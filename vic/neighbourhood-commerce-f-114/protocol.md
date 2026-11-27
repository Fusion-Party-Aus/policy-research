# Research protocol

> **Research — not adopted Fusion policy**

Version 1.0 · 27 November 2026 AEDT · written before the spatial and permit analyses were run. Amendments are recorded at the end with reasons.

## 1. Question and decision use

**Guiding question:** what is preventing ordinary suburban neighbourhoods from becoming complete neighbourhoods?

**Bounded question for this study:** why are small, distributed convenience shops scarce in contemporary residential estates in the City of Melton, given that the planning system appears to permit them?

The decision this research informs is which interventions — regulatory, subdivision-design, fiscal or commercial — would materially improve everyday walking access to groceries and basic services. It is not to defend an existing Fusion policy position.

## 2. Competing hypotheses

These are treated as rivals, not as a list to confirm.

| ID | Hypothesis | Mechanism | What would falsify or weaken it |
| --- | --- | --- | --- |
| H1 | **Statutory permission** — small shops are lawful but require a discretionary permit that is uncertain, slow or condition-heavy. | Approvals impose transaction costs and risk; lenders and small operators avoid discretionary processes. | Evidence that convenience shops are as-of-right, or that permits are routinely granted quickly with light conditions, or that no one applies. |
| H2 | **Private restrictions** — covenants, section 173 agreements or design guidelines prohibit or deter non-residential use. | Registered restrictions bind later owners and override zoning permissiveness in practice. | Title/plan evidence showing no relevant restriction, or evidence that restrictions are routinely varied. |
| H3 | **Subdivision and urban design** — estates allocate no small, serviced, street-facing commercial lots; the only commercial land is consolidated into activity centres. | Without a deliverable site, a permitted use has nowhere to go. | Evidence of abundant small commercial-zoned/vacant lots in walkable locations, or shops operating from converted dwellings. |
| H4 | **Commercial economics** — catchment size, rents, construction costs, labour and competition make small stores unviable regardless of planning. | Below a threshold of nearby households and turnover, a store cannot cover fixed costs. | Evidence that comparable catchments support stores elsewhere, or that stores are profitable but blocked. |
| H5 | **Neighbourhood maturity** — new estates lack population, income and passing trade; shops arrive later. | Retail follows rooftops with a lag; comparing new to old areas without a lag is misleading. | Evidence that older areas retain shops that new areas never had, after controlling for population and income; or that new estates remain shopless well after maturity. |
| H6 | **Retail consolidation and online substitution** — consumer behaviour and chain economics have reduced demand for tiny stores everywhere, not only in new estates. | The corner store declined nationally for reasons unrelated to estate design. | Evidence that small-store numbers are stable or growing in comparable established areas, or that new estates are an outlier after national trends. |
| H7 | **Measurement artefact** — shops exist but are missing from OSM/business data, or are classified as cafés, petrol stations or home businesses. | Apparent scarcity is a data artefact. | Field/source triangulation confirming absence, or finding the missing shops in another dataset. |

**Working position:** H4 and H5 are likely necessary conditions; H1–H3 may be sufficient to suppress the small number of marginal ventures that would otherwise test the market. The study is designed to distinguish "no business case" from "business case blocked".

## 3. Operational definitions

- **Neighbourhood convenience shop:** a land use meeting the planning definition of *convenience shop* (building with leasable floor area ≤240 m², selling food, drinks and other convenience goods), or a small independent grocer ≤240 m². Excludes supermarkets >240 m², petrol stations, restaurants and cafés whose primary function is prepared food.
- **Everyday groceries:** a shop selling a basic staple basket (bread, milk, eggs, fruit/vegetables, canned goods, toiletries). Supermarkets and convenience shops qualify; cafés and pharmacies do not.
- **Distributed amenity:** a qualifying shop that is not inside a designated activity centre or a shopping-centre development, and is accessible from the residential street network without crossing a barrier (freeway, railway without crossing, waterway without bridge).
- **Established area:** residential area substantially subdivided before 2000, verified by zoning history and 2016 built-up extent, not by suburb name alone.
- **Contemporary area:** residential area substantially subdivided after 2005, verified by precinct structure plan boundary, Urban Growth Zone application and 2016→2021 population growth.
- **Walkable access:** shortest path along the pedestrian network (footpaths, shared paths, residential streets, permitted crossings) within the stated distance. Straight-line distance is reported only as a sensitivity check.
- **Population-weighted access:** the share of residents in an area for whom at least one qualifying shop is within the threshold distance, weighted by ABS SA1 usual resident population.

## 4. Geographic and temporal scope

- **Primary:** City of Melton. Established: Melton, Melton South, Melton West, established Brookfield. Contemporary: Strathtulloh, Cobblebank, Weir Views, Thornhill Park, Atherstone and comparable estates within the Toolern and Melton East precincts.
- **Comparison:** one or two other Victorian growth municipalities only if the Melton evidence cannot separate local from systemic causes. Selection must be justified by similar age, density and income, not convenience.
- **Temporal:** current planning scheme as at 27 November 2026; historical zoning and subdivision from 1970 onward where documents are available; permit evidence as far back as public registers allow.
- **Exclusions:** regional towns outside the urban growth boundary; industrial and rural land; shops whose primary trade is not everyday groceries.

## 5. Data requirements and sources

