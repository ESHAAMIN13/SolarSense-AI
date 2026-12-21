from datetime import date, timedelta

import pytest

from app.modules.readings.calibration import ideal_energy_kwh
from tests.unit.test_solar_systems import SYSTEM, alice, bob, create  # noqa: F401  (fixtures reused)

TZ_TODAY = lambda: date.today()                                      # noqa: E731  (tests use days well inside the valid range)


def day(n):
    return (TZ_TODAY() - timedelta(days=n)).isoformat()


def reading(**over):
    return {"actual_kwh": 20.0, "sky": "sunny", "panel_state": "clean", **over}


def put(client, headers, sid, d, **over):
    return client.put(f"/api/v1/solar-systems/{sid}/readings/{d}", json=reading(**over), headers=headers)


@pytest.fixture
def sid(client, alice):
    return create(client, alice).json()["id"]


# ---------- basic behaviour ----------
def test_save_list_replace_delete(client, alice, sid):
    r = put(client, alice, sid, day(2), actual_kwh=18.4, notes="after rain")
    assert r.status_code == 200 and r.json()["actual_kwh"] == 18.4 and r.json()["date"] == day(2)
    put(client, alice, sid, day(3), actual_kwh=17.0)
    listed = client.get(f"/api/v1/solar-systems/{sid}/readings", headers=alice).json()
    assert [x["date"] for x in listed] == [day(2), day(3)]                      # newest first

    put(client, alice, sid, day(2), actual_kwh=19.9, sky="partly")              # same day again: replaces, no duplicate
    listed = client.get(f"/api/v1/solar-systems/{sid}/readings", headers=alice).json()
    assert len(listed) == 2 and listed[0]["actual_kwh"] == 19.9 and listed[0]["sky"] == "partly"

    assert client.delete(f"/api/v1/solar-systems/{sid}/readings/{day(2)}", headers=alice).status_code == 204
    assert client.delete(f"/api/v1/solar-systems/{sid}/readings/{day(2)}", headers=alice).status_code == 404
    assert len(client.get(f"/api/v1/solar-systems/{sid}/readings", headers=alice).json()) == 1


def test_requires_login(client, sid):
    assert client.get(f"/api/v1/solar-systems/{sid}/readings").status_code == 401
    assert client.put(f"/api/v1/solar-systems/{sid}/readings/{day(1)}", json=reading()).status_code == 401
    assert client.get(f"/api/v1/solar-systems/{sid}/calibration").status_code == 401


# ---------- validation ----------
@pytest.mark.parametrize("over", [
    {"actual_kwh": -1}, {"sky": "stormy"}, {"panel_state": "filthy"}, {"temp_air_c": 99}, {"notes": "x" * 301},
    {"user_id": "000000000000000000000000"},
])
def test_invalid_readings_rejected(client, alice, sid, over):
    assert put(client, alice, sid, day(1), **over).status_code == 422


def test_impossible_energy_rejected(client, alice, sid):
    r = put(client, alice, sid, day(1), actual_kwh=5.0 * 24 + 1)                # 5 kW system cannot make this in a day
    assert r.status_code == 422 and "more energy" in r.json()["detail"]


def test_future_and_ancient_dates_rejected(client, alice, sid):
    assert put(client, alice, sid, (date.today() + timedelta(days=3)).isoformat()).status_code == 422
    assert put(client, alice, sid, (date.today() - timedelta(days=366 * 6)).isoformat()).status_code == 422
    assert put(client, alice, sid, "not-a-date").status_code == 422


# ---------- data isolation ----------
def test_other_user_cannot_touch_readings(client, alice, bob, sid):
    put(client, alice, sid, day(2), actual_kwh=18.4)
    for call in (
        lambda: client.get(f"/api/v1/solar-systems/{sid}/readings", headers=bob),
        lambda: put(client, bob, sid, day(5)),
        lambda: put(client, bob, sid, day(2), actual_kwh=1.0),
        lambda: client.delete(f"/api/v1/solar-systems/{sid}/readings/{day(2)}", headers=bob),
        lambda: client.get(f"/api/v1/solar-systems/{sid}/calibration", headers=bob),
    ):
        assert call().status_code == 404
    mine = client.get(f"/api/v1/solar-systems/{sid}/readings", headers=alice).json()
    assert [x["date"] for x in mine] == [day(2)] and mine[0]["actual_kwh"] == 18.4


def test_missing_and_foreign_system_look_identical(client, alice, bob, sid):
    foreign = client.get(f"/api/v1/solar-systems/{sid}/readings", headers=bob)
    missing = client.get("/api/v1/solar-systems/000000000000000000000000/readings", headers=bob)
    assert foreign.status_code == missing.status_code == 404 and foreign.json() == missing.json()


