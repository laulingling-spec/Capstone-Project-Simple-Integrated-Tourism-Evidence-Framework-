# Review: T3 Framework

**Reviewer:** Sonnet, a different model from the one that builds T3, given the ticket, the brief, CLAUDE.md, ARCHITECTURE.md, `checks/validate.py` and its tests and samples, the merged T2 files, the T1 and T2 reviews and the mockups.
**Date:** 4 December 2026

## Agreed at the start of T3

Agreed by the owner on 4 December 2026, on the builder's recommendation (the ten decisions listed under the ticket review).

1. **Arithmetic in tests:** direction only (up, flat or down) from two printed values of the same indicator. A rate is quoted only if the custodian prints it. No computed %, ratios, shares, averages or summed months. Test results are prose in `framework.md`, never stored as data.
2. **Prior-period values:** only from the same release already in `sources.csv`. If none is printed, the test result is "not testable" and a T3 gap row is written.
3. **Gap status:** a T3 gap is a normal row with its own ID and `found_in` = T3. A policy question's status is its most serious row and is only ever raised. G07–G09 stay unchanged unless T3 raises a status. G02 still sets PQ2's status (T1 decision P7).
4. **Value line:** `- ID | value | unit with scale | source_id | period`, with an optional sixth field for the state. A period uses the existing grammar, plus `YYYY-Hn` for half-year cumulative figures. The scale is added to `unit` in `indicators.csv`. R14 checks the pattern, the ID, the source ID against the indicator's `source_id`, the unit, and that the period is valid and not in the future. ARCHITECTURE.md sections 5 and 6 are updated.
5. **Real or illustrative:** each example uses real latest-period figures where every release it needs can be opened and read; otherwise the whole example is marked illustrative. Mixing is not allowed.
6. **I10:** confirmed against S11 before it is quoted. If only separate domestic and international figures are printed, one is kept as I10 and renamed; no new indicator is added.
7. **Examples:** PQ1 uses `PQ1-tourism value added` (I01, I03); PQ2 uses `PQ2-accommodation demand and supply` (I08, I09, I10); PQ3 uses `PQ3-state demand and value` (I05, I06), printed state values only.
8. **Implications:** each example has `Finding:`, `Key issue:`, `Policy implication:` and `Tests applied:` lines, checked by R14. Directive wording (should, must, recommend and the like) is checked in the draft review, not by the script.
9. **Files T3 may change:** `framework/framework.md`, `data/gaps.csv`, `data/indicators.csv` (unit scale, names, I10), `checks/validate.py`, `checks/test_validate.py`, `checks/samples/`, and ARCHITECTURE.md sections 5 and 6. TICKETS.md T3 "Data touched" is corrected to match.
10. **Pull requests:** the builder pushes T3 work on its own branches; the owner reviews and merges.

## Ticket review

Read cold before the build by Sonnet. Four blocking, eight should-fix and three notes. Each is resolved by the decisions agreed above; "Pending (decision n)" below now means "Fixed (working rule n)", and the draft review checks them.

