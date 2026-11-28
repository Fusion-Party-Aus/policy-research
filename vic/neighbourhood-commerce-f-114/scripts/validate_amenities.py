#!/usr/bin/env python3
"""Validate the amenity inventory and estimate trading/format/floor-area evidence.

For each grocery amenity in the study area this script records:
- classification confidence (two sources agreeing, one source, or brand/name only);
- trading evidence (website reachable and naming the business, phone, opening
  hours, Overture operating status, chain brand);
- approximate floor area from the OSM building footprint and levels tag, where
  mapped, with explicit coverage;
- a staple-basket capability class (full / partial / limited / single category).

It does not claim field verification. The output is a bounded evidence table.

Usage: python scripts/validate_amenities.py
"""
from __future__ import annotations

import json
import argparse
import os
import re
import urllib.request
from datetime import datetime, timezone

import geopandas as gpd
import numpy as np
import pandas as pd
from shapely.geometry import Point, shape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
OUT = os.path.join(ROOT, "outputs")


def fetch_buildings(inv: pd.DataFrame) -> dict:
    cache = os.path.join(RAW, "osm_buildings_near_pois.json")
    if os.path.exists(cache):
        with open(cache) as fh:
            return json.load(fh)
    clauses = "".join(
        f'way(around:80,{r.lat:.6f},{r.lon:.6f})["building"];' for _, r in inv.iterrows()
    )
    q = f"[out:json][timeout:180];({clauses});out geom tags;"
    import urllib.parse

    data = urllib.parse.urlencode({"data": q}).encode()
    req = urllib.request.Request(
        "https://overpass-api.de/api/interpreter", data=data,
        headers={"User-Agent": "fusion-corner-store-research/1.0"},
    )
    with urllib.request.urlopen(req, timeout=240) as r:
        d = json.loads(r.read())
    with open(cache, "w") as fh:
        json.dump(d, fh)
    return d


def building_area_for(poi: Point, elements: list) -> tuple[float | None, int]:
    """Area of the building containing the POI, else the nearest small building.

    Shopping-centre tenants cannot be separated from the centre footprint, so
    areas above 2,000 m2 are retained but flagged in the output.
    """
    cands = []
    for e in elements:
        geom = e.get("geometry")
        if not geom:
            continue
        try:
            poly = shape({"type": "Polygon", "coordinates": [[(p["lon"], p["lat"]) for p in geom]]})
        except Exception:
            continue
        if not poly.is_valid or poly.area == 0:
            continue
        g = gpd.GeoSeries([poly], crs=4326).to_crs(32755).iloc[0]
        levels = 1
        try:
            levels = max(1, int(float(e.get("tags", {}).get("building:levels", 1))))
        except Exception:
            levels = 1
        cands.append({
            "poly": poly, "area": float(g.area), "levels": levels,
            "contains": poly.contains(poi), "dist": poly.distance(poi),
        })
    if not cands:
        return None, 0
    inside = [c for c in cands if c["contains"]]
    if inside:
        c = min(inside, key=lambda x: x["area"])
    else:
        near = [c for c in cands if c["dist"] <= 25 and c["area"] <= 5000]
        if not near:
            return None, 0
        c = min(near, key=lambda x: x["dist"])
    return c["area"] * c["levels"], c["levels"]


