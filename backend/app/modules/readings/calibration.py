"""
Compares real daily energy with the ideal physics estimate, on SUNNY days only (clouds cannot be modelled without
weather data). Ratio = actual kWh / estimate with no losses. 1.0 would mean a perfect system.
Dust: median ratio on clean sunny days against dusty sunny days.
"""
from statistics import median

from app.services.power_estimator import estimate_power

MIN_SUNNY_DAYS = 5
GOOD_SUNNY_DAYS = 10
MIN_PER_DUST_GROUP = 3
MAX_READINGS_USED = 120          # the newest sunny readings: keeps the request fast
DEFAULT_TEMP_C = 25.0


def ideal_energy_kwh(system: dict, day: str, temp_air_c: float | None) -> float:
    df = estimate_power(
        latitude=system["latitude"], longitude=system["longitude"], altitude_m=system.get("altitude_m") or 0.0,
        timezone=system["timezone"], dc_kw=system["dc_capacity_kw"], tilt_deg=system["tilt_deg"],
        azimuth_deg=system["azimuth_deg"], date=day, cloud_cover_pct=0,
        temp_air_c=DEFAULT_TEMP_C if temp_air_c is None else temp_air_c, wind_ms=2.0,
        soiling_loss_pct=0, system_losses_pct=0)
    return float(df["ac_power_kW"].sum())


def compute_calibration(system: dict, readings: list[dict]) -> dict:
    sunny = [r for r in readings if r["sky"] == "sunny"][:MAX_READINGS_USED]      # readings come newest first
    rows = []
    for r in sunny:
        ideal = ideal_energy_kwh(system, r["date"], r.get("temp_air_c"))
        if ideal > 0.5:
            rows.append((r["actual_kwh"] / ideal, r["panel_state"]))
    ratios = [x for x, _ in rows]
    clean = [x for x, s in rows if s == "clean"]
    dusty = [x for x, s in rows if s == "dusty"]

    n = len(ratios)
    out = {
        "readings_total": len(readings), "sunny_days_used": n,
        "min_sunny_days_required": MIN_SUNNY_DAYS, "good_confidence_days": GOOD_SUNNY_DAYS,
        "factor": None, "implied_system_loss_pct": None, "ratio_min": None, "ratio_max": None,
        "readings_vary_a_lot": False, "clean_sunny_days": len(clean), "dusty_sunny_days": len(dusty),
        "measured_dust_loss_pct": None,
    }
    if n < MIN_SUNNY_DAYS:
        out["status"] = "not_enough_data"
    else:
        factor = median(ratios)
        out.update(factor=round(factor, 3), implied_system_loss_pct=round((1 - factor) * 100, 1),
                   ratio_min=round(min(ratios), 3), ratio_max=round(max(ratios), 3),
                   readings_vary_a_lot=max(ratios) > 1.5 * min(ratios),
                   status="ok" if n >= GOOD_SUNNY_DAYS else "low_confidence")
    if len(clean) >= MIN_PER_DUST_GROUP and len(dusty) >= MIN_PER_DUST_GROUP:
        out["measured_dust_loss_pct"] = round((1 - median(dusty) / median(clean)) * 100, 1)

    out["assumptions"] = [
        "Only days you marked as sunny are used, because clouds cannot be modelled without weather data.",
        "If you did not enter an air temperature for a day, 25 °C is assumed. Hot days lower real output, which "
        "makes the loss look bigger than it is.",
        "The ideal estimate comes from the physics model with no losses at all.",
    ]
    out["limitations"] = [
        "A few days are a rough guide. The more sunny days, the better.",
        "The dust figure compares your 'clean' and 'dusty' sunny days and also contains any other difference between those days.",
        "Your inverter's own daily energy figure is the best source for the readings.",
    ]
    return out
