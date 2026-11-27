#!/usr/bin/env python3
"""Download Vicmap Address points for the Melton study area.

Source: Vicmap Address, Department of Transport and Planning, via the
open-data WFS (CC BY 4.0). Output: data/raw/addresses.csv with one row per
address point. Used only to distribute SA1 population across built-up areas;
no individual address is published.
"""
from __future__ import annotations

import csv
import json
import os
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
os.makedirs(RAW, exist_ok=True)

BASE = "https://opendata.maps.vic.gov.au/geoserver/wfs"
BBOX = "144.47,-37.78,144.83,-37.50,EPSG:4326"
PAGE = 5000


def fetch(start: int) -> dict:
    params = {
        "service": "WFS",
        "version": "2.0.0",
        "request": "GetFeature",
        "typeName": "open-data-platform:address",
        "outputFormat": "application/json",
        "bbox": BBOX,
        "count": str(PAGE),
        "startIndex": str(start),
    }
    url = BASE + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "fusion-corner-store-research/1.0"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read())


def main() -> None:
    rows = []
    start = 0
    while True:
        data = fetch(start)
        feats = data.get("features", [])
        print(f"  {start}: {len(feats)} features")
        for f in feats:
            p = f["properties"]
            lon, lat = f["geometry"]["coordinates"][:2]
            rows.append(
                {
                    "lon": lon,
                    "lat": lat,
                    "ezi_address": p.get("ezi_address"),
                    "locality": p.get("locality_name"),
                    "address_class": p.get("address_class"),
                    "property_status": p.get("property_status"),
                    "is_primary": p.get("is_primary"),
                    "num_address": p.get("num_address"),
                    "pfi_created": p.get("pfi_created"),
                    "pfi_created": p.get("pfi_created"),
                    "sa1_reported": p.get("mesh_block"),
                }
            )
        if len(feats) < PAGE:
            break
        start += PAGE
        time.sleep(1)

    out = os.path.join(RAW, "addresses.csv")
    with open(out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {len(rows)} rows to {out}")


if __name__ == "__main__":
    main()
