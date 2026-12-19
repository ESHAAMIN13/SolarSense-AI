"""
SolarSense AI - validation of the pvlib estimator on PVDAQ system 10092 (Tucson, AZ), year 2023.

Compares our CLEAR-SKY estimate with the REAL measured daily energy.
There is no irradiance sensor, so we cannot model clouds for this system.
Idea: on clear days, real output should be close to our clear-sky estimate.
Days with the highest real/estimate ratio are the clearest days.
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "inference"))
from power_estimator import estimate_power  # noqa: E402

DATA = Path("ml/datasets/raw/10092_2023.csv")
OUT = Path("ml/evaluation/validation_10092_2023.csv")

# From PVDAQ metadata for system 10092
SITE = dict(latitude=32.2163, longitude=-110.8851, altitude_m=783,
            timezone="America/Phoenix", dc_kw=4.725, tilt_deg=30, azimuth_deg=180)

df = pd.read_csv(DATA).rename(columns={"Unnamed: 0": "date",
                                       "ac_energy_inv_16513_daily_sum": "actual_kwh"})
df = df[["date", "actual_kwh"]]

est = []
for d in df["date"]:
    r = estimate_power(**SITE, date=d, cloud_cover_pct=0, soiling_loss_pct=0)
    est.append(r["ac_power_kW"].sum())      # hourly steps -> kWh
df["clear_sky_est_kwh"] = est
df["ratio"] = df["actual_kwh"] / df["clear_sky_est_kwh"]
df["month"] = pd.to_datetime(df["date"]).dt.month
df.to_csv(OUT, index=False)

clear_days = df[df["ratio"] >= df["ratio"].quantile(0.90)]   # clearest 10% of days
print(f"Days compared: {len(df)}")
print(f"Total real energy 2023:      {df['actual_kwh'].sum():8.0f} kWh")
print(f"Total clear-sky estimate:    {df['clear_sky_est_kwh'].sum():8.0f} kWh (upper bound)")
print()
print("Ratio real / clear-sky estimate (1.00 = estimate matches reality):")
print(f"  clearest 10% of days: median {clear_days['ratio'].median():.2f}, "
      f"range {clear_days['ratio'].min():.2f} to {clear_days['ratio'].max():.2f}")
print(f"  all days:             median {df['ratio'].median():.2f}")
print()
print("90th percentile of the ratio by month (= clearest days of each month):")
print(df.groupby("month")["ratio"].quantile(0.9).round(2).to_string())
print()
print("Saved:", OUT)
