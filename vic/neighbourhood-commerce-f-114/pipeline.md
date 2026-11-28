# Reproducible pipeline

> **Research — not adopted Fusion policy**

## 1. Run order

```bash
# From this directory, with the virtual environment at ../../.venv
python scripts/fetch_osm.py          # OSM POIs + pedestrian graph
python scripts/fetch_addresses.py    # Vicmap address points (paged WFS)
python scripts/build_inventory.py    # union + dedupe + completeness
python scripts/apply_corrections.py  # documented classification and duplicate corrections
python scripts/build_access.py      # population allocation + network catchments
python scripts/validate_amenities.py # trading/format/floor-area evidence
python scripts/hypothetical.py      # before/after placement in Strathtulloh
python scripts/feasibility.py       # commercial scenarios + sensitivity grid
python scripts/catchment_sensitivity.py # reconcile catchment proxy with corrected access
python scripts/test_feasibility.py  # 23 financial reconciliation tests
python scripts/validate_outputs.py  # cross-output validation
python scripts/fetch_vicmap_transport.py # rail and station layers for Figure 1
python scripts/build_visualisations.py # figures, map layers and chart data
```

`fetch_osm.py` retries with exponential backoff because the public Overpass endpoint is frequently at capacity. If the graph download fails, retry; OSMnx caches the response under `data/raw/osmnx_cache/`.

## 2. Inputs

| Input | Source | Licence | Effective date | Notes |
| --- | --- | --- | --- | --- |
| Planning scheme ordinances | Victorian planning scheme API, Melton scheme | State copyright; fair dealing for research | Amendment C255melt, gazetted 26 Nov 2026 | Fetched by ordinance ID; see `sources.md` |
| Toolern PSP | VPA, amended February 2026 | State copyright | Amendment C232melt, gazetted 8 May 2026 | PDF, 47 + 65 pages |
| Zone polygons | Vicmap Planning WFS, layer `plan_zone` | CC BY 4.0 | Current at retrieval | 340 polygons in the Melton LGA query |
| Address points | Vicmap Address WFS | CC BY 4.0 | Current at retrieval | 205,426 in the bbox; 32,896 in the study suburbs |
| SA1 boundaries | ABS ASGS 2021, GDA2020 | CC BY 4.0 | 2021 | 874 SA1s in the bbox; 394 in the LGA |
| SA1 population | ABS 2021 Census G01 | CC BY 4.0 | 2021 | Usual resident population |
| SA2 ERP | ABS Regional Population 2024–25, Table 1 | CC BY 4.0 | 30 June 2025 | Used to scale SA1 population |
| SAL boundaries | ABS ASGS 2021, GDA2020 | CC BY 4.0 | 2021 | Suburb assignment |
| Amenity POIs | OpenStreetMap via Overpass | ODbL 1.0 | Base timestamp 2026-07-24T11:04:51Z | Retrieved 27 Nov 2026 |
| Amenity POIs | Overture Maps Places 2026-11-18.0 | CDLA Permissive 2.0 | Release 2026-11-18.0 | Retrieved 27 Nov 2026 |

The OSM **base timestamp** is the date of the OSM data snapshot returned by Overpass; the **retrieval date** is 27 November 2026. They are different and are recorded separately in `outputs/inventory_qa.json`.

## 3. Key methodological decisions

### 3.1 Union inventory, not OSM alone

OSM recall against Overture was 16.3% overall, 12.5% in contemporary areas and 17.1% in established areas. OSM-only accessibility understated every area and produced a spurious comparison. The union inventory is the primary dataset. It is still not ground truth; see `outputs/amenity_validation.csv`.

### 3.2 Deduplication

Records within 60 m with name similarity ≥0.65, or within 25 m with similarity ≥0.4, or within 20 m where one name is blank, are clustered. This prevents node/way and OSM/Overture double counting. It does not merge different tenants in a shopping centre.

### 3.3 Population allocation

Five methods are computed:

- A: 2021 SA1 population × SA2 ERP growth.
- B: SA2 ERP 2025 by approved address points (primary).
- C: 50/50 blend.
- D/E: dwelling share with post-2021 addresses weighted 0.5/1.5.

Addresses in commercial/industrial/public-use zones are excluded from the dwelling proxy. Addresses outside any mapped zone are retained. ERP is allocated **within** each SA2, so the sum of SA1 estimates equals the SA2 ERP (subject to rounding).

### 3.4 Network

The graph retains all components (`retain_all=True`). Distances are network shortest paths in metres, plus the address snap distance and the amenity snap distance. The hypothetical placement uses the same address snap plus a 30 m entrance offset, so baseline and intervention are measured on the same footing. Disconnected addresses receive infinity and are counted in the off-network share.

### 3.5 Activity centres in UGZ

Vicmap records the parent UGZ polygon, not the applied commercial zone, so the "distance to commercial zone" measure is invalid in Cobblebank, Strathtulloh, Thornhill Park and Weir Views. It is retained in the outputs for transparency but is not used as a control. This is a data artefact, not evidence that no centre is planned.

### 3.6 Distributed shops

