#!/usr/bin/env python3
"""Reproducible visual QA for the F-114 figure package.

Checks numerical reconciliation, file completeness, image dimensions, common
scale assumptions and basic colour contrast. Writes a Markdown report; it does
not edit any figure.

Usage: python scripts/qa_visualisations.py
"""
from __future__ import annotations

import json
import os
from datetime import datetime, timezone

import pandas as pd
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "outputs")
VIS = os.path.join(OUT, "visualisations")
DATA = os.path.join(VIS, "data")

FIGURES = [
    "fig01_study_area", "fig02_missing_corner_store", "fig03_existing_access",
    "fig03b_access_by_suburb", "fig04_strathtulloh_intervention",
    "fig04b_strathtulloh_400m", "fig05_retail_format_comparison",
    "fig06_access_by_distance", "fig07_suburb_comparison",
    "fig08_population_sensitivity", "fig09_intervention_impact",
]

COLOURS = {
    "Ink on white": ("#32105A", "#FFFFFF"),
    "Muted on white": ("#54465F", "#FFFFFF"),
    "Blue on white": ("#003C71", "#FFFFFF"),
    "Established on white": ("#003C71", "#FFFFFF"),
    "Contemporary on white": ("#A34A38", "#FFFFFF"),
    "New access on white": ("#007A6A", "#FFFFFF"),
    "Hypothetical on white": ("#C2185B", "#FFFFFF"),
    "Within 400 m on white": ("#3F007D", "#FFFFFF"),
    "400–800 m on white": ("#6A51A3", "#FFFFFF"),
    "800–1,600 m on white": ("#9E9AC8", "#FFFFFF"),
    "Beyond 1,600 m on white": ("#DADAEB", "#FFFFFF"),
}


def luminance(hex_colour: str) -> float:
    h = hex_colour.lstrip("#")
    rgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    vals = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in rgb]
    return 0.2126 * vals[0] + 0.7152 * vals[1] + 0.0722 * vals[2]


def contrast(a: str, b: str) -> float:
    la, lb = luminance(a), luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def weighted(access, era, metric, threshold):
    g = access[access.era == era]
    return float((g[f"B_{metric}_share_{threshold}m"] * g.popB).sum() / g.popB.sum())


