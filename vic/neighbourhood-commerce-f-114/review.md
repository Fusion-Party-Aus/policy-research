# Adversarial review and quality assurance

> **Research — not adopted Fusion policy**

This review was written against the study's own claims. It asks what would make each claim wrong, and what the data cannot support.

## 1. The strongest claim, and its limits

**Claim:** contemporary estates have supermarkets but almost no distributed corner-store format; established areas retain a distributed layer.

**Why it survives:**

- The union inventory finds zero standalone convenience stores in the 800 m catchments of Cobblebank, Strathtulloh, Thornhill Park and Weir Views, while finding 7 standalone convenience records in the study area and 2.8–28% distributed access across the four established suburbs.
- The result is not an OSM artefact: OSM-only analysis is even more extreme, and the union adds Overture records that OSM misses.
- The hypothetical placement shows the measure responds to a real change (one store, +27.8 pp), so the zero is not a coding artefact.

**Why it could still be wrong:**

- **Classification.** "Standalone convenience" is a residual category. A small ethnic grocer classified as a supermarket could be functioning as a corner store. If 10 of the 26 "supermarkets" in the study area are actually corner stores, the zero becomes a small number, not zero. We inspected the names and addresses, but did not field-verify format.
- **Overture coverage.** Overture is better than OSM but is not ground truth. It may undercount informal, home-based or culturally specific businesses. The two field checks show OSM misses known businesses; they do not prove Overture is complete.
- **Boundary effects.** A shop just outside a study suburb boundary is still counted in the accessibility model (we retained cross-boundary amenities), but a shop just outside the 800 m network path is not. The threshold is arbitrary; the 1,600 m results show the pattern persists but weakens.
- **Small numbers.** Eight standalone convenience stores across eight suburbs is a small base. A single misclassification changes the percentage materially.

**Verdict:** the format contrast is the most robust finding in the study, but it should be reported as a **pattern**, not a precise count. The public summary and briefing do this.

## 2. Population allocation

The 2021 Census method (A) overstates access in the newest estates because it leaves new dwellings out of the denominator. At 1,600 m it overstates Strathtulloh by 19.4 pp and Thornhill Park by 34.7 pp. That is a material methodological error, and it would have biased the study toward the wrong conclusion.

Method B (dwelling share) is better, but it has its own problems:

- Address points include non-residential properties. We excluded addresses in commercial/industrial/public-use zones, but not all non-dwellings are in those zones.
- Equal weight per address ignores household size. New estates may have larger households; established areas may have older, smaller households. Method E (new addresses weighted 1.5) tests this and changes Strathtulloh 800 m access from 21.9% to 15.8%, but does not change the zero distributed result.
- ERP is for the whole SA2. Allocating it uniformly within the SA2 assumes the same occupancy rate everywhere. In a rapidly growing SA2, new dwellings may be more vacant or more crowded than old ones.
- `pfi_created` is an address/parcel creation date, not a completion certificate. A 2021 address may be a 2019 dwelling, or vice versa.
- We did not implement a building-footprint-weighted population. Address points are finer than footprints and avoid weighting by dwelling size, but they do not capture occupancy. A footprint method would be a useful cross-check, not a superior primary method.

**What would resolve it:** 2026 Census SA1 counts, VBA dwelling completions by postcode, and a field vacancy survey.

## 3. Amenity validation

The validation table is honest about its limits:

- 18 of 102 grocery records are corroborated by both datasets.
- 73 are brand/name matches to one dataset.
- 11 are OSM-only.
- 31 have a website that names the business; 74 have a phone; 3 have opening hours; 26 have no evidence beyond a directory listing.
- Trading status is not field-verified. A website can outlive a shop.
- Floor area is not available. OSM footprints are not leasable area; 17 are shopping-centre shells; the standalone convenience median (751 m²) is larger than the statutory 240 m² and should not be read as floor area.

**Implication:** the inventory is adequate for a **format and proximity** analysis; it is not adequate for a **shop count** or a **sales** analysis.

## 4. Network and snapping

- 0.6% of addresses are more than 150 m from the pedestrian network; 0.6% are in a non-largest component.
- The graph does not model footpath existence, crossing controls, traffic exposure, gradients or personal safety. A 400 m network distance can be a much harder walk than the number suggests.
- Amenity snapping is 14–25 m median, but some POIs snap to a road across a barrier. We did not apply a barrier penalty.
- The hypothetical placement uses a 30 m entrance offset; the true offset depends on the site.

**Implication:** distances are **lower bounds on effort**. The study measures potential access, not experienced access.

## 5. Activity centre: confounder or mediator?

