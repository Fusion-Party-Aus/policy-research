# Visual QA report

Generated 2026-11-28T04:28:52.919893+00:00 · F-114 · `scripts/qa_visualisations.py`

> Research — not adopted Fusion policy.

## 1. File and render checks

| Figure | Publication PNG | Web width | Mobile width | Vector masters |
| --- | ---: | ---: | ---: | --- |
| fig01_study_area | 3404×2620 | 1458 | 941 | PDF + SVG |
| fig02_missing_corner_store | 3370×2206 | 1444 | 1003 | PDF + SVG |
| fig03_existing_access | 3166×2717 | 1450 | 997 | PDF + SVG |
| fig03b_access_by_suburb | 3907×2754 | 1558 | 752 | PDF + SVG |
| fig04_strathtulloh_intervention | 3381×2380 | 1449 | 1017 | PDF + SVG |
| fig04b_strathtulloh_400m | 3381×2380 | 1449 | 1002 | PDF + SVG |
| fig05_retail_format_comparison | 2828×1694 | 1564 | 760 | PDF + SVG |
| fig06_access_by_distance | 3385×1651 | 1663 | 1375 | PDF + SVG |
| fig07_suburb_comparison | 2991×1816 | 1557 | 1191 | PDF + SVG |
| fig08_population_sensitivity | 3631×1592 | 1582 | 1447 | PDF + SVG |
| fig09_intervention_impact | 3097×1592 | 1582 | 752 | PDF + SVG |

All expected PNG and vector files are present.

## 2. Numerical reconciliation

The chart data reproduce the population-weighted values in `access_by_suburb.csv` to machine precision. The intervention values match `hypothetical_summary.json`.

| Format | Established | Contemporary | Max chart delta |
| --- | ---: | ---: | ---: |
| Supermarkets | 17.54% | 18.75% | 0.00e+00 |
| Convenience shops | 26.11% | 0.02% | 0.00e+00 |
| Core grocery retailers | 37.94% | 18.75% | 0.00e+00 |

| Intervention check | Value |
| --- | ---: |
| 800 m before | 7.52% |
| 800 m after | 40.66% |
| 800 m additional residents | 2,892 |
| 400 m before | 0.68% |
| 400 m after | 8.17% |
| 400 m additional residents | 654 |

## 3. Scale and projection

- CRS: WGS 84 / UTM zone 55S (EPSG:32755), metres.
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
- The public-facing format chart omits the zoning-derived convenience subset.
- The contemporary 0.02% is described as three addresses via a cross-boundary shop, not as a stable estimate.
- The hypothetical star is labelled an indicative network position, not a development parcel.
- No figure claims planning approval, landowner consent or commercial viability.
- The 800 m threshold is presented alongside 400 m and 1,600 m, and is not described as a universal standard.

## 6. Known limitations a reviewer should not mistake for errors

- Sparse cells have fewer than three addresses or five modelled residents and are shown with stipple.
- Cells summarise the most common distance band or the intervention class. See the address-level table for calculation inputs.
- OSM and Overture are not ground truth; trading status is not field-verified.
- The applied commercial zone in UGZ precincts is not separately mapped; the archived distributed indicator can misrepresent physical format there.
- The intervention candidate is one of 12 tested; it is not a parcel search or a feasibility study.

## 7. Visual inspection record

Every figure was rendered at publication, web (1600 px) and mobile (760 px) widths. Figures 1–5 and 9 have dedicated phone layouts, including supplementary maps 3b and 4b. See the separate visual audit for the inspection record and remaining limitations:

1. Figure 1 legend and station labels at 390 px viewport width.
2. Figure 2 panel titles and annotation boxes at 390 px.
3. Figure 3 legend separation from the map at 390 px.
4. Figure 4 panel order, star label and new-access colour at 390 px.
5. Figure 5 label collisions at 320 px if the chart is placed in a narrow column.

## 8. Manifest

The manifest records 77 outputs with SHA-256 checksums, generated at 2026-11-28T04:26:18.735968+00:00.

## 9. Result

**Pass with review notes.** No missing files or numerical mismatches were found.
