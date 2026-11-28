# Sources and verification

> **Research — not adopted Fusion policy**

Retrieval date for all web sources is **27 November 2026** unless stated. "Read scope" records how much of the document was actually inspected.

## 1. Primary regulatory instruments

| ID | Document | Publisher | Effective date | Read scope | URL | Limitations |
| --- | --- | --- | --- | --- | --- | --- |
| S1 | Melton Planning Scheme, clause 32.08 General Residential Zone | Department of Transport and Planning (DTP) | Scheme Amendment C255melt, gazetted 26 Nov 2026 | Full clause, table of uses, schedules 1 | `https://planning-schemes.app.planning.vic.gov.au/Melton/ordinance`; API `https://api.app.planning.vic.gov.au/planning/v2/schemes/melt/ordinances/22420786` | API returns current scheme; historical versions not inspected |
| S2 | Melton Planning Scheme, clause 32.09 Neighbourhood Residential Zone | DTP | C255melt | Full clause and table of uses | API `.../ordinances/22420810`; s2 table `22420812` | 80 m² condition is VPP-wide (VC237), not local |
| S3 | Melton Planning Scheme, clause 32.07 Residential Growth Zone | DTP | C255melt | Full clause and table of uses | API `.../ordinances/22420764`; table `22420766` | — |
| S4 | Melton Planning Scheme, clause 37.07 Urban Growth Zone and Schedule 3 (Toolern) | DTP | C255melt | Clause, Schedule 3 sections 2.1–2.5 and 6.0 | API `.../ordinances/22421071`, `22421114` | Applied zone tables read; Plan 2 map not georeferenced |
| S5 | Melton Planning Scheme, clause 52.06 Car parking | DTP | C255melt | Clauses 52.06-1 to -7, Table 1 | API `.../ordinances/22421798` | Car Parking Requirement Maps not available as open data; category per parcel unresolved |
| S6 | Melton Planning Scheme, clause 52.11 Home based business | DTP | C255melt | Full clause | API `.../ordinances/22421837` | — |
| S7 | Melton Planning Scheme, clause 73.03 Land use terms | DTP | C255melt | Definitions of convenience shop, shop, retail premises, food and drink premises, home based business | API `.../ordinances/22422518` | — |
| S8 | Melton Planning Scheme, clauses 11.03-1L-01 and 11.03-1L-02 Activity centres / New activity centres | DTP / Melton City Council | C255melt | Full clauses | API `.../ordinances/22420544`, `22420545` | Local policy; not an incorporated document |
| S9 | Melton Planning Scheme, clause 02.03-7 Economic development; 02.04 Activity centres plan | DTP / Melton | C255melt | Clause text | API `.../ordinances/22420519`, `22420526` | Activity centres plan map not extracted |
| S10 | Victorian Planning Provisions, clause 32.09-2 | DTP | Amendment VC237, 14 Jan 2025; scheme VC322 | Table of uses | API `.../schemes/vpp/ordinances/22124596` | Confirms 80 m² NRZ condition is statewide |
| S11 | *Planning and Environment Act 1987* (Vic) | Victorian Government | Authorised version 050 | ss 52, 60, 61, 77, 79, 82 | `https://content.legislation.vic.gov.au/sites/default/files/863d89a1-f75d-37ef-b4fb-f7c8bda10f60_87-45a050.pdf` | Section history read from annotations; no case law |
| S12 | Toolern Precinct Structure Plan, amended February 2026 (Amendment C232melt) | Victorian Planning Authority | Gazetted 8 May 2026 | Section 4.3 and Local Convenience Centre table; keyword search of full text | `https://vpa-web.s3.ap-southeast-2.amazonaws.com/wp-content/uploads/2026/08/Toolern-Precinct-Structure-Plan-including-Toolern-Native-Vegetation-Precinct-Plan-Victorian-Planning-Authority-July-2011-Amended-February-2026_Part1.pdf` (and Part 2) | Plan 9 and design maps not digitised; exact page references are to PDF pages, not printed page numbers |
| S13 | VPA Toolern project page | VPA | Current at retrieval | Full page | `https://vpa.vic.gov.au/project/toolern/` | Confirms amendment history and document links |

## 2. Spatial and population data

