# Visualisation data layers

All layers use WGS 84 / UTM zone 55S (`EPSG:32755`) in metres unless stated otherwise.

| File | Contents |
| --- | --- |
| `study_area.geojson` | Eight ABS 2021 suburb polygons with `suburb` and `era` |
| `grocery_retailers.geojson` | Corrected primary grocery retailers with `use_class`, `is_distributed` and source flags |
| `access_grid_200m.geojson` | 200 m residential grid with population, band shares and most common walking-distance band |
| `intervention_grid_200m.geojson` | 200 m grid for the Strathtulloh intervention, with before/after shares and intervention class |
| `major_roads.geojson` | OpenStreetMap primary, secondary and trunk edges used in the maps |
| `railways.geojson` | Vicmap `tr_rail` features |
| `stations.geojson` | Vicmap stations plus the OSM Cobblebank node |
| `chart_retail_format.csv` | Figure 5 source data |
| `chart_access_by_distance.csv` | Figure 6 source data |
| `chart_suburb_comparison.csv` | Figure 7 source data |
| `chart_population_sensitivity.csv` | Figure 8 source data |
| `chart_intervention_impact.csv` | Figure 9 source data |

The grid is an aggregation of address-level results. Cells with fewer than three addresses or five residents are included with `band = suppressed` but no distance data. See `visualisations.md` and `corrections.md` for method and caveats.
