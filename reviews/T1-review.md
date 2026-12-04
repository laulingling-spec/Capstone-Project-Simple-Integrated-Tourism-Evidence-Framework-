# Review: T1 Evidence Map

**Reviewer:** a different model from the one that builds T1, given the ticket, the brief, ARCHITECTURE.md, `checks/validate.py` and (for the draft review) the diff and the files.
**Date:** 4 December 2026

## Agreed at the start of T1

- **Structure:** `sources.csv`, `excluded.csv` and `gaps.csv` with the columns in ARCHITECTURE.md sections 4.1, 4.2 and 4.5, unchanged. Agreed by the owner on 4 December 2026.
- **Additional official bodies:** Bank Negara Malaysia (`bnm.gov.my`) and the Civil Aviation Authority of Malaysia (`caam.gov.my`). Agreed by the owner on 4 December 2026. The Ministry of Transport was offered and not chosen. Malaysia Airports Holdings is a listed company and is not cited.

## Ticket review

Read cold before the build. Three blocking, seven should-fix and two notes. All resolved below. The resolutions are the working rules the builder follows; the draft review checks them.

| # | Severity | Finding | Resolution |
|---|---|---|---|
| 1 | Blocking | "One row per series" is undefined, so rows could be per release, per table or per measure, and T2 indicators could map to over-broad rows. | **Fixed (working rule).** One row per published series: one release line from one custodian, with one frequency and one coverage. A release with both an annual national-and-state edition and a quarterly national edition is two rows. A row's lenses and policy questions are only those its measures directly answer (finding 5), so a T2 indicator's lens check stays meaningful. Several T2 indicators may come from one row. |
| 2 | Blocking | The additional bodies were not yet agreed or recorded, and the exact domains were not named. Some aviation figures come from Malaysia Airports (a company). | **Fixed.** Agreed by the owner on 4 December 2026 and recorded above, with domains `bnm.gov.my` and `caam.gov.my`. Each is added to `lists.csv` in the same change as its first row. Figures credited to Malaysia Airports or airlines are not mapped. |
| 3 | Blocking | "Checked in full" has no procedure, the review log has no format, and the outcome overclaims. | **Fixed (working rule).** For each custodian the builder walks its statistics index pages (release lists, publication pages, data portal) and searches its site for tourism, accommodation, travel and aviation releases. The "Release pages checked" table below logs each page with its date and result (mapped as S##, excluded, or nothing relevant). The claim is "the releases checked", not "all evidence that exists". Only published items count; release-calendar entries for future releases are not mapped. |
| 4 | Should fix | `latest_period` and `checked_on` could be filled from memory if a page cannot be opened. | **Fixed (working rule).** `checked_on` is set only on a day the page was opened and the period read from it. A series that cannot be opened and read goes to `excluded.csv` with "could not be verified on <date>", never into `sources.csv` from memory. |
| 5 | Should fix | Lens and policy-question tags have no criteria; T1 gap rows on a core lens will later count toward R10 and R13. | **Fixed (working rule).** A lens or policy question is tagged only if a measure in the series directly answers it. On gaps: ARCHITECTURE.md section 4.5 already says gap rows from T1, T2 and T3 form one list, so a T1 gap counting in T2 is intended. T2 re-reads each one before relying on it. |
| 6 | Should fix | The state-level boundary is unclear for mixed series (district, airport, single premises). | **Fixed (working rule).** A series published at national or state level is mapped with that coverage; any sub-state breakdown is noted and not used. A series published only below state level goes to `excluded.csv` ("below state level"). Registers of individual businesses are excluded as firm-level unless the custodian publishes counts by state. State totals are never derived from airport or district figures. |
| 7 | Should fix | The same figure appears under several custodians (arrivals, receipts, balance of payments travel, accommodation). | **Fixed (working rule).** The custodian is the body whose official page is cited. Where a body republishes another's series, the primary publisher's series is mapped and the repeat goes to `excluded.csv` as "duplicate of S##". |
| 8 | Should fix | Per-custodian pull requests risk clashing IDs; nothing checks that every listed custodian was actually covered. | **Fixed.** IDs are given in custodian order (DOSM, Tourism Malaysia, MOTAC, CAAM, BNM) on one branch. The work lands as one pull request with one commit per custodian, because this build has one working branch; each commit is small and reviewable on its own. The draft review confirms every custodian in `lists.csv` has at least one row in `sources.csv` or `excluded.csv`. "T1 merged" for T4 means this pull request. |
| 9 | Should fix | Some series publish no definition; `latest_period` is ambiguous; multi-year cycles have no frequency value. | **Fixed (working rule).** The definition is quoted or closely paraphrased from the custodian's own release or technical notes, and `notes` names the page it came from if that is not the row's `url`. If the custodian gives no definition anywhere, the row uses the custodian's own description of what the series measures and says so in `notes`. `latest_period` is the reference period, not the release date. A series on a multi-year or irregular cycle is `ad hoc`, with the cycle in `notes`. |
| 10 | Should fix | Domain check does not tie a URL to its custodian; state agencies and `data.gov.my` are undecided. | **Answered.** Only the five agreed bodies are mapped in T1; state agencies and `data.gov.my` are not added without the owner's approval. R05 stays domain-only (T0 review finding 8); the draft review confirms each row's URL is on its own custodian's domain. |
| 11 | Note | Wording: "in full" for three custodians only; T1 excludes international organisations, which the brief does not mention. | **Answered.** The same procedure (finding 3) applies to all five bodies. Excluding international organisations follows the owner's decision of 3 December 2026 that only Malaysian official bodies count. |
| 12 | Note | The proposed list is a start, not exhaustive; sustainability evidence is likely thin; the annual KPI report should be included only if public. | **Answered.** The index pages are walked (finding 3), not just the proposed list. Missing sustainability evidence is recorded as gap rows, not stretched from other series. Only publicly posted reports are mapped. |

## Release pages checked

All pages were opened on 4 December 2026. The cloud build environment could not reach `.gov.my` sites directly, so pages were read through a web-fetch tool; where a page or file could not be opened, that is stated. Result: S## = mapped in `sources.csv`; Excluded = row in `excluded.csv`; Index = page walked to find releases.

| Custodian | Page checked | Date checked | Result |
|---|---|---|---|
| DOSM | [National accounts release list](https://www.dosm.gov.my/portal-main/release-subthemes/national-accounts) | 4 Dec 2026 | Index: Tourism Satellite Account, Regional TSA Sabah and Sarawak, other satellite accounts |
| DOSM | [Tourism Satellite Account 2025](https://www.dosm.gov.my/portal-main/release-content/tourism-satellite-account-2025) | 4 Dec 2026 | S01 |
| DOSM | [TSA 2022 press statement](https://www.dosm.gov.my/site/downloadrelease?id=4e65dad2-8b83-11ed-96a6-1866daa77ef9&lang=English&admin_view=) | 4 Dec 2026 | Excluded (superseded) |
| DOSM | [Regional TSA Sabah 2025](https://www.dosm.gov.my/portal-main/release-content/regional-tourism-satellite-account-sabah-2025), [2023](https://www.dosm.gov.my/portal-main/release-content/regional-tourism-satellite-account-sabah-2023), [2022](https://www.dosm.gov.my/portal-main/release-content/regional-tourism-satellite-account-sabah) | 4 Dec 2026 | S02 (2022 page used for definitions; its technical notes link returned an error) |
| DOSM | [Regional TSA Sabah 2024](https://www.dosm.gov.my/portal-main/release-content/regional-tourism-satellite-account-sabah-2024) | 4 Dec 2026 | Excluded (superseded; server error) |
| DOSM | [Regional TSA Sarawak 2018](https://www.dosm.gov.my/portal-main/release-content/regional-tourism-satellite-account-sarawak-2018) | 4 Dec 2026 | S03 |
| DOSM | [Domestic Tourism Survey 2025](https://www.dosm.gov.my/portal-main/release-content/domestic-tourism-survey-2025) and [publication statement](https://www.dosm.gov.my/uploads/content-downloads/file_20260616121742.pdf) | 4 Dec 2026 | S04 |
| DOSM | [Domestic Tourism by State 2025](https://www.dosm.gov.my/uploads/release-content/file_20260915114144.pdf) | 4 Dec 2026 | S05 |
| DOSM | [DTS Q2 2026](https://www.dosm.gov.my/portal-main/release-content/malaysias-domestic-tourism-survey-q22026), [Q2 2026 media release](https://www.dosm.gov.my/uploads/release-content/file_20260923103501.pdf), [Q1 2026 infographic](https://www.dosm.gov.my/uploads/release-content/file_20260624102648.pdf) | 4 Dec 2026 | S06 |
| DOSM | [DTS Q2 2025 and annual 2024 by state](https://www.dosm.gov.my/portal-main/release-document-log?release_document_id=15977) | 4 Dec 2026 | Excluded (superseded) |
| DOSM | [Quarterly BOP Q3 2026](https://www.dosm.gov.my/portal-main/release-content/quarterly-balance-of-payments-q32026), [Q2 2026](https://www.dosm.gov.my/portal-main/release-content/quarterly-balance-of-payments-q22026) and [Q2 2026 publication](https://www.dosm.gov.my/uploads/release-content/file_20260814102125.pdf), [OpenDOSM BOP technical notes](https://open.dosm.gov.my/publications/technical-notes/bop-technotes) | 4 Dec 2026 | S07 |
| DOSM | [Economic Census 2023: Accommodation Services](https://www.dosm.gov.my/portal-main/release-content/economic-census-2023-accommodation-services-sector) | 4 Dec 2026 | S08 |
| DOSM | Site searches for tourism, accommodation, services and environment releases: [Volume Index of Services Q2 2026](https://www.dosm.gov.my/portal-main/release-content/volume-index-of-services-Q22026), [Services Statistics Q2 2025](https://v2.dosm.gov.my/uploads/release-content/file_20250808103841.pdf), [Compendium of Environment Statistics](https://www.dosm.gov.my/portal-main/release-content/compendium-of-environment-statistics-malaysia-2024), [TSA explainer](https://www.dosm.gov.my/uploads/content-downloads/file_20221107035221.pdf) | 4 Dec 2026 | Excluded (not tourism-specific, could not be opened, or concept note) |
| MOTAC | Site searches for statistics and licensing: [Statistics 2026](https://www.motac.gov.my/en/category/statistics-2026/), [Statistics 2025](https://www.motac.gov.my/en/category/statistik-2025/), [October 2026 homestay report](https://www.motac.gov.my/wp-content/uploads/2026/12/10.-Statistics-Report-as-of-October-2026.pdf), [Tourism licensing statistics June 2020](https://www.motac.gov.my/en/muat-turun/statistik-bahagian-pelesenan-pelancongan-jun-2020/) | 4 Dec 2026 | S13 (homestay pages are its only statistics categories); licensing page excluded |
| Tourism Malaysia | [Malaysia Tourism Statistics portal](https://data.tourism.gov.my/) and [market page](https://data.tourism.gov.my/?page_id=437) | 4 Dec 2026 | Index: arrivals dashboard, infographics, four publications |
| Tourism Malaysia | [Visitor Arrival Performance Jan–Sep 2026](https://data.tourism.gov.my/frontend/pdf/2026/infographics/Infographic_Visitor_Performance_Jan-Sept_2026.pdf) and [Jan–Jun 2026](https://data.tourism.gov.my/frontend/pdf/2026/infographics/Infographic_Visitor_Arrival_Performance_Jan_Jun_2026_Full.pdf) | 4 Dec 2026 | S09 |
| Tourism Malaysia | [Statistics in Brief 2024](https://data.tourism.gov.my/frontend/pdf/New_Final_Malaysia%20Tourism%20Statistics%20in%20Brief%202024.pdf) | 4 Dec 2026 | S10; flights table excluded (company source) |
| Tourism Malaysia | [Paid Accommodation Survey Jan–Jun 2026](https://data.tourism.gov.my/frontend/pdf/2026/hotel_survey/paid_accommodation/infografik_hotel%20_q2_2026_(v5).pdf) and [Jan–Dec 2025](https://data.tourism.gov.my/frontend/pdf/Infographic_paid_accommodation_performance_jan-dec2025.pdf) | 4 Dec 2026 | S11 |
| Tourism Malaysia | [Hotel Supply Statistics 2023](https://data.tourism.gov.my/frontend/pdf/Malaysia-Hotel-2023-Supply-Statistics.pdf) | 4 Dec 2026 | S12 |
| Tourism Malaysia | [Key Performance Indicators 2025](https://data.tourism.gov.my/frontend/pdf/2025/publications/kpi/kpi_2025_new.pdf) | 4 Dec 2026 | Excluded (compendium; later sections could not be read in full) |
| Tourism Malaysia | [Tourists Profile 2024](https://data.tourism.gov.my/frontend/pdf/Malaysia_Tourist_Profile_2024%20v2.pdf) | 4 Dec 2026 | Excluded (file returned an error) |
| Tourism Malaysia | [Domestic & Outbound Travel Behaviour 2025](https://data.tourism.gov.my/frontend/pdf/Malaysian%20Domestic%20&%20Outbound%20Travel%20Behavior%202025.pdf) | 4 Dec 2026 | Excluded (intentions survey) |
| MOTAC | [Homestay statistics 2026 index](https://www.motac.gov.my/en/category/download/malaysian-homestay-experience-program/homestay-experience-program-report/statistics-2026/) and [June 2026 report](https://www.motac.gov.my/wp-content/uploads/2026/07/6.-Statistics-Report-as-of-June-2026.pdf) | 4 Dec 2026 | S13 |
| MOTAC | [Check index](https://www.motac.gov.my/en/check/) and [Registered Hotel](https://www.motac.gov.my/en/kategori-semakan-new/registered-hotel/) | 4 Dec 2026 | Excluded (firm-level registers); the TOBTAB list page returned an error |
| MOTAC | [Tourism Policy and International Affairs Division](https://motac.gov.my/en/bahagian-dan-unit/tourism-policy-and-international-affairs-division/) | 4 Dec 2026 | Excluded (no statistics) |
| CAAM | [Industry data](https://www.caam.gov.my/industry/industry-data/) | 4 Dec 2026 | Excluded (built from AirportIS, a commercial dataset; owner decision) |
| CAAM | [Waypoint June 2026](https://www.caam.gov.my/wp-content/uploads/2026/06/26062026-CAAM-ECONOMICS-WAYPOINT-JUNE-2026.pdf) | 4 Dec 2026 | S14 |
| CAAM | [Air Transport Outlook 2026](https://www.caam.gov.my/wp-content/uploads/2026/01/20260129-CAAM-AIR-TRAFFIC-OUTLOOK-2026-FINAL.pdf) | 4 Dec 2026 | Excluded (forecast) |
| CAAM | [July 2025 news release](https://www.caam.gov.my/wp-content/uploads/2025/09/NR-Malaysias-Air-Travel-Nears-Full-Recovery-1.pdf), [February 2025 newsroom page](https://www.caam.gov.my/newsroom/mavcom-malaysias-aviation-recovery-holds-strong-with-8-7-million-passengers-in-february-2025/) | 4 Dec 2026 | Excluded (irregular releases repeating S14) |
| CAAM | [Economics e-services](https://www.caam.gov.my/e-services-forms/economics/) | 4 Dec 2026 | Excluded (forms only) |
| BNM | [Monthly Highlights & Statistics](https://www.bnm.gov.my/publications/mhs) | 4 Dec 2026 | Excluded (no tourism series) |
| BNM | [Quarterly Bulletin 2Q 2026](https://www.bnm.gov.my/documents/20124/22398807/qb26q2_en_book.pdf) | 4 Dec 2026 | Excluded (duplicate of S07, cites DOSM) |
| BNM | [data.bnm.gov.my](https://data.bnm.gov.my/) | 4 Dec 2026 | Excluded (no tourism dataset) |

Limits of this check: DOSM labour force and price index releases were not walked, because they are not tourism-specific; tourism employment comes from the TSA (S01). Tourism content behind Tourism Malaysia's portal registration was not reviewed, because it is not public. Five pages or files returned errors and are recorded in `excluded.csv` as "could not be verified". Every custodian in `lists.csv` has at least one row in `sources.csv` or `excluded.csv`.

## Draft review

Reviewed after the build by a different model, given the raw diff, the brief, TICKETS.md, ARCHITECTURE.md and the working rules above. `validate.py` passed. Spot-checks of S01, S09, S11 and S13 against the live pages agreed with the draft. No blocking, eight should-fix and six notes. All resolved below.

| # | Severity | Finding | Resolution |
|---|---|---|---|
| 1 | Should fix | The log showed no site searches; DOSM services, labour and price pages and MOTAC statistics pages were not logged. | **Fixed.** DOSM and MOTAC searches run and logged above. Four DOSM and one MOTAC page added to `excluded.csv`. Labour force and price indices are stated as not walked (not tourism-specific). |
| 2 | Should fix | G06 (hotel supply by state after 2023) rested on a reading limit, not a missing series. | **Fixed.** G06 removed. S12's latest period (2023) shows the age of the evidence. |
| 3 | Should fix | The KPI 2025 report was excluded as a duplicate without being read in full. | **Fixed.** Reason changed to "could not be verified", noting it may hold figures newer than S10 and S12, to recheck in T2. |
| 4 | Should fix | G05's claim that Sabah publishes visitor arrivals was not supported in the files. | **Fixed.** The Sabah 2025 release lists a "Visitor Arrivals to Sabah 2025" data table; S02's measures and notes now say so. |
| 5 | Should fix | S13's latest period (October 2026) came from the index, but only the June report was opened. | **Fixed.** The October 2026 report was opened and confirmed; S13's notes cite it. |
| 6 | Should fix | S14 and S15 rest on data from aerodrome operators, airlines and a commercial seat database (OAG), not only CAAM. | **Answered.** CAAM, an agreed official body, compiles and publishes these aggregates, as Tourism Malaysia does with Immigration data. Nothing credited to Malaysia Airports is mapped. The underlying sources are now in each row's notes and are flagged to the owner in the pull request. Superseded by R1 and R4 below. |
| 7 | Should fix | Several definitions are descriptions or paraphrases, not the custodian's definition (S07, S08, S10, S11). | **Fixed.** Each row's notes now say where the custodian gives no definition and the entry is a description (rule 9). S11 quotes the sample rule and says the AOR formula is paraphrased. |
| 8 | Should fix | Tagging inconsistent: S06 and S13 report spending or income but lacked the economic value lens and PQ1. | **Fixed.** Both now carry economic value and PQ1. |
| 9 | Note | Demand series tagged PQ2 only; supply rows also carry demand lenses. | **Answered.** Intended under rule 5; T2 picks each indicator's single lens. |
| 10 | Note | No gap for inbound expenditure and tourism employment by state. | **Fixed.** G01's basis now covers value added, inbound expenditure and employment by state. |
| 11 | Note | G04 might be resolved by DOSM's linked publications. | **Answered.** DOSM's TSA explainer was checked: it defines visitors but not tourism value added or employment. G04 kept, with that basis. |
| 12 | Note | The Sabah 2024 exclusion cited a server error but said "superseded". | **Fixed.** Reason now leads with "could not be verified". |
| 13 | Note | `lists.csv` changes limited to CAAM and BNM; every custodian has a row. | No change needed. |
| 14 | Note | Scope check clean: no forecasts, nothing below state level, no estimates, no prescription, no personal data; URLs on their own custodian's domains. | No change needed. |

### Re-review of the fixes

The same reviewer re-checked the fix commit: 13 of 14 findings resolved in the files, and three new points.

| # | Finding | Resolution |
|---|---|---|
| R1 | Finding 6 stays open: S14's seat capacity comes from OAG Analyser, a commercial database, while a Malaysia Airports table was excluded as a company source. | **Fixed (owner decision, 4 Dec 2026).** S14 keeps passenger traffic only; seat capacity and load factor from OAG are not used and are recorded as gap G06. |
| R2 | G05 claimed "only Sabah publishes visitor arrivals", a claim about all states. | **Fixed.** Now "no state series was found in the releases checked, except visitor arrivals to Sabah (S02)". |
| R3 | The KPI 2025 report is a core Tourism Malaysia release left as "could not be verified". | **Answered (owner decision, 4 Dec 2026).** Three attempts to read its later sections failed in this environment. The owner accepted the row as "could not be verified"; it is rechecked at the start of T2. |
| R4 | (Builder, applying R1's rule) S15, CAAM's carrier operating statistics, is built from AirportIS, also a commercial dataset. | **Fixed (owner decision, 4 Dec 2026).** S15 moved to `excluded.csv`; gap G06 now covers seat capacity, seat-kilometres and load factors. |

## Post-merge review

Run on 4 December 2026, after PR #5 merged, at the owner's request. Reviewer: Sonnet, a different model from the builder, given the brief, TICKETS.md, ARCHITECTURE.md, CLAUDE.md, the merged data files and this file. `validate.py` passed on main. Verdict: ready with minor fixes, no blocking findings. It found that the owner's three decisions (OAG seat capacity as gap G06, CAAM industry data excluded, KPI 2025 report rechecked at T2) are recorded consistently. Links opened and confirmed: S01, S02, S06, S09, S11, S13, S14; S07 could not be opened.

| # | Severity | Finding | Resolution |
|---|---|---|---|
| P1 | Should fix | G03 said seat capacity is "published nationally", contradicting G06 and S14. | **Fixed.** G03 now covers air passenger traffic only. |
| P2 | Should fix | S10 notes carried a statistic (2024 foreign visitor expenditure), beyond the section 4.1 metadata. | **Fixed.** Figure removed; the note keeps only the difference in basis from S01. |
| P3 | Should fix | S14 passenger traffic is reported by aerodrome operators, including Malaysia Airports (a company), while a Malaysia Airports table was excluded. | **Fixed (owner decision, 4 Dec 2026).** Kept: the report gives its source as "Aerodrome Operator Licence Holders, CAAM" and CAAM publishes the aggregate, so the owner treats it as official data. The excluded flights table credits Malaysia Airports itself as the source. Stated in S14's notes. |
| P4 | Should fix | The release-pages table gave one date for all pages, not each page's date. | **Fixed.** A "Date checked" column added. |
| P5 | Should fix | The Q3 2026 balance of payments page (S07) could not be opened in this review. | **Fixed at the T2 recheck.** Q3 2026 could not be confirmed, so `latest_period` fell back to 2026-Q2 (see "T2 start rechecks"). |
| P6 | Nit | G06 came before G05 in `gaps.csv`. | **Fixed.** Rows in ID order. |
| P7 | Nit | G02 (sustainability) is tagged PQ2; it could also serve PQ3. | **Answered.** The missing evidence (environmental pressure, carrying capacity) is about whether capacity keeps pace with demand, so PQ2. `gaps.csv` has no notes column; the rationale is recorded here. |
| P8 | Nit | Draft review row 6 still read "Answered" though R1 and R4 superseded it. | **Fixed.** Row 6 now points to R1 and R4. |
| P9 | Nit | Some notes quote figure-bearing titles. | **No change.** Titles only; no other statistics in notes. |
| P10 | Nit | S05 and S06 link to PDF media statements, which may move if DOSM re-uploads. | **No change.** The links work and are on the custodian's domain; R05 and the T2 recheck catch a broken link. |

Re-review of these fixes by the same reviewer: P1–P4 and P6–P8 resolved, P5 open as stated. Two new nits:

| # | Finding | Resolution |
|---|---|---|
| P11 | S14's note said the figures are "reported to CAAM", the builder's inference rather than the report's wording. | **Fixed.** The note quotes the report's source line and attributes the treatment to the owner's decision. |
| P12 | S07 keeps `latest_period` 2026-Q3 although the page could not be reopened. | **Kept until T2.** The build opened the Q3 2026 page on 4 Dec 2026 (release pages table); only this review's fetch failed. T2 rechecks it and falls back to 2026-Q2 if it cannot be confirmed. |

## T2 start rechecks

Run on 4 December 2026 at the start of T2, as recorded above (R3, P5, P12).

| Item | What was checked | Result |
|---|---|---|
| S07, balance of payments | The [Q3 2026 release page](https://www.dosm.gov.my/portal-main/release-content/quarterly-balance-of-payments-q32026) again failed to open. The [Q3 2026 GDP publication](https://www.dosm.gov.my/uploads/release-content/file_20261118091154.pdf) confirms Q3 2026 was released on 18 Nov 2026, but it shows only the current account totals, with no travel line. | **Fell back to 2026-Q2.** `latest_period` set to 2026-Q2 and the link set to the [Q2 2026 release page](https://www.dosm.gov.my/portal-main/release-content/quarterly-balance-of-payments-q22026), whose publication was read. Notes say why. |
| Key Performance Indicators 2025 | The [report](https://data.tourism.gov.my/frontend/pdf/2025/publications/kpi/kpi_2025_new.pdf) was reopened. Pages 1–33 were read: international visitor arrivals to December 2025 only, the same series as S09, and no foreign visitor expenditure. Sections from page 34 (hotel supply by state, occupancy, hotel guests, homestay, flights, terminology) could not be read. | **Stays excluded as "could not be verified".** Reason and date updated. It holds no receipts newer than S10; whether it holds hotel supply newer than S12 (2023) is still unknown. |

The owner approved making this fix and merging it on 4 December 2026.
