# The missing corner store: neighbourhood commerce in Melbourne's western growth corridor (F-114)

> **Research — not adopted Fusion policy**

**Author:** Policy Researcher, substantially AI-assisted. **Jurisdiction:** Victoria; City of Melton primary case. **Date:** 27 November 2026 AEDT. **Status:** draft, under human review. No policy adoption, planning amendment, commercial advice or party endorsement follows from this work.

## The finding

A small convenience shop is **not prohibited** in Melbourne's residential zones. It is a **Section 2, permit-required** use, advertised and open to third-party appeal. In the Neighbourhood Residential Zone it is capped at **80 m²**; above that, or above the 240 m² convenience-shop definition, it becomes a different and more conditional land-use category. The as-of-right home-business pathway cannot resell bought-in groceries.

The spatial result is sharper than the legal one. In eight City of Melton suburbs, **18.9% of established-area residents live within 800 m of a distributed grocery shop** — a standalone convenience shop outside mapped commercial land. The contemporary figure is **0.02%** (three addresses, through a shop across a suburb boundary). Standalone convenience access including shops inside commercial land is 26.1% in established areas and 0.02% in contemporary areas. Contemporary areas do have supermarkets within 800 m — 45% of Cobblebank, 35% of Weir Views, 8% of Strathtulloh — but almost no distributed corner-store format. Aggregate core grocery access is **37.9% versus 23.1%**.

A single hypothetical store at a public road node in southern Strathtulloh would raise core grocery access within 800 m from **7.9% to 41.1%** (+33.1 percentage points, about 2,892 additional residents), and 400 m access from 0.7% to 8.2% (about 654 residents). The corrected commercial model puts an 80 m² leased store's cash break-even at ~1,310 households under the original cost assumptions, ~1,661 with award-loaded labour and shrinkage, and ~1,942 after owner remuneration and a capital charge. The best hypothetical site in southern Strathtulloh has about 1,434 households within 800 m after the addition, used as a catchment proxy. The site is above the original cash break-even but below the refined cash break-even once award wages and shrinkage are included, and well below economic break-even. It is not comfortably viable without lower rent or a larger catchment. The constraint is a stack: discretionary permission, few small sites, and thin catchments.

## Read in this order

| Document | What it does |
| --- | --- |
| [public-summary.md](public-summary.md) | Plain-language summary for a general audience |
| [report.md](report.md) | Full findings, evidence and limitations |
| [briefing.md](briefing.md) | Evidence briefing for local, state and Commonwealth representatives |
| [decision-tree.md](decision-tree.md) | Statutory approval pathway, permitted/discretionary/prohibited uses |
| [feasibility.md](feasibility.md) | Five store formats, leased and owner-occupied, break-even and sensitivity |
| [interventions.md](interventions.md) | Eight interventions ranked by evidence, feasibility, jurisdiction, impact and uncertainty |
| [review.md](review.md) | First adversarial review: what would make the findings wrong |
| [review-2.md](review-2.md) | Second adversarial review: financial model correction, VicSmart reconciliation and moderated causal confidence |
| [pipeline.md](pipeline.md) | Reproducible geospatial pipeline, data sources and run order |
| [corrections.md](corrections.md) | Data-integrity review, correction decisions and their effect on results |
| [visualisations.md](visualisations.md) | Figure guide, captions, alternative text, licensing and publication package |
| [skills.md](skills.md) | Agent skills and open-source tools used for the visualisation work |
| [review-response.md](review-response.md) | Independent visual review and the changes made in response |
| [publication/README.md](publication/README.md) | Prepared publication changes: inline figure component, placements and copy corrections (not applied) |
| [sources.md](sources.md) | Source identity, dates, clauses, URLs and limitations |
| [protocol.md](protocol.md) | Research protocol written before analysis |
| [information-requests.md](information-requests.md) | Specific, unsent requests to Council, VPA, DTP and Landata |
| [hypothesis-register.csv](hypothesis-register.csv) | Supporting and contradictory evidence, confidence and decisive tests |

## Data and outputs

