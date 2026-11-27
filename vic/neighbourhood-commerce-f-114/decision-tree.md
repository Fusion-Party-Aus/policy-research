# Statutory decision tree: a small shop on a residential lot

> **Research — not adopted Fusion policy.** This is an analyst's reading of the Melton Planning Scheme as at 27 November 2026 (Amendment C255melt). It is not legal advice. A real application depends on the parcel, overlays, covenants and the responsible authority's view.

## 1. The short answer

A small convenience shop is **not prohibited** in the General Residential Zone, the Neighbourhood Residential Zone or the Residential Growth Zone. It is a **Section 2, permit-required** use. In the Toolern precinct the Urban Growth Zone applies the General Residential Zone, so the same answer holds — but only where the proposal is generally in accordance with the incorporated Toolern Precinct Structure Plan.

Two constraints do most of the work:

1. **The 240 m² definition.** A *convenience shop* is a building with a leasable floor area of no more than 240 m² used to sell food, drinks and other convenience goods (clause 73.03). Above that, the use becomes a *shop* or *retail premises*, which is a different and more conditional row in the residential zone tables.
2. **Discretion, notice and review.** There is no exemption from notice or third-party review for a shop. A permit application is advertised under section 52 of the *Planning and Environment Act 1987* and objectors can seek review under section 82. That is a real risk premium for a marginal operator, even where the planning merits are good.

The Toolern PSP says Local Convenience Centres "may occur anywhere within residential areas to a maximum of 250sqm". The municipality-wide local policy says new Local Convenience Centres should be on a **connector road** with good pedestrian and cycle access, and only where there is a **physical gap** in the network. These are not contradictory prohibitions, but they pull in different directions and the 250 m² PSP figure does not fit the 240 m² statutory definition.

## 2. Decision tree

```mermaid
flowchart TD
    A[Proposed small shop on a residential lot] --> B{What is the land use characterisation?}
    B -->|Sells food, drinks and convenience goods, leasable area <=240 m2| C[Convenience shop]
    B -->|Sells goods or services, or hires goods, >240 m2| D[Shop / retail premises]
    B -->|Prepares and sells food for immediate consumption| E[Food and drink premises]
    B -->|Run from the dwelling by a resident, no goods for sale except goods made there| F[Home based business]
    B -->|Sells alcohol| G[Bottle shop]

    C --> H{Which zone applies?}
    H -->|GRZ| I[Section 2: permit required. No size condition in the table.]
    H -->|NRZ| J[Section 2: permit required, condition: leasable floor area <=80 m2]
    H -->|RGZ| K[Section 2: permit required. General shops also Section 2.]
    H -->|UGZ3 Toolern| L[Applied GRZ, but only if generally in accordance with the incorporated Toolern PSP]

    D --> M{GRZ or NRZ?}
    M -->|Yes| N[Section 2 row is conditioned on clause 53.23 affordable housing. Otherwise residual Section 2 'any other use'. Discretionary, but policy hostile.]
    M -->|RGZ| O[Shop is Section 2, subject to conditions. Retail premises Section 2.]

    E --> P[Section 2, permit required. Take-away has a transport-road condition.]
    F --> Q[Section 1, no permit, but the goods-for-sale limit means a real milk bar does not qualify.]
    G --> R[NRZ: prohibited. GRZ/RGZ: Section 2 or prohibited depending on table and condition.]

    I --> S{Buildings or works?}
    J --> S
    K --> S
    L --> S
    N --> S
    P --> S
    S -->|New building or works| T[Permit under clause 32.08-10 / 32.09-10. VicSmart generally unavailable for a combined new-shop application (cl 71.06-1).]
    S -->|Fit-out only, no building or works| U[No buildings-and-works permit, but the use permit still applies.]

    T --> V{Parking}
    U --> V
    V -->|Can provide the Table 1 requirement| W[No parking permit]
    V -->|Cannot, or wants a reduction| X[Separate permit under clause 52.06-3]

    W --> Y[Notice under s 52 and third-party review under s 82 apply. No exemption in cl 32.08-13 for a shop.]
    X --> Y
    Y --> Z[Decision against cl 32.08-14, cl 65, local policy 11.03, and the incorporated PSP where it applies]
    Z --> AA[Conditions: hours, noise, loading, waste, signage, lighting, car parking]
    AA --> AB[Building permit, occupancy permit, food business registration, accessibility]
```

## 3. Step-by-step

### Step 1 — Characterise the use correctly

