# Framework: Simple Integrated Tourism Evidence Framework

**Services Industry Division, Ministry of Economy, Malaysia**
Status: draft for owner review · checked against the releases on 4 December 2026 · Owner: Lau Ling Ling

The framework sets out how the official tourism evidence is organised, connected, assessed and interpreted, so that each of the three policy questions ends in a finding, a key issue and a policy implication. It works only on the priority indicators in `data/indicators.csv`, read in the groups in `data/linkages.csv`. It adds no indicator, estimates nothing, forecasts nothing and goes no lower than state level. A policy implication says what the evidence means; it never states an action for the Ministry.

## Steps

### Organise

- **Inputs:** the official releases of DOSM, MOTAC, Tourism Malaysia and the other bodies agreed in T1.
- **What it does:** records each series with its custodian, definition, frequency, geographic coverage, latest period and the date it was checked, tags it to lenses and policy questions, lists series left out with a reason, and selects the priority indicators from those series.
- **Produces:** the Evidence Map (`data/sources.csv`, `data/excluded.csv`), the Priority Indicator Set (`data/indicators.csv`) and the gaps found while mapping (`data/gaps.csv`, `found_in` T1 and T2).

### Connect

- **Inputs:** the priority indicators and their source rows.
- **What it does:** places each indicator under one or more policy questions, in a read-with group of indicators that can be read together, and says in one line how they compare: shared coverage, the latest common period, and any difference in frequency, period, population or definition.
- **Produces:** the Linkage Matrix (`data/linkages.csv`) and the read-with groups in `data/lists.csv`.

### Assess

- **Inputs:** one read-with group and the printed values of its indicators, each from its own source row.
- **What it does:** applies the trend test to each indicator, the mismatch test to pairs within the group, and the evidence-gap test to the policy question.
- **Produces:** for each test, a stated result (for example "up", "potential mismatch", "partial"), written in the worked example. Results are prose, never new data, and any gap found becomes a row in `data/gaps.csv` with `found_in` T3.

### Interpret

- **Inputs:** the test results for one policy question, and its gap status.
- **What it does:** states what the results show (the finding), the one point that matters most for the policy question (the key issue), and what the evidence means for the question (the policy implication), together with the limits on reading it.
- **Produces:** one worked example per policy question, with `Finding:`, `Key issue:`, `Policy implication:` and `Tests applied:` lines. An implication describes what the evidence means; it does not recommend, prioritise or propose action.

## Tests

Each test uses only printed figures: the values a custodian publishes, its own growth rates, and its own statements of direction or rank. We do not compute growth rates, ratios, shares, averages or totals, and we do not combine figures from different releases. Values are shown as value lines (ARCHITECTURE.md section 5).

### Trend test

- **Which indicators go in:** one priority indicator at a time.
- **What is compared:** its latest printed value with the same period a year earlier (the same quarter, half year or year), both printed in the same release already in the Evidence Map. Where the release prints only the latest value, the custodian's own printed growth rate or its statement of direction ("increases across all states") is used instead.
- **What result means what:**
  - **up** or **down:** the later value is higher or lower, or the printed rate or statement says so;
  - **flat:** the printed values are equal, or the printed rate is 0.0 per cent;
  - **not testable:** the release prints no earlier comparable period and no rate or direction (for example a single edition, or an ad hoc series whose issues cover different periods). When the test is run in a worked example and gives "not testable", that result is recorded in `data/gaps.csv` (`found_in` T3, status `partial`) for the policy question and lens concerned.
- A trend is one comparison of two periods. It is not extended forward, and no cause is claimed.

### Mismatch test

- **Which indicators go in:** two or more indicators from the same read-with group.
- **What is compared:** the trend result of each, over a common comparison window. The window is common only if the indicators share a period and coverage, or their `why_together` line says how they differ and the difference does not change the comparison. Levels are compared only where the indicators share a unit and basis; otherwise only direction or the custodian's printed rank order is compared.
- **What result means what:**
  - **potential mismatch:** a supply indicator and a demand indicator move in opposite directions over the window (for example rooms up, guests down), or the printed rank order of states on one indicator differs from the rank order on another;
  - **aligned:** they move in the same direction, or rank the same states first. Indicators that are not a supply and demand pair (for example value added and jobs) are compared by direction only, and can only be aligned or not applicable;
  - **not applicable:** there is no common window or basis (for example indicators whose periods and spenders differ); the reason is written down, and when this happens in a worked example it is recorded in `data/gaps.csv` as for the trend test.
- "Potential" is deliberate: the test shows where two pieces of evidence diverge, not why.

### Evidence-gap test

- **Which indicators go in:** all indicators linked to one policy question, and that question's rows in `data/gaps.csv`.
- **What is compared:** what the policy question needs on each lens (national and state coverage, a current period, a published definition) with what the priority indicators provide.
- **What result means what:**
  - **missing:** no official series exists for a lens the question relies on;
  - **partial:** a series exists but falls short on coverage, period or definition, or a trend or mismatch test on it was not testable or not applicable;
  - **none found:** every lens the question relies on has a current, defined official indicator at the coverage it needs.
- A policy question's status is its most serious gap row (missing, then partial, then none found). A T3 row can raise a status, never lower one. Applied to the current files, the test gives PQ1 partial (G07), PQ2 missing (G08, set by sustainability; capacity evidence itself is partial) and PQ3 partial (G09). In the three worked examples below every test could be applied, so they add no new gap row.

