# Tickets: Simple Integrated Tourism Evidence Framework

**Services Industry Division, Ministry of Economy, Malaysia**
Status: agreed with the owner, 3 December 2026 · Owner: Lau Ling Ling

Five tickets build the project. T1–T3 are the brief's three outputs, one ticket each. T0 and T4 are the two pieces of tooling in [`ARCHITECTURE.md`](ARCHITECTURE.md): the checks and the read-only web page. If this file and the [brief](brief/project-brief.md) ever disagree, the brief wins.

## Order

```
T0 Data files and checks
 ├─► T1 Evidence Map
 │    └─► T2 Priority Indicator Set & Linkage Matrix
 │         └─► T3 Framework (structure can be agreed alongside T2)
 └─► T4 Web page: starts after T1 is merged, finishes last (after T3)
```

| # | Ticket | Depends on |
|---|---|---|
| T0 | Data files and checks | Brief and architecture agreed |
| T1 | Evidence Map | T0 |
| T2 | Priority Indicator Set & Linkage Matrix | T1 |
| T3 | Framework | T2 (structure can be agreed alongside T2) |
| T4 | Read-only web page | T0; starts after T1; finishes after T3 |

If T2 or T3 needs a source that is not in the Evidence Map, T1 is updated first, so the Evidence Map stays the single record of sources.

## How every ticket runs

1. **Agree the structure** with the owner before anything is drafted.
2. **Ticket review:** a different model reads the ticket cold and looks for gaps before the build starts. Its findings go under a `## Ticket review` heading in `reviews/Tn-review.md`.
3. **Build** on its own branch, as one or more small pull requests.
4. **Checks pass:** `checks/validate.py` reports no failures (from T0 onwards).
5. **Independent review:** a different model reviews the draft against this ticket, the brief's definition of done and the scope rules. Findings, and how each was fixed or answered, are saved under a `## Draft review` heading in `reviews/Tn-review.md`.
6. **Owner sign-off:** the owner sees the draft only when no finding is left unresolved, then signs off and merges.

Every ticket's "Done when" also includes the brief's clause for every output: the structure was agreed with the owner before drafting, and the independent review reports no unresolved issue before the owner sees the draft.

Scope rules from the brief apply to every ticket: official published evidence only, gaps recorded and never estimated, no invented indicators, no prescribed policy, nothing below state level, no forecasting or econometric modelling.

---

## T0 Data files and checks

**Outcome:** every data table exists with its agreed columns, and every change is checked automatically against the rules a computer can check.

**Scope**
- First, agree with the owner the columns of `lists.csv` and `approvals.csv`, which ARCHITECTURE.md does not yet define, and add them as sections 4.6 and 4.7. `lists.csv` must hold each read-with group's policy question and purpose; `approvals.csv` must hold what was approved, the count or item, the written justification, and the date.
- Header-only CSV files in `data/` with the columns in ARCHITECTURE.md section 4: `sources.csv`, `excluded.csv`, `indicators.csv`, `linkages.csv`, `gaps.csv`, `approvals.csv`.
- `data/lists.csv` with the allowed values in section 4 (custodians, official domains, lenses, policy questions, coverage, frequency, gap status). Read-with groups are left empty; T2 adds them.
- `checks/validate.py` covering every rule in section 6, plus basic integrity: IDs are unique, every `related_source_id` exists, every excluded URL is on an official domain, and no `latest_period` is in the future.
- Each rule states when it becomes active: rules on a table's rows apply as soon as it has rows; the indicator-count, lens-coverage, linkage and per-question gap rules apply once `indicators.csv` has rows (T2); the framework rules apply once `framework.md` exists (T3).
- A GitHub Actions workflow, `.github/workflows/validate.yml`, that runs the script on every pull request.
- Small sample files used only by the checks' own tests: one correct set that passes, and broken sets that each fail one rule.

**Out of scope:** any real evidence, indicators or gaps (T1–T3); the web page (T4).

**Data touched:** creates every file in `data/` (empty), `checks/`, `.github/workflows/`.