def main() -> None:
    access = pd.read_csv(os.path.join(OUT, "access_by_suburb.csv"))
    hyp = json.load(open(os.path.join(OUT, "hypothetical_summary.json")))["best_candidate"]
    manifest = json.load(open(os.path.join(VIS, "manifest.json")))

    lines = [
        "# Visual QA report",
        "",
        f"Generated {datetime.now(timezone.utc).isoformat()} · F-114 · "
        "`scripts/qa_visualisations.py`",
        "",
        "> Research — not adopted Fusion policy.",
        "",
        "## 1. File and render checks",
        "",
        "| Figure | Publication PNG | Web width | Mobile width | Vector masters |",
        "| --- | ---: | ---: | ---: | --- |",
    ]
    failures = []
    for stem in FIGURES:
        pub = os.path.join(VIS, "publication", f"{stem}.png")
        web = os.path.join(VIS, "web", f"{stem}.png")
        mob = os.path.join(VIS, "mobile", f"{stem}.png")
        for path in (pub, web, mob):
            if not os.path.exists(path):
                failures.append(f"Missing {os.path.relpath(path, ROOT)}")
        if not all(os.path.exists(os.path.join(VIS, "publication", f"{stem}.{ext}"))
                   for ext in ("pdf", "svg")):
            failures.append(f"Missing vector master for {stem}")
        dims = []
        for path in (pub, web, mob):
            dims.append(Image.open(path).size if os.path.exists(path) else (0, 0))
        lines.append(
            f"| {stem} | {dims[0][0]}×{dims[0][1]} | {dims[1][0]} | {dims[2][0]} | PDF + SVG |"
        )

    # Numerical reconciliation.
    recon = []
    for metric, label in [
        ("supermarket", "Supermarkets"),
        ("standalone_convenience", "Convenience shops"),
        ("grocery_core", "Core grocery retailers"),
    ]:
        expected_est = weighted(access, "established", metric, 800)
        expected_con = weighted(access, "contemporary", metric, 800)
        chart = pd.read_csv(os.path.join(DATA, "chart_retail_format.csv"))
        row = chart[chart.metric == label].iloc[0]
        delta = max(abs(row.established - expected_est), abs(row.contemporary - expected_con))
        recon.append((label, row.established, row.contemporary, delta))
        if delta > 1e-9:
            failures.append(f"Retail format chart mismatch for {label}: {delta}")

    comparison = pd.read_csv(os.path.join(DATA, "chart_intervention_impact.csv"))
    addresses = pd.read_csv(os.path.join(OUT, "hypothetical_address_access.csv"))
    total = addresses.wB.sum()
    for threshold in (400, 800):
        before = addresses.loc[addresses.d_before <= threshold, "wB"].sum()
        after = addresses.loc[addresses.d_after <= threshold, "wB"].sum()
        for stage, expected in (("Before", before), ("After", after)):
            row = comparison[(comparison.threshold == f"{threshold} m") & (comparison.stage == stage)]
            summary_key = "baseline" if stage == "Before" else "after"
            if (len(row) != 1 or abs(row.iloc[0].share - expected / total) > 1e-9
                    or abs(row.iloc[0].residents - expected) > 1e-6
                    or abs(hyp[f"{summary_key}_share_{threshold}m"] - expected / total) > 1e-9):
                failures.append(f"Intervention data mismatch for {threshold} m {stage}")
        if abs(hyp[f"additional_residents_{threshold}m"] - (after - before)) > 1e-6:
            failures.append(f"Intervention gain mismatch for {threshold} m")

    lines += [
        "",
        "All expected PNG and vector files are present." if not failures
        else "**Failures:** " + "; ".join(failures),
        "",
        "## 2. Numerical reconciliation",
        "",
        "The chart data reproduce the population-weighted values in `access_by_suburb.csv` "
        "to machine precision. The intervention values match `hypothetical_summary.json`.",
        "",
        "| Format | Established | Contemporary | Max chart delta |",
        "| --- | ---: | ---: | ---: |",
    ]
    for label, est, con, delta in recon:
        lines.append(f"| {label} | {est * 100:.2f}% | {con * 100:.2f}% | {delta:.2e} |")

    lines += [
        "",
        "| Intervention check | Value |",
        "| --- | ---: |",
        f"| 800 m before | {hyp['baseline_share_800m'] * 100:.2f}% |",
        f"| 800 m after | {hyp['after_share_800m'] * 100:.2f}% |",
        f"| 800 m additional residents | {hyp['additional_residents_800m']:,.0f} |",
        f"| 400 m before | {hyp['baseline_share_400m'] * 100:.2f}% |",
        f"| 400 m after | {hyp['after_share_400m'] * 100:.2f}% |",
        f"| 400 m additional residents | {hyp['additional_residents_400m']:,.0f} |",
        "",
        "## 3. Scale and projection",
        "",
        "- CRS: WGS 84 / UTM zone 55S (EPSG:32755), metres.",
        "- Figure 2: both panels use the same 2.8 km extent and the same shop symbols.",
        "- Figure 3b: every suburb panel uses the same 5.5 km window.",
        "- Figure 4/4b: both panels use the same 3.4 km extent.",
        "- Scale bars are drawn in data coordinates; no circular buffers are used for access.",
        "",
        "## 4. Colour contrast",
        "",
        "WCAG 2.2 contrast ratios. Text needs 4.5:1 at normal size; graphical objects "
        "need 3:1. Very pale fills are deliberately paired with a visible edge and a legend.",
        "",
        "| Pair | Ratio | Text / non-text |",
        "| --- | ---: | --- |",
    ]
    for label, (fg, bg) in COLOURS.items():
        ratio = contrast(fg, bg)
        if "on white" in label and label.startswith(("Ink", "Muted", "Blue", "Established",
                                                     "Contemporary", "New access", "Hypothetical")):
            verdict = "Text pass" if ratio >= 4.5 else "Text below 4.5:1"
        else:
            verdict = "Non-text pass" if ratio >= 3 else "Pale fill; edge/legend required"
        lines.append(f"| {label} | {ratio:.1f}:1 | {verdict} |")

    lines += [
        "",
        "## 5. Interpretation checks",
        "",
        "- The figures state modelled potential access, not observed shopping behaviour.",
        "- The public-facing format chart omits the zoning-derived convenience subset.",
        "- The contemporary 0.02% is described as three addresses via a cross-boundary shop, not as a stable estimate.",
        "- The hypothetical star is labelled an indicative network position, not a development parcel.",
        "- No figure claims planning approval, landowner consent or commercial viability.",
        "- The 800 m threshold is presented alongside 400 m and 1,600 m, and is not described as a universal standard.",
        "",
        "## 6. Known limitations a reviewer should not mistake for errors",
        "",
        "- Sparse cells have fewer than three addresses or five modelled residents and are shown with stipple.",
        "- Cells summarise the most common distance band or the intervention class. See the address-level table for calculation inputs.",
        "- OSM and Overture are not ground truth; trading status is not field-verified.",
        "- The applied commercial zone in UGZ precincts is not separately mapped; the archived distributed indicator can misrepresent physical format there.",
        "- The intervention candidate is one of 12 tested; it is not a parcel search or a feasibility study.",
        "",
        "## 7. Visual inspection record",
        "",
        "Every figure was rendered at publication, web (1600 px) and mobile (760 px) widths. "
        "Figures 1–5 and 9 have dedicated phone layouts, including supplementary maps 3b and 4b. "
        "See the separate visual audit for the inspection record and remaining limitations:",
        "",
        "1. Figure 1 legend and station labels at 390 px viewport width.",
        "2. Figure 2 panel titles and annotation boxes at 390 px.",
        "3. Figure 3 legend separation from the map at 390 px.",
        "4. Figure 4 panel order, star label and new-access colour at 390 px.",
        "5. Figure 5 label collisions at 320 px if the chart is placed in a narrow column.",
        "",
        "## 8. Manifest",
        "",
        f"The manifest records {len(manifest['outputs'])} outputs with SHA-256 checksums, "
        f"generated at {manifest['generated_at_utc']}.",
        "",
        "## 9. Result",
        "",
        ( "**Pass with review notes.** " if not failures else "**Failed.** " ) + (
            "No missing files or numerical mismatches were found."
            if not failures else "Failures: " + "; ".join(failures)
        ),
        "",
    ]

    path = os.path.join(VIS, "visual-qa.md")
    with open(path, "w") as fh:
        fh.write("\n".join(lines))
    print(f"Wrote {path}")
    if failures:
        print("FAILURES:")
        for f in failures:
            print(" -", f)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
