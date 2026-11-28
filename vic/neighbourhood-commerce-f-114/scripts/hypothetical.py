#!/usr/bin/env python3
"""Before/after accessibility for a hypothetical small shop in southern Strathtulloh.

Candidates are mapped network nodes beside roads. The exercise measures changes
in access at 400 m and 800 m. It does not identify feasible development parcels.

Usage: python scripts/hypothetical.py
"""
from __future__ import annotations

import json
import os

import geopandas as gpd
import networkx as nx
import numpy as np
import osmnx as ox
import pandas as pd
from shapely.geometry import Point

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
OUT = os.path.join(ROOT, "outputs")


def coverage_counts(baseline, proposed, weights, threshold):
    baseline_hit = np.asarray(baseline) <= threshold
    proposed_hit = np.asarray(proposed) <= threshold
    weights = np.asarray(weights)
    return {
        'baseline': float(weights[baseline_hit].sum()),
        'after_any': float(weights[baseline_hit | proposed_hit].sum()),
        'proposed_only': float(weights[proposed_hit].sum()),
        'newly_served': float(weights[proposed_hit & ~baseline_hit].sum()),
        'already_served_reached': float(weights[proposed_hit & baseline_hit].sum()),
    }


def main() -> None:
    addr = pd.read_csv(os.path.join(OUT, "address_access.csv"))
    strat = addr[addr.suburb == "STRATHTULLOH"].copy()
    if strat.empty:
        raise SystemExit("No Strathtulloh addresses in address_access.csv")

    G = ox.project_graph(ox.load_graphml(os.path.join(RAW, "walk_graph_all.graphml")))
    inv = pd.read_csv(os.path.join(OUT, "amenity_inventory_corrected.csv"))
    inv = inv[(inv.lat.notna()) & (inv.primary_eligible == True)].copy()  # noqa: E712
    inv = inv[(inv.lat.notna()) & inv.use_class.isin(["supermarket", "standalone_convenience"])].copy()
    inv_g = gpd.GeoDataFrame(inv, geometry=gpd.points_from_xy(inv.lon, inv.lat), crs=4326).to_crs(G.graph["crs"])
    shop_nodes, _ = ox.distance.nearest_nodes(G, inv_g.geometry.x.values, inv_g.geometry.y.values, return_dist=True)

    # Southern Strathtulloh: below the median latitude of its addresses.
    south_limit = strat.lat.median()
    sal = gpd.read_file(os.path.join(RAW, "sal", "SAL_2021_AUST_GDA2020.shp"),
                        bbox=(144.47, -37.78, 144.83, -37.50)).to_crs(4326)
    poly = sal[sal.SAL_NAME21 == "Strathtulloh"].geometry.union_all()
    poly = gpd.GeoSeries([poly], crs=4326).to_crs(G.graph["crs"]).iloc[0]

    nodes = ox.graph_to_gdfs(G, edges=False)
    nodes = nodes[nodes.within(poly)]
    # Project the latitude cut into the graph CRS.
    cut = gpd.GeoSeries([Point(144.6, south_limit)], crs=4326).to_crs(G.graph["crs"]).iloc[0].y
    nodes = nodes[nodes.geometry.y < cut]

    # Prefer public-road intersections, not footpath or service-road nodes.
    # The study describes the candidate as a public road node; degree alone is
    # not enough because footpath intersections also have degree 3+.
    public_roads = {
        "trunk", "primary", "secondary", "tertiary", "residential",
        "unclassified", "living_street",
    }

    def on_public_road(node) -> bool:
        for _, _, tags in G.edges(node, data=True):
            hw = tags.get("highway")
            if isinstance(hw, list):
                hw = hw[0] if hw else ""
            if hw in public_roads:
                return True
        return False

    deg = dict(G.degree())
    shop_pts = gpd.GeoSeries(inv_g.geometry.values, crs=G.graph["crs"])
    cand = []
    for n, row in nodes.iterrows():
        if deg.get(n, 0) < 3:
            continue
        if not on_public_road(n):
            continue
        if shop_pts.distance(row.geometry).min() < 500:
            continue
        cand.append(n)
    if not cand:
        raise SystemExit("No candidate nodes")

    # Rank by straight-line population within 800 m as a cheap prefilter.
    addr_g = gpd.GeoDataFrame(strat, geometry=gpd.points_from_xy(strat.lon, strat.lat), crs=4326).to_crs(G.graph["crs"])
    scored = []
    for n in cand:
        p = nodes.loc[n].geometry
        near = addr_g[addr_g.geometry.distance(p) <= 800]
        scored.append((float(near.wB.sum()), n))
    scored.sort(reverse=True)
    shortlist = [n for _, n in scored[:12]]

    # Baseline distances are route distances already in address_access.csv.
    base = strat.d_grocery_core.values
    weights = strat.wB.values

    rows = []
    for n in shortlist:
        dist = nx.single_source_dijkstra_path_length(G, n, weight="length")
        # Both the baseline and the hypothetical route must include the
        # address-to-network snap. The hypothetical shop also needs a 30 m
        # entrance offset from the network node to the shop door.
        cand_dist = np.array([dist.get(x, np.inf) + s + 30
                              for x, s in zip(strat.node, strat.snap_m)])
        new = np.minimum(base, cand_dist)
        row = {"node": n, "x": float(nodes.loc[n].geometry.x), "y": float(nodes.loc[n].geometry.y)}
        for t in (400, 800):
            row[f"baseline_share_{t}m"] = float(weights[base <= t].sum() / weights.sum())
            row[f"after_share_{t}m"] = float(weights[new <= t].sum() / weights.sum())
            row[f"additional_residents_{t}m"] = float(weights[(base > t) & (new <= t)].sum())
            row[f"additional_pct_{t}m"] = float(weights[(base > t) & (new <= t)].sum() / weights.sum() * 100)
        rows.append(row)

    df = pd.DataFrame(rows).sort_values("additional_residents_800m", ascending=False)
    df.to_csv(os.path.join(OUT, "hypothetical_strathtulloh.csv"), index=False)
    best = df.iloc[0].to_dict()
    best_node = int(best["node"])
    dist = nx.single_source_dijkstra_path_length(G, best_node, weight="length")
    cand_dist = np.array([dist.get(x, np.inf) + s + 30
                          for x, s in zip(strat.node, strat.snap_m)])
    coverage = coverage_counts(base, cand_dist, weights, 800)
    access = pd.read_csv(os.path.join(OUT, "access_by_suburb.csv"))
    strat_pop = float(access[access.suburb == "STRATHTULLOH"].popB.iloc[0])
    with open(os.path.join(OUT, "hypothetical_summary.json"), "w") as fh:
        json.dump({
            "best_candidate": best,
            "candidates_tested": len(shortlist),
            "strathtulloh_model_b_population": strat_pop,
            "residents_access_any_after_800m": coverage["after_any"],
            "residents_access_proposed_shop_800m": coverage["proposed_only"],
            "residents_access_proposed_and_existing_800m": coverage["already_served_reached"],
            "note": "Illustrative node on a mapped road, selected from 12 screened nodes. "
                    "No parcel or entrance has been identified.",
        }, fh, indent=2)

    # Address-level before/after distances for the best candidate, so the maps
    # and charts can be reproduced without re-running the network solve.
    after = np.minimum(base, cand_dist)
    out = strat[["lon", "lat", "suburb", "wB", "node", "snap_m"]].copy()
    out["d_before"] = base
    out["d_after"] = after
    out["d_proposed_shop"] = cand_dist
    out["candidate_node"] = best_node
    out["candidate_x"] = float(nodes.loc[best_node].geometry.x)
    out["candidate_y"] = float(nodes.loc[best_node].geometry.y)
    out["newly_400m"] = (base > 400) & (after <= 400)
    out["newly_800m"] = (base > 800) & (after <= 800)
    bands = ["within_400m", "400_800m", "800_1600m", "beyond_1600m"]
    before_band = pd.cut(base, bins=[-1, 400, 800, 1600, np.inf], labels=bands).astype(str)
    after_band = pd.cut(after, bins=[-1, 400, 800, 1600, np.inf], labels=bands).astype(str)
    before_band[~np.isfinite(base) | (out.snap_m > 150)] = "unresolved_network"
    after_band[~np.isfinite(after) | (out.snap_m > 150)] = "unresolved_network"
    out["band_before"] = before_band
    out["band_after"] = after_band
    out.to_csv(os.path.join(OUT, "hypothetical_address_access.csv"), index=False)

    print(df.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
