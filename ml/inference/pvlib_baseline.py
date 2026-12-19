"""
SolarSense AI - pvlib baseline (Phase 1, Step 2)

Estimates AC power of a fixed-tilt PV system under CLEAR-SKY conditions.
This is an ESTIMATE from a physics model, not a measured value.
Later, real weather data (cloud/irradiance) replaces the clear-sky inputs.
"""
import pandas as pd
from pvlib.location import Location
from pvlib.pvsystem import PVSystem, Array, FixedMount
from pvlib.modelchain import ModelChain
from pvlib.temperature import TEMPERATURE_MODEL_PARAMETERS

# ---- Inputs (later these come from the user's registered solar system) ----
LATITUDE = 28.42          # Rahim Yar Khan, Pakistan (approx.)
LONGITUDE = 70.30
ALTITUDE_M = 85
TIMEZONE = "Asia/Karachi"

SYSTEM_DC_KW = 5.0        # total panel capacity in kW (DC)
TILT_DEG = 28             # panel tilt (roughly equal to latitude)
AZIMUTH_DEG = 180         # 180 = facing south
GAMMA_PDC = -0.004        # power loss per deg C above 25C (typical silicon)
INVERTER_EFFICIENCY = 0.96
DATE = "2026-12-19"
# --------------------------------------------------------------------------

location = Location(LATITUDE, LONGITUDE, tz=TIMEZONE, altitude=ALTITUDE_M, name="Rahim Yar Khan")

times = pd.date_range(f"{DATE} 00:00", f"{DATE} 23:00", freq="1h", tz=TIMEZONE)
clearsky = location.get_clearsky(times)   # ghi, dni, dhi in W/m2

weather = clearsky.copy()
weather["temp_air"] = 20.0     # placeholder air temperature (deg C)
weather["wind_speed"] = 2.0    # placeholder wind speed (m/s)

array = Array(
    mount=FixedMount(surface_tilt=TILT_DEG, surface_azimuth=AZIMUTH_DEG),
    module_parameters={"pdc0": SYSTEM_DC_KW * 1000, "gamma_pdc": GAMMA_PDC},
    temperature_model_parameters=TEMPERATURE_MODEL_PARAMETERS["sapm"]["open_rack_glass_glass"],
)
system = PVSystem(
    arrays=[array],
    inverter_parameters={"pdc0": SYSTEM_DC_KW * 1000, "eta_inv_nom": INVERTER_EFFICIENCY},
)

mc = ModelChain.with_pvwatts(system, location)
mc.run_model(weather)

result = pd.DataFrame({
    "ghi_W_m2": clearsky["ghi"].round(0),
    "ac_power_kW": (mc.results.ac / 1000).round(2),
})
print(f"Location: {location.name} | Date: {DATE} | System: {SYSTEM_DC_KW} kW DC")
print(result[result["ac_power_kW"] > 0].to_string())
daily_kwh = float(result["ac_power_kW"].sum())  # hourly steps -> kW * 1h = kWh
print(f"\nEstimated clear-sky energy for the day: {daily_kwh:.1f} kWh")
print("NOTE: clear-sky ESTIMATE (upper bound). Real output is lower with clouds/dust.")
