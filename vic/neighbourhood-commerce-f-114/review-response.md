# Response to independent visual review

> Research — not adopted Fusion policy.

An independent reviewer inspected all 11 publication figures at desktop, web and mobile sizes, the corrected inventory, the chart data and the build scripts on 27–28 November 2026. This note records what changed.

## Blockers resolved

| Finding | Resolution |
| --- | --- |
| Figure 4/4b reused the Figure 3 walking-band colours with the opposite meaning | The intervention figures now use a separate categorical encoding: slate for areas already within the threshold, teal for newly accessible areas, pale grey-lavender for areas still outside, and a hatch for unresolved network access. The design note is in `visualisations.md` §2. |
| Figure 2 was not clipped or labelled to its suburbs and described several supermarkets as one | Both panels are clipped to the relevant ABS suburb polygon, the boundary is drawn, and each panel is labelled. The annotation is now “A supermarket at the edge; no distributed convenience shop in this panel.” “Matched” was replaced with “Two 2.8 km panels at the same scale.” |
| Figure 8 claimed a “format contrast” while plotting only core grocery access | Retitled to “Population allocation moves the level, not the cohort gap.” The caption and alt text were updated. |
| Figure 4b did not label the star or carry the no-consent caveat | Added the same “Indicative network position (not a development parcel)” box, the no-consent note and the Strathtulloh boundary used in Figure 4. |

## Should-fix items resolved

| Finding | Resolution |
| --- | --- |
| Residual non-grocery records | Excluded Melton South Dry Cleaning, HappyShack, Angourie Cresent Fish and Chips and the duplicate Jolly Miller record; flagged Konyo Konyo Variety Shop as identity-unresolved. Grocery records are now 99, not 102. |
| `grocery_retailers.geojson` contained all amenities | Filtered to the four grocery classes and added `in_study`. |
| Station symbols had no legend and labels collided | Stations are now confined to Figure 1, are labelled “Melton station”, “Cobblebank station” and “Rockbank station”, and the Rockbank/Thornhill SAL boundary is noted. |
| Figure 3b era label was obscured | Moved above the grid with a white background box. |
| Figure 7 Melton West labels collided | Core labels are placed to the right of the core marker; distributed labels to the left (or below-right for zero values). |
| “Outside 800 m” included unresolved addresses | Changed to “not within 800 m”; the alt text now says pale cells include suppressed and unresolved network access. |
| Mobile subtitle/map overlap and annotation collisions | Mobile axes were lowered; panel annotations were repositioned; the Figure 3 note was shortened. |
| Pale legend swatches were invisible | Suppressed cells now carry a visible edge and dot hatch and are labelled “no data”. |
| Attribution was abbreviated in captions | Full source credits now appear on every figure and in `manifest.json`. |
| Catchment was not reproducible | `hypothetical_summary.json` now records `catchment_residents_800m`, `catchment_households_800m` and the method; `outputs/feasibility_catchment.json` records the break-even comparison; `outputs/correction_effects.csv` records the aggregate before/after values. |
| The public-road claim was unverified | Candidate nodes are now restricted to public-road intersections. The current candidate is a residential-road node, not a footpath node. |
| Axis labels and titles overstated or misdescribed the measure | Figure 5, 7 and 9 axis labels and titles were corrected; Figure 6 notes the logarithmic x-axis; Figure 4b says “smaller modelled gain”. |
| Figure 1 showed retailers outside the study area | Retail is clipped to the union of the eight study suburbs. |
| Web/mobile widths were overstated | The guide now says “up to” and notes that actual widths vary because the export trims whitespace; the QA report records the actual dimensions. |

## Correction cascade

The public-road filter changed the selected candidate and the intervention estimates slightly:

- 800 m: 7.9% → **41.1%**, about **2,892** additional residents.
- 400 m: 0.7% → **8.2%**, about **654** additional residents.
- Catchment proxy: about **1,434** households.
- At that catchment, **31.2%** of 375 sensitivity scenarios are cash-viable and **18.7%** economically viable.
- The 80 m² leased store is about 9% above the original cash break-even, 14% below the refined cash break-even and 26% below economic break-even.

These replace the earlier 2,885/638/1,430 figures. All documents, chart data, figures and captions were regenerated.

## Not changed

- The study remains cross-sectional and observational; no causal claim was added.
- The hypothetical shop remains an indicative network position, not a parcel.
- Trading status, floor area and pedestrian comfort remain unverified.
- The live Sanity documents and website were not modified. The prepared changes are in `publication/`.