| ID | Dataset | Publisher | Effective date | Read scope | URL | Licence / limitation |
| --- | --- | --- | --- | --- | --- | --- |
| D1 | Vicmap Planning — Planning Scheme Zone Polygon (`plan_zone`) | DTP / Vicmap | Current at retrieval | 340 polygons in Melton LGA query | `https://opendata.maps.vic.gov.au/geoserver/wfs?service=WFS&version=2.0.0&request=GetFeature&typeName=open-data-platform:plan_zone` | CC BY 4.0. UGZ polygon carries no applied-zone schedule; commercial applied zones not separately mapped |
| D2 | Vicmap Address | DTP / Vicmap | Current at retrieval | 205,426 approved and proposed points in bbox; 32,896 approved in study suburbs | `https://opendata.maps.vic.gov.au/geoserver/wfs?service=WFS&version=2.0.0&request=GetFeature&typeName=open-data-platform:address` | CC BY 4.0. Address point is a dwelling proxy, not a household count; `pfi_created` is a parcel/address creation date, not a completion certificate |
| D3 | ABS 2021 Census G01, SA1, Victoria | ABS | 2021 Census | Total persons column | `https://www.abs.gov.au/census/find-census-data/datapacks/download/2021_GCP_SA1_for_VIC_short-header.zip` | CC BY 4.0. Usual resident population; 2021 vintage |
| D4 | ABS ASGS 2021 SA1 boundaries, GDA2020 | ABS | 2021 | All SA1s in bbox | `https://www.abs.gov.au/statistics/standards/australian-statistical-geography-standard-asgs/edition-3-july-2021-june-2026/access-and-downloads/digital-boundary-files/SA1_2021_AUST_SHP_GDA2020.zip` | CC BY 4.0 |
| D5 | ABS ASGS 2021 Suburbs and Localities boundaries, GDA2020 | ABS | 2021 | Study SALs | `https://www.abs.gov.au/statistics/standards/australian-statistical-geography-standard-asgs/edition-3-july-2021-june-2026/access-and-downloads/digital-boundary-files/SAL_2021_AUST_GDA2020_SHP.zip` | CC BY 4.0 |
| D6 | ABS Regional Population 2024–25, Table 1 (SA2 ERP 2001–2025) | ABS | 30 June 2025; released 31 Mar 2026 | SA2 ERP 2021 and 2025 | `https://www.abs.gov.au/statistics/people/population/regional-population/2024-25/32180DS0003_2001-25.xlsx` | CC BY 4.0. ERP is for the whole SA2; allocation within SA2 assumes uniform household size |
| D7 | Melton LGA boundary | Vicmap / open-data WFS | Gazettal S370 2026 | One polygon | `https://opendata.maps.vic.gov.au/geoserver/wfs?service=WFS&version=2.0.0&request=GetFeature&typeName=open-data-platform:lga_polygon` | CC BY 4.0 |
| D8 | Vicmap Transport — Railway (`tr_rail`) | DTP / Vicmap | Current at retrieval | 193 features in bbox | `https://opendata.maps.vic.gov.au/geoserver/wfs?service=WFS&version=2.0.0&request=GetFeature&typeName=open-data-platform:tr_rail` | CC BY 4.0. Used for Figure 1 railway lines |
| D9 | Vicmap Transport — Railway Station (`vmlite_tr_rail_station`) | DTP / Vicmap | Current at retrieval | 8 stations in bbox | `https://opendata.maps.vic.gov.au/geoserver/wfs?service=WFS&version=2.0.0&request=GetFeature&typeName=open-data-platform:vmlite_tr_rail_station` | CC BY 4.0. Cobblebank is absent from this extract; added from OSM node 5219137783 |

## 3. Amenity data

| ID | Dataset | Publisher | Effective date | Read scope | URL | Licence / limitation |
| --- | --- | --- | --- | --- | --- | --- |
| A1 | OpenStreetMap POIs and pedestrian network | OpenStreetMap contributors | Base timestamp 2026-07-24T11:04:51Z; retrieved 27 Nov 2026 | 255 relevant POIs in bbox; 72,540-node walk graph | `https://overpass-api.de/api/interpreter`; query in `scripts/fetch_osm.py` | ODbL 1.0. Incomplete: 16.3% recall against Overture in study suburbs |
| A2 | Overture Maps Places, release 2026-11-18.0 | Overture Maps Foundation | Release 2026-11-18.0; retrieved 27 Nov 2026 | 11,167 places in bbox; 1,034 relevant after filtering | `s3://overturemaps-us-west-2/release/2026-11-18.0/theme=places/type=place/*.parquet` | CDLA Permissive 2.0. Independent commercial dataset, not ground truth; operating status mostly null |
| A3 | Brookfield Convenience & Takeaway; Wilson Cafe | Client field observation via Google Maps | 27 Nov 2026 | Two named businesses | Not published | Used only as completeness checks; no private information published |
| A4 | OSM building footprints near POIs | OpenStreetMap contributors | Base timestamp as A1 | Buildings within 80 m of each grocery POI | `https://overpass-api.de/api/interpreter` | ODbL. Footprint is not leasable floor area |
| A5 | Cobblebank railway station node | OpenStreetMap contributors | Retrieved 27 Nov 2026 | One node (5219137783) | Nominatim search; cached in `data/raw/osm_stations.json` | ODbL 1.0. Added because the Vicmap station extract omits Cobblebank |

