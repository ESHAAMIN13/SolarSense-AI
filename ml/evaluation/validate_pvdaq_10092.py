"""
SolarSense AI - validation of the pvlib estimator on PVDAQ system 10092 (Tucson, AZ), year 2023.

Compares our estimate (with NO system losses) against REAL measured daily energy.
There is no irradiance sensor, so clouds cannot be modelled for this system.
The clearest days are the ones with the highest real/estimate ratio.
Then we test what system-loss percentage would make the estimate match reality.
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
    r = estimate_power(**SITE, date=d, cloud_cover_pct=0, soiling_loss_pct=0, system_losses_pct=0)
    est.append(r["ac_power_kW"].sum())      # hourly steps -> kWh
df["clear_sky_no_loss_kwh"] = est
df["month"] = pd.to_datetime(df["date"]).dt.month

# Clearest days are found WITHOUT assuming any loss (ratio of real to no-loss estimate)
raw_ratio = df["actual_kwh"] / df["clear_sky_no_loss_kwh"]
clear = raw_ratio >= raw_ratio.quantile(0.90)          # clearest 10% of days
df["raw_ratio"] = raw_ratio
df.to_csv(OUT, index=False)

print(f"Days compared: {len(df)} | clearest 10%: {int(clear.sum())} days")
print(f"Real energy 2023: {df['actual_kwh'].sum():.0f} kWh")
print()
print("What if the system losses were X%? (ratio = real / estimate on the clearest days)")
print("  losses%   median ratio   (1.00 = estimate matches reality)")
for loss in [14, 10, 6, 3, 0]:
    r = (df.loc[clear, "actual_kwh"] / (df.loc[clear, "clear_sky_no_loss_kwh"] * (1 - loss / 100))).median()
    print(f"  {loss:5d}      {r:6.2f}")
print()
print("Clearest-day ratio vs ideal no-loss estimate, by month (low in summer = heat losses):")
print(df.groupby("month")["raw_ratio"].quantile(0.9).round(2).to_string())
print()
print("Saved:", OUT)
