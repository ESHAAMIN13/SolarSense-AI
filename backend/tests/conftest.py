import pytest
from bson import ObjectId
from fastapi.testclient import TestClient
from pymongo.errors import DuplicateKeyError

from app.api.dependencies.db import get_db
from app.main import app


class FakeInsertResult:
    def __init__(self, inserted_id):
        self.inserted_id = inserted_id


class FakeCollection:
    """Tiny in-memory stand-in for a MongoDB collection (equality filters only)."""

    def __init__(self, unique_field=None):
        self.docs, self.unique_field = [], unique_field

    async def insert_one(self, doc):
        if self.unique_field and any(d.get(self.unique_field) == doc.get(self.unique_field) for d in self.docs):
            raise DuplicateKeyError("duplicate")
        doc = dict(doc)
        doc.setdefault("_id", ObjectId())
        self.docs.append(doc)
        return FakeInsertResult(doc["_id"])

    async def find_one(self, flt):
        for d in self.docs:
            if all(d.get(k) == v for k, v in flt.items()):
                return dict(d)
        return None


class FakeDB:
    def __init__(self):
        self.cols = {"users": FakeCollection(unique_field="email")}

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
