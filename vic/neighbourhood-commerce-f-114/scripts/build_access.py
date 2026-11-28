#!/usr/bin/env python3
"""Pedestrian accessibility with explicit population-allocation sensitivity.

The central methodological problem is that 2021 Census SA1 populations are a
poor denominator for 2025/26 growth-area accessibility. This script therefore
computes three allocations and reports all three side by side:

A. Census-growth: 2021 SA1 population x (SA2 ERP 2025 / SA2 ERP 2021).
   New SA1s with zero 2021 population stay at zero.
B. Dwelling-share: SA2 ERP 2025 allocated across SA1s in proportion to approved
   address points (a dwelling proxy).
C. Blend: 50% of the SA2 ERP 2025 allocated on 2021 population shares and 50%
   on dwelling shares.

Addresses in commercial/industrial zones are excluded from the dwelling proxy.
Results are population-weighted shares within 200/400/800/1,000/1,600 m.

Usage: python scripts/build_access.py
"""
from __future__ import annotations

import json
import os

import geopandas as gpd
import networkx as nx
import numpy as np
import osmnx as ox
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
OUT = os.path.join(ROOT, "outputs")
os.makedirs(OUT, exist_ok=True)

THRESHOLDS = [200, 400, 800, 1000, 1600]
STUDY = {
    "MELTON": "established", "MELTON SOUTH": "established",
    "MELTON WEST": "established", "BROOKFIELD": "established",
    "STRATHTULLOH": "contemporary", "COBBLEBANK": "contemporary",
    "WEIR VIEWS": "contemporary", "THORNHILL PARK": "contemporary",
}
SAL_MAP = {
    "Melton (Vic.)": "MELTON", "Melton South": "MELTON SOUTH",
    "Melton West": "MELTON WEST", "Brookfield (Vic.)": "BROOKFIELD",
    "Strathtulloh": "STRATHTULLOH", "Cobblebank": "COBBLEBANK",
    "Weir Views": "WEIR VIEWS", "Thornhill Park": "THORNHILL PARK",
}
COMMERCIAL = {"C1Z", "C2Z", "C3Z", "MUZ", "ACZ", "B1Z", "B2Z", "B3Z", "B4Z", "B5Z"}


def load_sa1() -> gpd.GeoDataFrame:
    s = gpd.read_file(os.path.join(RAW, "sa1", "SA1_2021_AUST_GDA2020.shp"),
                      bbox=(144.47, -37.78, 144.83, -37.50)).to_crs(4326)
    s = s.rename(columns={"SA1_CODE21": "SA1_CODE_2021", "SA2_CODE21": "SA2_CODE_2021"})
    s["SA1_CODE_2021"] = s.SA1_CODE_2021.astype(str)
    s["SA2_CODE_2021"] = s.SA2_CODE_2021.astype(str).str.zfill(9)
    pop = pd.read_csv(os.path.join(RAW, "2021Census_G01_VIC_SA1.csv"),
                      usecols=["SA1_CODE_2021", "Tot_P_P"])
    pop["SA1_CODE_2021"] = pop.SA1_CODE_2021.astype(str)
    s = s.merge(pop, on="SA1_CODE_2021", how="left")
    s["pop2021"] = s.Tot_P_P.fillna(0)

    erp = pd.read_excel(os.path.join(RAW, "erp_sa2.xlsx"), sheet_name="Table 1", header=5)
    yc = [c for c in erp.columns if str(c).startswith("no")]
    erp = erp[["SA2 code", "SA2 name"] + yc].copy()
    erp["SA2_CODE_2021"] = erp["SA2 code"].astype("Int64").astype(str).str.zfill(9)
    erp["erp2021"] = pd.to_numeric(erp[yc[20]], errors="coerce")
    erp["erp2025"] = pd.to_numeric(erp[yc[24]], errors="coerce")
    erp["factor"] = (erp.erp2025 / erp.erp2021).clip(0.5, 4.0)
    s = s.merge(erp[["SA2_CODE_2021", "SA2 name", "erp2021", "erp2025", "factor"]],
                on="SA2_CODE_2021", how="left")
    return s


