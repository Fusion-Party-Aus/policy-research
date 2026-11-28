# Data-integrity review and correction log

> **Research — not adopted Fusion policy.**

Version 1.0 · 27 November 2026 AEDT · applies to `outputs/amenity_inventory_corrected.csv`, `outputs/access_by_suburb.csv`, `outputs/hypothetical_summary.json` and every figure generated from them.

This note records a correction pass made after independent review. It separates **confirmed errors**, **uncertain classifications** and **method changes**. No published result was edited silently: the raw inventory is retained, the correction log is machine-readable, and the effect of each change on the headline figures is reported below.

## 1. The terminology error

The published reports said that **18.9% of established-area residents lived within 800 m of a standalone convenience shop**. That was the wrong label. The 18.9% figure is the population-weighted share with access to a **distributed grocery shop**: a standalone convenience shop outside mapped commercial land. The broader standalone-convenience class, which also includes convenience shops inside commercial centres, was **31.4%** before correction and **26.1%** after it.

| Measure (800 m, population model B) | Established | Contemporary | What it includes |
| --- | ---: | ---: | --- |
| Supermarkets | 17.6% | 23.1% | Full-range supermarkets, including independent and ethnic grocers classified as supermarkets |
| Standalone convenience shops | 26.1% | 0.02% | All standalone convenience shops, including those inside commercial centres |
| Distributed grocery shops | 18.9% | 0.02% | Standalone convenience shops outside mapped commercial land |
| Core grocery retailers | 37.9% | 23.1% | Supermarkets plus standalone convenience shops |

The 18.9% figure is therefore retained, but it is now called what it is. The reports also now state the broader 26.1% figure where the distinction matters. The contemporary 0.02% is three addresses in Thornhill Park served by a shop across a suburb boundary; it is not a distributed shop inside a contemporary suburb.

The distributed classification depends on mapped commercial zoning. Vicmap records the parent Urban Growth Zone polygon rather than the applied commercial zone, so the classification is less reliable in UGZ precincts. This is a known limitation, not a new finding. It means the distributed count is conservative in contemporary areas: a shop inside an unmapped applied commercial zone could be excluded.

## 2. Confirmed classification errors

The raw classifier used substring matching and a fuel-proximity rule. That produced five material false positives and several smaller ones. The corrections are recorded in `data/amenity_corrections.csv` and applied by `scripts/apply_corrections.py`.

| ID | Record | Problem | Action | Evidence |
| --- | --- | --- | --- | --- |
| C01 | Wilson Parking – Coles Melton | A car park, not a grocery shop | Excluded | Overture category `parking`; the name identifies parking |
| C02 | Niavigate \| Australia's Leading Migration Experts | A migration advice business | Excluded | Overture category `passport_and_visa_service`; the old classifier matched the substring "iga" in "Niavigate" |
| C03 | Spartansuppz Melton | A supplement retailer | Excluded | Overture category `health_food_store`; the old classifier matched "spar" in "Spartansuppz" |
| C04 | OTR | Fuel-associated convenience retail, not a neighbourhood shop | Reclassified `petrol_convenience` | OTR is an on-the-run fuel convenience brand; the record is co-located with the Shell service station |
| C05 | FoodWorks Melton Market Fresh | Duplicate listing with a conflicting coordinate | Merged into FoodWorks Melton | Same street address (Shop 1, 415–429 High St, cnr Station Road) about 1.0 km from the corroborated OSM + Overture point |
| C06 | Woolworths (Opalia, OSM) | Duplicate representation of Woolworths Opalia | Merged; both coordinates retained for network distance | OSM and Overture points are about 36 m apart |
| C07 | IGA (Thornhill Park, OSM) | Duplicate representation of Friendly Grocer | Merged; both coordinates retained for network distance | The two points are about 34 m apart at 2 Sadie Avenue; Friendly Grocer is an IGA banner |
| C08 | Woodgrove Cabbage Patch | A greengrocer, not a full-range supermarket | Reclassified `specialist_grocery` | Name and Woodgrove location; Overture `grocery_store` is broader than the study's supermarket class |
| C09 | Mercy's Taste of Samoa | A specialty food business, not a verified supermarket | Reclassified `specialist_grocery` | Overture category `grocery_store` with confidence 0.24; the name indicates a food business |
| C13 | Melton South Dry Cleaning | A dry cleaner, not a grocery shop | Excluded | Name identifies a dry cleaner; Overture `butcher_shop` category is inconsistent |
| C14 | HappyShack | A supplement/health-food retailer, not a core grocery | Excluded | Same category as Spartansuppz; the rule is now applied consistently |
| C15 | Angourie Cresent Fish and Chips | A takeaway, not a grocery shop | Excluded | Name identifies fish and chips; outside the study area, no effect on access |
| C16 | The Jolly Miller Bakery Cafe (second record) | Duplicate listing with a conflicting coordinate | Merged | Both records give 354–356 High St; the retained point is in the town centre |