In established areas, distance to an activity centre is a plausible confounder: shops cluster near existing centres for reasons that predate the current planning regime. In greenfield areas, it is a **mediator**: the regime and the PSP decide where centres go and how much commercial land is provided. Controlling for it would block part of the causal pathway.

The variable is also unmeasured in UGZ areas: Vicmap records the parent UGZ polygon, not the applied commercial zone. The 0% activity-centre access in all four contemporary suburbs is a data artefact, not evidence that no centre is planned. We therefore do not use it as a control and do not report a mediation estimate.

**What would resolve it:** a PSP-based centre layer and a design-based instrument (e.g. exogenous variation in PSP centre allocation) — neither of which this study has.

## 6. Absence of applications

No permit records were obtained. An absence of applications is consistent with two very different stories:

- **No demand:** prospective operators do not see a viable catchment and never apply.
- **Deterrence:** operators would apply if the process were cheaper, but the stacked approvals, notice and appeal risk stop them before lodgement.

The study cannot distinguish these. The legal analysis establishes that the process is discretionary and advertised; it does not establish that this is the binding constraint. The commercial model suggests demand is thin in the smallest catchments, which makes the "no demand" story plausible. The two may both be true.

**What would resolve it:** Council permit records plus interviews with prospective operators, including people who inquired but did not lodge.

## 7. Historical decline

The study is cross-sectional. It cannot show whether neighbourhood commerce has declined in established suburbs as well as being absent from new ones. The OSM vacant-shop query found no tagged vacancies, which is not evidence of absence. National retail consolidation is a live alternative explanation (H6), and it is not quantified.

**What would resolve it:** a longitudinal store count from historical business directories, aerial imagery or Council rate records, for 1990–2026.

## 8. Selection and aggregation

- The eight suburbs were selected because they are the brief's study area. They are not a random sample of Melbourne estates. The contrast may not generalise to other corridors.
- Suburb boundaries are not development-age boundaries. We used address creation dates and zone mix to validate the classification: post-2016 address shares are 3–24% in the established group and 74–99% in the contemporary group. That supports the grouping but does not eliminate within-suburb heterogeneity.
- The modifiable areal unit problem applies: SA1 and SAL boundaries affect the denominators and the aggregation.

## 9. What would overturn the conclusions

- A field audit finding 10+ unclassified corner stores in the contemporary suburbs.
- Council permit records showing a high, fast approval rate with light conditions, which would weaken H1.
- Title evidence showing that covenants, not planning, are the binding constraint.
- 2026 Census data showing that the address-based population is badly wrong in the contemporary cohort.
- A longitudinal store count showing that established suburbs have also lost their corner stores at the same rate, which would make the cross-section a national trend rather than an estate-design story.

## 10. QA checks completed

| Check | Result |
| --- | --- |
| OSM vs independent reference | 16.3% recall overall; 12.5% contemporary, 17.1% established |
| Named field checks | Brookfield Convenience & Takeaway and Wilson Cafe present in union, absent in OSM |
| Population allocation sensitivity | Five methods; A vs B changes 800 m access by +10.0 pp in Strathtulloh (A overstates) and −16.2 pp in Weir Views |
| Zero-2021 SA1 test | One SA1, 232 dwellings, 0.7% of method-B population |
| Disconnected components | Retained; 369 components; 0.6% of addresses outside largest |
| Snapping | Address median 31 m, p90 72 m; amenity median 14–27 m |
| Duplicate representations | Clustered by distance and name; different tenants in a centre are not merged |
| Trading status | 33 website-confirmed, 78 phone, 28 no evidence |
| Floor area | Footprint coverage 102/102 but 17 are centre shells; not leasable area |
| Causal language | Public summary and briefing use "consistent with", not "caused by" |
| Financial formula | Scenario, cash and economic household requirements separated; 80 m² legacy break-even 1,310; 23/23 tests pass (see [review-2.md](review-2.md)) |
| Owner-occupied capital | Charge on total capital employed (capex + working capital), not rent on land and building only |
| VicSmart | Combined new-shop application is not VicSmart (cl 71.06-1) |

## 11. Reviewer checklist

A human reviewer should:

1. Spot-check 20 inventory records against a map and, where possible, a business website.
2. Re-run `scripts/build_access.py` and confirm the population totals and the format contrast.
3. Read the planning scheme clauses directly, not this summary.
4. Decide whether the 800 m threshold is appropriate for the policy question, and report 400 m and 1,600 m alongside it.
5. Treat the commercial model as a scenario, not a forecast.
6. Require a field visit before publishing a shop count.
