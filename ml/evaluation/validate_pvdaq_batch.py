"""
SolarSense AI - validate the pvlib estimator on SEVERAL PVDAQ systems (year 2023).

For each chosen system: download the 2023 daily file, compute our clear-sky estimate with NO system
losses, and report which loss % would make estimate match reality on the clearest 10% of days.
(Clearest days = highest real/estimate ratio, so numbers are slightly optimistic.)
"""
import sys
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "inference"))
from power_estimator import estimate_power  # noqa: E402

BUCKET = "https://oedi-data-lake.s3.amazonaws.com"
SYSTEMS_CSV = Path("ml/datasets/raw/pvdaq_systems.csv")
RAW_DIR = Path("ml/datasets/raw")
OUT = Path("ml/evaluation/validation_batch_2023.csv")
YEAR = 2023
N_SYSTEMS = 10


def pick_systems(n):
    df = pd.read_csv(SYSTEMS_CSV)
    df = df.loc[:, ~df.columns.str.startswith("Unnamed")]
    first = pd.to_datetime(df["first_timestamp"], errors="coerce").dt.year
    last = pd.to_datetime(df["last_timestamp"], errors="coerce").dt.year
    ok = df[
        (df["qa_status"] == "pass") & (df["tracking"] == "fixed")
        & (df["kg_climate"].astype(str).str.upper().str.startswith("B"))
        & (df["dc_capacity_kW"].between(1, 30))
        & (first <= YEAR - 1) & (last >= YEAR)
        & df["timezone_or_utc_offset"].astype(str).str.contains("/")
        & df["azimuth"].notna() & df["tilt"].notna()
    ]
    return ok.sample(n=min(n, len(ok)), random_state=1)


def find_ac_file_key(system_id):
    url = f"{BUCKET}/?list-type=2&prefix=pvdaq/csv/pvdata/system_id={system_id}/year={YEAR}/&max-keys=50"
    xml = urllib.request.urlopen(url, timeout=60).read()
    ns = {"s": "http://s3.amazonaws.com/doc/2006-03-01/"}
    keys = [k.text for k in ET.fromstring(xml).findall(".//s:Key", ns)]
    ac = [k for k in keys if "_ac_" in k and k.endswith(".csv")]
    return ac[0] if ac else None


def download(system_id):
    path = RAW_DIR / f"{system_id}_{YEAR}.csv"
    if path.exists():
        return path
    key = find_ac_file_key(system_id)
    if key is None:
        return None
    urllib.request.urlretrieve(f"{BUCKET}/{key}", path)
    return path


def daily_energy(path):
    df = pd.read_csv(path).rename(columns={"Unnamed: 0": "date"})
    cols = [c for c in df.columns if "ac_energy" in c and c.endswith("daily_sum")]
    if not cols:
        return None
    out = pd.DataFrame({"date": df["date"], "actual_kwh": df[cols].sum(axis=1, min_count=1)})
    return out.dropna()


def analyse(row, energy):
    site = dict(latitude=float(row["latitude"]), longitude=float(row["longitude"]),
                altitude_m=float(row["elevation_m"]) if pd.notna(row["elevation_m"]) else 0.0,
                timezone=row["timezone_or_utc_offset"], dc_kw=float(row["dc_capacity_kW"]),
                tilt_deg=float(row["tilt"]), azimuth_deg=float(row["azimuth"]))
    est = [estimate_power(**site, date=d, cloud_cover_pct=0, soiling_loss_pct=0,
                          system_losses_pct=0)["ac_power_kW"].sum() for d in energy["date"]]
    e = energy.assign(est=est)
    e = e[e["est"] > 0]
    ratio = e["actual_kwh"] / e["est"]
    clear = ratio >= ratio.quantile(0.90)
    r0 = float(ratio[clear].median())
    return len(e), r0, (1 - r0) * 100


def main():
    rows = []
    for _, row in pick_systems(N_SYSTEMS).iterrows():
        sid = int(row["system_id"])
        label = f"{sid} {row['system_public_name']} ({row['kg_climate']}, {row['dc_capacity_kW']:.1f} kW)"
        try:
            path = download(sid)
            if path is None:
                print(f"SKIP {label}: no AC file for {YEAR}")
                continue
            energy = daily_energy(path)
            if energy is None or len(energy) < 200:
                print(f"SKIP {label}: not enough daily energy data")
                continue
            days, r0, loss = analyse(row, energy)
            print(f"OK   {label}: days={days}, ratio(0% loss)={r0:.2f}, implied loss={loss:.1f}%")
            rows.append(dict(system_id=sid, name=row["system_public_name"], climate=row["kg_climate"],
                             dc_kw=row["dc_capacity_kW"], tilt=row["tilt"], azimuth=row["azimuth"],
                             days=days, clear_day_ratio_no_loss=round(r0, 3),
                             implied_loss_pct=round(loss, 1)))
        except Exception as ex:  # keep going if one system fails
            print(f"FAIL {label}: {type(ex).__name__}: {ex}")
    if rows:
        res = pd.DataFrame(rows)
        res.to_csv(OUT, index=False)
        print()
        print(res[["system_id", "climate", "dc_kw", "implied_loss_pct"]].to_string(index=False))
        print(f"\nImplied loss % across systems: min {res['implied_loss_pct'].min():.1f}, "
              f"median {res['implied_loss_pct'].median():.1f}, max {res['implied_loss_pct'].max():.1f}")
        print("Saved:", OUT)


if __name__ == "__main__":
    main()
