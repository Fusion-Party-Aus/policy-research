# Data directory

Raw inputs are not committed because they are large and reproducible.

- `raw/osm_pois.json` and `raw/walk_graph_all.graphml`: produced by `scripts/fetch_osm.py`.
- `raw/addresses.csv`: produced by `scripts/fetch_addresses.py`.
- `raw/overture_places.csv`: query Overture Maps Places 2026-11-18.0 with DuckDB; query is in `pipeline.md`.
- `raw/melton_zones.json`, `raw/melton_lga.json`: Vicmap WFS extracts; URLs in `sources.md`.
- `raw/sa1/`, `raw/sal/`: ABS ASGS 2021 boundaries; URLs in `sources.md`.
- `raw/2021Census_G01_VIC_SA1.csv`, `raw/erp_sa2.xlsx`: ABS population inputs; URLs in `sources.md`.
- `raw/osm_buildings_near_pois.json`: cached Overpass building footprints.
- `raw/vicmap_rail.geojson`, `raw/vicmap_stations.geojson`: Vicmap `tr_rail` and `vmlite_tr_rail_station` WFS extracts (CC BY 4.0).
- `raw/osm_stations.json`: OSM station node used for Cobblebank, which is absent from the current Vicmap extract (ODbL 1.0).
- `amenity_corrections.csv`: documented classification, duplicate and reclassification rules applied by `scripts/apply_corrections.py`.

Derived, publishable outputs are in `../outputs/`.
