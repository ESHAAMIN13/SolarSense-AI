"""
Runs against a REAL MongoDB, but only on purpose and only in a database whose name ends with _test.
How to run (PowerShell, inside backend/, in a NEW terminal):
    $env:RUN_INTEGRATION="1"; $env:MONGODB_DB="solarsense_test"
    python -m pytest tests/integration -q
    Remove-Item Env:RUN_INTEGRATION, Env:MONGODB_DB
At the end all documents in the test collections are deleted. Your real database is never touched.
(The database user has no dropDatabase right, which is good, so the empty database itself stays.)
"""
import os
import uuid

import pytest
from fastapi.testclient import TestClient
from pymongo import MongoClient

pytestmark = pytest.mark.skipif(os.environ.get("RUN_INTEGRATION") != "1",
                                reason="set RUN_INTEGRATION=1 to run against a real database")

SYSTEM = {"name": "Home roof", "latitude": 28.42, "longitude": 70.30, "timezone": "Asia/Karachi",
          "dc_capacity_kw": 5.0, "tilt_deg": 28, "azimuth_deg": 180}
PASSWORD = "a-long-test-password"
TEST_COLLECTIONS = ("users", "solar_systems", "refresh_tokens", "readings", "rate_limit_events")
COOKIE = "refresh_token"


def new_user(c):
    email = f"it-{uuid.uuid4().hex[:10]}@example.com"
    assert c.post("/api/v1/auth/register", json={"email": email, "password": PASSWORD}).status_code == 201
    token = c.post("/api/v1/auth/login", json={"email": email, "password": PASSWORD}).json()["access_token"]
    return email, {"Authorization": f"Bearer {token}"}


def set_cookie(c, value):
    c.cookies.clear()
    c.cookies.set(COOKIE, value, path="/api/v1/auth")


def cleanup(s):
    client = MongoClient(s.mongodb_uri, serverSelectionTimeoutMS=10000)
    for name in TEST_COLLECTIONS:
        client[s.mongodb_db][name].delete_many({})


def test_isolation_on_real_mongodb():
    from app.config.settings import get_settings
    from app.main import app

    s = get_settings()
    assert s.mongodb_db.endswith("_test"), "refusing to run: MONGODB_DB must end with _test"
    try:
        with TestClient(app) as c:            # starts the app: real client and real indexes
            email_a, a = new_user(c)
            _, b = new_user(c)

            sid = c.post("/api/v1/solar-systems", json=SYSTEM, headers=a).json()["id"]
            assert c.get(f"/api/v1/solar-systems/{sid}", headers=a).status_code == 200

            assert c.get(f"/api/v1/solar-systems/{sid}", headers=b).status_code == 404
            assert c.patch(f"/api/v1/solar-systems/{sid}", json={"name": "hacked"}, headers=b).status_code == 404
            assert c.delete(f"/api/v1/solar-systems/{sid}", headers=b).status_code == 404
            assert c.get("/api/v1/solar-systems", headers=b).json() == []

            mine = c.get(f"/api/v1/solar-systems/{sid}", headers=a).json()
            assert mine["name"] == "Home roof"
            assert c.post("/api/v1/auth/register", json={"email": email_a.upper(), "password": PASSWORD}).status_code == 409
    finally:
        cleanup(s)


def test_refresh_rotation_and_indexes_on_real_mongodb():
    from app.config.settings import get_settings
    from app.main import app

    s = get_settings()
    assert s.mongodb_db.endswith("_test"), "refusing to run: MONGODB_DB must end with _test"
    try:
        with TestClient(app) as c:
            email = f"it-{uuid.uuid4().hex[:10]}@example.com"
            c.post("/api/v1/auth/register", json={"email": email, "password": PASSWORD})
            t1 = c.post("/api/v1/auth/login", json={"email": email, "password": PASSWORD}).cookies.get(COOKIE)
            assert t1

            set_cookie(c, t1)
            r2 = c.post("/api/v1/auth/refresh")
            assert r2.status_code == 200
            t2 = r2.cookies.get(COOKIE)
            assert t2 and t2 != t1

            set_cookie(c, t1)                                              # replay of a used token
            assert c.post("/api/v1/auth/refresh").status_code == 401
            set_cookie(c, t2)                                              # newest token is revoked as well
            assert c.post("/api/v1/auth/refresh").status_code == 401

        info = MongoClient(s.mongodb_uri, serverSelectionTimeoutMS=10000)[s.mongodb_db]["refresh_tokens"].index_information()
        assert info["token_hash_1"].get("unique") is True
        assert info["expires_at_1"]["expireAfterSeconds"] == 0             # expired tokens are deleted by MongoDB
    finally:
        cleanup(s)

def test_readings_on_real_mongodb():
    from datetime import date, timedelta

    from app.config.settings import get_settings
    from app.main import app

    s = get_settings()
    assert s.mongodb_db.endswith("_test"), "refusing to run: MONGODB_DB must end with _test"
    day = (date.today() - timedelta(days=2)).isoformat()
    body = {"actual_kwh": 18.5, "sky": "sunny", "panel_state": "clean"}
    try:
        with TestClient(app) as c:
            _, a = new_user(c)
            _, b = new_user(c)
            sid = c.post("/api/v1/solar-systems", json=SYSTEM, headers=a).json()["id"]
            url = f"/api/v1/solar-systems/{sid}/readings"

            assert c.put(f"{url}/{day}", json=body, headers=a).status_code == 200
            assert c.put(f"{url}/{day}", json={**body, "actual_kwh": 19.0}, headers=a).status_code == 200   # same day: replaced
            listed = c.get(url, headers=a).json()
            assert len(listed) == 1 and listed[0]["actual_kwh"] == 19.0

            assert c.get(url, headers=b).status_code == 404
            assert c.put(f"{url}/{day}", json=body, headers=b).status_code == 404
            assert c.get(f"/api/v1/solar-systems/{sid}/calibration", headers=a).json()["status"] == "not_enough_data"

            assert c.delete(f"/api/v1/solar-systems/{sid}", headers=a).status_code == 204     # also removes its readings

        readings = MongoClient(s.mongodb_uri, serverSelectionTimeoutMS=10000)[s.mongodb_db]["readings"]
        assert readings.count_documents({}) == 0
        assert readings.index_information()["system_id_1_date_1"].get("unique") is True
    finally:
        cleanup(s)

def test_login_rate_limit_on_real_mongodb():
    from app.config.settings import get_settings
    from app.main import app

    s = get_settings()
    assert s.mongodb_db.endswith("_test"), "refusing to run: MONGODB_DB must end with _test"
    email = f"it-{uuid.uuid4().hex[:10]}@example.com"
    login = lambda password: {"email": email, "password": password}  # noqa: E731
    try:
        with TestClient(app) as c:
            assert c.post("/api/v1/auth/register", json=login(PASSWORD)).status_code == 201
            assert [c.post("/api/v1/auth/login", json=login("wrong-password-123")).status_code for _ in range(5)] == [401] * 5
            blocked = c.post("/api/v1/auth/login", json=login("wrong-password-123"))
            assert blocked.status_code == 429 and blocked.headers["retry-after"] == "900"
            assert c.post("/api/v1/auth/login", json=login(PASSWORD)).status_code == 429     # the right password is refused too

        events = MongoClient(s.mongodb_uri, serverSelectionTimeoutMS=10000)[s.mongodb_db]["rate_limit_events"]
        assert events.count_documents({}) >= 5
        assert events.index_information()["expires_at_1"]["expireAfterSeconds"] == 0       # MongoDB removes old events
    finally:
        cleanup(s)
