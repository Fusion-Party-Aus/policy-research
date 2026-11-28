# Visual QA report

Generated 2026-11-28T02:55:53.100992+00:00 · F-114 · `scripts/qa_visualisations.py`

> Research — not adopted Fusion policy.

## 1. File and render checks

| Figure | Publication PNG | Web width | Mobile width | Vector masters |
| --- | ---: | ---: | ---: | --- |
| fig01_study_area | 3404×2620 | 1458 | 1084 | PDF + SVG |
| fig02_missing_corner_store | 3370×2206 | 1444 | 1084 | PDF + SVG |
| fig03_existing_access | 3166×2717 | 1450 | 1084 | PDF + SVG |
| fig03b_access_by_suburb | 3907×2754 | 1558 | 1558 | PDF + SVG |
| fig04_strathtulloh_intervention | 3381×2380 | 1449 | 1084 | PDF + SVG |
| fig04b_strathtulloh_400m | 3381×2380 | 1449 | 1347 | PDF + SVG |
| fig05_retail_format_comparison | 2857×1703 | 1580 | 1137 | PDF + SVG |
| fig06_access_by_distance | 3370×1651 | 1573 | 1347 | PDF + SVG |
| fig07_suburb_comparison | 2991×1816 | 1557 | 1191 | PDF + SVG |
| fig08_population_sensitivity | 3631×1592 | 1582 | 1447 | PDF + SVG |
| fig09_intervention_impact | 3097×1592 | 1582 | 1234 | PDF + SVG |

All expected PNG and vector files are present.

## 2. Numerical reconciliation

The chart data reproduce the population-weighted values in `access_by_suburb.csv` to machine precision. The intervention values match `hypothetical_summary.json`.

| Format | Established | Contemporary | Max chart delta |
| --- | ---: | ---: | ---: |
| Supermarkets | 17.56% | 23.09% | 0.00e+00 |
| Standalone convenience shops | 26.11% | 0.02% | 0.00e+00 |
| Distributed convenience shops | 18.88% | 0.02% | 0.00e+00 |
| Core grocery retailers | 37.95% | 23.09% | 0.00e+00 |

| Intervention check | Value |
| --- | ---: |
| 800 m before | 7.93% |
| 800 m after | 41.00% |
| 800 m additional residents | 2,885 |
| 400 m before | 0.68% |
| 400 m after | 7.99% |
| 400 m additional residents | 638 |

## 3. Scale and projection

- CRS: GDA2020 / MGA zone 55 (EPSG:32755), metres.
- Figure 2: both panels use the same 2.8 km extent and the same shop symbols.
- Figure 3b: every suburb panel uses the same 5.5 km window.
- Figure 4/4b: both panels use the same 3.4 km extent.
- Scale bars are drawn in data coordinates; no circular buffers are used for access.

## 4. Colour contrast

WCAG 2.2 contrast ratios. Text needs 4.5:1 at normal size; graphical objects need 3:1. Very pale fills are deliberately paired with a visible edge and a legend.

| Pair | Ratio | Text / non-text |
| --- | ---: | --- |
| Ink on white | 15.5:1 | Text pass |
| Muted on white | 8.7:1 | Text pass |
| Blue on white | 11.1:1 | Text pass |
| Established on white | 11.1:1 | Text pass |
| Contemporary on white | 5.8:1 | Text pass |
| New access on white | 5.3:1 | Text pass |
| Hypothetical on white | 5.9:1 | Text pass |
| Within 400 m on white | 13.9:1 | Non-text pass |
| 400–800 m on white | 6.3:1 | Non-text pass |
| 800–1,600 m on white | 2.7:1 | Pale fill; edge/legend required |
| Beyond 1,600 m on white | 1.4:1 | Pale fill; edge/legend required |

## 5. Interpretation checks

- The figures state modelled potential access, not observed shopping behaviour.
- The 18.9% established figure is labelled **distributed grocery**, not all standalone convenience.
- The contemporary 0.02% is described as three addresses via a cross-boundary shop, not as a stable estimate.
- The hypothetical star is labelled an indicative network position, not a development parcel.
- No figure claims planning approval, landowner consent or commercial viability.
- The 800 m threshold is presented alongside 400 m and 1,600 m, and is not described as a universal standard.

## 6. Known limitations a reviewer should not mistake for errors

- Pale cells with fewer than three addresses are shown without data; they are not zero-access cells.
- Cells are majority-class summaries; the underlying address-level table is the precise source.
- OSM and Overture are not ground truth; trading status is not field-verified.
- The applied commercial zone in UGZ precincts is not separately mapped; the distributed class is conservative there.
- The intervention candidate is one of 12 tested; it is not a parcel search or a feasibility study.

## 7. Visual inspection record

Every figure was rendered at publication, web (1600 px) and mobile (760 px) widths. Figures 1–4 use dedicated stacked mobile layouts; the charts use the web layout at mobile width. The reviewer should re-check the following before publication:

1. Figure 1 legend and station labels at 390 px viewport width.
2. Figure 2 panel titles and annotation boxes at 390 px.
3. Figure 3 legend separation from the map at 390 px.
4. Figure 4 panel order, star label and new-access colour at 390 px.
5. Figure 5 label collisions at 320 px if the chart is placed in a narrow column.

## 8. Manifest

The manifest records 77 outputs with SHA-256 checksums, generated at 2026-11-28T02:55:51.382758+00:00.

## 9. Result

**Pass with review notes.** No missing files or numerical mismatches were found.
