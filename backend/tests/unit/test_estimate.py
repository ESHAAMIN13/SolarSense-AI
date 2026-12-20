import pytest

from tests.unit.test_solar_systems import SYSTEM, alice, bob, create  # noqa: F401  (fixtures reused)

DAY = "2026-12-19"


def make_system(client, headers):
    return create(client, headers).json()["id"]


def est(client, headers, sid, **params):
    q = {"date": DAY, **params}
    return client.get(f"/api/v1/solar-systems/{sid}/estimate", params=q, headers=headers)


def test_estimate_basic_shape_and_honest_labels(client, alice):
    sid = make_system(client, alice)
    r = est(client, alice, sid)
    assert r.status_code == 200
    b = r.json()
    assert b["is_estimate"] is True and b["measured"] is False and b["calibrated"] is False
    assert b["model_version"].startswith("pvlib")
    assert len(b["hourly"]) == 24
    assert b["hourly"][0]["ac_power_kw"] == 0 and b["hourly"][12]["ac_power_kw"] > 1
    assert 15 < b["daily_energy_kwh"] < 26            # 5 kW system, clear December day, Rahim Yar Khan
    assert 2 < b["peak_power_kw"] < 5
    assert b["limitations"] and b["assumptions"]
    assert b["inputs"]["system_losses_pct"] == 14


def test_clouds_and_dust_reduce_energy(client, alice):
    sid = make_system(client, alice)
    clear = est(client, alice, sid).json()["daily_energy_kwh"]
    cloudy = est(client, alice, sid, cloud_cover_pct=80).json()["daily_energy_kwh"]
    assert cloudy < clear * 0.8
    dusty = est(client, alice, sid, soiling_loss_pct=10).json()
    assert dusty["daily_energy_kwh"] == pytest.approx(clear * 0.9, rel=0.02)
    assert dusty["energy_if_clean_kwh"] == pytest.approx(clear, rel=0.01)
    assert dusty["estimated_dust_loss_kwh"] == pytest.approx(clear * 0.1, rel=0.1)


def test_no_dust_means_no_dust_loss(client, alice):
    sid = make_system(client, alice)
    assert est(client, alice, sid).json()["estimated_dust_loss_kwh"] == 0


def test_lower_system_losses_give_more_energy(client, alice):
    sid = make_system(client, alice)
    a = est(client, alice, sid, system_losses_pct=14).json()["daily_energy_kwh"]
    b = est(client, alice, sid, system_losses_pct=5).json()["daily_energy_kwh"]
    assert b > a


@pytest.mark.parametrize("params", [
    {"cloud_cover_pct": 150}, {"temp_air_c": 200}, {"wind_ms": -1}, {"soiling_loss_pct": 95},
    {"system_losses_pct": 99}, {"date": "not-a-date"},
])
def test_bad_parameters_rejected(client, alice, params):
    sid = make_system(client, alice)
    assert est(client, alice, sid, **params).status_code == 422


def test_date_is_required(client, alice):
    sid = make_system(client, alice)
    assert client.get(f"/api/v1/solar-systems/{sid}/estimate", headers=alice).status_code == 422


def test_needs_login(client, alice):
    sid = make_system(client, alice)
    assert client.get(f"/api/v1/solar-systems/{sid}/estimate", params={"date": DAY}).status_code == 401


def test_other_user_cannot_estimate_my_system(client, alice, bob):
    sid = make_system(client, alice)
    assert est(client, bob, sid).status_code == 404