**Risk:** low. A wrong rule could block correct work, so each rule is tested both ways.

**Done when**
- Every rule in ARCHITECTURE.md section 6 is in `validate.py`, and the script says which file, row and rule failed.
- The correct sample set passes, and each broken sample fails on the rule it targets.
- The empty data files pass, because each rule is only active from the point stated above.
- The workflow runs on a pull request and a failure blocks the merge.
- Review findings are saved in `reviews/T0-review.md`, each fixed or answered.

---

## T1 Evidence Map

**Outcome:** a complete record of the official tourism evidence that exists, who holds it and what it measures.

**Scope**
- `data/sources.csv`: one row per series, with every DoD column in section 4.1.
- `data/excluded.csv`: every series checked and left out, with a reason (section 4.2).
- `data/gaps.csv`: gaps found while mapping, with `found_in` = T1.
- Releases checked: DOSM, MOTAC and Tourism Malaysia in full, plus a list of other official government bodies agreed with the owner at the start of T1 (for example Bank Negara Malaysia or the Civil Aviation Authority of Malaysia). An official government body here means a Malaysian federal or state ministry, department, agency, statutory body or the central bank. Each new custodian and its official domain are added to `lists.csv` in the same pull request.
- Landed as small pull requests, one per custodian.

**Out of scope:** non-official sources (industry bodies, companies including listed or government-linked ones, media, academic papers, international organisations); choosing priority indicators (T2); any statistics beyond the metadata in section 4.1.

**Data touched:** writes `sources.csv`, `excluded.csv`, `gaps.csv`; adds custodians and domains to `lists.csv`.

**Risk:** completeness and accuracy. A script cannot prove every release was checked or that a definition is faithful, so the review covers both.