def assign_suburb(s: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    sal = gpd.read_file(os.path.join(RAW, "sal", "SAL_2021_AUST_GDA2020.shp"),
                        bbox=(144.47, -37.78, 144.83, -37.50)).to_crs(4326)
    sal = sal[sal.SAL_NAME21.isin(SAL_MAP)].copy()
    sal["suburb"] = sal.SAL_NAME21.map(SAL_MAP)
    pts = s.copy()
    pts["geometry"] = pts.representative_point()
    j = gpd.sjoin(pts, sal[["suburb", "geometry"]], how="left", predicate="within")
    j = j[~j.index.duplicated(keep="first")]
    out = s.drop(columns=["suburb", "era"], errors="ignore").copy()
    out["suburb"] = j["suburb"].fillna("").reindex(out.index).values
    out["era"] = out["suburb"].map(STUDY)
    return out


def main() -> None:
    sa1 = assign_suburb(load_sa1())
    lga = gpd.read_file(os.path.join(RAW, "melton_lga.json")).to_crs(4326).geometry.iloc[0]
    sa1 = sa1[sa1.representative_point().within(lga)].copy()

    # Dwelling proxy: approved address points outside commercial/industrial zones.
    addr = pd.read_csv(os.path.join(RAW, "addresses.csv"))
    addr = addr[(addr.property_status == "A") & addr.lat.notna() & addr.lon.notna()].copy()
    ag = gpd.GeoDataFrame(addr, geometry=gpd.points_from_xy(addr.lon, addr.lat), crs=4326)
    zones = gpd.read_file(os.path.join(RAW, "melton_zones.json")).to_crs(4326)
    # Exclude addresses in known commercial/industrial/public-use zones; keep
    # addresses in residential zones and those outside any mapped zone.
    az = gpd.sjoin(ag, zones[["zone_code", "geometry"]], how="left", predicate="within")
    az = az[~az.index.duplicated(keep="first")]
    nonres = az.zone_code.fillna("").str.startswith(("C", "IN", "PUZ", "SUZ", "ACZ"))
    ag = az[~nonres].drop(columns=["index_right"], errors="ignore")

    j = gpd.sjoin(ag, sa1[["SA1_CODE_2021", "suburb", "era", "geometry"]], how="inner", predicate="within")
    j = j[~j.index.duplicated(keep="first")]
    counts = j.groupby("SA1_CODE_2021").size()
    sa1["dwellings"] = sa1.SA1_CODE_2021.map(counts).fillna(0)

    # SA2-level totals for allocation.
    sa2 = sa1.groupby("SA2_CODE_2021").agg(
        erp2025=("erp2025", "first"), erp2021=("erp2021", "first"),
        pop2021=("pop2021", "sum"), dwellings=("dwellings", "sum"),
    ).reset_index()
    totals = sa2.set_index("SA2_CODE_2021")[["pop2021", "dwellings", "erp2025"]]
    sa1["sa2_pop2021"] = sa1.SA2_CODE_2021.map(totals.pop2021)
    sa1["sa2_dwellings"] = sa1.SA2_CODE_2021.map(totals.dwellings)
    sa1["share_pop2021"] = sa1.pop2021 / sa1.sa2_pop2021.replace(0, np.nan)
    sa1["share_dwell"] = sa1.dwellings / sa1.sa2_dwellings.replace(0, np.nan)

    # Within-SA2 shares are computed on all SA1s, then scaled to the SA2 total.
    sa1["popA"] = sa1.pop2021 * sa1.factor
    sa1["popB"] = sa1.erp2025 * sa1.share_dwell
    sa1["popC"] = 0.5 * (sa1.erp2025 * sa1.share_pop2021) + 0.5 * (sa1.erp2025 * sa1.share_dwell)

    # Address creation date: post-2021 addresses are treated as recent dwellings.
    rec = j.copy()
    rec["yr"] = pd.to_datetime(rec.pfi_created, errors="coerce").dt.year
    rec["new"] = (rec.yr >= 2021).astype(int)
    new_counts = rec.groupby("SA1_CODE_2021").new.sum()
    sa1["new_dwell"] = sa1.SA1_CODE_2021.map(new_counts).fillna(0)
    sa1["old_dwell"] = (sa1.dwellings - sa1.new_dwell).clip(lower=0)
    for label, k in (("D", 0.5), ("E", 1.5)):
        wd = sa1.old_dwell + k * sa1.new_dwell
        sa1[f"wd{label}"] = wd
        tot = sa1.groupby("SA2_CODE_2021")[f"wd{label}"].transform("sum")
        sa1[f"pop{label}"] = sa1.erp2025 * wd / tot.replace(0, np.nan)

    study = sa1[sa1.suburb.isin(STUDY)].copy()
    study = study[study.dwellings > 0].copy()

    # Weights per address for each method.
    w = j.merge(study[["SA1_CODE_2021", "popA", "popB", "popC", "popD", "popE", "dwellings"]],
                on="SA1_CODE_2021", how="inner", suffixes=("", "_sa1"))
    for m in ("A", "B", "C", "D", "E"):
        w[f"w{m}"] = w[f"pop{m}"] / w.dwellings.replace(0, np.nan)

    # Amenities. The corrected inventory is the analysis input; records that
    # were excluded or merged by the documented correction pass are not used.
    inv = pd.read_csv(os.path.join(OUT, "amenity_inventory_corrected.csv"))
    inv = inv[(inv.lat.notna()) &
              ((inv.primary_eligible == True) | (inv.access_alternative == True))].copy()  # noqa: E712
    inv_g = gpd.GeoDataFrame(inv, geometry=gpd.points_from_xy(inv.lon, inv.lat), crs=4326)
    commercial = zones[zones.zone_code.isin(COMMERCIAL)].geometry.union_all()
    inv_g["in_commercial"] = inv_g.geometry.within(commercial)
    inv = pd.DataFrame(inv_g.drop(columns="geometry"))
    # "Distributed" means a standalone corner-store format outside mapped
    # commercial land. Supermarkets are excluded because UGZ precincts do not
    # carry separate commercial zone polygons in Vicmap.
    inv["distributed"] = (~inv.in_commercial) & (inv.use_class == "standalone_convenience")

    # Graph.
    G = ox.project_graph(ox.load_graphml(os.path.join(RAW, "walk_graph_all.graphml")))
    comps = list(nx.connected_components(G.to_undirected()))
    comp_id = {n: i for i, c in enumerate(sorted(comps, key=len, reverse=True)) for n in c}
    largest = max(len(c) for c in comps)

    zones_pts = zones[zones.zone_code.isin(COMMERCIAL)].copy()
    zones_pts["geometry"] = zones_pts.representative_point()

    def dist_to(points):
        if isinstance(points, gpd.GeoDataFrame) and points.crs:
            pts = points.to_crs(G.graph["crs"])
        else:
            pts = gpd.GeoDataFrame(points, geometry=gpd.points_from_xy(points.lon, points.lat),
                                   crs=4326).to_crs(G.graph["crs"])
        nodes, snap = ox.distance.nearest_nodes(G, pts.geometry.x.values, pts.geometry.y.values, return_dist=True)
        by_node = {}
        for n, d in zip(nodes, snap):
            by_node[n] = min(by_node.get(n, 1e9), float(d))
        H = G.copy()
        for n, d in by_node.items():
            H.add_edge("__SRC__", n, length=d)
        out = nx.multi_source_dijkstra_path_length(H, ["__SRC__"], weight="length")
        out.pop("__SRC__", None)
        return out, {"n_pois": len(points), "snap_median_m": float(np.median(snap)),
                     "snap_p90_m": float(np.percentile(snap, 90))}

    classes = {
        "grocery_core": inv[inv.use_class.isin(["supermarket", "standalone_convenience"])],
        "supermarket": inv[inv.use_class == "supermarket"],
        "standalone_convenience": inv[inv.use_class == "standalone_convenience"],
        "grocery_incl_petrol": inv[inv.use_class.isin(["supermarket", "standalone_convenience", "petrol_convenience"])],
        "distributed_grocery": inv[inv.distributed],
        "osm_only_grocery": inv[(inv.in_osm == True) & inv.use_class.isin(["supermarket", "standalone_convenience"])],  # noqa: E712
        "activity_centre": zones_pts,
    }
    dist, meta = {}, {}
    for k, pts in classes.items():
        dist[k], meta[k] = dist_to(pts)

    # Address snapping.
    ag2 = gpd.GeoDataFrame(w, geometry=gpd.points_from_xy(w.lon, w.lat), crs=4326).to_crs(G.graph["crs"])
    nodes, snap = ox.distance.nearest_nodes(G, ag2.geometry.x.values, ag2.geometry.y.values, return_dist=True)
    w["node"] = nodes
    w["snap_m"] = snap
    w["component"] = [comp_id.get(n, -1) for n in nodes]

    rows = []
    for m in ("A", "B", "C"):
        for k, dd in dist.items():
            w[f"d_{k}"] = [dd.get(n, np.inf) + s for n, s in zip(w.node, w.snap_m)]

    for (suburb, era), grp in w.groupby(["suburb", "era"]):
        row = {"suburb": suburb, "era": era,
               "dwellings": int(grp.dwellings.iloc[0]),
               "n_addresses": len(grp),
               "share_off_network_150m": float((grp.snap_m > 150).mean()),
               "share_non_largest_component": float((grp.component != 0).mean())}
        for m in ("A", "B", "C", "D", "E"):
            row[f"pop{m}"] = float(grp[f"w{m}"].sum())
        for k in classes:
            for t in THRESHOLDS:
                for m in ("A", "B", "C", "D", "E"):
                    tot = grp[f"w{m}"].sum()
                    row[f"{m}_{k}_share_{t}m"] = float(
                        grp.loc[grp[f"d_{k}"] <= t, f"w{m}"].sum() / tot
                    ) if tot else np.nan
        rows.append(row)
    area = pd.DataFrame(rows)
    area.to_csv(os.path.join(OUT, "access_by_suburb.csv"), index=False)
    w["d_distributed_grocery"] = [dist["distributed_grocery"].get(n, np.inf) + s
                                  for n, s in zip(w.node, w.snap_m)]
    w["d_grocery_incl_petrol"] = [dist["grocery_incl_petrol"].get(n, np.inf) + s
                                  for n, s in zip(w.node, w.snap_m)]

    def access_band(d: float, snap_m: float, component: int) -> str:
        if snap_m > 150 or component != 0 or not np.isfinite(d):
            return "unresolved_network"
        if d <= 400:
            return "within_400m"
        if d <= 800:
            return "400_800m"
        if d <= 1600:
            return "800_1600m"
        return "beyond_1600m"

    w["band_core"] = [
        access_band(d, s, c) for d, s, c in zip(w.d_grocery_core, w.snap_m, w.component)
    ]
    w["band_distributed"] = [
        access_band(d, s, c) for d, s, c in zip(w.d_distributed_grocery, w.snap_m, w.component)
    ]
    w[["lon", "lat", "suburb", "era", "wA", "wB", "wC", "wD", "wE", "node", "snap_m",
       "component", "d_grocery_core", "d_supermarket", "d_standalone_convenience",
       "d_distributed_grocery", "d_grocery_incl_petrol", "band_core", "band_distributed"]
      ].to_csv(os.path.join(OUT, "address_access.csv"), index=False)

    # Explicit test: SA1s with zero 2021 population but dwellings in 2025.
    zero21 = study[study.pop2021 == 0]
    test = {
        "study_sa1s": int(len(study)),
        "study_dwellings": int(study.dwellings.sum()),
        "sa1_zero_2021_pop": int(len(zero21)),
        "dwellings_in_zero_2021_sa1": int(zero21.dwellings.sum()),
        "popB_in_zero_2021_sa1": float(zero21.popB.sum()),
        "popA_in_zero_2021_sa1": float(zero21.popA.sum()),
        "popC_in_zero_2021_sa1": float(zero21.popC.sum()),
        "share_study_pop_in_zero_2021_sa1": {
            m: float(zero21[f"pop{m}"].sum() / study[f"pop{m}"].sum()) for m in ("A", "B", "C", "D", "E")
        },
    }

    qa = {
        "methods": {
            "A": "2021 SA1 population x SA2 ERP growth; new SA1s remain zero",
            "B": "SA2 ERP 2025 allocated by approved address points (dwellings)",
            "C": "50% 2021-population share + 50% dwelling share",
            "D": "Dwelling share with post-2021 addresses weighted 0.5 (vacancy sensitivity)",
            "E": "Dwelling share with post-2021 addresses weighted 1.5 (larger-household sensitivity)",
        },
        "population_totals": {m: float(study[f"pop{m}"].sum()) for m in ("A", "B", "C", "D", "E")},
        "zero_2021_test": test,
        "address_snap": {
            "median_m": float(np.median(snap)), "p90_m": float(np.percentile(snap, 90)),
            "max_m": float(np.max(snap)), "share_over_150m": float((snap > 150).mean()),
        },
        "graph": {
            "nodes": len(G), "edges": len(G.edges), "components": len(comps),
            "largest_component_share": largest / len(G),
            "share_addresses_non_largest": float((w.component != 0).mean()),
        },
        "poi_snap": meta,
        "caveats": [
            "Address points are a dwelling proxy; they include some non-residential properties.",
            "ERP 2025 is for the whole SA2 and is allocated within it; this assumes uniform household size.",
            "OSM path network and amenity trading status are not field-verified.",
        ],
    }
    with open(os.path.join(OUT, "qa_access.json"), "w") as fh:
        json.dump(qa, fh, indent=2)

    print(json.dumps(test, indent=2))
    print(json.dumps(qa["population_totals"], indent=2))
    show = area[["suburb", "era", "popA", "popB", "popC"] +
                [f"B_grocery_core_share_{t}m" for t in (400, 800, 1600)] +
                [f"A_grocery_core_share_{t}m" for t in (400, 800, 1600)]]
    print(show.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
