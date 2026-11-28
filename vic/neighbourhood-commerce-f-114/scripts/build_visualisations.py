#!/usr/bin/env python3
"""Build the F-114 publication figures, map layers and chart data.

Everything is derived from the study's corrected outputs. No basemap tiles,
generated imagery or decorative illustrations are used. The maps draw the ABS
suburb boundaries, the OpenStreetMap walking network, Vicmap rail and station
features and the corrected grocery inventory.

Usage: python scripts/build_visualisations.py
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
from datetime import datetime, timezone

import geopandas as gpd
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
import numpy as np
import osmnx as ox
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle
from matplotlib.ticker import FuncFormatter, PercentFormatter
from PIL import Image
from shapely.geometry import Point, box

from viz_common import (
    ACCENT_GREY, BAND_COLORS, BAND_EDGES, BAND_LABELS, BLUE, CONTEMPORARY,
    ESTABLISHED, HYPOTHETICAL, INK, LINE, MUTED, NEW_ACCESS, PAPER, WHITE,
    add_map_frame, attribution, fmt_int, format_pct, north_arrow, save_figure,
    scale_bar, set_style, source_note, title_block,
)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
OUT = os.path.join(ROOT, "outputs")
VIS = os.path.join(OUT, "visualisations")
PUB = os.path.join(VIS, "publication")
WEB = os.path.join(VIS, "web")
MOB = os.path.join(VIS, "mobile")
DATA = os.path.join(VIS, "data")
for directory in (PUB, WEB, MOB, DATA):
    os.makedirs(directory, exist_ok=True)

CRS = "EPSG:32755"  # GDA2020 / MGA zone 55, metres
SUPPRESSED_COLOR = "#F0ECF4"
INTERVENTION_UNCHANGED = "#8C96A8"
INTERVENTION_OUTSIDE = "#EDE9F2"
STUDY = {
    "MELTON": ("Melton (Vic.)", "established"),
    "MELTON SOUTH": ("Melton South", "established"),
    "MELTON WEST": ("Melton West", "established"),
    "BROOKFIELD": ("Brookfield (Vic.)", "established"),
    "STRATHTULLOH": ("Strathtulloh", "contemporary"),
    "COBBLEBANK": ("Cobblebank", "contemporary"),
    "WEIR VIEWS": ("Weir Views", "contemporary"),
    "THORNHILL PARK": ("Thornhill Park", "contemporary"),
}
SAL_TO_KEY = {v[0]: k for k, v in STUDY.items()}
ERA = {k: v[1] for k, v in STUDY.items()}

SOURCE_LINE = (
    "Sources: ABS ASGS 2021 © Commonwealth of Australia (CC BY 4.0); "
    "Vicmap © State of Victoria (CC BY 4.0);\n"
    "OpenStreetMap © OpenStreetMap contributors (ODbL 1.0); "
    "Overture Maps Places 2026-11-18.0 (CDLA-Permissive 2.0)."
)


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------

def load_data() -> dict:
    sal = gpd.read_file(os.path.join(RAW, "sal", "SAL_2021_AUST_GDA2020.shp"),
                        bbox=(144.47, -37.78, 144.83, -37.50)).to_crs(4326)
    sal = sal[sal.SAL_NAME21.isin(SAL_TO_KEY)].copy()
    sal["suburb"] = sal.SAL_NAME21.map(SAL_TO_KEY)
    sal["era"] = sal.suburb.map(ERA)
    sal = sal.to_crs(CRS)

    inv = pd.read_csv(os.path.join(OUT, "amenity_inventory_corrected.csv"))
    inv = inv[(inv.lat.notna()) & (inv.primary_eligible == True)].copy()  # noqa: E712
    retail = gpd.GeoDataFrame(
        inv, geometry=gpd.points_from_xy(inv.lon, inv.lat), crs=4326
    )
    zones = gpd.read_file(os.path.join(RAW, "melton_zones.json")).to_crs(4326)
    commercial_codes = {"C1Z", "C2Z", "C3Z", "MUZ", "ACZ", "B1Z", "B2Z", "B3Z", "B4Z", "B5Z"}
    commercial = zones[zones.zone_code.isin(commercial_codes)].geometry.union_all()
    retail["in_commercial"] = retail.geometry.within(commercial)
    retail = retail.to_crs(CRS)
    retail["is_distributed"] = (
        (retail.use_class == "standalone_convenience") & (~retail.in_commercial)
    )

    addr = pd.read_csv(os.path.join(OUT, "address_access.csv"))
    addresses = gpd.GeoDataFrame(
        addr, geometry=gpd.points_from_xy(addr.lon, addr.lat), crs=4326
    ).to_crs(CRS)

    hyp = pd.read_csv(os.path.join(OUT, "hypothetical_address_access.csv"))
    hyp_g = gpd.GeoDataFrame(
        hyp, geometry=gpd.points_from_xy(hyp.lon, hyp.lat), crs=4326
    ).to_crs(CRS)

    access = pd.read_csv(os.path.join(OUT, "access_by_suburb.csv"))

    # Walking network: one load, reused by every map. Primary/secondary/trunk
    # edges are drawn as major roads; the full graph is not shown.
    G = ox.project_graph(ox.load_graphml(os.path.join(RAW, "walk_graph_all.graphml")))
    edges = ox.graph_to_gdfs(G, nodes=False, edges=True)
    edges = edges.to_crs(CRS)

    def highway_value(value):
        if isinstance(value, list):
            return value[0] if value else ""
        return value or ""

    edges["highway1"] = edges["highway"].map(highway_value)
    major = edges[edges.highway1.isin(["trunk", "primary", "secondary"])].copy()
    major = major[~major.index.duplicated(keep="first")]
    minor = edges[edges.highway1.isin(
        ["residential", "tertiary", "unclassified", "living_street", "service"]
    )].copy()
    minor = minor[~minor.index.duplicated(keep="first")]

    rail = gpd.read_file(os.path.join(RAW, "vicmap_rail.geojson")).to_crs(CRS)
    stations = gpd.read_file(os.path.join(RAW, "vicmap_stations.geojson")).to_crs(CRS)
    # Cobblebank station is not in the current Vicmap extract; add the OSM node
    # recorded in data/raw/osm_stations.json so the contemporary station is shown.
    with open(os.path.join(RAW, "osm_stations.json")) as fh:
        oms = json.load(fh)
    cobble_rows = [
        {"name": e["name"].upper(),
         "source": f"OpenStreetMap {e['osm_type']} {e['osm_id']}",
         "geometry": Point(e["lon"], e["lat"])}
        for e in oms["elements"]
    ]
    cobble = gpd.GeoDataFrame(cobble_rows, crs=4326).to_crs(CRS)
    stations["source"] = "Vicmap"
    stations = pd.concat([stations, cobble], ignore_index=True)
    stations = gpd.GeoDataFrame(stations, geometry="geometry", crs=CRS)

    return {
        "sal": sal, "retail": retail, "addresses": addresses, "hyp": hyp_g,
        "access": access, "major": major, "minor": minor, "rail": rail,
        "stations": stations,
        "label_points": addresses.groupby("suburb").geometry.apply(
            lambda s: Point(s.x.median(), s.y.median())
        ).to_dict(),
    }


def aggregate_grid(points: gpd.GeoDataFrame, cell_m: int = 200,
                   min_addresses: int = 3, min_population: float = 5.0,
                   before_after: bool = False) -> gpd.GeoDataFrame:
    """Aggregate address-level results to a 200 m residential grid.

    Cells are assigned the walking-distance band containing the largest share of
    their residents. Cells with too few addresses or residents are suppressed.
    Mixed cells are therefore generalised; the address-level table remains the
    source of the population-weighted totals.
    """
    g = points.copy()
    g["cx"] = np.floor(g.geometry.x / cell_m).astype(int)
    g["cy"] = np.floor(g.geometry.y / cell_m).astype(int)

    rows = []
    for (cx, cy), grp in g.groupby(["cx", "cy"]):
        pop = float(grp.wB.sum())
        if len(grp) < min_addresses or pop < min_population:
            rows.append({
                "cx": cx, "cy": cy, "n_addresses": int(len(grp)), "population": pop,
                "band": "suppressed", "unresolved_share": np.nan,
                "share_within_400": np.nan, "share_400_800": np.nan,
                "share_800_1600": np.nan, "share_beyond_1600": np.nan,
                "intervention_class": "suppressed" if before_after else None,
                "share_before_800": np.nan, "share_after_800": np.nan,
                "share_newly_800": np.nan,
            })
            continue
        if "band_core" in grp.columns:
            unresolved = float(grp.loc[grp.band_core == "unresolved_network", "wB"].sum())
            shares = {
                band: float(grp.loc[grp.band_core == band, "wB"].sum()) / pop
                for band in BAND_COLORS
            }
            band = max(shares, key=shares.get)
        else:
            unresolved = float(
                grp.loc[(grp.snap_m > 150) | (~np.isfinite(grp.d_before)), "wB"].sum()
            )
            shares = {}
            band = "unresolved_network" if unresolved >= 0.5 * pop else "outside_800"
        row = {
            "cx": cx, "cy": cy, "n_addresses": int(len(grp)), "population": pop,
            "band": band, "unresolved_share": unresolved / pop,
            "share_within_400": shares.get("within_400m", np.nan),
            "share_400_800": shares.get("400_800m", np.nan),
            "share_800_1600": shares.get("800_1600m", np.nan),
            "share_beyond_1600": shares.get("beyond_1600m", np.nan),
        }
        if before_after:
            before = float(grp.loc[grp.d_before <= 800, "wB"].sum()) / pop
            after = float(grp.loc[grp.d_after <= 800, "wB"].sum()) / pop
            newly = float(grp.loc[grp.newly_800m, "wB"].sum()) / pop
            row.update({"share_before_800": before, "share_after_800": after,
                        "share_newly_800": newly})
            if newly >= 0.5:
                row["intervention_class"] = "newly_800"
            elif after >= 0.5:
                row["intervention_class"] = "existing_800"
            elif unresolved >= 0.5 * pop:
                row["intervention_class"] = "unresolved_network"
            else:
                row["intervention_class"] = "outside_800"
        else:
            row["intervention_class"] = "suppressed"
        rows.append(row)

    out = pd.DataFrame(rows)
    out["geometry"] = [
        box(cx * cell_m, cy * cell_m, (cx + 1) * cell_m, (cy + 1) * cell_m)
        for cx, cy in zip(out.cx, out.cy)
    ]
    return gpd.GeoDataFrame(out, geometry="geometry", crs=CRS)


# ---------------------------------------------------------------------------
# Map helpers
# ---------------------------------------------------------------------------

def plot_base(ax, data, extent, show_rail=True, show_stations=True,
              show_boundaries=True, road_alpha=0.75, show_station_labels=True):
    xmin, ymin, xmax, ymax = extent
    if show_boundaries:
        data["sal"].boundary.plot(ax=ax, color=INK, linewidth=0.9, alpha=0.55, zorder=3)
    # Residential and service streets give the residential fabric without
    # using a basemap or decorative imagery.
    minor = data["minor"].cx[xmin:xmax, ymin:ymax]
    if len(minor):
        minor.plot(ax=ax, color="#E7E1EE", linewidth=0.32, zorder=0.5)
    if show_rail and len(data["rail"]):
        data["rail"].plot(ax=ax, color="#4B3B5E", linewidth=1.15,
                          linestyle=(0, (5, 3)), zorder=2)
    data["major"].plot(ax=ax, color="#CFC5D9", linewidth=1.35, alpha=road_alpha, zorder=1)
    data["major"][data["major"].highway1 == "trunk"].plot(
        ax=ax, color="#B3A5C3", linewidth=2.0, alpha=road_alpha, zorder=1.2
    )
    if show_stations and len(data["stations"]):
        st = data["stations"].cx[xmin:xmax, ymin:ymax]
        if len(st):
            ax.scatter(st.geometry.x, st.geometry.y, marker="s", s=26,
                       facecolor=WHITE, edgecolor=INK, linewidth=1.1, zorder=8)
            if show_station_labels:
                station_offsets = {
                    "MELTON": (-8, -13), "COBBLEBANK": (7, -12),
                    "ROCKBANK": (7, -12),
                }
                for _, row in st.iterrows():
                    ox_, oy_ = station_offsets.get(row["name"], (4, 4))
                    ax.annotate(f"{row['name'].title()} station", (row.geometry.x, row.geometry.y),
                                xytext=(ox_, oy_), textcoords="offset points",
                                family="Outfit", size=5.7, color=MUTED, zorder=9,
                                path_effects=[pe.withStroke(linewidth=2, foreground=WHITE)])
    ax.set_xlim(xmin, xmax)
    ax.set_ylim(ymin, ymax)
    ax.set_aspect("equal")
    ax.set_xlabel("")
    ax.set_ylabel("")
    add_map_frame(ax)


def plot_retail(ax, retail, classes=("supermarket", "standalone_convenience"),
                size=22, alpha=1.0, edge=WHITE, zorder=10):
    styles = {
        "supermarket": dict(marker="o", s=size * 1.15, facecolor=INK),
        "standalone_convenience": dict(marker="s", s=size, facecolor=CONTEMPORARY),
        "distributed_grocery": dict(marker="s", s=size, facecolor=CONTEMPORARY),
        "petrol_convenience": dict(marker="D", s=size * 0.85, facecolor=ACCENT_GREY),
    }
    for cls in classes:
        sub = retail[retail.use_class == cls]
        if not len(sub):
            continue
        st = styles[cls]
        ax.scatter(sub.geometry.x, sub.geometry.y, marker=st["marker"], s=st["s"],
                   facecolor=st["facecolor"], edgecolor=edge, linewidth=0.8,
                   alpha=alpha, zorder=zorder)


def legend_retail(ax, classes=("supermarket", "standalone_convenience"),
                  loc="lower left", ncol=1, fontsize=8, title=None):
    handles = []
    for cls in classes:
        if cls == "distributed_grocery":
            handles.append(Line2D([0], [0], marker="s", color="none",
                                  markerfacecolor=CONTEMPORARY, markeredgecolor=WHITE,
                                  markersize=7, label="Distributed convenience shop"))
        elif cls == "standalone_convenience":
            handles.append(Line2D([0], [0], marker="s", color="none",
                                  markerfacecolor=CONTEMPORARY, markeredgecolor=WHITE,
                                  markersize=7, label="Convenience shop"))
        elif cls == "supermarket":
            handles.append(Line2D([0], [0], marker="o", color="none",
                                  markerfacecolor=INK, markeredgecolor=WHITE,
                                  markersize=7.5, label="Supermarket"))
        else:
            handles.append(Line2D([0], [0], marker="D", color="none",
                                  markerfacecolor=ACCENT_GREY, markeredgecolor=WHITE,
                                  markersize=6.5, label="Petrol-associated convenience"))
    leg = ax.legend(handles=handles, loc=loc, fontsize=fontsize, title=title,
                    title_fontsize=fontsize + 0.5, handletextpad=0.6,
                    borderpad=0.2, labelspacing=0.55, ncol=ncol)
    return leg


def legend_bands(ax, loc="lower left", ncol=1, fontsize=8, include_unresolved=True):
    handles = []
    for band in ["within_400m", "400_800m", "800_1600m", "beyond_1600m"]:
        handles.append(Patch(facecolor=BAND_COLORS[band], edgecolor=BAND_EDGES[band],
                             linewidth=0.6, label=BAND_LABELS[band]))
    if include_unresolved:
        handles.append(Patch(facecolor=BAND_COLORS["unresolved_network"],
                             edgecolor=BAND_EDGES["unresolved_network"],
                             hatch="////", linewidth=0.6,
                             label=BAND_LABELS["unresolved_network"]))
    return ax.legend(handles=handles, loc=loc, fontsize=fontsize, ncol=ncol,
                     handlelength=1.1, handleheight=0.9, borderpad=0.2,
                     labelspacing=0.5, title="Walk to nearest grocery",
                     title_fontsize=fontsize + 0.5)


def plot_grid(ax, grid, column="band", colors=None, edgecolors=None,
              linewidth=0.35, alpha=1.0, hatch_unresolved=True):
    colors = colors or BAND_COLORS
    edgecolors = edgecolors or BAND_EDGES
    for cls, color in colors.items():
        sub = grid[grid[column] == cls]
        if not len(sub):
            continue
        hatch = "////" if (hatch_unresolved and cls == "unresolved_network") else None
        sub.plot(ax=ax, facecolor=color, edgecolor=edgecolors.get(cls, LINE),
                 linewidth=linewidth, alpha=alpha, hatch=hatch, zorder=4)


def label_suburbs(ax, sal, label_points=None, offsets=None, size=7.4):
    offsets = offsets or {}
    for _, row in sal.iterrows():
        p = (label_points or {}).get(row.suburb) or row.geometry.representative_point()
        dx, dy = offsets.get(row.suburb, (0, 0))
        ax.annotate(row.suburb.title(),
                    (p.x + dx, p.y + dy), ha="center", va="center",
                    family="Outfit", size=size, weight="bold", color=INK,
                    zorder=12,
                    path_effects=[pe.withStroke(linewidth=2.6, foreground=WHITE)])


def label_shops(ax, retail, names, size=6.6):
    xmin, xmax = ax.get_xlim()
    ymin, ymax = ax.get_ylim()
    for name in names:
        sub = retail[retail.name.astype(str).str.contains(name, case=False, na=False, regex=False)]
        sub = sub[(sub.geometry.x >= xmin) & (sub.geometry.x <= xmax) &
                  (sub.geometry.y >= ymin) & (sub.geometry.y <= ymax)]
        if not len(sub):
            continue
        row = sub.iloc[0]
        ax.annotate(row["name"], (row.geometry.x, row.geometry.y),
                    xytext=(5, 5), textcoords="offset points",
                    family="Outfit", size=size, color=INK, zorder=14,
                    path_effects=[pe.withStroke(linewidth=2.4, foreground=WHITE)])


def strip_map_labels(*axes):
    for ax in axes:
        ax.set_xlabel("")
        ax.set_ylabel("")


def locator_inset(fig, data, rects, bounds, position=(0.40, 0.055, 0.20, 0.14)):
    ax = fig.add_axes(position)
    data["sal"].plot(ax=ax, facecolor=PAPER, edgecolor=INK, linewidth=0.6)
    for name, (xmin, ymin, xmax, ymax) in rects.items():
        ax.add_patch(Rectangle((xmin, ymin), xmax - xmin, ymax - ymin,
                               fill=False, edgecolor=HYPOTHETICAL, linewidth=1.2))
        ax.text(xmin + 0.04 * (xmax - xmin), ymax - 0.12 * (ymax - ymin), name,
                family="Outfit", size=7.2, weight="bold", color=HYPOTHETICAL)
    ax.set_xlim(bounds[0], bounds[2])
    ax.set_ylim(bounds[1], bounds[3])
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_color(LINE)
    ax.set_title("Study area and panel locations", family="Outfit",
                 size=7.4, color=MUTED, pad=3)


def map_extent_for(gdf, pad=0) -> tuple:
    b = gdf.total_bounds
    return (b[0] - pad, b[1] - pad, b[2] + pad, b[3] + pad)


# ---------------------------------------------------------------------------
# Figure 1: study area
# ---------------------------------------------------------------------------

def fig01_study_area(data, mobile=False):
    sal = data["sal"]
    retail = data["retail"]
    bounds = map_extent_for(sal, 350)
    if mobile:
        fig = plt.figure(figsize=(8.2, 10.8))
        ax = fig.add_axes([0.06, 0.28, 0.88, 0.56])
    else:
        fig = plt.figure(figsize=(12.4, 8.9))
        ax = fig.add_axes([0.045, 0.10, 0.60, 0.76])

    for era, color in (("established", "#E3EAF4"), ("contemporary", "#F4E4DE")):
        sal[sal.era == era].plot(ax=ax, facecolor=color, edgecolor="none", alpha=0.9, zorder=0)
    plot_base(ax, data, bounds)

    study_poly = sal.geometry.union_all()
    retail = retail[retail.within(study_poly)]
    supermarket = retail[(retail.use_class == "supermarket")]
    distributed = retail[(retail.use_class == "standalone_convenience") & retail.is_distributed]
    petrol = retail[retail.use_class == "petrol_convenience"]
    ax.scatter(supermarket.geometry.x, supermarket.geometry.y, marker="o", s=34,
               facecolor=INK, edgecolor=WHITE, linewidth=0.9, zorder=11)
    ax.scatter(distributed.geometry.x, distributed.geometry.y, marker="s", s=27,
               facecolor=CONTEMPORARY, edgecolor=WHITE, linewidth=0.9, zorder=11)
    ax.scatter(petrol.geometry.x, petrol.geometry.y, marker="D", s=22,
               facecolor=ACCENT_GREY, edgecolor=WHITE, linewidth=0.8, zorder=10)

    label_suburbs(ax, sal, data["label_points"], offsets={
        "MELTON WEST": (-500, 700), "MELTON": (900, 600),
        "MELTON SOUTH": (-750, -700), "BROOKFIELD": (-600, 400),
        "COBBLEBANK": (250, -500), "WEIR VIEWS": (-500, -450),
        "STRATHTULLOH": (0, -600), "THORNHILL PARK": (500, 350),
    }, size=8.6 if mobile else 7.8)

    scale_bar(ax, 5000, x=0.065, y=0.065)
    north_arrow(ax, x=0.93, y=0.88)

    legend_handles = [
        Patch(facecolor="#E3EAF4", edgecolor="none", label="Established suburb"),
        Patch(facecolor="#F4E4DE", edgecolor="none", label="Contemporary suburb"),
        Line2D([0], [0], marker="o", color="none", markerfacecolor=INK,
               markeredgecolor=WHITE, markersize=8, label="Supermarket"),
        Line2D([0], [0], marker="s", color="none", markerfacecolor=CONTEMPORARY,
               markeredgecolor=WHITE, markersize=7.5, label="Distributed convenience shop"),
        Line2D([0], [0], marker="D", color="none", markerfacecolor=ACCENT_GREY,
               markeredgecolor=WHITE, markersize=6.5, label="Petrol-associated convenience"),
        Line2D([0], [0], color="#B3A5C3", linewidth=2.2, label="Major road"),
        Line2D([0], [0], color="#4B3B5E", linewidth=1.2, linestyle=(0, (5, 3)),
               label="Railway"),
        Line2D([0], [0], marker="s", color="none", markerfacecolor=WHITE,
               markeredgecolor=INK, markersize=7, label="Station"),
    ]
    if mobile:
        fig.legend(handles=legend_handles, loc="lower center",
                   bbox_to_anchor=(0.5, 0.15), fontsize=9.2, ncol=2,
                   handlelength=1.4, labelspacing=0.75, borderpad=0.3,
                   title="Map key", title_fontsize=10.0)
    else:
        ax.legend(handles=legend_handles, loc="center left",
                  bbox_to_anchor=(1.02, 0.55), fontsize=8.2, ncol=1,
                  handlelength=1.4, labelspacing=0.8, borderpad=0.3,
                  title="Map key", title_fontsize=9.0)

    strip_map_labels(ax)
    title_block(
        fig, "F-114 · Neighbourhood commerce · Figure 1",
        "Eight suburbs, two development eras",
        "Study area in the City of Melton, showing suburb boundaries, major roads, "
        "railway stations and mapped grocery retailers. Distributed convenience shops "
        "are standalone shops outside mapped commercial land.",
        y=0.975, title_size=24,
    )
    attribution(fig, SOURCE_LINE, y=0.016)
    source_note(fig, "Research — not adopted Fusion policy", y=0.044)
    return fig


# ---------------------------------------------------------------------------
# Figure 2: matched neighbourhoods
# ---------------------------------------------------------------------------

def fig02_missing_corner_store(data, mobile=False):
    sal = data["sal"]
    retail = data["retail"]
    # Matched 2.8 km panels, same scale, same symbols. Panel centres are
    # documented in visualisations.md.
    centres = {
        "A": (144.5725, -37.7035),  # Melton South established fabric
        "B": (144.5960, -37.7220),  # Strathtulloh contemporary fabric
    }
    half = 1400
    panels = {}
    for key, (lon, lat) in centres.items():
        p = gpd.GeoSeries([Point(lon, lat)], crs=4326).to_crs(CRS).iloc[0]
        panels[key] = (p.x - half, p.y - half, p.x + half, p.y + half)

    fig = plt.figure(figsize=(8.2, 12.4) if mobile else (12.4, 7.4))
    if mobile:
        axes = {
            "A": fig.add_axes([0.14, 0.50, 0.72, 0.28]),
            "B": fig.add_axes([0.14, 0.15, 0.72, 0.28]),
        }
    else:
        axes = {
            "A": fig.add_axes([0.04, 0.20, 0.44, 0.60]),
            "B": fig.add_axes([0.52, 0.20, 0.44, 0.60]),
        }

    panel_suburb = {"A": "MELTON SOUTH", "B": "STRATHTULLOH"}
    for key, ax in axes.items():
        ext = panels[key]
        suburb_key = panel_suburb[key]
        poly = sal[sal.suburb == suburb_key].geometry.union_all()
        panel_retail = retail[retail.within(poly)]
        plot_base(ax, data, ext, show_boundaries=False, show_stations=False)
        # A light suburb fill makes the residential fabric readable.
        sal[sal.suburb == suburb_key].plot(ax=ax, facecolor=PAPER, edgecolor="none",
                                           alpha=0.55, zorder=0)
        sal[sal.suburb == suburb_key].boundary.plot(ax=ax, color=INK, linewidth=1.0,
                                                     alpha=0.7, zorder=5)
        plot_retail(ax, panel_retail, classes=("supermarket", "standalone_convenience",
                                               "petrol_convenience"), size=30)
        label_shops(ax, panel_retail, ["Coles", "Hume Milk Bar", "Friendly Grocer"], size=6.6)
        p = data["label_points"].get(suburb_key) or poly.representative_point()
        ax.annotate(suburb_key.title(), (p.x, p.y - 850), ha="center", va="center",
                    family="Outfit", size=8.2, weight="bold", color=INK, zorder=12,
                    path_effects=[pe.withStroke(linewidth=2.6, foreground=WHITE)])
        scale_bar(ax, 500, x=0.06, y=0.065)
        north_arrow(ax, x=0.93, y=0.88)
        title = ("A · Established: Melton South" if key == "A"
                 else "B · Contemporary: Strathtulloh")
        ax.set_title(title, loc="left", family="Outfit", size=11,
                     weight="bold", color=INK, pad=7)

    axes["A"].text(
        0.02, 0.72, "Grid streets, a supermarket and\nseveral small shops inside the fabric",
        transform=axes["A"].transAxes, family="Outfit", size=8.4 if not mobile else 9.2,
        color=INK, va="top", ha="left",
        bbox=dict(boxstyle="round,pad=0.35", facecolor=WHITE, edgecolor=LINE, alpha=0.95),
    )
    axes["B"].text(
        0.02, 0.72, "A supermarket at the edge; no distributed\nconvenience shop in this panel",
        transform=axes["B"].transAxes, family="Outfit", size=8.4 if not mobile else 9.2,
        color=INK, va="top", ha="left",
        bbox=dict(boxstyle="round,pad=0.35", facecolor=WHITE, edgecolor=LINE, alpha=0.95),
    )
    axes["A"].text(0.97, 0.06, "Melton South", transform=axes["A"].transAxes,
                   ha="right", va="bottom", family="Outfit", size=8.2,
                   weight="bold", color=INK, zorder=12,
                   bbox=dict(boxstyle="round,pad=0.2", facecolor=WHITE,
                             edgecolor="none", alpha=0.85))

    # Shared legend below the panels.
    handles = [
        Line2D([0], [0], marker="o", color="none", markerfacecolor=INK,
               markeredgecolor=WHITE, markersize=8, label="Supermarket"),
        Line2D([0], [0], marker="s", color="none", markerfacecolor=CONTEMPORARY,
               markeredgecolor=WHITE, markersize=7.5, label="Standalone convenience shop"),
        Line2D([0], [0], marker="D", color="none", markerfacecolor=ACCENT_GREY,
               markeredgecolor=WHITE, markersize=6.5, label="Petrol-associated convenience"),
        Line2D([0], [0], color="#B3A5C3", linewidth=2.0, label="Major road"),
        Line2D([0], [0], color="#4B3B5E", linewidth=1.2, linestyle=(0, (5, 3)),
               label="Railway"),
    ]
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.055),
               ncol=2 if mobile else 5, fontsize=9.0 if mobile else 8,
               frameon=False, handlelength=1.3, columnspacing=1.4)

    strip_map_labels(*axes.values())
    title_block(
        fig, "F-114 · Neighbourhood commerce · Figure 2",
        "The missing corner store",
        "Two 2.8 km panels at the same scale. Panel A retains a fine-grained shop layer; "
        "panel B has a supermarket at the edge but no distributed convenience shop.",
        y=0.975, title_size=21 if mobile else 24,
    )
    attribution(fig, SOURCE_LINE, y=0.008)
    source_note(fig, "Panel locations are illustrative; Figures 1 and 3 show the full study area.",
                y=0.035)
    return fig


# ---------------------------------------------------------------------------
# Figure 3: existing access
# ---------------------------------------------------------------------------

def fig03_existing_access(data, grid, mobile=False):
    sal = data["sal"]
    retail = data["retail"]
    bounds = map_extent_for(sal, 300)
    if mobile:
        fig = plt.figure(figsize=(8.2, 11.2))
        ax = fig.add_axes([0.06, 0.28, 0.88, 0.55])
    else:
        fig = plt.figure(figsize=(11.6, 9.2))
        ax = fig.add_axes([0.04, 0.13, 0.66, 0.73])

    plot_grid(ax, grid, "band")
    suppressed = grid[grid.band == "suppressed"]
    if len(suppressed):
        suppressed.plot(ax=ax, facecolor=SUPPRESSED_COLOR, edgecolor="#E4DDEC",
                        linewidth=0.25, zorder=3.5)
    plot_base(ax, data, bounds, show_boundaries=True, show_stations=False)
    plot_retail(ax, retail, classes=("supermarket", "standalone_convenience"), size=16, alpha=0.9)
    label_suburbs(ax, sal, data["label_points"], offsets={
        "MELTON WEST": (-700, 800), "MELTON": (850, 500),
        "MELTON SOUTH": (-700, -300), "BROOKFIELD": (-550, 400),
        "COBBLEBANK": (250, -450), "WEIR VIEWS": (-500, -400),
        "STRATHTULLOH": (0, -550), "THORNHILL PARK": (550, 300),
    }, size=8.4 if mobile else 7.4)
    scale_bar(ax, 5000, x=0.06, y=0.065)
    north_arrow(ax, x=0.94, y=0.89)

    leg1 = legend_bands(ax, loc="upper left", ncol=1, fontsize=7.6)
    retail_handles = [
        Line2D([0], [0], marker="o", color="none", markerfacecolor=INK,
               markeredgecolor=WHITE, markersize=7.5, label="Supermarket"),
        Line2D([0], [0], marker="s", color="none", markerfacecolor=CONTEMPORARY,
               markeredgecolor=WHITE, markersize=7, label="Standalone convenience shop"),
        Patch(facecolor=SUPPRESSED_COLOR, edgecolor="#B9AED0", hatch="..",
              label="Fewer than 3 addresses (no data)"),
    ]
    if mobile:
        band_handles = list(leg1.legend_handles)
        leg1.remove()
        fig.legend(handles=band_handles, loc="lower left",
                   bbox_to_anchor=(0.06, 0.115), fontsize=9.0, ncol=1,
                   title="Walk to nearest grocery", title_fontsize=9.6)
        fig.legend(handles=retail_handles, loc="lower right",
                   bbox_to_anchor=(0.94, 0.115), fontsize=9.0, ncol=1,
                   title="Retailer", title_fontsize=9.6)
    else:
        leg1.set_bbox_to_anchor((1.01, 0.98), transform=ax.transAxes)
        ax.add_artist(leg1)
        leg2 = ax.legend(handles=retail_handles, loc="upper left", fontsize=7.2,
                         bbox_to_anchor=(1.01, 0.55), handlelength=1.1,
                         borderpad=0.2, labelspacing=0.5)
        ax.add_artist(leg2)

    fig.text(
        0.06, 0.045,
        "Residential cells: 200 m grid. Cells with fewer than 3 addresses are pale and "
        "carry no data. Mixed cells take the majority band.",
        family="Outfit", size=8.2 if mobile else 7.2, color=MUTED, ha="left", va="bottom",
        wrap=True,
    )

    strip_map_labels(ax)
    title_block(
        fig, "F-114 · Neighbourhood commerce · Figure 3",
        "Walking access to a supermarket or convenience shop",
        "Population-weighted network distance from each residential address to the nearest "
        "core grocery retailer. Distance is measured along the pedestrian network, not as a circle.",
        y=0.975, title_size=24,
    )
    attribution(fig, SOURCE_LINE, y=0.012)
    if not mobile:
        source_note(fig, "Research — not adopted Fusion policy", y=0.038)
    return fig


def fig03b_access_suburbs(data, grid):
    sal = data["sal"]
    retail = data["retail"]
    fig, axes = plt.subplots(2, 4, figsize=(13.5, 9.6))
    fig.subplots_adjust(left=0.035, right=0.985, top=0.82, bottom=0.09,
                        wspace=0.08, hspace=0.16)
    # A common 5.5 km window keeps the scale identical across panels.
    half = 2750
    order = ["MELTON", "MELTON SOUTH", "MELTON WEST", "BROOKFIELD",
             "COBBLEBANK", "WEIR VIEWS", "STRATHTULLOH", "THORNHILL PARK"]
    for ax, suburb in zip(axes.flat, order):
        sub = sal[sal.suburb == suburb]
        p = data["label_points"].get(suburb) or sub.geometry.union_all().centroid
        ext = (p.x - half, p.y - half, p.x + half, p.y + half)
        plot_grid(ax, grid[grid.suburb == suburb] if "suburb" in grid else grid,
                  "band", linewidth=0.2)
        sup = grid[(grid.suburb == suburb) & (grid.band == "suppressed")]
        if len(sup):
            sup.plot(ax=ax, facecolor=SUPPRESSED_COLOR, edgecolor="#E4DDEC",
                     linewidth=0.2, zorder=3.5)
        plot_base(ax, data, ext, show_boundaries=True, show_stations=False)
        plot_retail(ax, retail, classes=("supermarket", "standalone_convenience"),
                    size=13, alpha=0.85)
        ax.set_title(suburb.title(), loc="left", family="Outfit", size=9.5,
                     weight="bold", color=INK, pad=4)
        ax.set_xlim(ext[0], ext[2]); ax.set_ylim(ext[1], ext[3])
        ax.text(0.02, 0.04, ERA[suburb].title(), transform=ax.transAxes,
                family="Outfit", size=6.8, color=MUTED, zorder=8,
                bbox=dict(boxstyle="round,pad=0.18", facecolor=WHITE,
                          edgecolor="none", alpha=0.9))
        scale_bar(ax, 1000, x=0.7, y=0.055, height_m=50, label="1 km")
    handles = [Patch(facecolor=BAND_COLORS[b], edgecolor=BAND_EDGES[b],
                     label=BAND_LABELS[b]) for b in
               ["within_400m", "400_800m", "800_1600m", "beyond_1600m"]]
    handles.append(Patch(facecolor=BAND_COLORS["unresolved_network"],
                         edgecolor=BAND_EDGES["unresolved_network"], hatch="////",
                         label=BAND_LABELS["unresolved_network"]))
    handles.append(Patch(facecolor=SUPPRESSED_COLOR, edgecolor="#B9AED0", hatch="..",
                         label="Fewer than 3 addresses (no data)"))
    fig.legend(handles=handles, loc="lower center", ncol=6, fontsize=7.6,
               bbox_to_anchor=(0.5, 0.035), frameon=False)
    strip_map_labels(*axes.flat)
    fig.text(0.035, 0.93, "SUPPLEMENTARY · F-114 · FIGURE 3B", family="Outfit",
             size=8, weight="bold", color=BLUE)
    fig.text(0.035, 0.885, "Access by suburb, common scale", family="Newsreader",
             size=21, weight="bold", color=INK)
    fig.text(0.035, 0.85, "All panels use the same 5.5 km window and 200 m residential grid. "
             "Cells with fewer than 3 addresses or 5 residents are suppressed.",
             family="Outfit", size=8.6, color=MUTED)
    attribution(fig, SOURCE_LINE, y=0.006, size=6.2)
    return fig


# ---------------------------------------------------------------------------
# Figure 4: intervention
# ---------------------------------------------------------------------------

def fig04_intervention(data, hyp_grid, mobile=False):
    sal = data["sal"]
    retail = data["retail"]
    h = json.load(open(os.path.join(OUT, "hypothetical_summary.json")))
    best = h["best_candidate"]
    cx, cy = best["x"], best["y"]
    half = 1700
    ext = (cx - half, cy - half, cx + half, cy + half)

    if mobile:
        fig = plt.figure(figsize=(8.2, 14.2))
        axes = {
            "A": fig.add_axes([0.19, 0.53, 0.62, 0.31]),
            "B": fig.add_axes([0.19, 0.19, 0.62, 0.31]),
        }
    else:
        fig = plt.figure(figsize=(12.4, 8.0))
        axes = {
            "A": fig.add_axes([0.04, 0.17, 0.44, 0.64]),
            "B": fig.add_axes([0.52, 0.17, 0.44, 0.64]),
        }
    for key, ax in axes.items():
        if key == "A":
            colors = {
                "existing_800": INTERVENTION_UNCHANGED,
                "outside_800": INTERVENTION_OUTSIDE,
                "newly_800": WHITE,
                "unresolved_network": BAND_COLORS["unresolved_network"],
                "suppressed": SUPPRESSED_COLOR,
            }
            plot_grid(ax, hyp_grid, "intervention_class", colors=colors,
                      edgecolors={k: "#B9AED0" for k in colors},
                      linewidth=0.3)
        else:
            colors = {
                "existing_800": INTERVENTION_UNCHANGED,
                "newly_800": NEW_ACCESS,
                "outside_800": INTERVENTION_OUTSIDE,
                "unresolved_network": BAND_COLORS["unresolved_network"],
                "suppressed": SUPPRESSED_COLOR,
            }
            plot_grid(ax, hyp_grid, "intervention_class", colors=colors,
                      edgecolors={**{k: "#B9AED0" for k in colors},
                                  "newly_800": NEW_ACCESS},
                      linewidth=0.3)
        plot_base(ax, data, ext, show_boundaries=False, show_stations=False)
        sal.plot(ax=ax, facecolor="none", edgecolor=INK, linewidth=0.7,
                 alpha=0.45, zorder=5)
        plot_retail(ax, retail, classes=("supermarket", "standalone_convenience"), size=28)
        if key == "B":
            ax.scatter([cx], [cy], marker="o", s=470, facecolor=WHITE,
                       edgecolor="none", zorder=14.5)
            ax.scatter([cx], [cy], marker="*", s=320, facecolor=HYPOTHETICAL,
                       edgecolor=WHITE, linewidth=1.0, zorder=15)
            ax.annotate("Indicative network position\n(not a development parcel)",
                        (cx, cy), xytext=(12, 16), textcoords="offset points",
                        family="Outfit", size=7.4, weight="bold", color=HYPOTHETICAL,
                        zorder=16,
                        bbox=dict(boxstyle="round,pad=0.35", facecolor=WHITE,
                                  edgecolor=HYPOTHETICAL, alpha=0.95))
        scale_bar(ax, 500, x=0.06, y=0.06)
        north_arrow(ax, x=0.93, y=0.88)
        ax.set_title("A · Existing access" if key == "A" else "B · With one additional shop",
                     loc="left", family="Outfit", size=11 if not mobile else 12,
                     weight="bold", color=INK, pad=7)

    axes["A"].text(
        0.02, 0.93,
        f"{format_pct(best['baseline_share_800m'])} within 800 m\n"
        f"{format_pct(1 - best['baseline_share_800m'])} not within 800 m",
        transform=axes["A"].transAxes, family="Outfit", size=8.2 if not mobile else 9.4,
        color=INK, va="top", ha="left",
        bbox=dict(boxstyle="round,pad=0.35", facecolor=WHITE, edgecolor=LINE, alpha=0.95),
    )
    axes["B"].text(
        0.02, 0.93,
        f"{format_pct(best['after_share_800m'])} within 800 m\n"
        f"+{best['additional_pct_800m']:.1f} pp\n"
        f"{fmt_int(best['additional_residents_800m'])} more residents",
        transform=axes["B"].transAxes, family="Outfit", size=8.2 if not mobile else 8.8,
        color=INK, va="top", ha="left",
        bbox=dict(boxstyle="round,pad=0.35", facecolor=WHITE, edgecolor=LINE, alpha=0.95),
    )

    # Shared legend below.
    handles = [
        Patch(facecolor=INTERVENTION_UNCHANGED, edgecolor="#B9AED0",
              label="Within 800 m before and after"),
        Patch(facecolor=NEW_ACCESS, edgecolor=NEW_ACCESS,
              label="Newly within 800 m"),
        Patch(facecolor=INTERVENTION_OUTSIDE, edgecolor="#B9AED0",
              label="Still beyond 800 m"),
        Patch(facecolor=BAND_COLORS["unresolved_network"],
              edgecolor=BAND_EDGES["unresolved_network"], hatch="////",
              label="Unresolved network"),
        Patch(facecolor=SUPPRESSED_COLOR, edgecolor="#B9AED0", hatch="..",
              label="Fewer than 3 addresses (no data)"),
        Line2D([0], [0], marker="o", color="none", markerfacecolor=INK,
               markeredgecolor=WHITE, markersize=8, label="Supermarket"),
        Line2D([0], [0], marker="s", color="none", markerfacecolor=CONTEMPORARY,
               markeredgecolor=WHITE, markersize=7.5, label="Standalone convenience shop"),
        Line2D([0], [0], marker="*", color="none", markerfacecolor=HYPOTHETICAL,
               markeredgecolor=WHITE, markersize=13, label="Hypothetical shop"),
    ]
    fig.legend(handles=handles, loc="lower center",
               bbox_to_anchor=(0.5, 0.035 if mobile else 0.075),
               ncol=2 if mobile else 4, fontsize=9.0 if mobile else 7.8,
               frameon=False, handlelength=1.2, columnspacing=1.2,
               labelspacing=0.6)

    strip_map_labels(*axes.values())
    title_block(
        fig, "F-114 · Neighbourhood commerce · Figure 4",
        "One additional shop in Strathtulloh",
        f"A modelled store at the public road node with the largest 800 m gain among the "
        f"tested candidates. {fmt_int(best['additional_residents_800m'])} additional residents "
        f"gain access; the location is indicative, not a proposed site.",
        y=0.975, title_size=21 if mobile else 24,
    )
    attribution(fig, SOURCE_LINE, y=0.008)
    source_note(fig, "No landowner consent, planning approval or commercial viability is implied.",
                y=0.155 if mobile else 0.035)
    return fig


def fig04b_intervention_400m(data, hyp_grid):
    sal = data["sal"]
    retail = data["retail"]
    h = json.load(open(os.path.join(OUT, "hypothetical_summary.json")))["best_candidate"]
    cx, cy = h["x"], h["y"]
    half = 1700
    ext = (cx - half, cy - half, cx + half, cy + half)

    # Build a 400 m variant directly from the address-level table.
    hyp = data["hyp"].copy()
    rows = []
    for (cxg, cyg), grp in hyp.groupby([np.floor(hyp.geometry.x / 200).astype(int),
                                        np.floor(hyp.geometry.y / 200).astype(int)]):
        pop = grp.wB.sum()
        if len(grp) < 3 or pop < 5:
            continue
        newly = grp.loc[(grp.d_before > 400) & (grp.d_after <= 400), "wB"].sum() / pop
        after = grp.loc[grp.d_after <= 400, "wB"].sum() / pop
        cls = ("newly_400" if newly >= 0.5 else
               "existing_400" if after >= 0.5 else "outside_400")
        rows.append({"cx": cxg, "cy": cyg, "population": pop, "intervention_400": cls,
                     "geometry": box(cxg * 200, cyg * 200, (cxg + 1) * 200, (cyg + 1) * 200)})
    grid400 = gpd.GeoDataFrame(rows, geometry="geometry", crs=CRS)

    fig = plt.figure(figsize=(12.4, 8.0))
    axes = {"A": fig.add_axes([0.04, 0.17, 0.44, 0.64]),
            "B": fig.add_axes([0.52, 0.17, 0.44, 0.64])}
    for key, ax in axes.items():
        colors = {"existing_400": INTERVENTION_UNCHANGED,
                  "newly_400": NEW_ACCESS if key == "B" else WHITE,
                  "outside_400": INTERVENTION_OUTSIDE}
        plot_grid(ax, grid400, "intervention_400", colors=colors,
                  edgecolors={k: "#B9AED0" for k in colors},
                  linewidth=0.3, hatch_unresolved=False)
        plot_base(ax, data, ext, show_boundaries=False, show_stations=False)
        sal[sal.suburb == "STRATHTULLOH"].boundary.plot(
            ax=ax, color=INK, linewidth=0.9, alpha=0.6, zorder=5)
        plot_retail(ax, retail, classes=("supermarket", "standalone_convenience"), size=28)
        if key == "B":
            ax.scatter([cx], [cy], marker="o", s=470, facecolor=WHITE,
                       edgecolor="none", zorder=14.5)
            ax.scatter([cx], [cy], marker="*", s=320, facecolor=HYPOTHETICAL,
                       edgecolor=WHITE, linewidth=1.0, zorder=15)
            ax.annotate("Indicative network position\n(not a development parcel)",
                        (cx, cy), xytext=(12, 16), textcoords="offset points",
                        family="Outfit", size=7.0, weight="bold", color=HYPOTHETICAL,
                        zorder=16,
                        bbox=dict(boxstyle="round,pad=0.35", facecolor=WHITE,
                                  edgecolor=HYPOTHETICAL, alpha=0.95))
        scale_bar(ax, 500, x=0.06, y=0.06)
        north_arrow(ax, x=0.93, y=0.88)
        ax.set_title("A · Existing 400 m access" if key == "A" else "B · With one additional shop",
                     loc="left", family="Outfit", size=11, weight="bold", color=INK, pad=7)

    axes["A"].text(0.02, 0.93, f"{format_pct(h['baseline_share_400m'])} within 400 m",
                   transform=axes["A"].transAxes, family="Outfit", size=8.2,
                   va="top", ha="left",
                   bbox=dict(boxstyle="round,pad=0.35", facecolor=WHITE, edgecolor=LINE))
    axes["B"].text(0.02, 0.93,
                   f"{format_pct(h['after_share_400m'])} within 400 m\n"
                   f"+{fmt_int(h['additional_residents_400m'])} residents",
                   transform=axes["B"].transAxes, family="Outfit", size=8.2,
                   va="top", ha="left",
                   bbox=dict(boxstyle="round,pad=0.35", facecolor=WHITE, edgecolor=LINE))

    handles = [
        Patch(facecolor=INTERVENTION_UNCHANGED, edgecolor="#B9AED0",
              label="Within 400 m before and after"),
        Patch(facecolor=NEW_ACCESS, edgecolor=NEW_ACCESS, label="Newly within 400 m"),
        Patch(facecolor=INTERVENTION_OUTSIDE, edgecolor="#B9AED0",
              label="Beyond 400 m"),
        Line2D([0], [0], marker="o", color="none", markerfacecolor=INK,
               markeredgecolor=WHITE, markersize=8, label="Supermarket"),
        Line2D([0], [0], marker="s", color="none", markerfacecolor=CONTEMPORARY,
               markeredgecolor=WHITE, markersize=7.5, label="Standalone convenience shop"),
        Line2D([0], [0], marker="*", color="none", markerfacecolor=HYPOTHETICAL,
               markeredgecolor=WHITE, markersize=13, label="Hypothetical shop"),
    ]
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.045),
               ncol=3, fontsize=7.8, frameon=False)
    strip_map_labels(*axes.values())
    title_block(fig, "F-114 · SUPPLEMENTARY · FIGURE 4B",
                "The same shop at the 400 m threshold",
                "A shorter walking distance shows a smaller modelled gain. "
                "The 800 m comparison is the primary figure.",
                y=0.975, title_size=23)
    attribution(fig, SOURCE_LINE, y=0.008)
    source_note(fig, "No landowner consent, planning approval or commercial viability is implied.",
                y=0.035)
    return fig


# ---------------------------------------------------------------------------
# Statistical figures
# ---------------------------------------------------------------------------

def weighted(access, era, metric, threshold):
    g = access[access.era == era]
    return float((g[f"B_{metric}_share_{threshold}m"] * g.popB).sum() / g.popB.sum())


def fig05_retail_format(access):
    rows = []
    for metric, label in [
        ("supermarket", "Supermarkets"),
        ("standalone_convenience", "Standalone convenience shops"),
        ("distributed_grocery", "Distributed convenience shops"),
        ("grocery_core", "Core grocery retailers"),
    ]:
        rows.append({"metric": label,
                     "established": weighted(access, "established", metric, 800),
                     "contemporary": weighted(access, "contemporary", metric, 800)})
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(DATA, "chart_retail_format.csv"), index=False)

    fig, ax = plt.subplots(figsize=(9.6, 5.6))
    y = np.arange(len(df))
    h = 0.34
    bars1 = ax.barh(y + h / 2, df.established, height=h, color=ESTABLISHED,
                    label="Established", zorder=3)
    bars2 = ax.barh(y - h / 2, df.contemporary, height=h, color=CONTEMPORARY,
                    label="Contemporary", zorder=3)
    for bars in (bars1, bars2):
        for bar in bars:
            v = bar.get_width()
            ax.text(v + 0.012, bar.get_y() + bar.get_height() / 2,
                    format_pct(v), va="center", ha="left", family="Outfit",
                    size=9, color=INK, zorder=4)
    ax.set_yticks(y, df.metric)
    ax.invert_yaxis()
    ax.set_xlim(0, 0.50)
    ax.xaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
    ax.set_xlabel("Share of residents within 800 m of a retailer of that format")
    ax.grid(axis="x", color=LINE, linewidth=0.7, zorder=0)
    ax.set_axisbelow(True)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    ax.legend(loc="upper right", fontsize=9, ncol=1)
    fig.subplots_adjust(top=0.80, left=0.28, right=0.97, bottom=0.15)
    fig.text(0.012, 0.955, "The small-shop layer differs sharply by development era",
             family="Newsreader", size=17, weight="bold", color=INK, ha="left")
    fig.text(0.012, 0.882, "Population-weighted, primary model B. Distributed shops exclude "
             "standalone convenience stores inside mapped commercial land.",
             family="Outfit", size=8.5, color=MUTED, ha="left")
    fig.text(0.012, 0.012, SOURCE_LINE, family="Outfit", size=6.2, color=MUTED)
    return fig


def fig06_access_by_distance(access):
    rows = []
    for metric, label in [("grocery_core", "Core grocery"),
                          ("distributed_grocery", "Distributed convenience")]:
        for era in ("established", "contemporary"):
            for t in (200, 400, 800, 1000, 1600):
                rows.append({"metric": label, "era": era, "distance_m": t,
                             "share": weighted(access, era, metric, t)})
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(DATA, "chart_access_by_distance.csv"), index=False)

    fig, axes = plt.subplots(1, 2, figsize=(11.4, 5.4), sharey=True)
    for ax, metric in zip(axes, ["Core grocery", "Distributed convenience"]):
        sub = df[df.metric == metric]
        for era, color, label in [("established", ESTABLISHED, "Established"),
                                  ("contemporary", CONTEMPORARY, "Contemporary")]:
            s = sub[sub.era == era].sort_values("distance_m")
            ax.plot(s.distance_m, s.share, marker="o", markersize=5, linewidth=2.2,
                    color=color, label=label, zorder=3)
            last = s.iloc[-1]
            ax.annotate(f"{format_pct(last.share)}", (last.distance_m, last.share),
                        xytext=(5, 0), textcoords="offset points", va="center",
                        family="Outfit", size=8.5, color=color, weight="bold")
        ax.set_xscale("log")
        ax.set_xticks([200, 400, 800, 1000, 1600])
        ax.set_xticklabels(["200", "400", "800", "1,000", "1,600"])
        from matplotlib.ticker import NullLocator, NullFormatter
        ax.xaxis.set_minor_locator(NullLocator())
        ax.xaxis.set_minor_formatter(NullFormatter())
        ax.set_xlabel("Walking distance (metres, log scale)")
        ax.set_ylim(0, 0.95)
        ax.yaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
        ax.grid(color=LINE, linewidth=0.7, zorder=0)
        ax.set_axisbelow(True)
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)
        ax.set_title(metric, family="Outfit", size=11, weight="bold", loc="left")
    axes[0].set_ylabel("Residents within distance")
    axes[0].legend(loc="upper left", fontsize=9)
    fig.suptitle("Access rises with distance, but the format gap persists",
                 family="Newsreader", size=18, weight="bold", x=0.02, ha="left", y=0.99)
    fig.text(0.02, 0.925, "Cumulative population-weighted access. The x-axis is logarithmic, so the five "
             "thresholds are not equally spaced. The contemporary line sits below the established "
             "line for distributed shops at every threshold.",
             family="Outfit", size=8.8, color=MUTED)
    fig.tight_layout(rect=(0, 0.03, 1, 0.90))
    fig.text(0.012, 0.012, SOURCE_LINE, family="Outfit", size=6.2, color=MUTED)
    return fig


def fig07_suburb_comparison(access):
    df = access[["suburb", "era", "popB", "B_grocery_core_share_800m",
                 "B_distributed_grocery_share_800m"]].copy()
    df = df.rename(columns={"B_grocery_core_share_800m": "core_800",
                            "B_distributed_grocery_share_800m": "distributed_800"})
    df["suburb_label"] = df.suburb.str.title()
    order = ["MELTON", "MELTON SOUTH", "MELTON WEST", "BROOKFIELD",
             "COBBLEBANK", "WEIR VIEWS", "STRATHTULLOH", "THORNHILL PARK"]
    df["order"] = df.suburb.map({k: i for i, k in enumerate(order)})
    df = df.sort_values("order").reset_index(drop=True)
    df.to_csv(os.path.join(DATA, "chart_suburb_comparison.csv"), index=False)

    fig, ax = plt.subplots(figsize=(10.2, 6.0))
    y = np.arange(len(df))
    for i, row in df.iterrows():
        color = ESTABLISHED if row.era == "established" else CONTEMPORARY
        ax.plot([row.distributed_800, row.core_800], [y[i], y[i]],
                color=LINE, linewidth=1.8, zorder=2)
        ax.scatter(row.core_800, y[i], s=65, facecolor=WHITE, edgecolor=color,
                   linewidth=2.0, zorder=3)
        ax.scatter(row.distributed_800, y[i], s=65, facecolor=color,
                   edgecolor=WHITE, linewidth=1.2, zorder=4)
        if abs(row.core_800 - row.distributed_800) < 0.001:
            ax.annotate(f"{format_pct(row.core_800)} (both)", (row.core_800, y[i]),
                        xytext=(8, 0), textcoords="offset points", va="center",
                        ha="left", family="Outfit", size=8.4, color=color, zorder=6)
        else:
            ax.annotate(format_pct(row.core_800), (row.core_800, y[i]),
                        xytext=(8, 0), textcoords="offset points", va="center",
                        ha="left", family="Outfit", size=8.0, color=color, zorder=6)
            if row.distributed_800 < 0.02:
                ax.annotate(format_pct(row.distributed_800), (row.distributed_800, y[i]),
                            xytext=(8, -9), textcoords="offset points", va="top",
                            ha="left", family="Outfit", size=7.6, color=MUTED, zorder=6)
            else:
                ax.annotate(format_pct(row.distributed_800), (row.distributed_800, y[i]),
                            xytext=(-8, 0), textcoords="offset points", va="center",
                            ha="right", family="Outfit", size=7.6, color=MUTED, zorder=6)
    ax.set_yticks(y, df.suburb_label)
    ax.invert_yaxis()
    ax.set_xlim(0, 0.85)
    ax.xaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
    ax.set_xlabel("Share of residents within 800 m of the relevant shop type")
    ax.grid(axis="x", color=LINE, linewidth=0.7, zorder=0)
    ax.set_axisbelow(True)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    handles = [
        Line2D([0], [0], marker="o", color="none", markerfacecolor=WHITE,
               markeredgecolor=MUTED, markersize=8, label="Core grocery (hollow)"),
        Line2D([0], [0], marker="o", color="none", markerfacecolor=MUTED,
               markeredgecolor=WHITE, markersize=8, label="Distributed convenience (filled)"),
        Patch(facecolor=ESTABLISHED, label="Established cohort"),
        Patch(facecolor=CONTEMPORARY, label="Contemporary cohort"),
    ]
    ax.legend(handles=handles, loc="lower right", fontsize=8.2, ncol=1)
    fig.subplots_adjust(top=0.82, left=0.18, right=0.97, bottom=0.14)
    fig.text(0.012, 0.955, "Every contemporary suburb has low distributed-shop access",
             family="Newsreader", size=17, weight="bold", color=INK, ha="left")
    fig.text(0.012, 0.882, "Primary model B. Core grocery includes supermarkets and standalone "
             "convenience shops; distributed shops exclude commercial land.",
             family="Outfit", size=8.3, color=MUTED, ha="left")
    fig.text(0.012, 0.012, SOURCE_LINE, family="Outfit", size=6.2, color=MUTED)
    return fig


def fig08_population_sensitivity(access):
    methods = list("ABCDE")
    rows = []
    for _, r in access.iterrows():
        for m in methods:
            rows.append({"suburb": r.suburb, "era": r.era, "method": m,
                         "share_800": r[f"{m}_grocery_core_share_800m"],
                         "pop": r[f"pop{m}"]})
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(DATA, "chart_population_sensitivity.csv"), index=False)

    fig, axes = plt.subplots(1, 3, figsize=(12.2, 5.2), sharey=True)
    panels = [("STRATHTULLOH", "Strathtulloh"), ("THORNHILL PARK", "Thornhill Park")]
    for ax, (suburb, label) in zip(axes[:2], panels):
        s = df[df.suburb == suburb]
        ax.plot(methods, s.set_index("method").loc[methods, "share_800"],
                color=CONTEMPORARY, marker="o", linewidth=2.2, markersize=6)
        for m in methods:
            v = float(s[s.method == m].share_800.iloc[0])
            ax.annotate(f"{v * 100:.1f}", (m, v), xytext=(0, 8),
                        textcoords="offset points", ha="center",
                        family="Outfit", size=8, color=CONTEMPORARY)
        ax.set_title(label, family="Outfit", size=11, weight="bold", loc="left")
        ax.set_ylim(0, 0.50)
        ax.yaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
        ax.grid(color=LINE, linewidth=0.7)
        ax.set_axisbelow(True)
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)
        ax.set_xlabel("Population model")
    # Cohort aggregate panel.
    agg = []
    for m in methods:
        for era in ("established", "contemporary"):
            g = df[(df.era == era) & (df.method == m)]
            agg.append({"era": era, "method": m,
                        "share": float((g.share_800 * g["pop"]).sum() / g["pop"].sum())})
    agg = pd.DataFrame(agg)
    for era, color, label in [("established", ESTABLISHED, "Established"),
                              ("contemporary", CONTEMPORARY, "Contemporary")]:
        s = agg[agg.era == era].set_index("method").loc[methods]
        axes[2].plot(methods, s.share, color=color, marker="o", linewidth=2.2,
                     markersize=6, label=label)
    axes[2].set_title("Cohort aggregate", family="Outfit", size=11, weight="bold", loc="left")
    axes[2].set_ylim(0, 0.50)
    axes[2].yaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
    axes[2].grid(color=LINE, linewidth=0.7)
    axes[2].set_axisbelow(True)
    for spine in ("top", "right"):
        axes[2].spines[spine].set_visible(False)
    axes[2].set_xlabel("Population model")
    axes[2].legend(fontsize=8, loc="upper left")
    axes[0].set_ylabel("Core grocery access within 800 m")
    fig.suptitle("Population allocation moves the level, not the cohort gap",
                 family="Newsreader", size=18, weight="bold", x=0.02, ha="left", y=0.99)
    fig.text(0.02, 0.925, "A: 2021 Census × SA2 growth; B: 2025 ERP by address points "
             "(primary); C: 50/50 blend; D/E: dwelling share with post-2021 addresses "
             "weighted 0.5/1.5. These are allocation scenarios, not confidence intervals.",
             family="Outfit", size=8.2, color=MUTED)
    fig.tight_layout(rect=(0, 0.03, 1, 0.89))
    fig.text(0.012, 0.012, SOURCE_LINE, family="Outfit", size=6.2, color=MUTED)
    return fig


def fig09_intervention_impact():
    h = json.load(open(os.path.join(OUT, "hypothetical_summary.json")))["best_candidate"]
    total_pop_800 = h["additional_residents_800m"] / max(h["additional_pct_800m"] / 100, 1e-9)
    total_pop_400 = h["additional_residents_400m"] / max(h["additional_pct_400m"] / 100, 1e-9)
    df = pd.DataFrame([
        {"threshold": "800 m", "stage": "Before", "share": h["baseline_share_800m"],
         "residents": h["baseline_share_800m"] * total_pop_800},
        {"threshold": "800 m", "stage": "After", "share": h["after_share_800m"],
         "residents": h["after_share_800m"] * total_pop_800},
        {"threshold": "400 m", "stage": "Before", "share": h["baseline_share_400m"],
         "residents": h["baseline_share_400m"] * total_pop_400},
        {"threshold": "400 m", "stage": "After", "share": h["after_share_400m"],
         "residents": h["after_share_400m"] * total_pop_400},
    ])
    df.to_csv(os.path.join(DATA, "chart_intervention_impact.csv"), index=False)

    fig, axes = plt.subplots(1, 2, figsize=(10.4, 5.2), sharey=True)
    for ax, threshold in zip(axes, ["800 m", "400 m"]):
        s = df[df.threshold == threshold]
        x = np.arange(2)
        vals = s.share.values
        bars = ax.bar(x, vals, width=0.55, color=[BAND_COLORS["800_1600m"], NEW_ACCESS],
                      edgecolor=WHITE, linewidth=1.0, zorder=3)
        for bar, v in zip(bars, vals):
            ax.text(bar.get_x() + bar.get_width() / 2, v + 0.012,
                    format_pct(v), ha="center", va="bottom",
                    family="Outfit", size=11, weight="bold", color=INK)
        ax.set_xticks(x, ["Before", "After"])
        ax.set_ylim(0, 0.50)
        ax.yaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
        ax.set_title(f"Within {threshold}", family="Outfit", size=11, weight="bold",
                     loc="left")
        ax.grid(axis="y", color=LINE, linewidth=0.7, zorder=0)
        ax.set_axisbelow(True)
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)
        additional = s.share.iloc[1] - s.share.iloc[0]
        residents = h["additional_residents_800m"] if threshold == "800 m" else h["additional_residents_400m"]
        ax.text(0.5, 0.91, f"+{additional * 100:.1f} pp\n{fmt_int(residents)} residents",
                transform=ax.transAxes, ha="center", va="top",
                family="Outfit", size=9, color=NEW_ACCESS, weight="bold")
    axes[0].set_ylabel("Share of residents with access (%)")
    fig.suptitle("One shop could raise modelled 800 m access for about one in three residents",
                 family="Newsreader", size=18, weight="bold", x=0.02, ha="left", y=0.99)
    fig.text(0.02, 0.925, "Modelled change for the best-performing of the 12 tested candidates in "
             "southern Strathtulloh. The store is an indicative network position, not a proposal.",
             family="Outfit", size=8.6, color=MUTED)
    fig.tight_layout(rect=(0, 0.03, 1, 0.90))
    fig.text(0.012, 0.012, SOURCE_LINE, family="Outfit", size=6.2, color=MUTED)
    return fig


# ---------------------------------------------------------------------------
# Export
# ---------------------------------------------------------------------------

def export_map_layers(data, grid, hyp_grid):
    sal = data["sal"]
    sal[["suburb", "era", "SAL_NAME21", "geometry"]].to_file(
        os.path.join(DATA, "study_area.geojson"), driver="GeoJSON")
    retail = data["retail"]
    grocery = retail[retail.use_class.isin(
        ["supermarket", "standalone_convenience", "petrol_convenience", "specialist_grocery"]
    )].copy()
    grocery["in_study"] = grocery.suburb.notna() & (grocery.suburb != "")
    grocery[["record_id", "name", "use_class", "suburb", "era", "in_study",
             "is_distributed", "sources", "geometry"]].to_file(
        os.path.join(DATA, "grocery_retailers.geojson"), driver="GeoJSON")
    grid.to_file(os.path.join(DATA, "access_grid_200m.geojson"), driver="GeoJSON")
    hyp_grid.to_file(os.path.join(DATA, "intervention_grid_200m.geojson"), driver="GeoJSON")
    data["major"][["highway1", "name", "geometry"]].to_file(
        os.path.join(DATA, "major_roads.geojson"), driver="GeoJSON")
    data["rail"][["name", "geometry"]].to_file(
        os.path.join(DATA, "railways.geojson"), driver="GeoJSON")
    data["stations"][["name", "source", "geometry"]].to_file(
        os.path.join(DATA, "stations.geojson"), driver="GeoJSON")


def export_figure(fig, stem: str, formats=("png", "pdf", "svg"), dpi=300,
                  mobile_fig=None):
    written = save_figure(fig, os.path.join(PUB, stem), formats=formats, dpi=dpi)
    # Web render at 1600 px wide.
    path = os.path.join(WEB, f"{stem}.png")
    fig.savefig(path, dpi=max(120, 1600 / fig.get_size_inches()[0]),
                bbox_inches="tight", pad_inches=0.08,
                facecolor=fig.get_facecolor())
    img = Image.open(path).convert("RGB")
    img.save(path.replace(".png", ".webp"), "WEBP", quality=88, method=6)
    written.extend([path, path.replace(".png", ".webp")])

    # Mobile render. Use a dedicated stacked layout where one exists.
    mfig = mobile_fig or fig
    mpath = os.path.join(MOB, f"{stem}.png")
    mfig.savefig(mpath, dpi=max(120, 760 / mfig.get_size_inches()[0]),
                 bbox_inches="tight", pad_inches=0.08,
                 facecolor=mfig.get_facecolor())
    mimg = Image.open(mpath).convert("RGB")
    mimg.save(mpath.replace(".png", ".webp"), "WEBP", quality=88, method=6)
    written.extend([mpath, mpath.replace(".png", ".webp")])
    return written


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    set_style()
    data = load_data()
    grid = aggregate_grid(data["addresses"])
    # Attach suburb labels to grid cells by spatial join for the small multiples.
    grid = gpd.sjoin(grid, data["sal"][["suburb", "geometry"]], how="left",
                     predicate="intersects").drop(columns="index_right")
    grid = grid[~grid.index.duplicated(keep="first")]
    hyp_grid = aggregate_grid(data["hyp"], before_after=True)

    export_map_layers(data, grid, hyp_grid)

    figures = {
        "fig01_study_area": fig01_study_area(data),
        "fig02_missing_corner_store": fig02_missing_corner_store(data),
        "fig03_existing_access": fig03_existing_access(data, grid),
        "fig03b_access_by_suburb": fig03b_access_suburbs(data, grid),
        "fig04_strathtulloh_intervention": fig04_intervention(data, hyp_grid),
        "fig04b_strathtulloh_400m": fig04b_intervention_400m(data, hyp_grid),
        "fig05_retail_format_comparison": fig05_retail_format(data["access"]),
        "fig06_access_by_distance": fig06_access_by_distance(data["access"]),
        "fig07_suburb_comparison": fig07_suburb_comparison(data["access"]),
        "fig08_population_sensitivity": fig08_population_sensitivity(data["access"]),
        "fig09_intervention_impact": fig09_intervention_impact(),
    }
    mobile = {
        "fig01_study_area": fig01_study_area(data, mobile=True),
        "fig02_missing_corner_store": fig02_missing_corner_store(data, mobile=True),
        "fig03_existing_access": fig03_existing_access(data, grid, mobile=True),
        "fig04_strathtulloh_intervention": fig04_intervention(data, hyp_grid, mobile=True),
    }

    outputs = []
    for stem, fig in figures.items():
        written = export_figure(fig, stem, mobile_fig=mobile.get(stem))
        plt.close(fig)
        outputs.extend(written)
    for fig in mobile.values():
        if fig not in figures.values():
            plt.close(fig)

    manifest = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "study": "F-114 The missing corner store",
        "crs": CRS,
        "projection": "GDA2020 / MGA zone 55 (EPSG:32755), metres",
        "inputs": [
            "outputs/amenity_inventory_corrected.csv",
            "outputs/address_access.csv",
            "outputs/hypothetical_address_access.csv",
            "outputs/hypothetical_summary.json",
            "outputs/access_by_suburb.csv",
            "data/raw/sal/SAL_2021_AUST_GDA2020.shp",
            "data/raw/walk_graph_all.graphml",
            "data/raw/vicmap_rail.geojson",
            "data/raw/vicmap_stations.geojson",
        ],
        "assumptions": [
            "Population model B is primary.",
            "Core grocery = supermarket + standalone convenience shop.",
            "Distributed convenience = standalone convenience shop outside mapped commercial land.",
            "Walking distance is network shortest path plus address and amenity snap offsets.",
            "Grid cells are 200 m; cells with fewer than 3 addresses or 5 residents are suppressed.",
            "Mixed grid cells take the band containing the largest share of residents.",
            "The hypothetical shop is a public road node with a 30 m entrance offset; it is not a parcel.",
        ],
        "outputs": [
            {"path": os.path.relpath(p, ROOT), "sha256": sha256(p),
             "bytes": os.path.getsize(p)} for p in outputs
        ],
        "licences": {
            "OpenStreetMap": "ODbL 1.0, © OpenStreetMap contributors",
            "ABS": "CC BY 4.0, © Commonwealth of Australia",
            "Vicmap": "CC BY 4.0, © State of Victoria",
            "Overture Maps Places": "CDLA Permissive 2.0",
        },
    }
    with open(os.path.join(VIS, "manifest.json"), "w") as fh:
        json.dump(manifest, fh, indent=2)
    print(json.dumps({"figures": len(figures), "files": len(outputs)}, indent=2))


if __name__ == "__main__":
    main()
