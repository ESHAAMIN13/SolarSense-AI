"""
SolarSense AI - power estimator (Phase 1)

Physics-based ESTIMATE of AC power for a fixed-tilt PV system.
Inputs: system specs + weather (cloud, temperature, wind) + dust (soiling) loss + system losses.
Weather values are passed in by the caller, so ANY weather provider can be plugged in later.
This is an estimate, not a measured value.
"""
import pandas as pd
from pvlib import irradiance
from pvlib.location import Location
from pvlib.modelchain import ModelChain
from pvlib.pvsystem import Array, FixedMount, PVSystem
from pvlib.temperature import TEMPERATURE_MODEL_PARAMETERS


def estimate_power(
    latitude, longitude, altitude_m, timezone,
    dc_kw, tilt_deg, azimuth_deg, date,
    cloud_cover_pct=0.0, temp_air_c=25.0, wind_ms=2.0, soiling_loss_pct=0.0,
    system_losses_pct=14.0, gamma_pdc=-0.004, inverter_efficiency=0.96,
):
    """Return a DataFrame (hourly) with ghi_W_m2 and ac_power_kW for one day."""
    location = Location(latitude, longitude, tz=timezone, altitude=altitude_m)
    times = pd.date_range(f"{date} 00:00", f"{date} 23:00", freq="1h", tz=timezone)

    clear = location.get_clearsky(times)
    solpos = location.get_solarposition(times)

    # Cloud effect on GHI (Kasten-Czeplak empirical relation), then split into dni/dhi
    c = cloud_cover_pct / 100.0
    ghi = clear["ghi"] * (1 - 0.75 * c ** 3.4)
    split = irradiance.erbs(ghi, solpos["zenith"], times.day_of_year)
    weather = pd.DataFrame(
        {"ghi": ghi, "dni": split["dni"], "dhi": split["dhi"],
         "temp_air": temp_air_c, "wind_speed": wind_ms},
        index=times,
    )

    array = Array(
        mount=FixedMount(surface_tilt=tilt_deg, surface_azimuth=azimuth_deg),
        module_parameters={"pdc0": dc_kw * 1000, "gamma_pdc": gamma_pdc},
        temperature_model_parameters=TEMPERATURE_MODEL_PARAMETERS["sapm"]["open_rack_glass_glass"],
    )
    system = PVSystem(
        arrays=[array],
        inverter_parameters={"pdc0": dc_kw * 1000, "eta_inv_nom": inverter_efficiency},
        # all pvlib default losses switched off: we apply an explicit, visible loss below
        losses_parameters=dict(soiling=0, shading=0, snow=0, mismatch=0, wiring=0,
                               connections=0, lid=0, nameplate_rating=0, age=0, availability=0),
    )
    mc = ModelChain.with_pvwatts(system, location)
    mc.run_model(weather)

    ac_kw = (mc.results.ac / 1000) * (1 - system_losses_pct / 100.0) * (1 - soiling_loss_pct / 100.0)
    return pd.DataFrame({"ghi_W_m2": ghi.round(0), "ac_power_kW": ac_kw.round(2)})


if __name__ == "__main__":
    base = dict(latitude=28.42, longitude=70.30, altitude_m=85, timezone="Asia/Karachi",
                dc_kw=5.0, tilt_deg=28, azimuth_deg=180, date="2026-12-19")
    scenarios = {
        "1. Clear sky, clean panels":      dict(cloud_cover_pct=0,  soiling_loss_pct=0),
        "2. Clear sky, 10% dust":          dict(cloud_cover_pct=0,  soiling_loss_pct=10),
        "3. 50% clouds, clean panels":     dict(cloud_cover_pct=50, soiling_loss_pct=0),
        "4. 50% clouds, 10% dust":         dict(cloud_cover_pct=50, soiling_loss_pct=10),
    }
    print("Rahim Yar Khan | 5 kW system | 2026-12-19 | ESTIMATED daily energy")
    for name, extra in scenarios.items():
        df = estimate_power(**base, **extra)
        print(f"{name:32s} -> {df['ac_power_kW'].sum():5.1f} kWh   (peak {df['ac_power_kW'].max():.2f} kW)")
