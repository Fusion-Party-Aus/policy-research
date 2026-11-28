#!/usr/bin/env python3
"""Fetch the Vicmap rail and station layers used in Figure 1.

Vicmap data are CC BY 4.0. Cobblebank station is absent from the current
Vicmap station extract, so the OSM node recorded by Nominatim is cached
separately under ODbL 1.0.

Usage: python scripts/fetch_vicmap_transport.py
"""
from __future__ import annotations

import json
import os
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
os.makedirs(RAW, exist_ok=True)

BBOX = "144.47,-37.78,144.83,-37.50,EPSG:4326"
BASE = "https://opendata.maps.vic.gov.au/geoserver/wfs"
LAYERS = {
    "tr_rail": "vicmap_rail.geojson",
    "vmlite_tr_rail_station": "vicmap_stations.geojson",
}


def fetch_layer(layer: str, filename: str) -> None:
    query = urllib.parse.urlencode({
        "service": "WFS", "version": "2.0.0", "request": "GetFeature",
        "typeName": f"open-data-platform:{layer}", "outputFormat": "application/json",
        "bbox": BBOX,
    })
    url = f"{BASE}?{query}"
    req = urllib.request.Request(url, headers={"User-Agent": "fusion-corner-store-research/1.0"})
    with urllib.request.urlopen(req, timeout=120) as response:
        body = response.read()
    with open(os.path.join(RAW, filename), "wb") as fh:
        fh.write(body)
    print(f"{filename}: {len(body)} bytes")


def fetch_cobblebank() -> None:
    query = urllib.parse.urlencode({
        "q": "Cobblebank railway station, Victoria",
        "format": "json", "limit": 1,
    })
    url = f"https://nominatim.openstreetmap.org/search?{query}"
    req = urllib.request.Request(url, headers={"User-Agent": "fusion-corner-store-research/1.0"})
    with urllib.request.urlopen(req, timeout=60) as response:
        results = json.loads(response.read())
    if not results:
        raise SystemExit("Cobblebank station not found in Nominatim")
    item = results[0]
    payload = {
        "source": "OpenStreetMap via Nominatim search, retrieved by fetch_vicmap_transport.py",
        "licence": "ODbL 1.0, © OpenStreetMap contributors",
        "query": "Cobblebank railway station, Victoria",
        "elements": [{
            "osm_type": item["osm_type"].replace("node", "node"),
            "osm_id": item["osm_id"],
            "name": item["name"],
            "lat": float(item["lat"]),
            "lon": float(item["lon"]),
            "class": item.get("class", "railway"),
            "type": item.get("type", "station"),
            "display_name": item.get("display_name", ""),
        }],
    }
    with open(os.path.join(RAW, "osm_stations.json"), "w") as fh:
        json.dump(payload, fh, indent=2)
    print("osm_stations.json: 1 station")


if __name__ == "__main__":
    for layer, filename in LAYERS.items():
        fetch_layer(layer, filename)
    fetch_cobblebank()
