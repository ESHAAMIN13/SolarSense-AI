"""
SolarSense AI - validate the PV physics with REAL measured irradiance (plane of array).
Usage: python ml/evaluation/validate_pvdaq_poa.py SYSTEM_ID YEAR DC_KW

Inputs from the system itself: POA irradiance, module temperature, ambient temperature, AC power.
Model: pvlib PVWatts DC (temperature coefficient -0.4 %/C) x inverter efficiency 0.96, NO other losses.
Two variants: (A) measured module temperature, (B) module temperature modelled from ambient (SAPM, wind 1 m/s).
Ratio = measured kWh / modelled kWh. 1.00 = model matches. A flat ratio across months = good physics.
"""
import argparse
from pathlib import Path

import pandas as pd
from pvlib import pvsystem, temperature

GAMMA, INV_EFF, WIND = -0.004, 0.96, 1.0
SAPM = temperature.TEMPERATURE_MODEL_PARAMETERS["sapm"]["open_rack_glass_glass"]


def load_year(folder):
    frames = []
    for f in sorted(folder.glob("*.csv")):
        try:
            frames.append(pd.read_csv(f))
        except Exception:
            pass
    df = pd.concat(frames, ignore_index=True)
    df["t"] = pd.to_datetime(df["measured_on"], errors="coerce")
    return df.dropna(subset=["t"]).sort_values("t").reset_index(drop=True)


def cols(df, prefix):
    return [c for c in df.columns if c.startswith(prefix)]


def build(df, dc_kw):
    poa_col = max(cols(df, "poa_irradiance"), key=lambda c: df[c].between(50, 1500).sum())
    ac_col = cols(df, "ac_power")[0]
    amb_col = cols(df, "ambient_temp")[0]
    mod_cols = cols(df, "module_temp")
    out = pd.DataFrame({"t": df["t"]})
    out["poa"] = df[poa_col].where(df[poa_col].between(50, 1500))
    out["ac_w"] = df[ac_col].clip(lower=0)
    out["amb"] = df[amb_col].where(df[amb_col].between(-40, 50))
    out["mod"] = df[mod_cols].where(df[mod_cols].apply(lambda s: s.between(-40, 120))).mean(axis=1)
    ok = out["poa"].notna() & out["ac_w"].notna()
    out["ok_a"] = ok & out["mod"].notna()
    out["ok_b"] = ok & out["amb"].notna()

    cell_a = temperature.sapm_cell_from_module(out["mod"], out["poa"], SAPM["deltaT"])
    cell_b = temperature.sapm_cell(out["poa"], out["amb"], WIND, SAPM["a"], SAPM["b"], SAPM["deltaT"])
    for name, cell in (("a", cell_a), ("b", cell_b)):
        dc = pvsystem.pvwatts_dc(out["poa"], cell, dc_kw * 1000, GAMMA)
        out[f"model_{name}_w"] = dc * INV_EFF
    return out, (poa_col, ac_col, amb_col, mod_cols)


def daily(out):
    dt_h = out["t"].diff().median().total_seconds() / 3600
    out["date"] = out["t"].dt.date
    rows = []
    for d, g in out.groupby("date"):
        row = dict(date=d)
        for v in ("a", "b"):
            m = g[g[f"ok_{v}"]]
            row[f"hours_{v}"] = len(m) * dt_h
            row[f"measured_kwh_{v}"] = m["ac_w"].sum() * dt_h / 1000
            row[f"model_kwh_{v}"] = m[f"model_{v}_w"].sum() * dt_h / 1000
        rows.append(row)
    res = pd.DataFrame(rows)
    for v in ("a", "b"):
        good = (res[f"hours_{v}"] >= 4) & (res[f"model_kwh_{v}"] > 0.05)
        res[f"ratio_{v}"] = (res[f"measured_kwh_{v}"] / res[f"model_kwh_{v}"]).where(good)
    res["month"] = pd.to_datetime(res["date"]).dt.month
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("system_id", type=int)
    ap.add_argument("year", type=int)
    ap.add_argument("dc_kw", type=float)
    a = ap.parse_args()
    folder = Path(f"ml/datasets/raw/pvdaq_{a.system_id}_{a.year}")
    df = load_year(folder)
    out, used = build(df, a.dc_kw)
    print("Columns used:", used)
    res = daily(out)
    path = Path(f"ml/evaluation/validation_poa_{a.system_id}_{a.year}.csv")
    res.to_csv(path, index=False)

    m = res.groupby("month")[["ratio_a", "ratio_b"]].median().round(2)
    print(f"\nDays with usable data: A={int(res['ratio_a'].notna().sum())}, B={int(res['ratio_b'].notna().sum())}")
    print("\nMedian ratio measured/model by month")
    print("  A = measured module temperature | B = modelled temperature from ambient")
    print(m.to_string())
    print(f"\nOverall median ratio: A={res['ratio_a'].median():.2f}  B={res['ratio_b'].median():.2f}")
    print(f"Seasonal swing:       A={m['ratio_a'].max() - m['ratio_a'].min():.2f}  "
          f"B={m['ratio_b'].max() - m['ratio_b'].min():.2f}")
    print("Saved:", path)


if __name__ == "__main__":
    main()
