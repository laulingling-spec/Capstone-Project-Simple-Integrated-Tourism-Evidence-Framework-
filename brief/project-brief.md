# Project Brief: Simple Integrated Tourism Evidence Framework

**Services Industry Division, Ministry of Economy, Malaysia**
**Owner:** Lau Ling Ling (agrees the structure of each output and signs off each ticket)
**Status:** Confirmed, 3 Dec 2026

---

## Why

Official tourism evidence already exists across DOSM, MOTAC and Tourism Malaysia, but it isn't connected into one macro-level view. The aim is better synthesis of that evidence, not more indicators.

Supporting facts:
- **Scale:** RM323.0bn tourism value added, 15.9% of GDP and 3.7m tourism-related jobs.
- **Complexity:** RM236.9bn internal tourism expenditure, split between inbound (RM124.8bn) and domestic (RM112.1bn) visitors.
- **Custodians:** DOSM produces the Tourism Satellite Account; MOTAC covers policy, monitoring, research and indicators; Tourism Malaysia collates data from multiple sources.

## Three policy questions

- **PQ1 Value:** Is tourism growth translating into greater economic value?
- **PQ2 Capacity:** Is capacity aligned with tourism demand?
- **PQ3 Geography:** Where are demand, value and capacity concentrated?

## Framework

- **Organise:** set out the priority evidence, with its custodian, definition, frequency and coverage.
- **Connect:** group compatible indicators together for each policy question.
- **Assess:** look for trends, potential mismatches and evidence gaps.
- **Interpret:** state a finding, a key issue and a policy implication.

## Outputs

- An evidence map
- A priority indicator set (about 12–14 indicators) with a linkage matrix
- The framework itself

## Intended outcomes

- **Immediate:** relevant official tourism evidence is organised and linked to the three policy questions.
- **Intermediate:** policymakers interpret tourism performance more consistently and spot key issues and evidence gaps earlier.
- **Macro level:** the Ministry gets a clearer, coherent picture of value, capacity and concentration, which strengthens evidence-informed tourism policy.

## Scope

These rules apply to every piece of work in this project.

**In scope**
- Existing official tourism evidence, mainly from DOSM, MOTAC and Tourism Malaysia.
- A macro-level (national and state) view, organised around the three policy questions.
- Three core lenses (demand and visitor profile, economic value, supply and connectivity) and two supporting lenses (geography, sustainability).
- A focused set of about 12–14 priority indicators, subject to evidence availability and policy relevance.
- Recording evidence gaps explicitly, including partial or missing evidence.

**Out of scope**
- Collecting new data or running new surveys.
- Inventing or estimating indicators where official evidence is missing. These are recorded as gaps.
- Prescribing policy solutions. An implication describes what the evidence means; it does not say what the Ministry should do.
- Firm-level or individual-destination analysis below state level.
- Forecasting or econometric modelling.

## Functionality

| Output | What it does |
|---|---|
| **Evidence Map** | Shows what official tourism evidence exists, who holds it and what it measures, with its definition, frequency and coverage. |
| **Priority Indicator Set & Linkage Matrix** | Selects about 12–14 indicators and shows which ones are read together for each policy question, and where evidence gaps remain. |
| **Framework** | Sets out how to Organise, Connect, Assess and Interpret the evidence, so each policy question ends in a finding, a key issue and a policy implication. |

## Definition of done

**Evidence Map** is done when:
- Every entry names its custodian (with a link to the official source), definition, frequency, geographic coverage and latest available period, with the date it was checked.
- Each entry is tagged to at least one lens and one policy question.
- The tourism releases of DOSM, MOTAC and Tourism Malaysia have been checked, and any series left out is listed with a reason.
- Gaps found while mapping are listed separately.

**Priority Indicator Set & Linkage Matrix** is done when:
- It holds 12–14 indicators, each drawn from the Evidence Map. A count outside that range is justified in writing and approved by the owner.
- Each indicator has a short reason for selection.
- Every core lens has at least one indicator, or a recorded gap.
- The matrix links every indicator to at least one policy question, and every policy question to at least two indicators.
- Each policy question has a gap status (partial, missing or none found) with a one-line basis.

**Framework** is done when:
- Each of the four steps has a plain description of its inputs and what it produces.
- The trend, mismatch and evidence-gap tests each have a stated rule that can be applied to the priority indicators.
- One worked example per policy question runs from finding to key issue to policy implication, using only priority indicators. Values are real latest-period data or clearly marked as illustrative.
- It stays within the scope above, with no new indicators and no prescribed policy.

**For every output:** the structure is agreed with the owner before drafting, and an independent review by a different model reports no unresolved issues against this definition of done and the scope rules before the owner sees the draft.

## Tickets

| # | Ticket | Depends on | Done when |
|---|---|---|---|
| T0 | Data files and checks: empty tables, allowed values, `checks/validate.py` running on every pull request | Brief and architecture agreed | Every rule in the architecture is checked and tested both ways, and the owner signs off |
| T1 | Evidence Map: agree structure, draft, review | T0 | Its definition of done is met and the owner signs off |
| T2 | Priority Indicator Set & Linkage Matrix: agree structure, draft, review | T1 | Its definition of done is met and the owner signs off |
| T3 | Framework: agree structure, draft, review | T2 (structure can be agreed alongside T2) | Its definition of done is met and the owner signs off |
| T4 | Read-only web page: the 7 agreed screens built from the files, not published | T0; starts after T1, finishes after T3 | Every screen is built from the real files, every figure links to its official source, and the owner signs off |

T0 and T4 are tooling, not outputs. Each ticket's scope, out of scope, data touched, risk and full definition of done are in [`TICKETS.md`](../TICKETS.md).

If T2 or T3 needs a source that is not in the Evidence Map, T1 is updated first, so the Evidence Map stays the single record of sources.

---

**Sources:** [DOSM, Tourism Satellite Account 2025](https://www.dosm.gov.my/portal-main/release-content/tourism-satellite-account-2025) · [MOTAC, Tourism Policy and International Affairs Division](https://motac.gov.my/en/bahagian-dan-unit/tourism-policy-and-international-affairs-division/) · [Tourism Malaysia, Malaysia Tourism Statistics](https://data.tourism.gov.my/)
