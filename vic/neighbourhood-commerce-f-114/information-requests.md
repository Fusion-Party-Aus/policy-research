# Outstanding information requests

> **Research — not adopted Fusion policy.** These requests are drafted for authorisation. None has been sent.

## 1. Melton City Council — planning permit register

**Requested:** An extract of planning permit applications for the period 1 January 2010 to 30 June 2026 where the application:

- proposed a use in the *convenience shop*, *shop*, *retail premises*, *food and drink premises* or *home based business* categories; or
- included the words "convenience", "milk bar", "general store", "corner store", "cafe", "takeaway", "grocer" or "supermarket" in the description; and
- was located in the suburbs of Melton, Melton South, Melton West, Brookfield, Strathtulloh, Cobblebank, Weir Views or Thornhill Park.

**Fields:** application number; lodgement date; decision date; address (or SA1/parcel identifier if address is confidential); zone and overlays; proposed use and floor area; application type (use, buildings and works, both); decision (grant/refuse); conditions relevant to hours, floor area, parking, loading and signage; number of objections; VCAT appeal number and outcome; whether the permit was acted on (if recorded).

**Purpose:** to distinguish "no applications" from "applications refused or abandoned", and to measure processing time and condition burden against other Section 2 uses.

**Format:** CSV or XLSX, one row per application. If address-level data cannot be released, aggregated counts by suburb, year and outcome are still useful.

**Why it cannot be substituted:** the Council's public planning register returned HTTP 403 to automated access, and no bulk open dataset was found on data.vic. The register is the only complete local source.

## 2. Melton City Council — food premises register

**Requested:** The current register of food premises under the *Food Act 1984*, with:

- business name;
- address (or suburb and street if address is confidential);
- premises type (supermarket, convenience store, café, takeaway, bakery, butcher, mobile);
- registration status (registered, suspended, cancelled);
- registration date and last inspection date.

**Purpose:** an independent list of food businesses to validate the OSM/Overture inventory, especially cafés, bakeries and convenience stores that sell food. This is the most direct way to measure directory completeness.

**Format:** CSV or XLSX.

**Privacy:** no proprietor names or personal information are requested.

## 3. Melton City Council — s 173 agreements and development approvals

**Requested:** A list of section 173 agreements, development plan approvals and subdivision permits for the study suburbs since 2000 that contain:

- restrictions on commercial or retail use;
- design guidelines that apply to non-residential use;
- obligations to deliver a commercial site or shop;
- timeframes for delivery of activity centres.

**Fields:** agreement/permit reference; date; land affected (parcel or PSP precinct); relevant clause; whether the obligation has been discharged.

**Purpose:** to test H2 (private restrictions) and H3 (site delivery). We are not asking for the full agreements if only the relevant clauses can be provided.

## 4. Land Use Victoria — title and covenant sample

**Requested:** A quoted price for title searches for a stratified random sample of 30 residential lots in each of Strathtulloh, Cobblebank, Weir Views and Thornhill Park, plus 30 in Melton West as a control.

**Purpose:** to read registered restrictive covenants and any s 173 agreement recorded on title. This is the only way to test whether private restrictions prohibit or deter commercial use.

**Status:** title searches are paid. No purchase will be made without authorisation. If a bulk data product or Council-held copy is available, that is preferred.

## 5. Victorian Planning Authority — commercial land delivery in Toolern

**Requested:** A table of every commercial or mixed-use site in the Toolern PSP, with:

- PSP land-use designation (Local Convenience Centre, Neighbourhood Activity Centre, Metropolitan Activity Centre, Mixed Use);
- parcel identifier and area;
- applied zone;
- planning permit status;
- delivery status (vacant, under construction, operating);
- any obligation or agreement requiring delivery.

**Purpose:** to measure planned versus delivered commercial floorspace and to test whether Local Convenience Centre sites were delivered. This directly addresses the "planned but undelivered" question in the brief.

## 6. Department of Transport and Planning — Car Parking Requirement Maps

**Requested:** A machine-readable version of the 2025 Car Parking Requirement Maps, or a parcel-level lookup for the study area, showing the parking category (1–4) that applies to each parcel.

**Purpose:** to resolve the parking requirement for a convenience shop and the need for a separate parking-reduction permit. The maps were not available as open data.

## 7. Department of Transport and Planning — planning permit activity data

**Requested:** Small-area or LGA-level planning permit activity data for Melton, 2010–2026, with application type, use category, decision and processing time.

**Purpose:** if Council cannot supply the register, this is the next-best source. It may not identify convenience shops specifically, but it can establish base rates for Section 2 applications.

## 8. ABS — 2026 Census small-area data

**Requested:** When released, SA1-level 2026 Census population and dwelling counts for the study area.

**Purpose:** to replace the 2021-based allocation with an observed 2026 denominator and to validate the address-based method. This is a waiting request, not an access constraint.

## 9. Field validation

**Requested:** Authorisation for a half-day field visit to Strathtulloh, Cobblebank, Weir Views and Melton West to:

- confirm the trading status and format of the 99 grocery records in the validation table;
- measure or estimate the floor area of the standalone convenience stores;
- observe pedestrian crossings, footpath continuity and barriers on the routes the model treats as walkable.

**Purpose:** the largest remaining uncertainty is amenity and network ground truth. A field visit would resolve both. It requires travel and staff time, so it is an authorisation decision, not a routine research step.

## Priorities after the independent audit, 28 November 2026

These are proposed requests. No new contact has been made.

1. Ask Council and DTP how an 80 m² single convenience shop on applied GRZ land is assessed under the Toolern PSP, clauses 11.03-1L-01 and 11.03-1L-02, UGZ3 notice requirements, and the parcel's parking category. Ask what would trigger different treatment if the proposal were a multi-tenant centre.
2. Request dated permit histories and planning register records for grocery and convenience uses, including refusals, withdrawals, advertised applications and any pre-application records Council can share. Seek approved plans showing currently usable entrances, centre staging and recorded subdivision restrictions.
3. Request an appropriately licensed, dated extract of food-premises addresses and business types for the study and buffer areas. Verify named high-influence and ambiguous businesses independently and check missing small grocers in both cohorts.
4. Seek pedestrian crossings, footpaths, access barriers and completion dates from the relevant road authorities. Compare actual entrances at existing retailers and realistic frontages near the scenario node.
5. Seek anonymised transaction, basket and roster data, comparable lease quotes, fit-out and utility estimates, and local occupancy information. These inputs would narrow the current commercial uncertainty more than extending the unweighted scenario grid.
