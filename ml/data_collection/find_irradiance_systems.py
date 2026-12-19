"""
SolarSense AI - find PVDAQ systems whose irradiance sensor really works.
For each candidate system we download ONE mid-summer day file (2021-07-15, or the next days if missing)
and check the irradiance columns. Only a quick probe: ~1 MB per system.
"""
import urllib.request
from pathlib import Path

import pandas as pd

BUCKET = "https://oedi-data-lake.s3.amazonaws.com"
SYSTEMS_CSV = Path("ml/datasets/raw/pvdaq_systems.csv")
PROBE_DIR = Path("ml/datasets/raw/probe")
OUT = Path("ml/data_collection/irradiance_probe_results.csv")
YEAR, MONTH, DAYS = 2021, 7, (15, 16, 17, 18)
N_CANDIDATES = 25


def candidates():
    df = pd.read_csv(SYSTEMS_CSV)
    df = df.loc[:, ~df.columns.str.startswith("Unnamed")]
    first = pd.to_datetime(df["first_timestamp"], errors="coerce").dt.year
    last = pd.to_datetime(df["last_timestamp"], errors="coerce").dt.year
    ok = df[(df["qa_status"] == "pass") & (df["tracking"] == "fixed")
            & (df["available_sensor_channels"] >= 8)
            & (first <= YEAR - 1) & (last >= YEAR + 1)
            & df["azimuth"].notna() & df["tilt"].notna()]
    return ok.sort_values("available_sensor_channels", ascending=False).head(N_CANDIDATES)


def get_day_file(sid):
    PROBE_DIR.mkdir(parents=True, exist_ok=True)
    for d in DAYS:
        name = f"system_{sid}__date_{YEAR}_{MONTH:02d}_{d:02d}.csv"
        path = PROBE_DIR / name
        if path.exists():
            return path
        url = f"{BUCKET}/pvdaq/csv/pvdata/system_id={sid}/year={YEAR}/month={MONTH}/day={d}/{name}"
        try:
            urllib.request.urlretrieve(url, path)
            return path
        except Exception:
            continue
    return None


def check(path):
    df = pd.read_csv(path)
    irr_cols = [c for c in df.columns if "irradiance" in c.lower() or "irrad" in c.lower()]
    power_cols = [c for c in df.columns if c.lower().startswith("ac_power")]
    best = None
    for c in irr_cols:
        ok = df[c].between(0, 1500)
        frac = float(ok.mean())
        mx = float(df.loc[ok, c].max()) if ok.any() else None
        if best is None or frac > best[1]:
            best = (c, frac, mx)
    return dict(rows=len(df), irradiance_col=best[0] if best else None,
                irr_valid_frac=round(best[1], 2) if best else None,
                irr_max=round(best[2], 0) if best and best[2] is not None else None,
                has_ac_power=bool(power_cols),
                has_ambient=any("ambient" in c.lower() for c in df.columns),
                has_module_temp=any("module_temp" in c.lower() for c in df.columns))


def main():
    rows = []
    for _, r in candidates().iterrows():
        sid = int(r["system_id"])
        label = f"{sid} {r['system_public_name']} ({r['kg_climate']}, {r['dc_capacity_kW']:.1f} kW)"
        try:
            path = get_day_file(sid)
            if path is None:
                print(f"SKIP {label}: no day file found")
                continue
            res = check(path)
            print(f"{label}: irr={res['irradiance_col']}, valid={res['irr_valid_frac']}, max={res['irr_max']}, "
                  f"power={res['has_ac_power']}, amb={res['has_ambient']}, modT={res['has_module_temp']}")
            rows.append(dict(system_id=sid, name=r["system_public_name"], climate=r["kg_climate"],
                             dc_kw=r["dc_capacity_kW"], tilt=r["tilt"], azimuth=r["azimuth"], **res))
        except Exception as ex:
            print(f"FAIL {label}: {type(ex).__name__}: {ex}")
    if rows:
        pd.DataFrame(rows).to_csv(OUT, index=False)
        good = [x for x in rows if x["irr_max"] and x["irr_max"] > 300 and x["irr_valid_frac"] > 0.4 and x["has_ac_power"]]
        print(f"\nSystems with a working irradiance sensor AND power data: {len(good)}")
        for x in good:
            print(f"  {x['system_id']} {x['name']} ({x['climate']}, {x['dc_kw']:.1f} kW)")
        print("Saved:", OUT)


if __name__ == "__main__":
    main()