## 4. Comparative and contextual sources

| ID | Document | Publisher | Date | Read scope | URL | Limitation |
| --- | --- | --- | --- | --- | --- | --- |
| C1 | *Overview of City Policies* (City Bureau) | MLIT Japan | Undated PDF, retrieved 2026 | Pages 14–17 on area classification and use districts | `https://www.mlit.go.jp/common/000997836.pdf` | English overview; does not set out the current floor-area limits by district |
| C2 | City Planning Act (Japan) | Japanese Law Translation | Current at retrieval | Not read in full | `https://www.japaneselawtranslation.go.jp/` | The precise shop-size limits in each district were not verified against the current Act. The Japan comparison is therefore indicative, not operative |

## 5. Sources sought but not obtained

| Item | Custodian | Why it matters | Status |
| --- | --- | --- | --- |
| Planning permit register, Melton City Council | Melton City Council | Application volumes, approval rates, processing times, conditions, refusals | Council website returned HTTP 403 to automated access; no bulk open dataset found. Request drafted in `information-requests.md` |
| Food premises register | Melton City Council | Independent list of food businesses, including cafés and convenience stores | No open dataset found; request drafted |
| Registered restrictive covenants and s 173 agreements | Land Use Victoria / Melton City Council | Whether private restrictions prohibit or deter commercial use | Title searches are paid; not authorised. Request drafted |
| Car Parking Requirement Maps (2025) | DTP | Parking category for each parcel | Not available as an open dataset; parcel-level check on VicPlan required |
| Melton Retail and Activity Centres Strategy (2014) | Melton City Council | The evidence base for the activity-centre hierarchy | Referenced in cl 17.02-1L; not retrieved |
| VCAT and Planning Panels Victoria decisions on convenience shops in Melton | VCAT / PPV | How discretion has been exercised | Not searched exhaustively; no claim of zero decisions |

## 6. Verification notes
- The planning scheme text was read from the **current** ordinance API, not from a search summary or an earlier AI-generated note. Clause numbers, table entries and amendment metadata were checked against the returned JSON.
- The NRZ 80 m² condition was checked against the statewide VPP ordinance, confirming it is not a Melton-specific invention.
- The Toolern PSP was read from the **amended February 2026** PDF linked by the VPA, not the 2011 or 2019 version.
- OSM and Overture are separate datasets with separate effective dates. Their counts are not treated as a time series.
- The two named businesses were supplied by the client from Google Maps. They are used as a completeness check, not as a verified trading record.
- No source was purchased. No stakeholder was contacted. No field visit was made.

## 7. Typography and visualisation software

| Item | Source | Version | Licence |
| --- | --- | --- | --- |
| Newsreader typeface | Google Fonts, Production Type / David Jonathan Ross | Variable font, retrieved 27 Nov 2026 | SIL Open Font License 1.1; `assets/fonts/OFL-Newsreader.txt` |
| Outfit typeface | Google Fonts, Smartsheet / Rodrigo Fuenzalida | Variable font, retrieved 27 Nov 2026 | SIL Open Font License 1.1; `assets/fonts/OFL-Outfit.txt` |
| Space Mono typeface | Google Fonts, Colophon Foundry | Regular, retrieved 27 Nov 2026 | SIL Open Font License 1.1; `assets/fonts/OFL-SpaceMono.txt` |
| GeoPandas | Open-source geospatial library | 1.2.0 | BSD 3-Clause |
| Matplotlib | Open-source plotting library | 3.11.2 | PSF-based |
| OSMnx | Open-source street-network library | 2.1.2 | MIT |
| Shapely / PyProj | Open-source geometry and projection libraries | 2.2.0 / 3.7.2 | BSD / MIT |
| Pillow | Image export and WebP encoding | 13.0.0 | HPND |

The visualisation stack is open source and locally installed. No paid mapping, tile, font or illustration service is used.

## Independent verification, 28 November 2026

See the [evidence register](audit/evidence-register.csv) and [statutory verification](audit/statutory-verification.md) for current citations, checked passages and gaps. The original Act citation above was superseded. Use the Victorian Government's [version 168](https://www.legislation.vic.gov.au/in-force/acts/planning-and-environment-act-1987/168) for the audit date. Use the [independent retailer sample](audit/amenity-sample.csv) and the exact input hashes in the [baseline manifest](audit/replication/baseline.json).
