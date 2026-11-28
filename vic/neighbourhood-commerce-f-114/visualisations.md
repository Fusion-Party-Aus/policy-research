# Visualisation guide and publication package

> **Research — not adopted Fusion policy.** Figures are derived from the corrected F-114 outputs. The figures do not establish causation, commercial viability or planning approval.

This package turns the F-114 accessibility results into publication-quality maps, charts and geographic layers for Fusion Victoria's Research & Data and News & Analysis pages. Every figure is generated from the study's own data by `scripts/build_visualisations.py`. No basemap tiles, stock map backgrounds, generated imagery or decorative illustrations are used.

## 1. What is in the package

```text
outputs/visualisations/
  publication/   PNG at 300 dpi, PDF and SVG vector masters
  web/           PNG and WebP at up to 1600 px wide
  mobile/        PNG and WebP at mobile width; Figures 1–4 use dedicated stacked layouts, other figures use the web layout
  data/          GeoJSON layers and chart source CSV files
  manifest.json  Inputs, assumptions, outputs, checksums and licences
```

The principal public-facing figure is **Figure 4**. The supporting statistical figures are intended for the research publication and the methodology record, not for every article.

## 2. Design system

The palette and typefaces follow the deployed Fusion Victoria theme (`data-theme="vic"`):

| Token | Value | Use |
| --- | --- | --- |
| Ink | `#32105A` | Primary text, suburb boundaries, supermarkets |
| Blue | `#003C71` | Kicker, established cohort, links |
| Paper | `#F8F5FB` | Suburb fill, map background |
| Muted | `#54465F` | Secondary text |
| Line | `#DED6E7` | Rules, gridlines, boundaries |
| Accent grey | `#A8A8AD` | Petrol-associated convenience, unresolved network |
| Terracotta | `#A34A38` | Contemporary cohort, convenience shops |
| Teal | `#007A6A` | Newly accessible areas in the intervention figure |

Typography is **Newsreader** for titles and **Outfit** for labels, captions and body text, matching the site's display and sans faces. Both are open-source fonts under the SIL Open Font License; the font files and licences are in `assets/fonts/`. Text sizes are set for an approximately 1600 px web render and an approximately 760 px mobile render; the mobile layouts use larger relative type and stacked panels.

The walking-distance ramp is a single-hue purple sequence, so it remains ordered in greyscale and for the common forms of colour blindness. The intervention figures use a separate categorical encoding rather than that ramp: slate for areas already within the threshold, teal for newly accessible areas, pale grey-lavender for areas still outside, and a hatch for unresolved network access. This prevents a reader from carrying the Figure 3 band meanings across to Figure 4. The established/contemporary contrast uses blue and terracotta, not red and green. Retail types are distinguished by shape as well as colour: circle for supermarket, square for convenience, diamond for petrol-associated convenience, star for the hypothetical shop.

## 3. Figure inventory

| Figure | File stem | Purpose | Primary placement |
| --- | --- | --- | --- |
| 1 | `fig01_study_area` | Study area, cohorts, roads, rail, stations and grocery retailers | Research publication, opening |
| 2 | `fig02_missing_corner_store` | Matched established/contemporary neighbourhood panels | Analysis article |
| 3 | `fig03_existing_access` | Existing walking access across all eight suburbs | Research publication |
| 3b | `fig03b_access_by_suburb` | Supplementary small multiples, common scale | Research methodology record |
| 4 | `fig04_strathtulloh_intervention` | Existing access vs one additional shop, 800 m | Research publication and case study |
| 4b | `fig04b_strathtulloh_400m` | The same intervention at 400 m | Case study, supplementary |
| 5 | `fig05_retail_format_comparison` | Retail format access by cohort | Research publication |
| 6 | `fig06_access_by_distance` | Cumulative access at five thresholds | Research methodology |
| 7 | `fig07_suburb_comparison` | All eight suburbs, core and distributed access | Analysis article |
| 8 | `fig08_population_sensitivity` | Population models A–E | Research methodology |
| 9 | `fig09_intervention_impact` | Before/after percentage and residents | Case study |

## 4. Captions and alternative text

The publication-ready captions and alt text are in `publication/figure-blocks.json`. They are written for inline use under the site's figure component. The short versions below are for index pages or social cards.

**Figure 1.** The study area: four established and four contemporary suburbs in the City of Melton. Distributed convenience shops are standalone shops outside mapped commercial land.

**Figure 2.** Two 2.8 km panels at the same scale. Melton South retains a fine-grained shop layer inside the residential grid; Strathtulloh has a supermarket at the edge but no distributed convenience shop in the panel.

**Figure 3.** Modelled walking access to a supermarket or convenience shop, measured along the pedestrian network. The unresolved class marks addresses with insufficient network information.

**Figure 4.** One additional shop at the best-performing public road node in southern Strathtulloh. Modelled 800 m access rises from 7.9% to 41.1%, about 2,892 additional residents. The location is indicative, not a proposed parcel.

**Figure 5.** Population-weighted access within 800 m by retail format. The contemporary cohort has more supermarket access but effectively no distributed convenience layer.

**Figure 6.** Cumulative access by walking distance. The contemporary line sits below the established line for distributed shops at every threshold.

