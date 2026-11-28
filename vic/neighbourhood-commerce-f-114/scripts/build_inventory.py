#!/usr/bin/env python3
"""Build a triangulated, deduplicated amenity inventory for the Melton study area.

Sources
-------
- OpenStreetMap POIs (ODbL), base timestamp recorded in outputs/inventory_qa.json.
- Overture Maps Places, release 2026-11-18.0, retrieved 27 Nov 2026.
- Two named businesses independently observed by the client on Google Maps
  (27 Nov 2026) are used only as completeness checks.

The script clusters records from both sources that are close together and have
compatible names, so a node and a way (or an OSM and an Overture record) do not
count twice. It publishes an inventory, not a claim that every business trades.

Usage: python scripts/build_inventory.py
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import unicodedata
from collections import Counter
from datetime import datetime, timezone

import geopandas as gpd
import pandas as pd
from shapely.geometry import Point, shape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
OUT = os.path.join(ROOT, "outputs")
os.makedirs(OUT, exist_ok=True)

STUDY_SUBURBS = {
    "MELTON": ("Melton (Vic.)", "established"),
    "MELTON SOUTH": ("Melton South", "established"),
    "MELTON WEST": ("Melton West", "established"),
    "BROOKFIELD": ("Brookfield (Vic.)", "established"),
    "STRATHTULLOH": ("Strathtulloh", "contemporary"),
    "COBBLEBANK": ("Cobblebank", "contemporary"),
    "WEIR VIEWS": ("Weir Views", "contemporary"),
    "THORNHILL PARK": ("Thornhill Park", "contemporary"),
}

SUPERMARKET_BRANDS = [
    "coles", "woolworths", "woolworth", "aldi", "iga", "supa iga", "foodworks",
    "food works", "costco", "spar", "drakes", "friendly grocer", "harris farm",
]
FUEL_BRANDS = [
    "bp", "shell", "caltex", "ampol", "united", "mobil", "7-eleven", "7 eleven",
    "speedway", "metro petroleum", "liberty", "apco", "pearl energy", "reddy express",
    "coles express", "woolworths express", "eg fuel", "otg", "foodary",
    "wildbean", "eg australia", "reddy", "ampol", "caltex", "shell", "bp",
]
GROCERY_OVERTURE = {
    "convenience_store", "grocery_store", "supermarket", "delicatessen",
    "butcher_shop", "bakery", "greengrocer", "health_food_store",
    "specialty_foods_store", "international_grocery_store", "organic_grocery_store",
    "food_and_beverage_store", "market", "farmers_market",
}
SERVICE_OVERTURE = {"pharmacy", "post_office"}
CAFE_OVERTURE = {"cafe", "fast_food_restaurant", "restaurant", "food_and_drink"}
FUEL_OVERTURE = {"gas_station", "fueling_station"}
RELEVANT = GROCERY_OVERTURE | SERVICE_OVERTURE | CAFE_OVERTURE | FUEL_OVERTURE


def norm(s: object) -> str:
    if not isinstance(s, str):
        return ""
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    s = s.lower().replace("&", " and ")
    s = re.sub(r"[^a-z0-9 ]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def tokens(s: str) -> set[str]:
    stop = {"the", "and", "pty", "ltd", "shop", "store", "melton", "vic", "australia"}
    return {t for t in norm(s).split() if t not in stop and len(t) > 1}


def jaccard(a: str, b: str) -> float:
    ta, tb = tokens(a), tokens(b)
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / len(ta | tb)


SUPERMARKET_TOKENS = {
    "coles", "woolworths", "woolworth", "aldi", "iga", "foodworks", "foodland",
    "costco", "drakes", "spar",
}
NON_FOOD_CATEGORIES = {
    "parking", "parking_lot", "passport_and_visa_service", "financial_service",
    "trusts", "lake", "playground", "fire_station", "child_care_and_day_care",
    "contractor", "smoke_and_vape_store", "pub", "bar", "driving_school",
    "real_estate_agency", "insurance_agency", "bank", "atm", "travel_agency",
    "physiotherapist", "doctor", "dentist", "veterinarian", "school",
}
FUEL_TOKENS = {
    "bp", "shell", "caltex", "ampol", "mobil", "united", "liberty", "otr",
    "reddy", "foodary", "apco", "speedway", "metro", "pearl", "eg",
}


def classify(name: str, category: str, near_fuel: bool, shop_tag: str = "") -> str:
    """Classify a place using name tokens and source category.

    Substring matching is deliberately avoided: "Niavigate" is not an IGA and
    "Spartansuppz" is not a SPAR. Token matching plus source category prevents
    those false positives. Petrol-associated convenience retail is identified
    from a fuel brand/name or a fuel category before supermarket/convenience
    rules, but a supermarket next to a service station is not reclassified as
    fuel retail.
    """
    n, cat = norm(name), (category or "").lower()
    toks = set(n.split())

    fuel_name = bool(toks & FUEL_TOKENS)
    fuel_name = fuel_name or "7 eleven" in n or "7-eleven" in n
    fuel_name = fuel_name or (
        "express" in n and bool(toks & {"coles", "woolworths", "shell"})
    )
    if cat in FUEL_OVERTURE or fuel_name:
        if cat in CAFE_OVERTURE or cat in {"restaurant", "fast_food_restaurant", "pub"}:
            return "cafe_takeaway"
        return "petrol_convenience"

    # Non-food/service categories are not grocery shops unless the name is
    # explicit. This removes parking lots, migration agents, lakes and so on.
    explicit_grocery = bool(toks & {"supermarket", "grocer", "grocery"}) or any(
        k in n for k in ("milk bar", "general store", "corner store", "foodworks")
    )
    if cat in NON_FOOD_CATEGORIES and not explicit_grocery:
        return "other_service" if cat in SERVICE_OVERTURE else "other"

    if toks & SUPERMARKET_TOKENS or "supa iga" in n or "friendly grocer" in n:
        return "supermarket"
    if any(k in n for k in ("convenience", "milk bar", "general store", "corner store", "variety")):
        return "standalone_convenience"
    if cat == "supermarket" or cat == "grocery_store":
        return "supermarket"
    if cat == "convenience_store" or shop_tag == "convenience":
        # A generic convenience shop at a service station is fuel-associated.
        if near_fuel and not (toks & {"supermarket", "grocer", "grocery"}):
            return "petrol_convenience"
        return "standalone_convenience"
    if cat in {"delicatessen", "butcher_shop", "bakery", "greengrocer", "health_food_store",
               "specialty_foods_store", "international_grocery_store", "organic_grocery_store",
               "market", "farmers_market", "food_and_beverage_store"}:
        return "specialist_grocery"
    if shop_tag in {"greengrocer", "deli", "butcher", "bakery", "health_food", "seafood"}:
        return "specialist_grocery"
    if shop_tag == "supermarket":
        return "supermarket"
    if cat in CAFE_OVERTURE:
        return "cafe_takeaway"
    if cat in SERVICE_OVERTURE:
        return "other_service"
    return "other"


def load_osm() -> tuple[pd.DataFrame, str]:
    with open(os.path.join(RAW, "osm_pois.json")) as fh:
        d = json.load(fh)
    rows = []
    for e in d["elements"]:
        t = e.get("tags", {})
        if "lat" in e:
            lat, lon = e["lat"], e["lon"]
        elif "center" in e:
            lat, lon = e["center"]["lat"], e["center"]["lon"]
        else:
            continue
        rows.append({
            "source": "osm",
            "source_id": f"{e['type']}/{e['id']}",
            "name": t.get("name") or t.get("brand") or "",
            "brand": t.get("brand", ""),
            "category_raw": t.get("shop") or t.get("amenity") or "",
            "shop_tag": t.get("shop", ""),
            "lat": lat, "lon": lon,
            "opening_hours": t.get("opening_hours", ""),
            "website": t.get("website", ""),
            "phone": t.get("phone", ""),
            "address": " ".join(x for x in [t.get("addr:housenumber"), t.get("addr:street")] if x),
            "locality": "",
            "operating_status": "",
            "confidence": "",
            "first_source": "OpenStreetMap",
        })
    return pd.DataFrame(rows), d.get("osm3s", {}).get("timestamp_osm_base", "")


def load_overture() -> pd.DataFrame:
    d = pd.read_csv(os.path.join(RAW, "overture_places.csv"))
    d = d.rename(columns={"category": "category_raw"})
    d["source"] = "overture"
    d["source_id"] = d["id"]
    d["shop_tag"] = ""
    for c in ("name", "brand", "category_raw", "operating_status", "confidence",
              "website", "phone", "address", "locality", "first_source"):
        d[c] = d[c].fillna("") if c in d else ""
    d["opening_hours"] = ""
    return d[["source", "source_id", "name", "brand", "category_raw", "shop_tag", "lat", "lon",
              "opening_hours", "website", "phone", "address", "locality",
              "operating_status", "confidence", "first_source"]]


def assign_suburb(df: pd.DataFrame) -> pd.DataFrame:
    sal = gpd.read_file(
        os.path.join(RAW, "sal", "SAL_2021_AUST_GDA2020.shp"),
        bbox=(144.47, -37.78, 144.83, -37.50),
    ).to_crs(4326)
    sal = sal[sal.SAL_NAME21.isin([v[0] for v in STUDY_SUBURBS.values()])].copy()
    sal["suburb"] = sal.SAL_NAME21.map({v[0]: k for k, v in STUDY_SUBURBS.items()})
    g = gpd.GeoDataFrame(df, geometry=gpd.points_from_xy(df.lon, df.lat), crs=4326)
    joined = gpd.sjoin(g, sal[["suburb", "geometry"]], how="left", predicate="within")
    joined = joined[~joined.index.duplicated(keep="first")]
    out = pd.DataFrame(joined.drop(columns="geometry"))
    out["suburb"] = out["suburb"].fillna("")
    return out


def main() -> None:
    osm, osm_ts = load_osm()
    ov = load_overture()

    # Restrict Overture to relevant categories or clearly relevant names.
    ov = ov[
        ov.category_raw.isin(RELEVANT)
        | ov.name.str.contains(
            r"convenience|supermarket|grocer|foodworks|iga|coles|woolworth|aldi|bakery|butcher|deli|cafe",
            case=False, regex=True, na=False,
        )
    ].copy()

    combined = pd.concat([osm, ov], ignore_index=True)
    combined = combined.drop_duplicates(subset=["source", "source_id"])
    combined = assign_suburb(combined)

    # Fuel proximity (any fuel place within 40 m), computed before clustering.
    fuel = combined[combined.category_raw.isin(FUEL_OVERTURE)][["lat", "lon"]]
    g = gpd.GeoDataFrame(combined, geometry=gpd.points_from_xy(combined.lon, combined.lat), crs=4326).to_crs(32755)
    if len(fuel):
        gf = gpd.GeoDataFrame(fuel, geometry=gpd.points_from_xy(fuel.lon, fuel.lat), crs=4326).to_crs(32755)
        combined["near_fuel"] = [gf.geometry.distance(r.geometry).min() <= 40 for _, r in g.iterrows()]
    else:
        combined["near_fuel"] = False

    combined["use_class"] = [
        classify(r["name"], r["category_raw"], bool(r["near_fuel"]), r["shop_tag"])
        for _, r in combined.iterrows()
    ]

    # Cluster duplicates: 50 m plus compatible names, or 15 m regardless of name.
    g = gpd.GeoDataFrame(combined, geometry=gpd.points_from_xy(combined.lon, combined.lat), crs=4326).to_crs(32755)
    parent = list(range(len(g)))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def union(i: int, j: int) -> None:
        ri, rj = find(i), find(j)
        if ri != rj:
            parent[rj] = ri

    sindex = g.sindex
    for i, row in g.iterrows():
        for j in sindex.query(row.geometry.buffer(50)):
            if j <= i:
                continue
            dist = row.geometry.distance(g.geometry.iloc[j])
            ja = jaccard(row["name"], g["name"].iloc[j])
            blank = not row["name"] or not g["name"].iloc[j]
            if (ja >= 0.65 and dist <= 60) or (ja >= 0.4 and dist <= 25) or (blank and dist <= 20):
                union(i, j)

    combined["cluster"] = [find(i) for i in range(len(g))]

    # Aggregate each cluster, preferring named, sourced, classified records.
    class_rank = {"petrol_convenience": 7, "supermarket": 6, "standalone_convenience": 5,
                  "specialist_grocery": 4, "cafe_takeaway": 3, "other_service": 2, "other": 1}
    rows = []
    for cid, grp in combined.groupby("cluster"):
        grp = grp.sort_values(
            by=["name", "address", "use_class"],
            key=lambda s: s.map(lambda x: len(str(x))) if s.name == "name" else (
                s.map(lambda x: len(str(x))) if s.name == "address" else s.map(lambda x: class_rank.get(x, 0))
            ),
            ascending=False,
        )
        base = grp.iloc[0]
        sources = sorted(set(grp.source))
        use = max(grp.use_class, key=lambda x: class_rank.get(x, 0))
        rows.append({
            "name": next((x for x in grp.name if x), ""),
            "use_class": use,
            "sources": "+".join(sources),
            "in_osm": "osm" in sources,
            "in_overture": "overture" in sources,
            "suburb": next((x for x in grp.suburb if x), ""),
            "address": next((x for x in grp.address if x), ""),
            "lat": base.lat, "lon": base.lon,
            "category_raw": next((x for x in grp.category_raw if x), ""),
            "brand": next((x for x in grp.brand if x), ""),
            "website": next((x for x in grp.website if x), ""),
            "phone": next((x for x in grp.phone if x), ""),
            "opening_hours": next((x for x in grp.opening_hours if x), ""),
            "operating_status": next((x for x in grp.operating_status if x), ""),
            "confidence": next((str(x) for x in grp.confidence if str(x)), ""),
            "n_records": len(grp),
        })
    inv = pd.DataFrame(rows)
    inv["era"] = inv.suburb.map({k: v[1] for k, v in STUDY_SUBURBS.items()})
    inv["in_study"] = inv.suburb != ""

    # Stable, human-checkable identifier for corrections and figure joins.
    inv["record_id"] = [
        hashlib.sha1(
            f"{norm(r['name'])}|{r['lat']:.5f}|{r['lon']:.5f}|{r['sources']}".encode()
        ).hexdigest()[:12]
        for _, r in inv.iterrows()
    ]

    # Completeness: Overture reference in the study suburbs.
    ref = inv[inv.in_study & inv.in_overture & inv.category_raw.isin(GROCERY_OVERTURE | FUEL_OVERTURE)]
    completeness = (
        ref.groupby(["suburb", "era"])
        .agg(reference_records=("name", "size"), also_in_osm=("in_osm", "sum"))
        .reset_index()
    )
    completeness["osm_recall"] = completeness.also_in_osm / completeness.reference_records

    qa = {
        "osm_timestamp": osm_ts,
        "overture_release": "2026-11-18.0",
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "osm_raw_features": int(len(osm)),
        "overture_relevant_features": int(len(ov)),
        "union_records_before_study_filter": int(len(inv)),
        "study_records": int(inv.in_study.sum()),
        "study_counts_by_class": inv[inv.in_study].use_class.value_counts().to_dict(),
        "osm_recall_overall_study": float(ref.in_osm.mean()) if len(ref) else None,
        "osm_recall_by_era": {
            k: float(v) for k, v in ref.groupby("era").in_osm.mean().items()
        },
        "named_field_checks": {
            "Brookfield Convenience & Takeaway": bool(
                ((inv.name.str.contains("Brookfield Convenience", case=False, na=False))
                 & inv.in_study).any()),
            "Wilson Cafe": bool(((inv.name.str.contains("Wilson Cafe", case=False, na=False))
                                 & inv.in_study).any()),
        },
        "caveats": [
            "Overture is an independent commercial dataset, not ground truth.",
            "Operating status is null for most records; trading was not field-verified.",
            "Floor area is not present in either source.",
        ],
    }

    inv.to_csv(os.path.join(OUT, "amenity_inventory.csv"), index=False)
    completeness.to_csv(os.path.join(OUT, "osm_completeness.csv"), index=False)
    with open(os.path.join(OUT, "inventory_qa.json"), "w") as fh:
        json.dump(qa, fh, indent=2)

    print(json.dumps(qa, indent=2))
    print("\nStudy inventory by class:")
    print(inv[inv.in_study].use_class.value_counts().to_string())
    print("\nCompleteness:")
    print(completeness.to_string(index=False))


if __name__ == "__main__":
    main()
