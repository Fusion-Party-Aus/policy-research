# The missing corner store: neighbourhood commerce in Melbourne's western growth corridor (F-114)

> **Research — not adopted Fusion policy**

**Author:** Policy Researcher, substantially AI-assisted. **Jurisdiction:** Victoria; City of Melton primary case. **Date:** 27 November 2026 AEDT. **Status:** draft, under human review. No policy adoption, planning amendment, commercial advice or party endorsement follows from this work.

## The finding

A small convenience shop is **not prohibited** in Melbourne's residential zones. It is a **Section 2, permit-required** use, advertised and open to third-party appeal. In the Neighbourhood Residential Zone it is capped at **80 m²**; above that, or above the 240 m² convenience-shop definition, it becomes a different and more conditional land-use category. The as-of-right home-business pathway cannot resell bought-in groceries.

The spatial result is sharper than the legal one. In eight City of Melton suburbs, **18.9% of established-area residents live within 800 m of a standalone convenience shop, against 0.0% in the contemporary cohort**. Contemporary areas do have supermarkets within 800 m — 45% of Cobblebank, 35% of Weir Views, 18% of Strathtulloh — but almost no distributed corner-store format. Aggregate grocery access is 42.2% versus 26.0%.

A single hypothetical store at a public road node in southern Strathtulloh would raise 800 m access from **18.3% to 46.1%** (about 2,427 additional residents). The corrected commercial model puts an 80 m² leased store's cash break-even at ~1,310 households under the original cost assumptions, ~1,661 with award-loaded labour and shrinkage, and ~1,942 after owner remuneration and a capital charge. The best hypothetical site in southern Strathtulloh has ~1,610 households within 800 m. The site is cash-marginal but not economically viable without lower rent or a larger catchment. The constraint is a stack: discretionary permission, few small sites, and thin catchments.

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
| [sources.md](sources.md) | Source identity, dates, clauses, URLs and limitations |
| [protocol.md](protocol.md) | Research protocol written before analysis |
| [information-requests.md](information-requests.md) | Specific, unsent requests to Council, VPA, DTP and Landata |
| [hypothesis-register.csv](hypothesis-register.csv) | Supporting and contradictory evidence, confidence and decisive tests |

## Data and outputs

| Output | Contents |
| --- | --- |
| [outputs/access_by_suburb.csv](outputs/access_by_suburb.csv) | Population-weighted access at 200/400/800/1,000/1,600 m, five population methods, six amenity classes |
| [outputs/amenity_inventory.csv](outputs/amenity_inventory.csv) | 1,154 deduplicated amenity records with source flags, class and coordinates |
| [outputs/amenity_validation.csv](outputs/amenity_validation.csv) | 109 grocery records with classification confidence, trading evidence, basket capability and footprint |
| [outputs/osm_completeness.csv](outputs/osm_completeness.csv) | OSM recall against Overture by suburb and era |
| [outputs/area_profile.csv](outputs/area_profile.csv) | Address counts, post-2016/post-2021 shares and zone mix |
| [outputs/hypothetical_strathtulloh.csv](outputs/hypothetical_strathtulloh.csv) | Before/after access for 12 candidate road nodes |
| [outputs/feasibility_scenarios.csv](outputs/feasibility_scenarios.csv) | 30 commercial scenarios with scenario, cash and economic break-even |
| [outputs/feasibility_sensitivity.csv](outputs/feasibility_sensitivity.csv) | 375-scenario sensitivity grid for the 80 m² leased store |
| [outputs/feasibility_coverage.csv](outputs/feasibility_coverage.csv) | Coverage-consistent 80 m² leased scenario |
| [outputs/feasibility_tests.json](outputs/feasibility_tests.json) | 23 automated financial reconciliation tests |
| [outputs/qa_access.json](outputs/qa_access.json) | Population totals, zero-2021 test, snap and component diagnostics |
| [outputs/inventory_qa.json](outputs/inventory_qa.json) | Inventory counts, timestamps, recall and caveats |

Raw data are not committed. `scripts/fetch_osm.py` and `scripts/fetch_addresses.py` re-download them; `pipeline.md` lists the remaining public sources and their URLs.

## Method in one paragraph

Current Melton Planning Scheme ordinances were read from the Victorian planning scheme API at Amendment C255melt (26 November 2026), and the Toolern PSP from the VPA's amended February 2026 version (C232melt). Amenity locations are a union of OpenStreetMap and Overture Maps Places 2026-11-18.0, deduplicated and classified. Population is ABS 2021 Census SA1 distributed across 2025 Vicmap address points and scaled to ABS SA2 ERP 2025; four alternative allocations test sensitivity. Pedestrian distances are network shortest paths on a 72,540-node graph with all components retained. Distances include address and amenity snap offsets. The commercial model is a transparent annual profit-and-loss with stated assumptions.

## What this study cannot say

It cannot estimate the causal effect of zoning on shop counts. It cannot verify trading status, floor area or basket depth for most amenities. It could not obtain planning permit records, title covenants, s 173 agreements or the food-premises register. Activity-centre distance is invalid in UGZ areas because applied commercial zones are not separately mapped. The absolute percentages are sensitive to population allocation and amenity completeness; the **format contrast** is the more robust finding.

## Rights and disclosure

Substantial AI assistance was used for code, data processing, drafting and review. Every cited instrument and dataset was read directly; citations were not taken from AI output. Source documents are linked or quoted minimally under fair dealing for research and criticism; they are not redistributed. OpenStreetMap data are © OpenStreetMap contributors, ODbL 1.0. ABS data are © Commonwealth of Australia, CC BY 4.0. Overture Maps Places are used under CDLA Permissive 2.0. The repository has no general licence; this work does not create one.