| Output | Contents |
| --- | --- |
| [outputs/access_by_suburb.csv](outputs/access_by_suburb.csv) | Population-weighted access at 200/400/800/1,000/1,600 m, five population methods, six amenity classes |
| [outputs/amenity_inventory.csv](outputs/amenity_inventory.csv) | 1,154 deduplicated amenity records with source flags, class and coordinates |
| [outputs/amenity_validation.csv](outputs/amenity_validation.csv) | 99 grocery records with classification confidence, trading evidence, basket capability and footprint |
| [outputs/correction_log.csv](outputs/correction_log.csv) | Audit log of the classification and duplicate corrections |
| [outputs/correction_effects.csv](outputs/correction_effects.csv) | Aggregate before/after effects of the corrections |
| [corrections.md](corrections.md) | Data-integrity review, correction decisions and their effect on results |
| [visualisations.md](visualisations.md) | Figure guide, captions, alternative text and publication placements |
| [outputs/osm_completeness.csv](outputs/osm_completeness.csv) | OSM recall against Overture by suburb and era |
| [outputs/area_profile.csv](outputs/area_profile.csv) | Address counts, post-2016/post-2021 shares and zone mix |
| [outputs/hypothetical_strathtulloh.csv](outputs/hypothetical_strathtulloh.csv) | Before/after access for 12 candidate road nodes |
| [outputs/feasibility_scenarios.csv](outputs/feasibility_scenarios.csv) | 30 commercial scenarios with scenario, cash and economic break-even |
| [outputs/feasibility_sensitivity.csv](outputs/feasibility_sensitivity.csv) | 375-scenario sensitivity grid for the 80 m² leased store |
| [outputs/feasibility_coverage.csv](outputs/feasibility_coverage.csv) | Coverage-consistent 80 m² leased scenario |
| [outputs/feasibility_tests.json](outputs/feasibility_tests.json) | 23 automated financial reconciliation tests |
| [outputs/feasibility_catchment.json](outputs/feasibility_catchment.json) | Corrected catchment proxy and sensitivity shares |
| [outputs/qa_access.json](outputs/qa_access.json) | Population totals, zero-2021 test, snap and component diagnostics |
| [outputs/inventory_qa.json](outputs/inventory_qa.json) | Inventory counts, timestamps, recall and caveats |
| [outputs/visualisations/](outputs/visualisations/) | Publication, web and mobile figures; GeoJSON layers; chart data and manifest |
| [outputs/visualisations/visual-qa.md](outputs/visualisations/visual-qa.md) | Reproducible visual QA: files, reconciliation, scale and contrast |

Raw data are not committed. `scripts/fetch_osm.py` and `scripts/fetch_addresses.py` re-download them; `pipeline.md` lists the remaining public sources and their URLs.

## Method in one paragraph

Current Melton Planning Scheme ordinances were read from the Victorian planning scheme API at Amendment C255melt (26 November 2026), and the Toolern PSP from the VPA's amended February 2026 version (C232melt). Amenity locations are a union of OpenStreetMap and Overture Maps Places 2026-11-18.0, deduplicated and classified. Population is ABS 2021 Census SA1 distributed across 2025 Vicmap address points and scaled to ABS SA2 ERP 2025; four alternative allocations test sensitivity. Pedestrian distances are network shortest paths on a 72,540-node graph with all components retained. Distances include address and amenity snap offsets. The commercial model is a transparent annual profit-and-loss with stated assumptions.

## What this study cannot say

It cannot estimate the causal effect of zoning on shop counts. It cannot verify trading status, floor area or basket depth for most amenities. It could not obtain planning permit records, title covenants, s 173 agreements or the food-premises register. Activity-centre distance is invalid in UGZ areas because applied commercial zones are not separately mapped. The absolute percentages are sensitive to population allocation and amenity completeness; the **format contrast** is the more robust finding.

## Rights and disclosure

Substantial AI assistance was used for code, data processing, drafting and review. Every cited instrument and dataset was read directly; citations were not taken from AI output. Source documents are linked or quoted minimally under fair dealing for research and criticism; they are not redistributed. OpenStreetMap data are © OpenStreetMap contributors, ODbL 1.0. ABS data are © Commonwealth of Australia, CC BY 4.0. Overture Maps Places are used under CDLA Permissive 2.0. The repository has no general licence; this work does not create one.