**Done when** (the brief's definition of done, plus)
- Every entry names its custodian (with a link on an official domain), definition, frequency, geographic coverage and latest available period, with the date it was checked.
- Each entry is tagged to at least one lens and one policy question.
- The tourism releases of DOSM, MOTAC, Tourism Malaysia and each agreed additional body have been checked, and any series left out is in `excluded.csv` with a reason.
- Gaps found while mapping are listed separately in `gaps.csv`.
- `reviews/T1-review.md` lists every release page checked for each custodian, with its date (section 4.2), and every finding fixed or answered.
- Checks pass and the owner signs off.

---

## T2 Priority Indicator Set & Linkage Matrix

**Outcome:** about 12–14 indicators chosen from the Evidence Map, and a matrix showing which ones are read together for each policy question.

**Scope**
- `data/indicators.csv`: 12–14 indicators, each from a `sources.csv` row, with a selection reason (section 4.3).
- `data/linkages.csv`: every indicator linked to at least one policy question, in a read-with group (section 4.4).
- Read-with groups added to `lists.csv`, each with its policy question and one-line purpose.
- `data/gaps.csv`: rows with `found_in` = T2, including a gap status (partial, missing or none found) and one-line basis for each policy question.
- `data/approvals.csv`: an owner approval row only if the count falls outside 12–14.

**Out of scope:** new sources (T1 is updated first); test rules and worked examples (T3); any indicator not published by its custodian.

**Data touched:** writes `indicators.csv`, `linkages.csv`, `gaps.csv`, `lists.csv` (groups), and `approvals.csv` if needed. Reads `sources.csv`.

**Risk:** choosing the wrong indicators; a script cannot judge that, so the review does.

**Done when** (the brief's definition of done, plus)
- It holds 12–14 indicators, each drawn from the Evidence Map. A count outside that range is justified in writing and approved by the owner in `approvals.csv`.
- Each indicator has a short reason for selection.
- Every core lens has at least one indicator, or a recorded gap.
- The matrix links every indicator to at least one policy question, and every policy question to at least two indicators.
- Each policy question has a gap status with a one-line basis.
- Review findings are saved in `reviews/T2-review.md`, each fixed or answered. Checks pass and the owner signs off.

---

## T3 Framework

**Outcome:** a written method for Organise, Connect, Assess and Interpret, ending in a finding, a key issue and a policy implication for each policy question.

**Scope**
- `framework/framework.md` with the exact headings in ARCHITECTURE.md section 5.
- The trend, mismatch and evidence-gap tests, each as a rule that can be applied to the priority indicators.
- One worked example per policy question, using only priority indicators by ID, with each value's source ID and period and a `Data status` line.
- A fixed line format for each value (`- I01 | 323.0 | RM billion | S01 | 2025`, with an optional state field), agreed at the start of T3, added to ARCHITECTURE.md section 5, and checked by `validate.py`.
- `data/gaps.csv`: rows with `found_in` = T3 for gaps found while applying the tests.

**Out of scope:** new indicators; prescribing what the Ministry should do; forecasting or modelling.

**Data touched:** writes `framework/framework.md` and `gaps.csv`; may correct `indicators.csv` (unit scale, names, I10); updates `checks/validate.py`, `checks/test_validate.py`, `checks/samples/` and ARCHITECTURE.md sections 5 and 6 for the value-line format. Reads all other data files.

**Risk:** an implication drifting into prescribing policy, or an illustrative value read as real. The `Data status` line and the review cover both.

**Done when** (the brief's definition of done, plus)
- Each of the four steps has a plain description of its inputs and what it produces.
- The trend, mismatch and evidence-gap tests each have a stated rule that can be applied to the priority indicators.
- One worked example per policy question runs from finding to key issue to policy implication, using only priority indicators. Values are real latest-period data or clearly marked as illustrative.
- It stays within scope, with no new indicators and no prescribed policy.
- Review findings are saved in `reviews/T3-review.md`, each fixed or answered. Checks pass and the owner signs off.

---

## T4 Read-only web page

**Outcome:** policymakers can browse the evidence map, indicators, matrix, framework and gaps in one place, built from the files and never edited by hand.

**Scope**
- `site/build.py` (Python) reads `data/` and `framework/` and writes plain HTML into `site/output/` (not kept in the repo).
- The 7 agreed screens (9 HTML files, since the Policy Question screen is one template used for PQ1, PQ2 and PQ3), following the mockups in `mockups/`: Overview, Evidence Map (filterable by custodian, lens and policy question, with excluded series listed), Priority Indicator Set, Linkage Matrix, Framework (with the worked examples inline), one Policy Question page each for PQ1–PQ3, and Evidence Gaps.
- A policy question's gap status shown as its most serious gap row (missing, then partial, then none found).
- Worked-example values marked `Data status: illustrative` are shown with a visible "Illustrative" label and no source link. They are the only figures exempt from the source-link rule.
- The build stops with a clear message if `validate.py` fails or a required file is missing; an empty table is shown as "not yet available", not as an error.
- Can start after T1 using the data then available; finishes after T3.

**Out of scope:** hosting the page at a web address (needs separate owner approval, ARCHITECTURE.md D6); a database, sign-in, forms or editing; charts that forecast or estimate; AI features.

**Data touched:** reads every file in `data/` and `framework/`; writes only `site/output/`.

**Risk:** showing a figure without its source, or an illustrative value read as real. Every screen is built from the real files, and illustrative values carry a label.

**Done when**
- After T3 is merged, `python site/build.py` builds all 7 screens from the real files, with none of the mockups' placeholder text.
- Every figure shown links to its official source and shows its period, except illustrative values, which carry the "Illustrative" label.
- Each screen has the sections, filters and columns shown in its mockup.
- The build stops with a clear message on invalid input, and shows "not yet available" for an empty table.
- Nothing is published at a web address.
- Review findings are saved in `reviews/T4-review.md`, each fixed or answered. The owner has seen the built screens and signs off.

---

## Not a ticket

- **Publishing the page with real data.** This needs the owner's separate approval (ARCHITECTURE.md D6). The mockups already on Vercel hold placeholder data only and were approved by the owner on that basis.
- **Upkeep after the project** (ARCHITECTURE.md open question 2) is still open.
