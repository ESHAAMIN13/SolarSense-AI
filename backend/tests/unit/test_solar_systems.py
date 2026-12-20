import pytest

SYSTEM = {"name": "Home roof", "latitude": 28.42, "longitude": 70.30, "altitude_m": 85,
          "timezone": "Asia/Karachi", "dc_capacity_kw": 5.0, "tilt_deg": 28, "azimuth_deg": 180,
          "panel_count": 10}


def make_user(client, email):
    pw = "a-long-test-password"
    client.post("/api/v1/auth/register", json={"email": email, "password": pw})
    token = client.post("/api/v1/auth/login", json={"email": email, "password": pw}).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def alice(client):
    return make_user(client, "alice@example.com")


@pytest.fixture
def bob(client):
    return make_user(client, "bob@example.com")


def create(client, headers, **over):
    return client.post("/api/v1/solar-systems", json={**SYSTEM, **over}, headers=headers)


# ---------- basic behaviour ----------
def test_create_list_get_update_delete(client, alice):
    r = create(client, alice)
    assert r.status_code == 201
    sid = r.json()["id"]
    assert r.json()["name"] == "Home roof"
    assert "user_id" not in r.json()

    assert [s["id"] for s in client.get("/api/v1/solar-systems", headers=alice).json()] == [sid]
    assert client.get(f"/api/v1/solar-systems/{sid}", headers=alice).json()["dc_capacity_kw"] == 5.0

    u = client.patch(f"/api/v1/solar-systems/{sid}", json={"tilt_deg": 30}, headers=alice)
    assert u.status_code == 200 and u.json()["tilt_deg"] == 30 and u.json()["name"] == "Home roof"

    assert client.delete(f"/api/v1/solar-systems/{sid}", headers=alice).status_code == 204
    assert client.get(f"/api/v1/solar-systems/{sid}", headers=alice).status_code == 404


def test_requires_login(client):
    assert client.get("/api/v1/solar-systems").status_code == 401
    assert client.post("/api/v1/solar-systems", json=SYSTEM).status_code == 401


# ---------- validation ----------
@pytest.mark.parametrize("over", [
    {"latitude": 95}, {"longitude": -200}, {"dc_capacity_kw": 0}, {"dc_capacity_kw": -3},
    {"tilt_deg": 120}, {"azimuth_deg": 400}, {"timezone": "Mars/Base"}, {"name": ""},
])
def test_invalid_values_rejected(client, alice, over):
    assert create(client, alice, **over).status_code == 422


def test_empty_patch_rejected(client, alice):
    sid = create(client, alice).json()["id"]
    assert client.patch(f"/api/v1/solar-systems/{sid}", json={}, headers=alice).status_code == 422


def test_cannot_set_owner_through_body(client, alice, bob):
    assert create(client, alice, user_id="000000000000000000000000").status_code == 422
    sid = create(client, alice).json()["id"]
    r = client.patch(f"/api/v1/solar-systems/{sid}", json={"user_id": "000000000000000000000000"}, headers=alice)
    assert r.status_code == 422


def test_system_limit(client, alice, monkeypatch):
    from app.modules.solar_systems import service
    monkeypatch.setattr(service, "MAX_SYSTEMS_PER_USER", 2)
    assert create(client, alice).status_code == 201
    assert create(client, alice).status_code == 201
    assert create(client, alice).status_code == 409


# ---------- DATA ISOLATION: user B must never touch user A's data ----------
def test_other_user_cannot_read(client, alice, bob):
    sid = create(client, alice).json()["id"]
    assert client.get(f"/api/v1/solar-systems/{sid}", headers=bob).status_code == 404


def test_other_user_list_is_empty(client, alice, bob):
    create(client, alice)
    assert client.get("/api/v1/solar-systems", headers=bob).json() == []


def test_other_user_cannot_update(client, alice, bob):
    sid = create(client, alice).json()["id"]
    r = client.patch(f"/api/v1/solar-systems/{sid}", json={"name": "hacked", "dc_capacity_kw": 1}, headers=bob)
    assert r.status_code == 404
    mine = client.get(f"/api/v1/solar-systems/{sid}", headers=alice).json()
    assert mine["name"] == "Home roof" and mine["dc_capacity_kw"] == 5.0


def test_other_user_cannot_delete(client, alice, bob):
    sid = create(client, alice).json()["id"]
    assert client.delete(f"/api/v1/solar-systems/{sid}", headers=bob).status_code == 404
    assert client.get(f"/api/v1/solar-systems/{sid}", headers=alice).status_code == 200


def test_missing_and_foreign_look_identical(client, alice, bob):
    sid = create(client, alice).json()["id"]
    foreign = client.get(f"/api/v1/solar-systems/{sid}", headers=bob)
    missing = client.get("/api/v1/solar-systems/000000000000000000000000", headers=bob)
    bad_id = client.get("/api/v1/solar-systems/not-an-id", headers=bob)
    assert foreign.status_code == missing.status_code == bad_id.status_code == 404
    assert foreign.json() == missing.json() == bad_id.json()


def test_each_user_sees_only_own_systems(client, alice, bob):
    a = create(client, alice, name="A1").json()["id"]
    b = create(client, bob, name="B1").json()["id"]
    assert [s["id"] for s in client.get("/api/v1/solar-systems", headers=alice).json()] == [a]
    assert [s["id"] for s in client.get("/api/v1/solar-systems", headers=bob).json()] == [b]
