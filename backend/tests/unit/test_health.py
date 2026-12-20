from fastapi.testclient import TestClient

from app.api.dependencies.db import get_db
from app.main import app

client = TestClient(app)


class FakeDB:
    def __init__(self, fail=False):
        self.fail = fail

    async def command(self, name):
        if self.fail:
            raise RuntimeError("secret connection details should never leak")
        return {"ok": 1}


def test_health_ok():
    r = client.get("/api/v1/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["app"] == "SolarSense AI"


def test_docs_available():
    assert client.get("/docs").status_code == 200


def test_health_db_ok():
    app.dependency_overrides[get_db] = lambda: FakeDB()
    try:
        r = client.get("/api/v1/health/db")
    finally:
        app.dependency_overrides.clear()
    assert r.status_code == 200
    assert r.json() == {"status": "ok", "database": "connected"}


def test_health_db_failure_hides_details():
    app.dependency_overrides[get_db] = lambda: FakeDB(fail=True)
    try:
        r = client.get("/api/v1/health/db")
    finally:
        app.dependency_overrides.clear()
    assert r.status_code == 503
    assert "secret" not in r.text