The classifier itself was also corrected so that these errors do not recur on a rerun:

- Brand matching now uses whole name tokens, not substrings.
- A fuel brand or fuel category is identified before supermarket rules, but a supermarket next to a service station is no longer reclassified as fuel retail.
- Non-food categories such as parking, migration services, banks, lakes and playgrounds are no longer eligible for a grocery class unless the name explicitly says otherwise.
- Restaurants and cafés near service stations are no longer counted as petrol convenience retail.

## 3. Uncertain classifications retained or flagged

| ID | Record | Issue | Treatment |
| --- | --- | --- | --- |
| C10 | ALDI, 523–538 High St, Melton West | Two Overture ALDI records about 500 m apart; one OSM ALDI is corroborated at 533 High Street | Retained in the primary analysis, flagged `duplicate_suspected`. Removing it changes established core access by 0.01 percentage points and leaves the format contrast unchanged. |
| C11 | Unnamed convenience premises, Melton | OSM node 2921301862 is tagged `shop=convenience` with no name or brand | Retained and flagged `identity_unresolved`. Removing it changes established core access by 0.02 points and leaves the 800 m headline figures unchanged. |
| C12 | Malwa belt PB10 | Two Overture records share the name; no corroborating source | Retained and flagged `identity_unresolved`. Removing it changes established core access by less than 0.01 points. |
| C17 | Konyo Konyo Variety Shop | A variety shop whose grocery range is not verified | Retained and flagged `identity_unresolved`; it is a standalone convenience record in Melton |

A combined sensitivity that removes C10, C11 and C12 changes established core access from 37.95% to 37.92% and leaves contemporary access and the Strathtulloh baseline unchanged at the reported precision. The uncertain records are therefore documented but not material to the findings.

Other small independent and ethnic grocers remain classified as supermarkets where Overture's category is `grocery_store` and the name does not identify a single category. This is a **known uncertainty**, not a confirmed error: a shop such as an Indian or halal grocery may sell a full staple basket, or may be closer to a specialist grocer. The review already identifies this as the main classification risk. The figures label the class "supermarket" as a format category, not a verified floor-area or basket audit.

## 4. Effect on the results

The corrections are material in three places and immaterial in one.

| Result | Before correction | After correction | Main reason |
| --- | ---: | ---: | --- |
| Established distributed grocery, 800 m | 18.9% | **18.9%** | The distributed class was not affected by the false positives |
| Established standalone convenience, 800 m | 31.4% | **26.1%** | OTR removed from standalone |
| Established core grocery, 800 m | 42.2% | **37.9%** | FoodWorks duplicate, Mercy's and Woodgrove reclassifications |
| Contemporary core grocery, 800 m | 26.0% | **23.1%** | Niavigate removal and related corrections |
| Melton South supermarket, 800 m | 41.6% | **24.7%** | FoodWorks duplicate and Mercy's reclassification |
| Melton South standalone, 800 m | 42.7% | **26.2%** | OTR reclassified as fuel retail |
| Strathtulloh core grocery, 800 m | 18.3% | **7.9%** | Niavigate removal |
| Strathtulloh intervention, 800 m | 18.3% → 46.1% | **7.9% → 41.1%** | Corrected baseline and candidate |
| Additional residents, 800 m | 2,427 | **2,892** | Lower baseline, same order of magnitude |
| 400 m intervention | 2.1% → 8.7% | **0.7% → 8.2%** | Corrected baseline and candidate |
| Strathtulloh catchment proxy | ~1,610 households | **~1,434 households** | Corrected 41.1% after-coverage at 2.5 persons per household |

