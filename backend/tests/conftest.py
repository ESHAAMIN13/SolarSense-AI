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
    """Tiny in-memory stand-in for a MongoDB collection (equality filters, $set only)."""

    def __init__(self, unique_field=None):
        self.docs, self.unique_field = [], unique_field

    @staticmethod
    def _match(doc, flt):
        return all(doc.get(k) == v for k, v in flt.items())

    async def insert_one(self, doc):
        if self.unique_field and any(d.get(self.unique_field) == doc.get(self.unique_field) for d in self.docs):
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

    async def delete_one(self, flt):
        for i, d in enumerate(self.docs):
            if self._match(d, flt):
                del self.docs[i]
                return FakeDeleteResult(1)
        return FakeDeleteResult(0)


class FakeDB:
    def __init__(self):
        self.cols = {"users": FakeCollection(unique_field="email"),
                     "refresh_tokens": FakeCollection(unique_field="token_hash")}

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
