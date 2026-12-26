import pytest
from bson import ObjectId
from fastapi.testclient import TestClient
from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError

from app.api.dependencies.db import get_db
from app.main import app


class FakeInsertResult:
    def __init__(self, inserted_id):
        self.inserted_id = inserted_id


class FakeDeleteResult:
    def __init__(self, deleted_count):
        self.deleted_count = deleted_count


class FakeUpdateResult:
    def __init__(self, modified_count):
        self.modified_count = modified_count


class FakeCursor:
    def __init__(self, docs):
        self.docs = docs

    def sort(self, key, direction):
        self.docs = sorted(self.docs, key=lambda d: d[key], reverse=direction == -1)
        return self

    async def to_list(self, length=None):
        return [dict(d) for d in self.docs[:length]]


class FakeCollection:
    """Tiny in-memory stand-in for a MongoDB collection (equality and $gt filters, $set only)."""

    def __init__(self, unique=()):
        self.docs, self.unique = [], unique        # unique: tuple of field tuples, e.g. (("system_id", "date"),)

    @staticmethod
    def _match(doc, flt):
        def ok(have, want):
            if isinstance(want, dict) and "$gt" in want:
                return have is not None and have > want["$gt"]
            return have == want
        return all(ok(doc.get(k), v) for k, v in flt.items())

    async def insert_one(self, doc):
        for fields in self.unique:
            if any(all(d.get(f) == doc.get(f) for f in fields) for d in self.docs):
                raise DuplicateKeyError("duplicate")
        doc = dict(doc)
        doc.setdefault("_id", ObjectId())
        self.docs.append(doc)
        return FakeInsertResult(doc["_id"])

    async def find_one(self, flt):
        for d in self.docs:
            if self._match(d, flt):
                return dict(d)
        return None

    def find(self, flt):
        return FakeCursor([d for d in self.docs if self._match(d, flt)])

    async def count_documents(self, flt):
        return sum(1 for d in self.docs if self._match(d, flt))

    async def find_one_and_update(self, flt, update, return_document=ReturnDocument.BEFORE):
        for d in self.docs:
            if self._match(d, flt):
                before = dict(d)
                d.update(update["$set"])
                return dict(d) if return_document == ReturnDocument.AFTER else before
        return None

    async def update_many(self, flt, update):
        n = 0
        for d in self.docs:
            if self._match(d, flt):
                d.update(update["$set"])
                n += 1
        return FakeUpdateResult(n)

    async def delete_many(self, flt):
        before = len(self.docs)
        self.docs = [d for d in self.docs if not self._match(d, flt)]
        return FakeDeleteResult(before - len(self.docs))

    async def delete_one(self, flt):
        for i, d in enumerate(self.docs):
            if self._match(d, flt):
                del self.docs[i]
                return FakeDeleteResult(1)
        return FakeDeleteResult(0)


class FakeDB:
    def __init__(self):
        self.cols = {"users": FakeCollection(unique=(("email",),)),
                     "refresh_tokens": FakeCollection(unique=(("token_hash",),)),
                     "readings": FakeCollection(unique=(("system_id", "date"),))}

    def __getitem__(self, name):
        return self.cols.setdefault(name, FakeCollection())

    async def command(self, name):
        return {"ok": 1}


@pytest.fixture
def db():
    return FakeDB()


@pytest.fixture
def client(db):
    app.dependency_overrides[get_db] = lambda: db
    yield TestClient(app)
    app.dependency_overrides.clear()
