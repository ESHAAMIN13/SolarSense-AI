"""
SolarSense AI - download PVDAQ system 50 (NREL x-Si 6, Golden CO) for 2022 and build a daily summary.
Raw minute files go to ml/datasets/raw/pvdaq_50_2022/ (not committed to Git).
Summary goes to ml/datasets/processed/system50_2022_daily.csv
"""
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

import pandas as pd

BUCKET = "https://oedi-data-lake.s3.amazonaws.com"
PREFIX = "pvdaq/csv/pvdata/system_id=50/year=2022/"
RAW = Path("ml/datasets/raw/pvdaq_50_2022")
OUT = Path("ml/datasets/processed/system50_2022_daily.csv")
NS = {"s": "http://s3.amazonaws.com/doc/2006-03-01/"}


def list_keys():
    keys, token = [], None
    while True:
        url = f"{BUCKET}/?list-type=2&prefix={PREFIX}&max-keys=1000"
        if token:
            url += "&continuation-token=" + urllib.parse.quote(token)
        root = ET.fromstring(urllib.request.urlopen(url, timeout=60).read())
        keys += [c.find("s:Key", NS).text for c in root.findall("s:Contents", NS)]
        t = root.find("s:NextContinuationToken", NS)
        if t is None:
            return [k for k in keys if k.endswith(".csv")]
        token = t.text


def summarize(df):
    """One-day summary from a minute-level file."""
    t = pd.to_datetime(df["measured_on"])
    ac = df["ac_power__752"].clip(lower=0)
    poa = df["poa_irradiance__750"]
    poa_ok = poa.between(0, 1500)
    day = ac > 50
    mod = df[["module_temp_1__760", "module_temp_2__761", "module_temp_3__762"]].mean(axis=1)
    return dict(
        date=t.dt.date.iloc[0], rows=len(df),
        ac_energy_kwh=round(float(ac.fillna(0).sum() / 60 / 1000), 3),   # 1-minute steps
        ac_max_w=round(float(ac.max()), 1),
        poa_valid_frac=round(float(poa_ok.mean()), 3),
        poa_max=round(float(poa[poa_ok].max()), 1) if poa_ok.any() else None,
        ambient_c_daytime=round(float(df.loc[day, "ambient_temp__759"].mean()), 1) if day.any() else None,
        module_c_daytime=round(float(mod[day].mean()), 1) if day.any() else None,
    )


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    keys = list_keys()
    print("Files to get:", len(keys))
    rows = []
    for i, k in enumerate(keys, 1):
        path = RAW / Path(k).name
        if not path.exists():
            urllib.request.urlretrieve(f"{BUCKET}/{k}", path)
        try:
            rows.append(summarize(pd.read_csv(path)))
        except Exception as ex:
            print("  skipped", path.name, type(ex).__name__, ex)
        if i % 50 == 0:
            print(f"  {i}/{len(keys)} done")
    res = pd.DataFrame(rows).sort_values("date")
    res.to_csv(OUT, index=False)
    print("\nDays:", len(res))
    print("Days with a working irradiance sensor (>50% valid):", int((res["poa_valid_frac"] > 0.5).sum()))
    print("Days with >0.5 kWh generation:", int((res["ac_energy_kwh"] > 0.5).sum()))
    print("Max daily energy (kWh):", res["ac_energy_kwh"].max(), "| median:", round(res["ac_energy_kwh"].median(), 2))
    print("Saved:", OUT)


if __name__ == "__main__":
    main()