The **format contrast survives**: established areas retain a distributed shop layer, contemporary areas do not. The absolute levels move, and the Strathtulloh baseline moves a lot. The published article must use the corrected figures.

The correction also changes the commercial comparison. The earlier draft used about 1,610 households as the Strathtulloh catchment proxy, derived from the old 46.1% after-coverage. The corrected 41.1% after-coverage gives about 1,434 households. The 80 m² leased store is therefore about 9% above the original cash break-even (1,310), about 14% below the refined cash break-even (1,661) and about 26% below economic break-even (1,942). At a 1,434-household catchment, 31.2% of the 375 sensitivity scenarios are cash-viable and 18.7% are economically viable, rather than 40.8% and 26.9%. The conclusion is unchanged in direction but less favourable to viability.

## 5. Hypothetical placement consistency

The baseline address distance includes the address-to-network snap and the amenity-to-network snap. The earlier hypothetical script added only a 30 m entrance offset to the candidate network path, omitting the address snap. That made the hypothetical store look slightly more accessible than an equivalent existing shop. The script now adds the address snap and the entrance offset to the candidate path, matching the baseline. The best candidate changed because the corrected inventory removed the false supermarket; the new selected node is about 70 m from the earlier one.

The selected location remains a **public road-network node**, not a parcel. It does not imply landowner consent, planning approval, a deliverable site or commercial viability.

## 6. What this correction does not resolve

- Trading status and floor area are still not field-verified.
- The inventory still depends on Overture and OSM; neither is ground truth.
- The applied commercial zone in UGZ precincts is still unmapped, so the distributed classification is conservative there.
- Small ethnic and independent grocers may be misclassified as supermarkets in either direction.
- The 0.02% contemporary distributed figure is three addresses, not a stable estimate.
- The hypothetical store assumes a trading grocery shop at the node and does not model demand, competition, rent or approval.

## 7. Reproduce

```bash
python scripts/build_inventory.py
python scripts/apply_corrections.py
python scripts/build_access.py
python scripts/validate_amenities.py
python scripts/hypothetical.py
python scripts/build_visualisations.py
```

The machine-readable audit is `outputs/correction_log.csv`; the aggregate before/after table is `outputs/correction_effects.csv`; the correction rules are `data/amenity_corrections.csv`; the raw inventory remains `outputs/amenity_inventory.csv`.

## Independent audit, 28 November 2026

Earlier rows and review responses record interim values. The current recommendations are in [the reconciliation](audit/reconciliation.csv).

| Change | Effect |
| --- | --- |
| Remove a Cobblebank grocery point with no evidenced walk-in premises and merge the duplicate Melton West ALDI point | Contemporary core 800 m moves from 23.1% to 18.7%. Established rounds to 37.9%. Strathtulloh moves from 7.9% to 7.5% existing and 41.1% to 40.7% with the hypothetical addition. The gain remains about 2,892. |
| Group by mapped category with an explicit alternative | Small-grocer coverage in the contemporary group can read 4.9% after recoding one store. Do not use 0.02% to claim near-absence of the physical shop format. |
| Keep each access numerator separate | The earlier 1,434 households refer to any-shop after-coverage from the earlier inventory. The candidate itself reaches about 1,157 household equivalents at 2.5 persons per household. |
| Cost the full weekly roster and revalue stock at economic break-even | The grid changes from 117 cash and 70 economic cases to 15 and four, using the candidate's walking reach. These counts are conditional scenarios. |
| Clarify candidate and shortlist criteria | The selected mapped point has two road neighbours. Two screened nodes tie at 800 m and another candidate performs better at 400 m. |
| Correct map symbols and projection labelling | Unresolved and sparse classes shown separately. Small multiples use a common mapped context. EPSG:32755 is WGS 84 / UTM zone 55S. |

The [publication notice](publication/correction-notice.md) includes the earlier public values. The text package is separate from the frontend patches.