| Domain | Required data | Source | Status |
| --- | --- | --- | --- |
| Statutory | Current zone tables, definitions, parking, home-business provisions | Melton Planning Scheme via Victorian planning API (C255melt) | Acquired |
| Statutory | Toolern PSP objectives and Local Convenience Centre guidance | VPA, amended February 2026 (C232melt) | Acquired |
| Statutory | Local activity-centre policy | Melton Planning Scheme clauses 11.03-1L-01/02, 02.04 | Acquired |
| Spatial | Zone polygons for Melton | Vicmap Planning WFS (CC BY 4.0) | Acquired |
| Spatial | Pedestrian network | OpenStreetMap via Overpass (ODbL) | Acquired |
| Spatial | Amenity locations | OpenStreetMap POIs; field/source triangulation for gaps | Partly acquired |
| Population | SA1 usual resident population, 2021 | ABS Census DataPacks (CC BY 4.0) | Acquired |
| Population | SA1 boundaries, 2021 | ABS ASGS GDA2020 | Acquired |
| Population | 2016 SA1 population for growth classification | ABS 2016 DataPacks | Pending |
| Permits | Planning permit applications and outcomes | Melton City Council register; Planning Panels Victoria; VCAT | Not publicly retrievable in bulk; request drafted |
| Private law | Covenants and s 173 agreements | Land titles (paid), plan of subdivision, Council | Not acquired; paid access not authorised |
| Commercial | Rents, fit-out costs, margins, turnover | Published retail benchmarks, ABS Retail Trade, industry data | Partly acquired; assumptions documented |

## 6. Methods

1. **Doctrinal regulatory analysis.** Read the current ordinance and the incorporated PSP. Build a decision tree for a representative residential lot. Check each possible land-use characterisation (convenience shop, shop, retail premises, food and drink premises, home-based business) against the zone table, definitions, parking, notice and review. Verify whether the PSP and local policy conflict, and whether they can operate concurrently.
2. **Historical-institutional comparison.** Trace zoning, subdivision and approval instruments for one established and one contemporary area. Examine whether existing shops were purpose-built, infill or dwelling conversions. Where titles are unavailable, record the gap.
3. **Spatial accessibility.** Build a pedestrian graph from OSM. Snap POIs and SA1 population-weighted centroids. Compute network shortest-path distances to the nearest qualifying shop. Aggregate by area at 200/400/800/1,000/1,600 m. Report absolute and population-normalised results. Test sensitivity to straight-line distance, POI inclusion rules and graph simplification.
4. **Permit audit.** Attempt structured retrieval from public registers. If bulk records are unavailable, use a bounded keyword search and record the sampling frame. Do not infer zero applications from an inaccessible register.
5. **Commercial feasibility.** Build a transparent monthly model for five formats. Use stated assumptions, a base case and low/high sensitivity. Report break-even households and turnover. Do not present the model as a valuation or investment recommendation.
6. **Matched comparison.** Compare SA1s or small areas matched on population density, median household income, household size and distance to the nearest activity centre. Use development era as the exposure. Report standardised differences before and after matching; do not run a regression that the sample cannot support.
7. **Adversarial review.** A separate review pass challenges each causal claim, lists confounders, and states what evidence would overturn it.

## 7. Confounders and identification limits

Known confounders: population and density; household income and car ownership; age structure; distance to a metropolitan/neighbourhood activity centre; retail competition; land values; construction costs; labour costs; developer incentives and staging; private covenants; consumer preferences and online shopping; differences in travel behaviour; measurement error in OSM.

The design is **cross-sectional and observational**. Planning regimes are not randomly assigned; estates are selected by developers and approved in sequence. No credible instrument or policy discontinuity has yet been identified. Therefore:

- The study can establish **legal possibility**, **spatial pattern** and **commercial plausibility**.
- It can narrow the set of explanations by showing which are inconsistent with the evidence.
- It **cannot** estimate a causal effect of zoning on shop counts without stronger identification. Any causal language will be labelled a hypothesis.

## 8. Evidence-quality criteria

- **Verified:** primary instrument or official dataset read directly, with clause/page/URL and date.
- **Corroborated:** two independent sources agree, at least one primary.
- **Indicative:** single credible secondary source or model output with stated assumptions.
- **Hypothesis:** plausible mechanism not yet tested.
- **Unresolved:** evidence missing or inaccessible.

Legal conclusions are stated as the analyst's reading of the instrument, not as legal advice. Commercial conclusions are modelled scenarios, not forecasts.

## 9. Bias controls

- Record disconfirming evidence in the hypothesis register, not only supporting evidence.
- Prefer primary instruments over summaries, media and prior AI output.
- Do not treat OSM absence as real-world absence without triangulation.
- Do not compare whole suburbs without checking that the suburb is a valid proxy for development age.
- Do not select comparison areas after seeing the outcome.
- Disclose all modelling assumptions and run sensitivities on the assumptions that matter most.
- Do not purchase documents or contact stakeholders without authorisation.

## 10. Conditions for revising conclusions

Conclusions will be revised if any of the following is found:

- A zone or overlay makes convenience shops as-of-right in the study areas, or prohibits them outright.
- Registered covenants in contemporary estates expressly prohibit non-residential use and are enforced.
- OSM undercounts shops by a margin large enough to erase the measured difference.
- Permit records show a high, fast approval rate with light conditions, undermining H1.
- A matched comparison finds no accessibility difference after controlling for population and income, undermining the premise.
- Commercial modelling shows viable stores at catchments that exist in the study areas, undermining H4.

## 11. Amendments

| Version | Date | Change | Reason |
| --- | --- | --- | --- |
| 1.0 | 27 Nov 2026 | Protocol established | Before spatial analysis. |