| Characterisation | Definition | Consequence |
| --- | --- | --- |
| **Convenience shop** | Building with leasable floor area ≤240 m², used to sell food, drinks and other convenience goods; may hire convenience goods (cl 73.03). | Section 2 in GRZ, NRZ and RGZ. The core pathway. |
| **Shop** | Land used to sell goods or services, or hire goods; excludes food and drink premises, gambling, landscape supplies, manufacturing sales, markets, motor vehicle sales and postal agency (cl 73.03). | Broader than convenience shop; in GRZ/NRZ it is Section 2 only with the cl 53.23 condition, otherwise residual Section 2. In RGZ it is Section 2. |
| **Retail premises** | Land used to sell goods by retail or retail and wholesale, sell services, or hire goods (cl 73.03). | Parent category. The residential tables carve convenience shop and food and drink out of it. |
| **Food and drink premises** | Land used to prepare and sell food and drink for immediate consumption on or off the premises (cl 73.03). | Section 2; take-away has a transport-road condition. A café is not a convenience shop. |
| **Home based business** | Occupation carried on in a dwelling, or on land around it, by a resident (cl 73.03); cl 52.11-1 limits floor area, employees and goods for sale. | Section 1, no permit — but **goods may not be offered for sale unless made or serviced in the business** (online sales excepted). A retail milk bar cannot use this pathway. |

**Key finding:** the home-based business pathway, which is as-of-right, expressly excludes resale of bought-in groceries. The only lawful pathway for a real corner store is the discretionary convenience-shop permit. This is a structural gap in the "small business in a dwelling" idea.

### Step 2 — Read the zone table

**General Residential Zone (cl 32.08-2)**

- Convenience shop: Section 2, no size condition. The 240 m² definition is the boundary between a convenience shop and a shop/retail premises.
- Food and drink premises (other than convenience restaurant and take-away): Section 2.
- Retail premises other than convenience shop, food and drink, market and plant nursery: Section 2 **only if** associated with a cl 53.23 significant residential development with affordable housing. Otherwise the residual "any other use" Section 2 entry applies; it is not prohibited, but the specific condition signals policy resistance.
- Home based business: Section 1.

**Neighbourhood Residential Zone (cl 32.09-2)**

- Convenience shop: Section 2, **condition: leasable floor area must not exceed 80 m²**. This is a statewide VPP condition (VC237, 14 January 2025), not a Melton invention.
- The 80 m² cap is materially below the 240 m² convenience-shop definition. A 100 m² store in NRZ does not meet the Section 2 condition; it falls to the residual Section 2 entry (discretionary) rather than being automatically prohibited, but the specific condition is a strong signal.
- Bottle shop is prohibited in NRZ. Adult sex product shop is prohibited.

**Residential Growth Zone (cl 32.07-2)**

- Convenience shop: Section 2.
- Shop other than adult sex product shop, bottle shop and convenience shop: Section 2, with a condition that the land be within 100 m of a commercial zone or Mixed Use Zone, on the same street frontage.
- This is the most permissive of the three residential zones for small retail, but it applies to a small share of the study area.

**Urban Growth Zone Schedule 3 — Toolern (cl 37.07-s3)**

- Table 1 applies the General Residential Zone to land shown as Residential.
- Clause 2.2 applies the GRZ use, subdivision and buildings/works provisions **only when the use or development is carried out or proposed generally in accordance with the incorporated Toolern PSP**.
- Clause 2.3 then lists specific Section 1 and Section 2 uses. "Any use listed in Section 1 of the applied zone" is Section 1. A convenience shop is Section 2 in the GRZ, so it remains permit-required.
- The PSP's Local Convenience Centre guidance therefore operates as a policy and design expectation inside a discretionary permit, not as an as-of-right entitlement.

### Step 3 — Buildings and works

Clause 32.08-10 (and 32.09-10) requires a permit to construct a building or carry out works for a Section 2 use.

A **VicSmart** class exists for buildings and works not associated with a dwelling, primary school or secondary school, with an estimated cost up to **$150,000**, where specified Clause 54 standards are met (side and rear setbacks, walls on boundaries, daylight, north-facing windows, overshadowing, overlooking, solar systems). VicSmart applications are exempt from notice and third-party review (cl 71.06-2).

**But a new shop will not usually qualify.** Clause 71.06-1 makes an application VicSmart only if a permit is required *only* under the provisions specified as VicSmart, and not under any other provision. A new convenience shop needs a use permit under cl 32.08-2, which is not a VicSmart provision. A combined use-and-buildings application is therefore not VicSmart. A separate buildings-only application might qualify after the use is approved, but that adds a second application rather than removing the discretionary use decision.

### Step 4 — Parking

Clause 52.06-5 Table 1 sets the requirement for a *shop* at 4 spaces per 100 m² leasable floor area in Category 1, 2 in Category 2, 0–2 in Category 3 and a maximum of 1 in Category 4. The applicable category is read from the Car Parking Requirement Maps (2025). The maps were not available as an open dataset in this study, so the category for each Melton parcel must be checked on VicPlan.

- A 100 m² shop at 2 spaces per 100 m² needs 2 spaces. On a typical 300–500 m² residential lot that is feasible but consumes most of the site.
- A reduction, including to zero, requires a separate permit under cl 52.06-3.
- The parking requirement is a **second discretionary decision** stacked on the use and buildings approvals. For a marginal store, this is a real fixed cost and delay.

