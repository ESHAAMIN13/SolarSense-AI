import asyncio
from datetime import date

from app.modules.solar_systems.estimate_schemas import EstimateInputs, EstimateResponse, HourlyPoint
from app.services.power_estimator import estimate_power

MODEL_VERSION = "pvlib-pvwatts-clearsky-v0.1"


async def run_estimate(system: dict, day: date, *, cloud_cover_pct: float, temp_air_c: float, wind_ms: float,
                       soiling_loss_pct: float, system_losses_pct: float) -> EstimateResponse:
    base = dict(
        latitude=system["latitude"], longitude=system["longitude"], altitude_m=system.get("altitude_m") or 0.0,
        timezone=system["timezone"], dc_kw=system["dc_capacity_kw"], tilt_deg=system["tilt_deg"],
        azimuth_deg=system["azimuth_deg"], date=day.isoformat(), cloud_cover_pct=cloud_cover_pct,
        temp_air_c=temp_air_c, wind_ms=wind_ms, system_losses_pct=system_losses_pct,
    )

    def compute():
        now = estimate_power(**base, soiling_loss_pct=soiling_loss_pct)
        clean = estimate_power(**base, soiling_loss_pct=0.0) if soiling_loss_pct > 0 else now
        return now, clean

    now, clean = await asyncio.to_thread(compute)      # CPU work: keep off the event loop
    energy_now = round(float(now["ac_power_kW"].sum()), 2)          # hourly steps: kW x 1 h = kWh
    energy_clean = round(float(clean["ac_power_kW"].sum()), 2)
    hourly = [HourlyPoint(hour_local=ts.strftime("%H:%M"), ghi_w_m2=float(r.ghi_W_m2), ac_power_kw=float(r.ac_power_kW))
              for ts, r in now.iterrows()]

    return EstimateResponse(
        system_id=str(system["_id"]), date=day, model_version=MODEL_VERSION,
        inputs=EstimateInputs(cloud_cover_pct=cloud_cover_pct, temp_air_c=temp_air_c, wind_ms=wind_ms,
                              soiling_loss_pct=soiling_loss_pct, system_losses_pct=system_losses_pct),
        daily_energy_kwh=energy_now, peak_power_kw=round(float(now["ac_power_kW"].max()), 2),
        energy_if_clean_kwh=energy_clean, estimated_dust_loss_kwh=round(energy_clean - energy_now, 2),
        hourly=hourly,
        assumptions=[
            "Sunlight comes from a clear-sky model scaled by the cloud cover you entered. No live weather data is used yet.",
            "Cloud cover, air temperature, wind and dust loss are values you entered, not measurements.",
            f"System losses of {system_losses_pct:g}% are a starting value, not calibrated for this system.",
        ],
        limitations=[
            "This is an estimate, not a measured value.",
            "Not calibrated against this system's own inverter data.",
            "The relation between visible dust and power loss has not been validated; the dust loss is your input.",
        ],
    )
