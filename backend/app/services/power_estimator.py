"""
SolarSense AI - power estimator

Physics-based ESTIMATE of AC power for a fixed-tilt PV system (pvlib PVWatts).
Weather values (cloud, temperature, wind) and losses are passed in by the caller, so any weather
provider can be plugged in later. This is an estimate, never a measured value.
Validation results: docs/MODEL_EVALUATION.md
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