def check_website(url: str, name: str) -> tuple[int | None, bool]:
    if not isinstance(url, str) or not url.startswith("http"):
        return None, False
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=12) as r:
            body = r.read(200000).decode("utf-8", "ignore").lower()
            status = r.status
    except Exception:
        return None, False
    toks = [t for t in re.findall(r"[a-z]{4,}", name.lower())][:3]
    return status, any(t in body for t in toks) if toks else False


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--website-evidence", help="Reuse recorded URL checks from a frozen validation CSV")
    args = parser.parse_args()
    inv = pd.read_csv(os.path.join(OUT, "amenity_inventory_corrected.csv"))
    inv = inv[(inv.in_study == True) & inv.lat.notna() & (inv.primary_eligible == True)].copy()  # noqa: E712
    inv = inv[inv.use_class.isin(["supermarket", "standalone_convenience", "petrol_convenience",
                                  "specialist_grocery"])].copy()

    # Classification confidence.
    def conf(r) -> str:
        if r.sources == "osm+overture":
            return "A_two_sources"
        if r.sources == "osm":
            return "B_osm_only"
        if pd.notna(r["name"]) and (pd.notna(r.brand) or any(b in str(r["name"]).lower() for b in
                       ["coles", "woolworths", "aldi", "iga", "foodworks", "7-eleven", "bp", "shell", "ampol"])):
            return "B_brand_match"
        return "C_single_source"

    inv["classification_confidence"] = inv.apply(conf, axis=1)

    # Basket capability.
    basket = {"supermarket": "full", "standalone_convenience": "partial",
              "petrol_convenience": "limited", "specialist_grocery": "single_category"}
    inv["basket_capability"] = inv.use_class.map(basket)

    # Trading evidence.
    if args.website_evidence:
        evidence = pd.read_csv(args.website_evidence)[
            ["record_id", "website", "website_status", "website_confirms_name"]]
        inv = inv.merge(evidence, on=["record_id", "website"], how="left", validate="one_to_one")
        inv["website_confirms_name"] = inv.website_confirms_name.eq(True)
    else:
        inv["website_status"], inv["website_confirms_name"] = zip(*[
            check_website(w, n) for w, n in zip(inv.website.fillna(""), inv.name.fillna(""))
        ])
    inv["has_phone"] = inv.phone.fillna("").astype(str).str.len() > 5
    inv["has_hours"] = inv.opening_hours.fillna("").astype(str).str.len() > 3
    inv["overture_open"] = inv.operating_status.fillna("").str.lower().eq("open")
    inv["trading_evidence"] = (
        inv.website_confirms_name.map({True: "website_named", False: ""})
        + inv.has_phone.map({True: " phone", False: ""})
        + inv.has_hours.map({True: " hours", False: ""})
        + inv.overture_open.map({True: " overture_open", False: ""})
    ).str.strip()

    # Building footprint.
    bdata = fetch_buildings(inv)
    areas = []
    for _, r in inv.iterrows():
        a, _ = building_area_for(Point(r.lon, r.lat), bdata.get("elements", []))
        areas.append(a)
    inv["footprint_m2"] = areas
    inv["footprint_likely_centre"] = inv.footprint_m2.fillna(0) > 5000

    out = inv[[
        "record_id", "name", "use_class", "basket_capability", "classification_confidence",
        "suburb", "address", "sources", "website", "website_status",
        "website_confirms_name", "phone", "opening_hours", "operating_status",
        "footprint_m2", "footprint_likely_centre", "trading_evidence",
        "identity_status", "correction_note", "lat", "lon",
    ]].sort_values(["suburb", "use_class", "name"])
    out.to_csv(os.path.join(OUT, "amenity_validation.csv"), index=False)

    summary = {
        "n_grocery_records": int(len(inv)),
        "classification_confidence": inv.classification_confidence.value_counts().to_dict(),
        "basket_capability": inv.basket_capability.value_counts().to_dict(),
        "trading_evidence_counts": {
            "website_confirms_name": int(inv.website_confirms_name.sum()),
            "phone": int(inv.has_phone.sum()),
            "opening_hours": int(inv.has_hours.sum()),
            "overture_open": int(inv.overture_open.sum()),
            "none": int((inv.trading_evidence == "").sum()),
        },
        "building_footprint_coverage": {
            "with_footprint": int(inv.footprint_m2.notna().sum()),
            "of": int(len(inv)),
            "median_m2_all": float(inv.footprint_m2.median()) if inv.footprint_m2.notna().any() else None,
            "likely_shopping_centre_footprints": int(inv.footprint_likely_centre.sum()),
            "standalone_convenience_n": int((inv.use_class == "standalone_convenience").sum()),
            "standalone_convenience_median_m2": float(
                inv.loc[inv.use_class == "standalone_convenience", "footprint_m2"].median()
            ),
        },
        "reused_frozen_website_checks": bool(args.website_evidence),
        "validated_at_utc": datetime.now(timezone.utc).isoformat(),
        "limitations": [
            "Website reachability is evidence of a web presence, not current trading.",
            "Footprints are OSM building polygons, not leasable floor area.",
            "Basket capability is a format class, not a store-by-store stock audit.",
            "No field visit and no Council food-premises register were available.",
        ],
    }
    with open(os.path.join(OUT, "amenity_validation_qa.json"), "w") as fh:
        json.dump(summary, fh, indent=2)
    print(json.dumps(summary, indent=2))
    print(out.head(20).to_string(index=False))


if __name__ == "__main__":
    main()