**Figure 7.** All eight suburbs on a common scale. Core grocery access varies widely within both cohorts; the distributed-shop layer does not.

**Figure 8.** Population allocation moves the level, not the cohort gap. These are scenarios, not confidence intervals.

**Figure 9.** The modelled change from one additional shop: 7.9% to 41.1% within 800 m (about 2,892 residents), and 0.7% to 8.2% within 400 m (about 654 residents). The estimate assumes the store is trading and open.

## 5. Cartographic method

- **Projection and scale.** All maps use GDA2020 / MGA zone 55 (EPSG:32755) in metres. Panels that are compared use identical extents: Figure 2 uses 2.8 km squares; Figure 4 uses 3.4 km squares; Figure 3b uses a 5.5 km window for every suburb. The scale bar is drawn in data coordinates.
- **Suburb boundaries.** ABS ASGS 2021 Suburbs and Localities (CC BY 4.0).
- **Residential fabric.** OpenStreetMap pedestrian and street network (ODbL 1.0). Residential, tertiary, service, living-street and unclassified edges are drawn as thin lines; primary, secondary and trunk roads are drawn more strongly. No basemap tiles are used.
- **Rail and stations.** Vicmap `tr_rail` and `vmlite_tr_rail_station` (CC BY 4.0), with the Cobblebank station point from OpenStreetMap (node 5219137783) because it is absent from the current Vicmap extract. Rockbank station lies inside the ABS Thornhill Park suburb polygon; that is the ABS boundary, not a plotting error.
- **Grocery retailers.** Corrected union inventory of OpenStreetMap and Overture Maps Places 2026-11-18.0. Supermarkets, standalone convenience shops and petrol-associated convenience shops are distinguished by symbol and colour. Distributed shops are standalone convenience shops outside mapped commercial land.
- **Access grid.** Address-level network distances are aggregated to 200 m cells. A cell is assigned the walking-distance band containing the largest share of its residents. Cells with fewer than three addresses or five residents are drawn pale and carry no data. This suppresses household-level information and avoids publishing a misleading single-household cell.
- **Unresolved access.** Addresses more than 150 m from the mapped network, on a non-largest component, or without a finite route are shown as "unresolved network" with a hatch. This is deliberately distinct from "beyond 1,600 m".
- **Intervention.** The hypothetical shop is placed at a public road-network node, with the address snap and a 30 m entrance offset. It is not a parcel. The star and label state this explicitly.

## 6. What the figures do and do not show

The figures show **modelled potential access** to mapped retailers. They do not show:

- whether a shop is currently trading;
- whether the mapped pedestrian network is complete, safe or comfortable;
- whether residents actually walk, or how far they are willing to walk;
- whether a hypothetical shop would obtain planning approval, a lease or a viable catchment;
- a causal effect of zoning or estate design.

The 800 m threshold is a policy-relevant walking distance, not a universal standard. The 400 m and 1,600 m results are shown because the choice of threshold changes the level, though not the format contrast.

The 18.9% established figure is the **distributed** subset, not all standalone convenience shops. The broader standalone figure is 26.1%. The difference is explained in `corrections.md`.

## 7. Source attribution and licensing

Figures should carry the following attribution in the caption or a source line:

> Sources: ABS ASGS 2021 (CC BY 4.0); Vicmap Planning, Address and Rail (CC BY 4.0); OpenStreetMap contributors (ODbL 1.0); Overture Maps Places 2026-11-18.0 (CDLA-Permissive 2.0).

Licence handling:

- **OpenStreetMap** data are © OpenStreetMap contributors and licensed under ODbL 1.0. Derived maps that use OSM data must attribute OSM and share alike under ODbL if the database is publicly distributed. The GeoJSON layers in this package are derived from the study's analysis; they are published for inspection and reuse subject to the underlying licences.
- **ABS** data are © Commonwealth of Australia, CC BY 4.0.
- **Vicmap** data are © State of Victoria, CC BY 4.0.
- **Overture Maps Places** are used under CDLA Permissive 2.0.
- Combining these datasets does **not** create a new blanket licence over the combined work. The repository has no general licence. Each source retains its own terms.

The fonts are under the SIL Open Font License; the licence files are in `assets/fonts/`.

## 8. Reproduction

```bash
python scripts/build_inventory.py
python scripts/apply_corrections.py
python scripts/build_access.py
python scripts/validate_amenities.py
python scripts/hypothetical.py
python scripts/build_visualisations.py
```

`scripts/build_visualisations.py` writes the figures, the GeoJSON layers, the chart data and `manifest.json`. The manifest records the SHA-256 of every output, the CRS, the inputs and the assumptions.

## 9. Visual QA

The visual QA record is `outputs/visualisations/visual-qa.md`. It records:

- desktop, web and mobile renders for every figure;
- the numerical reconciliation between the figures and `access_by_suburb.csv` / `hypothetical_summary.json`;
- the common-scale checks for Figures 2, 3b and 4;
- contrast checks for the palette;
- the known limitations that a reviewer should not mistake for errors.

## 10. Publication status

The figures are ready for review. The live publications have **not** been modified. The proposed inline figure component, placements and copy corrections are in `publication/README.md`; they require human authorisation and a preview deployment before use.