"Distributed" is restricted to standalone convenience stores outside mapped commercial land. It is a subset of the broader **standalone convenience** class, which also includes convenience shops inside commercial centres. Supermarkets are excluded from the distributed class because UGZ precincts do not carry separate commercial zone polygons, which would otherwise misclassify a precinct supermarket as distributed. The 18.9% established-area figure refers to the distributed subset, not to all standalone convenience shops (26.1%).

## 4. Outputs

| File | Contents |
| --- | --- |
| `outputs/amenity_inventory.csv` | Raw deduplicated union inventory with source flags, use class, suburb, coordinates |
| `outputs/amenity_inventory_corrected.csv` | Corrected inventory with `primary_eligible`, `access_alternative` and correction notes |
| `outputs/correction_log.csv` | Audit log of every correction and its effect |
| `outputs/osm_completeness.csv` | OSM recall against the Overture reference by suburb and era |
| `outputs/inventory_qa.json` | Counts, timestamps, recall, named field checks, caveats |
| `outputs/amenity_validation.csv` | Classification confidence, basket capability, website/phone/hours evidence, footprint |
| `outputs/amenity_validation_qa.json` | Validation summary and coverage |
| `outputs/access_by_suburb.csv` | Population-weighted shares at 200/400/800/1,000/1,600 m for five population methods and six amenity classes |
| `outputs/address_access.csv` | Address-level weights, distances and walking-distance bands (method B) |
| `outputs/area_profile.csv` | Address counts, post-2016/post-2021 address shares, zone mix |
| `outputs/hypothetical_strathtulloh.csv` | Before/after access for 12 candidate road nodes |
| `outputs/hypothetical_address_access.csv` | Address-level before/after distances for the selected candidate |
| `outputs/hypothetical_summary.json` | Best candidate and caveat |
| `outputs/feasibility_scenarios.csv` | 30 scenarios (5 formats × 2 tenures × 3 turnover cases), with scenario, cash and economic household requirements |
| `outputs/feasibility_sensitivity.csv` | 375 scenarios for the 80 m² leased store across capture, spend, margin and establishment cost |
| `outputs/feasibility_coverage.csv` | Coverage-consistent 80 m² leased scenario |
| `outputs/feasibility_tests.json` | 23 automated reconciliation checks |
| `outputs/feasibility_catchment.json` | Corrected catchment proxy and scenario viability shares |
| `outputs/qa_access.json` | Population totals, zero-2021 test, snap and component diagnostics |
| `outputs/visualisations/` | Publication/web/mobile figures, vector masters, GeoJSON layers, chart data, manifest and QA |

## 5. Validation and known limitations

- **Population:** address points are a dwelling proxy; they include some non-residential properties and do not capture household size variation. ERP is allocated uniformly within SA2s.
- **Amenity:** Overture is an independent commercial dataset, not ground truth. 26 of 99 grocery records have no evidence beyond a directory listing. Trading status is not field-verified.
- **Floor area:** OSM building footprints are not leasable floor area; 17 are shopping-centre shells. The standalone convenience median (751 m²) exceeds the statutory 240 m² and should not be read as floor area.
- **Network:** OSM pedestrian coverage, crossing controls, footpath existence, gradients and traffic exposure are not verified. Distances are lower bounds on effort.
- **Activity centres:** invalid in UGZ areas, as above.
- **Permits and covenants:** not obtained. See `information-requests.md`.

## 6. Checks a reviewer should run

1. Does `outputs/amenity_inventory.csv` contain the two named field checks? (Yes: Brookfield Convenience & Takeaway and Wilson Cafe.)
2. Does the union inventory contain more records than the OSM-only inventory in every study suburb? (Yes.)
3. Do the five population methods sum to plausible totals? (A 69,111; B 73,950; C 72,035; D 73,741; E 74,079.)
4. Does the zero-2021 SA1 test show any material population? (One SA1, 232 dwellings, 0.7% of method-B population.)
5. Are the disconnected components retained? (369 components; 0.6% of addresses outside the largest.)
6. Does the hypothetical placement improve access monotonically with proximity? (Yes; top 12 candidates shown.)
7. Do the feasibility scenarios reproduce? (`python scripts/feasibility.py`.)
8. Does `outputs/correction_log.csv` account for every excluded, merged or reclassified record?
9. Do the visualisation figures reconcile to `outputs/access_by_suburb.csv` and `outputs/hypothetical_summary.json`?

## Audit update, 28 November 2026

For the frozen replay, use [the audit commands and environment inventory](audit/replication/README.md). Fresh acquisition is a separate exercise and may return a different map. `fetch_osm.py` now writes the graph filename and retain-all setting expected downstream. Exact historical extraction of Overture and Vicmap remains outstanding. `validate_amenities.py --website-evidence /path/to/frozen/amenity_validation.csv` reuses recorded URL checks for a reproducible offline validation pass. Use `n_addresses` for area address totals. The former first-SA1 `dwellings` column was removed.

The hypothetical output now includes `d_proposed_shop` separately from `d_after`, the shortest distance to any retailer after the scenario. The catchment comparison uses reach of the proposed shop only. The released 80 m² leased sensitivity grid budgets full roster coverage and solves the stock charge at economic break-even. See [commercial findings](audit/commercial-audit.md) and the [consolidated corrections](corrections.md).
