"""
SolarSense AI - does REAL temperature remove the seasonal error? (PVDAQ system 50, Golden CO, 2022)

No irradiance sensor worked, so we compare on clear days only.
We run the estimator twice: (a) air temperature fixed at 25C, (b) real hourly ambient temperature.
If the physics is right, (b) should show a much flatter ratio across the months than (a).
Real/estimate ratio uses NO system losses, so the overall level is not the point; the SHAPE is.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "inference"))
from power_estimator import estimate_power  # noqa: E402

RAW = Path("ml/datasets/raw/pvdaq_50_2022")
SUMMARY = Path("ml/datasets/processed/system50_2022_daily.csv")
OUT = Path("ml/evaluation/validation_system50_2022.csv")

# PVDAQ metadata for system 50 (NREL x-Si 6). Timestamps are fixed UTC-7 (no daylight saving).
SITE = dict(latitude=39.742, longitude=-105.1727, altitude_m=1994.7, timezone="Etc/GMT+7",
            dc_kw=6.0, tilt_deg=45, azimuth_deg=158)


def hourly_ambient(df):
    t = pd.to_datetime(df["measured_on"])
    amb = df["ambient_temp__759"].where(df["ambient_temp__759"].between(-40, 50))
    h = amb.groupby(t.dt.hour).mean().reindex(range(24))
    return h.interpolate(limit_direction="both").to_numpy()


def main():
    days = pd.read_csv(SUMMARY)
    days = days[(days["ac_energy_kwh"] > 5) & (days["rows"] >= 1400)]
    rows = []
    for _, r in days.iterrows():
        f = RAW / f"system_50__date_{r['date'].replace('-', '_')}.csv"
        if not f.exists():
            continue
        temps = hourly_ambient(pd.read_csv(f))
        if np.isnan(temps).any():
            continue
        e25 = estimate_power(**SITE, date=r["date"], temp_air_c=25.0, system_losses_pct=0)["ac_power_kW"].sum()
        ereal = estimate_power(**SITE, date=r["date"], temp_air_c=temps, system_losses_pct=0)["ac_power_kW"].sum()
        rows.append(dict(date=r["date"], actual_kwh=r["ac_energy_kwh"], est_25c=e25, est_real_temp=ereal))
    df = pd.DataFrame(rows)
    df["month"] = pd.to_datetime(df["date"]).dt.month
    df["ratio_25c"] = df["actual_kwh"] / df["est_25c"]
    df["ratio_real_temp"] = df["actual_kwh"] / df["est_real_temp"]
    df.to_csv(OUT, index=False)

    m = df.groupby("month")[["ratio_25c", "ratio_real_temp"]].quantile(0.9).round(2)
    print(f"Days compared: {len(df)}")
    print("\nClearest-day ratio (90th percentile) by month: real kWh / estimate")
    print(m.to_string())
    swing = lambda s: s.max() - s.min()
    print(f"\nSeasonal swing (highest month minus lowest month):")
    print(f"  temperature fixed at 25C: {swing(m['ratio_25c']):.2f}")
    print(f"  real temperature:         {swing(m['ratio_real_temp']):.2f}   (smaller = physics shape is better)")
    print("Saved:", OUT)


if __name__ == "__main__":
    main()
