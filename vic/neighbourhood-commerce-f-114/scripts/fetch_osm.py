#!/usr/bin/env python3
"""Acquire OpenStreetMap amenity POIs and a pedestrian graph for the Melton study area.

Source: OpenStreetMap via the Overpass API, ODbL 1.0.
The script retries with exponential backoff because the public endpoint is
frequently at capacity. It writes raw responses and a provenance receipt.

Usage:  python scripts/fetch_osm.py
"""
from __future__ import annotations

import hashlib
import json
import os
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone

import osmnx as ox

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
os.makedirs(RAW, exist_ok=True)

# Melton urban area: covers Melton, Melton South/West, Brookfield, Cobblebank,
# Strathtulloh, Weir Views, Thornhill Park, Atherstone, Rockbank and surrounds.
BBOX = (144.47, -37.78, 144.83, -37.50)  # west, south, east, north

ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
]

SHOP_RE = "^(convenience|supermarket|bakery|butcher|greengrocer|deli|general|kiosk|dairy|frozen_food|health_food|food)$"
AMENITY_RE = "^(cafe|pharmacy|post_office|marketplace)$"


def overpass(query: str, attempts: int = 8) -> dict:
    last = None
    for i in range(attempts):
        url = ENDPOINTS[i % len(ENDPOINTS)]
        data = urllib.parse.urlencode({"data": query}).encode()
        req = urllib.request.Request(
            url,
            data=data,
            headers={"User-Agent": "fusion-corner-store-research/1.0 (policy research)"},
        )
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                body = r.read()
            if body.lstrip().startswith(b"{"):
                return json.loads(body)
            last = body[:200]
        except Exception as exc:  # noqa: BLE001 - network variability is expected
            last = repr(exc)
        wait = min(5 * (2**i), 120)
        print(f"  attempt {i + 1} failed ({last}); waiting {wait}s")
        time.sleep(wait)
    raise RuntimeError(f"Overpass failed after {attempts} attempts: {last}")


def pois() -> dict:
    w, s, e, n = BBOX
    query = f"""
[out:json][timeout:180];
(
  nwr["shop"~"{SHOP_RE}"]({s},{w},{n},{e});
  nwr["amenity"~"{AMENITY_RE}"]({s},{w},{n},{e});
);
out center tags;
"""
    return overpass(query)


def graph():
    return ox.graph_from_bbox(
        bbox=BBOX,
        network_type="walk",
        simplify=True,
        retain_all=True,
        truncate_by_edge=True,
    )


def receipt(path: str, url: str, extra: dict | None = None) -> dict:
    with open(path, "rb") as fh:
        digest = hashlib.sha256(fh.read()).hexdigest()
    rec = {
        "path": os.path.relpath(path, ROOT),
        "url": url,
        "bytes": os.path.getsize(path),
        "sha256": digest,
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    if extra:
        rec.update(extra)
    return rec


def main() -> None:
    receipts = []

    print("Fetching POIs")
    data = pois()
    poi_path = os.path.join(RAW, "osm_pois.json")
    with open(poi_path, "w") as fh:
        json.dump(data, fh)
    print(f"  {len(data['elements'])} elements")
    receipts.append(receipt(poi_path, "Overpass API query; see query in fetch_osm.py"))

    print("Fetching pedestrian graph")
    g = graph()
    gp = os.path.join(RAW, "walk_graph_all.graphml")
    ox.save_graphml(g, gp)
    print(f"  {len(g.nodes)} nodes, {len(g.edges)} edges")
    receipts.append(receipt(gp, "osmnx.graph_from_bbox network_type=walk"))

    with open(os.path.join(RAW, "osm_receipts.json"), "w") as fh:
        json.dump(receipts, fh, indent=2)
    print("Done")


if __name__ == "__main__":
    main()