### Step 5 — Notice and review

Clause 32.08-13 exempts certain residential applications (subdivision of existing dwellings, one dwelling, small second dwelling, two or more dwellings meeting specified standards) from notice, decision and review requirements. **There is no equivalent exemption for a convenience shop.**

Section 52 of the *Planning and Environment Act 1987* requires notice of a permit application. Section 82 gives objectors review rights to VCAT. The applicant can appeal a refusal or failure to decide (ss 77, 79).

This matters for the causal story: even a high probability of approval carries a low-probability, high-cost tail. A neighbour objection can add months and tens of thousands of dollars. That is a deterrent before application, not only a refusal after it.

### Step 6 — Decision guidelines

Clause 32.08-14 requires the responsible authority to consider, for non-residential use and development:

- compatibility with residential use;
- whether the use generally serves local community needs;
- scale and intensity;
- design, height, setback and appearance;
- landscaping;
- car and bicycle parking and access;
- loading and refuse;
- traffic safety, efficiency and amenity effects.

Clause 65 adds the Municipal Planning Strategy and Planning Policy Framework. Local policy 11.03-1L-01 supports corner stores in Local Convenience Centres. Policy 11.03-1L-02 supports new Local Convenience Centres where there is a **physical gap**, the floor area is **reasonable**, the site is on a **connector road**, and there is **good pedestrian and cycle access**. The Toolern PSP adds a design expectation of mixed-use live/work buildings in a small main-street environment, and says Local Convenience Centres are encouraged outside designated activity centres and may occur anywhere in residential areas up to 250 m².

### Step 7 — Conditions and downstream approvals

Typical conditions: trading hours, noise limits, odour and waste, loading and delivery times, car parking and access, landscaping, signage, lighting, and limits on floor area or product lines. Downstream: building permit, occupancy permit, food business registration under the Food Act 1984, accessibility under the Disability Discrimination Act 1992 and the NCC, and trade waste agreements.

## 4. Permitted, discretionary and prohibited

| Use | GRZ | NRZ | RGZ | UGZ3 (Residential) |
| --- | --- | --- | --- | --- |
| Convenience shop ≤80 m² | Discretionary | Discretionary (meets condition) | Discretionary | Discretionary (applied GRZ) |
| Convenience shop 80–240 m² | Discretionary | Discretionary via residual entry; specific condition not met | Discretionary | Discretionary |
| Shop/retail premises >240 m² | Discretionary, policy-hostile | Discretionary, policy-hostile | Discretionary | Discretionary, policy-hostile |
| Home based business (no bought-in goods) | Permitted | Permitted | Permitted | Permitted |
| Bottle shop | Discretionary | Prohibited | Discretionary | Discretionary |
| Adult sex product shop | Prohibited | Prohibited | Prohibited | Prohibited |

## 5. The two apparent conflicts

**Toolern PSP vs municipality-wide policy.** The PSP says Local Convenience Centres "may occur anywhere within residential areas"; local policy 11.03-1L-02 says new centres should be on a connector road with good pedestrian and cycle access and only where there is a physical gap. These can operate concurrently: the PSP is a site-specific incorporated document and design expectation; the local policy is a scheme-wide decision guideline. In practice the local policy narrows the PSP's "anywhere" language, and a permit applicant would need to address both. This is a genuine policy tension, not a statutory prohibition.

**250 m² vs 240 m².** The PSP contemplates up to 250 m² of combined retail and commercial floor space; the VPP definition of convenience shop stops at 240 m². A 250 m² proposal steps outside the convenience-shop definition and into the shop/retail-premises row, with different conditions. This is a real drafting inconsistency. It is small in area terms but large in regulatory category.

## 6. What the decision tree does not decide

- Whether a particular parcel is affected by a Development Plan Overlay, Design and Development Overlay, Heritage Overlay, Parking Overlay or a registered restrictive covenant.
- Whether the land is in a bushfire or flood overlay.
- Whether the responsible authority would exercise discretion favourably on the day.
- Whether the business is commercially viable (see [feasibility.md](feasibility.md)).

Those are parcel-specific and, for covenants, require a title search that was outside this study's authorisation.

## 7. Sources

- Melton Planning Scheme, clauses 32.07, 32.08, 32.09, 37.07 (including Schedule 3), 52.06, 52.11, 73.03, 73.04; Amendment C255melt, gazetted 26 November 2026. Retrieved via the Victorian planning scheme API, 27 November 2026.
- Toolern Precinct Structure Plan, amended February 2026 (Amendment C232melt), section 4.3. VPA.
- *Planning and Environment Act 1987* (Vic), ss 52, 60, 61, 77, 79, 82; authorised version 050.
- Melton Planning Scheme local policies 11.03-1L-01 and 11.03-1L-02.
