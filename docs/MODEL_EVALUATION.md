# Model Evaluation

## Power estimator (pvlib PVWatts) - validation summary (2026-12-20)

Method: real measured irradiance (plane of array), module and ambient temperature, and AC power from
NREL PVDAQ system 4 (x-Si, 1.0 kW, Golden CO), year 2021, 254 usable days.
Model: pvlib PVWatts DC (gamma -0.4 %/C) x inverter efficiency 0.96, NO other losses.
Ratio = measured kWh / modelled kWh.

Results:
- Ratio by month 0.82-0.85 (measured module temp) and 0.83-0.87 (temperature modelled from ambient).
- Seasonal swing 0.03 (measured temp) and 0.04 (modelled temp): the physics shape is correct.
- Overall ratio 0.84-0.85 means about 15% system loss for this 14-year-old system, close to the 14% default in system_losses_pct.
- Modelled vs measured module temperature changes energy by only about 1-2%.

NOT validated yet:
1. Accuracy when irradiance comes from a weather provider (including GHI to plane-of-array conversion).
2. The relation between visible dust and power loss.
3. Hot, dusty climates such as Pakistan. Data is from Colorado only.
4. Other module types (CIS system 10 has not been tested).

Earlier tests (kept for the record):
- PVDAQ systems from pvoutput.org: capacity/tilt/azimuth are self-reported and unreliable. Implied loss ranged from -41% to +16%. Do not use them to set defaults.
- PVDAQ system 50 (Golden CO): irradiance sensor never worked in 2022. Real temperature reduced the seasonal error (swing 0.29 to 0.22) but could not remove it. Clouds and model error cannot be separated without irradiance.

## Rules that follow
- system_losses_pct stays an explicit parameter (default 14%, a starting point only).
- Every real system must be calibrated against its own measured data when available.
- Until calibrated, show users an estimate range, not a single number.
- Never claim an accuracy figure for Pakistan until we have measured data from Pakistan.

## Datasets used for validation (CC BY 4.0, attribution required)
NREL PVDAQ public datasets, https://data.openei.org/submissions/4568 (doi 10.25984/1846021). Used only for validation, not for production training.