## Worked examples

### PQ1 Value

Is tourism growth translating into greater economic value? Read-with group: `PQ1-tourism value added`.

Data status: latest-period

- I01 | 323.0 | RM billion | S01 | 2025
- I03 | 3.7 | million persons | S01 | 2025

DOSM prints the change from 2024 in the same release: tourism industry value added grew 8.6 per cent in 2025 (2024: 7.8 per cent), and employment in tourism-related industries rose 3.5 per cent (2024: 4.6 per cent). Source S01, 2025.

Tests applied: Trend test on I01 (up) and I03 (up), from DOSM's printed growth rates; mismatch test on I01 against I03 (aligned: same direction); evidence-gap test for PQ1 (partial, G07).
Finding: In 2025 tourism industry value added and employment in tourism-related industries both rose, by 8.6 per cent (2024: 7.8 per cent) and 3.5 per cent (2024: 4.6 per cent) respectively, as DOSM prints them.
Key issue: Both the value and the jobs side of tourism rose in 2025, but DOSM publishes no formal definition of tourism value added or tourism employment (G04), so the two rates are read as directions only, not compared as a measure of productivity.
Policy implication: The evidence indicates that, nationally in 2025, tourism's economic value rose, in both the value added it generates and the jobs in tourism-related industries; it answers PQ1 only partially, because the measures are not formally defined (G04) and tourism value added is published by state only for Sabah and Sarawak (G01).

Reading limits: national and annual only. Employment is DOSM's "employment in the tourism related industries", as it labels it. The growth rates are DOSM's; the 2024 levels are not printed in the release overview.

### PQ2 Capacity

Is capacity aligned with tourism demand? Read-with group: `PQ2-accommodation demand and supply`.

Data status: latest-period

- I09 | 347534 | rooms | S11 | 2025-H1
- I09 | 350069 | rooms | S11 | 2026-H1
- I10 | 48697497 | persons | S11 | 2025-H1
- I10 | 47762984 | persons | S11 | 2026-H1
- I08 | 54.1 | % | S11 | 2025-H1
- I08 | 51.2 | % | S11 | 2026-H1

All six values are January to June cumulative figures from the Paid Accommodation Survey (recorded in the Evidence Map as 2026-Q2). Tourism Malaysia prints the changes as rooms +0.73 per cent and hotel guests −1.9 per cent.

Tests applied: Trend test on I09 (up), I10 (down) and I08 (down); mismatch test on I09 against I10 and I08 (potential mismatch: room supply up, guests and occupancy down); evidence-gap test for PQ2 (missing, G08; capacity evidence partial, G06).
Finding: In January to June 2026 the hotel room stock rose to 350,069 rooms, while hotel guests fell to 47,762,984 and the average occupancy rate fell from 54.1 to 51.2 per cent, compared with the same months of 2025.
Key issue: Hotel room supply grew while hotel demand fell over the same half year, in the same survey, which is a potential mismatch between capacity and demand in the hotel sector; only one pair of half-year figures is printed.
Policy implication: The evidence indicates that, nationally in the first half of 2026, hotel room stock rose while hotel guests and occupancy fell, a potential mismatch between capacity and demand in hotels; it does not cover other accommodation or transport capacity, as official air seat capacity is not published (G06).

Reading limits: hotels covered by the Paid Accommodation Survey only, national figures. Hotel guests are Tourism Malaysia's "Overall" figure, covering domestic and international guests.

### PQ3 Geography

Where are demand, value and capacity concentrated? Read-with group: `PQ3-state demand and value`.

Data status: latest-period

- I06 | 11.0 | million persons | S05 | 2025 | Pahang
- I06 | 10.6 | million persons | S05 | 2025 | Selangor
- I06 | 10.4 | million persons | S05 | 2025 | Perak
- I05 | 16.9 | RM billion | S05 | 2025 | W.P. Kuala Lumpur
- I05 | 15.8 | RM billion | S05 | 2025 | Selangor
- I05 | 9.8 | RM billion | S05 | 2025 | Pahang

DOSM prints the three highest states on each measure, and states that visitor arrivals, tourist trips and tourism receipts increased in every state in 2025. Source S05, 2025.

Tests applied: Trend test on I05 and I06 (up in every state, on DOSM's statement that receipts and tourist trips rose in every state); mismatch test on the rank order of states on I06 against I05 (potential mismatch: different states lead); evidence-gap test for PQ3 (partial, G09).
Finding: In 2025 Pahang received the most domestic tourists (11.0 million) but ranked third on domestic tourism receipts, while W.P. Kuala Lumpur led on receipts (RM16.9 billion) without being among the three states with the most domestic tourists; Selangor ranked second on both.
Key issue: In the three-state lists DOSM prints, the states with the highest number of domestic tourists and the states with the highest domestic tourism receipts differ in part; international arrivals and tourism value added are not published for every state (G05, G01).
Policy implication: The evidence indicates that, for domestic tourism in 2025, the states with the highest number of domestic tourists and those with the highest domestic tourism receipts are partly different; it gives only a partial picture of where tourism is concentrated, because international arrivals are published by state only for Sabah (G05), air traffic not by state (G03), and tourism value added only for Sabah and Sarawak (G01).

Reading limits: domestic (resident) tourism only. I06 counts domestic tourists; I05 is DOSM's domestic tourism receipts, and the release does not say whether the two share a base. Only the three highest states printed by DOSM are shown.
