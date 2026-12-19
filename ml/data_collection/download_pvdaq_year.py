"""
SolarSense AI - download all daily files of one PVDAQ system for one year.
Usage: python ml/data_collection/download_pvdaq_year.py SYSTEM_ID YEAR
Files go to ml/datasets/raw/pvdaq_<SYSTEM_ID>_<YEAR>/ (not committed to Git). Safe to re-run: existing files are kept.
"""
import argparse
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

BUCKET = "https://oedi-data-lake.s3.amazonaws.com"
NS = {"s": "http://s3.amazonaws.com/doc/2006-03-01/"}


def list_keys(prefix):
    keys, token = [], None
    while True:
        url = f"{BUCKET}/?list-type=2&prefix={prefix}&max-keys=1000"
        if token:
            url += "&continuation-token=" + urllib.parse.quote(token)
        root = ET.fromstring(urllib.request.urlopen(url, timeout=60).read())
        keys += [(c.find("s:Key", NS).text, int(c.find("s:Size", NS).text)) for c in root.findall("s:Contents", NS)]
        t = root.find("s:NextContinuationToken", NS)
        if t is None:
            return [(k, s) for k, s in keys if k.endswith(".csv")]
        token = t.text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("system_id", type=int)
    ap.add_argument("year", type=int)
    a = ap.parse_args()
    prefix = f"pvdaq/csv/pvdata/system_id={a.system_id}/year={a.year}/"
    folder = Path(f"ml/datasets/raw/pvdaq_{a.system_id}_{a.year}")
    folder.mkdir(parents=True, exist_ok=True)
    keys = list_keys(prefix)
    print(f"Files: {len(keys)} | total size: {sum(s for _, s in keys) / 1e6:.0f} MB")
    for i, (k, _) in enumerate(keys, 1):
        path = folder / Path(k).name
        if not path.exists():
            for attempt in range(3):
                try:
                    urllib.request.urlretrieve(f"{BUCKET}/{k}", path)
                    break
                except Exception as ex:
                    if attempt == 2:
                        print("  failed:", path.name, ex)
                    time.sleep(2)
        if i % 50 == 0:
            print(f"  {i}/{len(keys)}")
    print("Done. Folder:", folder)


if __name__ == "__main__":
    main()