def test_deleting_a_system_deletes_its_readings(client, alice, db, sid):
    put(client, alice, sid, day(2))
    assert len(db["readings"].docs) == 1
    assert client.delete(f"/api/v1/solar-systems/{sid}", headers=alice).status_code == 204
    assert db["readings"].docs == []


# ---------- calibration ----------
SYS_DOC = {**SYSTEM, "altitude_m": 85}


def fake_actual(d, factor, temp=None):
    """What a system with the given 'efficiency factor' would really produce on that day."""
    return round(ideal_energy_kwh(SYS_DOC | {"dc_capacity_kw": SYSTEM["dc_capacity_kw"]}, d, temp) * factor, 2)


def test_not_enough_data(client, alice, sid):
    for n in range(1, 4):
        put(client, alice, sid, day(n), actual_kwh=fake_actual(day(n), 0.85))
    body = client.get(f"/api/v1/solar-systems/{sid}/calibration", headers=alice).json()
    assert body["status"] == "not_enough_data" and body["factor"] is None
    assert body["sunny_days_used"] == 3 and body["readings_total"] == 3


def test_factor_is_recovered_and_confidence_grows(client, alice, sid):
    for n in range(1, 8):
        put(client, alice, sid, day(n), actual_kwh=fake_actual(day(n), 0.85))
    low = client.get(f"/api/v1/solar-systems/{sid}/calibration", headers=alice).json()
    assert low["status"] == "low_confidence" and low["factor"] == pytest.approx(0.85, abs=0.01)
    assert low["implied_system_loss_pct"] == pytest.approx(15.0, abs=1.0)
    for n in range(8, 13):
        put(client, alice, sid, day(n), actual_kwh=fake_actual(day(n), 0.85))
    ok = client.get(f"/api/v1/solar-systems/{sid}/calibration", headers=alice).json()
    assert ok["status"] == "ok" and ok["sunny_days_used"] == 12
    assert ok["assumptions"] and ok["limitations"]


def test_cloudy_and_partly_days_are_ignored(client, alice, sid):
    for n in range(1, 8):
        put(client, alice, sid, day(n), actual_kwh=fake_actual(day(n), 0.85))
    put(client, alice, sid, day(9), actual_kwh=3.0, sky="cloudy")
    put(client, alice, sid, day(10), actual_kwh=9.0, sky="partly")
    body = client.get(f"/api/v1/solar-systems/{sid}/calibration", headers=alice).json()
    assert body["readings_total"] == 9 and body["sunny_days_used"] == 7
    assert body["factor"] == pytest.approx(0.85, abs=0.01)


def test_entered_temperature_is_used(client, alice, sid):
    for n in range(1, 8):
        put(client, alice, sid, day(n), actual_kwh=fake_actual(day(n), 0.88, temp=42), temp_air_c=42)
    hot = client.get(f"/api/v1/solar-systems/{sid}/calibration", headers=alice).json()
    assert hot["factor"] == pytest.approx(0.88, abs=0.01)                      # heat is not mistaken for system loss


def test_measured_dust_loss(client, alice, sid):
    for n in range(1, 5):
        put(client, alice, sid, day(n), actual_kwh=fake_actual(day(n), 0.90), panel_state="clean")
    for n in range(5, 9):
        put(client, alice, sid, day(n), actual_kwh=fake_actual(day(n), 0.81), panel_state="dusty")
    body = client.get(f"/api/v1/solar-systems/{sid}/calibration", headers=alice).json()
    assert body["clean_sunny_days"] == 4 and body["dusty_sunny_days"] == 4
    assert body["measured_dust_loss_pct"] == pytest.approx(10.0, abs=1.0)       # 1 - 0.81/0.90


def test_no_dust_figure_without_both_groups(client, alice, sid):
    for n in range(1, 8):
        put(client, alice, sid, day(n), actual_kwh=fake_actual(day(n), 0.85), panel_state="clean")
    body = client.get(f"/api/v1/solar-systems/{sid}/calibration", headers=alice).json()
    assert body["measured_dust_loss_pct"] is None


def test_wildly_different_readings_are_flagged(client, alice, sid):
    factors = [0.4, 0.9, 0.5, 0.95, 0.45, 0.9]
    for n, f in enumerate(factors, start=1):
        put(client, alice, sid, day(n), actual_kwh=fake_actual(day(n), f))
    body = client.get(f"/api/v1/solar-systems/{sid}/calibration", headers=alice).json()
    assert body["readings_vary_a_lot"] is True