| # | Severity | Finding | Resolution |
|---|---|---|---|
| 1 | Blocking | The trend test needs two periods, but `sources.csv` and `indicators.csv` record only `latest_period`, and the T2 working rule bans ratios and growth rates "we would compute". The mockup's "monthly series as annual totals" is a derived figure. | Pending (decision 1). Proposed: a test result is a classification (up, flat or down) written in prose, never stored as data; direction only from two printed values; no computed %, averages or summed months; a custodian-printed rate may be quoted. |
| 2 | Blocking | Many indicators cannot be trend-tested: I13 (one 2024 edition), I11 (ad hoc, different periods), cumulative I07, I08, I09, I10, I12 recorded as single periods, I04 quarterly. The period grammar cannot express "Jan–Jun cumulative". | Pending (decisions 2, 4). Proposed eligibility rule: a prior comparable period printed in the same release already in `sources.csv`; otherwise "not testable" and a T3 gap row. A period convention for cumulative series is needed. |
| 3 | Blocking | Mismatch test often has no common period or base within a group (`PQ1-visitor spending`, `PQ3-state demand and value`, `PQ2-visitor flows and air connectivity`). The mockups pair indicators across groups (I01 with I04, I11 with I08) and use I11 in PQ3, where it is not linked. | Pending (decision 7). Proposed rule: same group, common comparison window, compare direction; "not applicable" with a reason where periods or populations do not overlap. Candidate worked pairs: `PQ1-tourism value added` (I01, I03) and `PQ2-accommodation demand and supply` (I08, I09, I10). Mockup divergence noted for T4. |
| 4 | Blocking | The value line is not specified: the ticket's example fits no real indicator, units are bare "RM", a trend needs two lines, PQ3 needs a state field, cumulative periods need a qualifier, T4 needs the source link via the source ID. | Pending (decision 4). Proposed fields `ID \| value \| unit (with scale) \| source_id \| period`, plus optional state. New R14 sub-checks: pattern, ID exists, source ID equals the indicator's `source_id`, unit matches `indicators.csv` plus scale, period valid and not in the future, every cited ID has a value line. Active with R14. ARCHITECTURE.md sections 5 and 6 and the ticket's "Data touched" are updated. |
| 5 | Should fix | `validate.py` only finds `I\d{2,}` anywhere in the body; the good sample pairs I03 with S04 and I05 with S02, which a source match would fail; no broken sample for a bad value line. | Pending. Update the good sample, and add broken samples that each fail R14 only, plus a pass overlay. |
| 6 | Should fix | "Latest-period" is undefined; S07 is recorded at 2026-Q2 though Q3 was released; I13 is 2024. | Pending. Proposed: "the latest period recorded in `sources.csv`, checked on [date]"; the newest value line per indicator must equal its source's `latest_period`; ages and caveats stated in the example. |
| 7 | Should fix | One `Data status:` line per example forbids mixing real and illustrative values; several `.gov.my` pages could not be opened in T1 and T2. | Pending (decision 5). Keep one line per example and state that mixing is forbidden; illustrative values must not be mistakable for real ones. |
| 8 | Should fix | I10 may be two measures; splitting would add an indicator. | Pending (decision 6). Confirm against S11 before drafting; if only separate figures are printed, keep one as I10 and rename it, with no I14, and record the change with the owner's approval. |
| 9 | Should fix | How `found_in = T3` gaps (e.g. "not testable") fit the status vocabulary and the T2 summary rows G07–G09 is not stated. | Pending (decision 3). Proposed: a T3 gap is a normal row; a PQ status is the most serious row and is only ever raised; the evidence-gap test must reproduce G07–G09 on current data. |
| 10 | Should fix | No fixed markers for Finding, Key issue, Policy implication and Tests applied, which T4 needs; no guardrail against prescriptive implications. | Pending (decision 8). Proposed fixed markers checked by R14; the directive-word check as a review item or warning, not a failure. |
| 11 | Should fix | Indicator names follow T1 wording, not the custodian's printed label. | Pending. Compare when a value is quoted and fix `indicators.csv` in T3. |
| 12 | Should fix | I11 is not tourism-only and not capacity (G06); I12 covers registered homestays in 14 states; I13 and I04 are on different bases. | Pending. Each example carries a reading-limits line, checked in the draft review against `selection_reason` and `why_together`. |
| 13 | Note | PQ3 may tempt computed shares or rankings, and sub-state data. | Pending. Printed state values and rank order only; nothing below state level. |
| 14 | Note | Mockup group labels ("PQ1-A") differ from the real labels. | Examples use the real labels; T4 maps them. |
| 15 | Note | Mockup pairs and test scope differ from the final rules. | Mockups aligned in T4; noted here. |

### Decisions for the owner before drafting

1. Arithmetic allowed in the tests (finding 1).
2. Where prior-period values come from: same release only, or T1 updated for earlier editions first (finding 2).
3. Gap-status rule for T3 rows and G07–G09; whether G02 still sets PQ2's status (finding 9).
4. Final value-line format, state field, cumulative-period convention and unit scales (finding 4).
5. How many examples must use real data (finding 7).
6. How I10 is resolved (finding 8).
7. Which group and indicators each example uses (finding 3).
8. Directive-word check: script rule, warning or review item (finding 10).
9. T3 may edit `indicators.csv`, `validate.py`, `test_validate.py`, the samples and ARCHITECTURE.md sections 5 and 6.
10. How T3 gap rows are labelled when a test cannot be applied (finding 2).

## Draft review

To follow after the build.
