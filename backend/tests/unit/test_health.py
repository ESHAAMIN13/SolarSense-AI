from app.api.dependencies.db import get_db
from app.main import app


class FailingDB:
    async def command(self, name):
        raise RuntimeError("secret connection details should never leak")


def test_health_ok(client):
    r = client.get("/api/v1/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_docs_available(client):
    assert client.get("/docs").status_code == 200


def test_health_db_ok(client):
    r = client.get("/api/v1/health/db")
    assert r.status_code == 200
    assert r.json() == {"status": "ok", "database": "connected"}


def test_health_db_failure_hides_details(client):
    app.dependency_overrides[get_db] = lambda: FailingDB()
    r = client.get("/api/v1/health/db")
    assert r.status_code == 503
    assert "secret" not in r.text
