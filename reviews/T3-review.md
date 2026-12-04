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

Read cold before the build by Sonnet. Four blocking, eight should-fix and three notes. Each is resolved by the decisions agreed above (working rules 1–10); the draft review checks them.

| # | Severity | Finding | Resolution |
|---|---|---|---|
| 1 | Blocking | The trend test needs two periods, but `sources.csv` and `indicators.csv` record only `latest_period`, and the T2 working rule bans ratios and growth rates "we would compute". The mockup's "monthly series as annual totals" is a derived figure. | **Fixed (working rule 1).** Tests classify direction from two printed values; results are prose, never data. The mockup's summed monthly totals are not used. |
| 2 | Blocking | Many indicators cannot be trend-tested: I13 (one 2024 edition), I11 (ad hoc, different periods), cumulative I07, I08, I09, I10, I12 recorded as single periods, I04 quarterly. The period grammar cannot express "Jan–Jun cumulative". | **Fixed (working rules 2 and 4).** Prior values come only from the same release; otherwise "not testable" and a T3 gap row. Value lines accept `YYYY-Hn` for half-year cumulative figures. |
| 3 | Blocking | Mismatch test often has no common period or base within a group (`PQ1-visitor spending`, `PQ3-state demand and value`, `PQ2-visitor flows and air connectivity`). The mockups pair indicators across groups (I01 with I04, I11 with I08) and use I11 in PQ3, where it is not linked. | **Fixed (working rule 7).** The mismatch test needs the same group and a common comparison window, else "not applicable" with the reason. Examples use `PQ1-tourism value added`, `PQ2-accommodation demand and supply` and `PQ3-state demand and value`. Mockup pairs are aligned in T4. |
| 4 | Blocking | The value line is not specified: the ticket's example fits no real indicator, units are bare "RM", a trend needs two lines, PQ3 needs a state field, cumulative periods need a qualifier, T4 needs the source link via the source ID. | **Fixed (working rule 4).** Value-line format added to ARCHITECTURE.md sections 5 and 6 and checked by R14: field count, plain-number value, source ID equal to the indicator's `source_id`, unit equal to the `indicators.csv` unit, valid period not in the future, optional state field. Each unit's scale is written into `indicators.csv` when its value is first quoted, from the release itself. TICKETS.md example corrected. |
| 5 | Should fix | `validate.py` only finds `I\d{2,}` anywhere in the body; the good sample pairs I03 with S04 and I05 with S02, which a source match would fail; no broken sample for a bad value line. | **Fixed.** Good sample updated (its source IDs already matched `indicators.csv`). R14 now has 22 broken samples (four rebuilt on the new good file, 18 new), each failing R14 only and, through `expect.txt`, for its stated reason; plus a pass overlay for a half-year period with a state field. |
| 6 | Should fix | "Latest-period" is undefined; S07 is recorded at 2026-Q2 though Q3 was released; I13 is 2024. | **Answered.** Not added to the script (not in the agreed decisions). The draft review checks that a `latest-period` example uses each source's recorded `latest_period`, and the example states any age or caveat (S07 at 2026-Q2, I13 at 2024). |
| 7 | Should fix | One `Data status:` line per example forbids mixing real and illustrative values; several `.gov.my` pages could not be opened in T1 and T2. | **Fixed (working rule 5).** One `Data status:` line per example; mixing is forbidden, now stated in ARCHITECTURE.md section 5. |
| 8 | Should fix | I10 may be two measures; splitting would add an indicator. | **Fixed (working rule 6).** I10 is confirmed against S11 before it is quoted; no new indicator. |
| 9 | Should fix | How `found_in = T3` gaps (e.g. "not testable") fit the status vocabulary and the T2 summary rows G07–G09 is not stated. | **Fixed (working rule 3).** T3 gaps are normal rows; statuses are only raised; G07–G09 stay unless raised; G02 still sets PQ2. |
| 10 | Should fix | No fixed markers for Finding, Key issue, Policy implication and Tests applied, which T4 needs; no guardrail against prescriptive implications. | **Fixed (working rule 8).** `Finding:`, `Key issue:`, `Policy implication:` and `Tests applied:` lines are checked by R14 (once each, with text). Directive wording is checked in the draft review. |
| 11 | Should fix | Indicator names follow T1 wording, not the custodian's printed label. | **Fixed (working rule 9).** Names are compared with the release when a value is quoted and corrected in `indicators.csv`. |
| 12 | Should fix | I11 is not tourism-only and not capacity (G06); I12 covers registered homestays in 14 states; I13 and I04 are on different bases. | **Fixed (working rule).** Each example states the reading limits of the indicators it cites; the draft review checks them against `selection_reason` and `why_together`. |
| 13 | Note | PQ3 may tempt computed shares or rankings, and sub-state data. | **Fixed (working rules 1 and 7).** Printed state values and rank order only; no computed shares; nothing below state level. |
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

### Part 1: value-line format and checks (pull request #10)

Reviewed by Sonnet, given the diff against `main`, the brief, TICKETS.md, ARCHITECTURE.md sections 5 and 6 and the agreed decisions. It ran the checks and tests and probed the new R14 code with near-miss lines. One blocking, six should-fix and four notes. All resolved below.

| # | Severity | Finding | Resolution |
|---|---|---|---|
| 1 | Blocking | Near-miss value lines (`*` or `+` bullet, no bullet, lower-case `i01`, full-width or box pipes, a one-digit ID) were skipped, so a wrong source or unit passed. | **Fixed.** Any line in an example with an indicator-like ID and a pipe-like character must be a proper value line, or R14 fails ("looks like a value line"). Broken samples added for another bullet, lower case, a look-alike pipe and an indent. |
| 2 | Should fix | Indented lines and lines inside a code block were checked as value lines, but Markdown shows them as code. | **Fixed.** A value line starts at the left margin; an indented one fails as a near miss, and one inside a code block fails. Stated in section 5; two broken samples. |
| 3 | Should fix | An empty state field gave a generic message. | **Fixed.** The message names the empty field, or gives the field count. Broken samples for an empty state and for too many fields. States are not checked against a list (`lists.csv` has none); the draft review checks them, and nothing below state level is allowed. |
| 4 | Should fix | An indicator cited only in prose needed no value line. | **Fixed.** Every indicator an example cites must have at least one value line (section 5 and 6); broken sample added. |
| 5 | Should fix | Marker matching was loose (`Finding:SAMPLE` counted). | **Fixed.** A marker counts only at the start of its own line, exact spelling, followed by a space; stated in section 5. |
| 6 | Should fix | Tests asserted only the rule, not the reason. | **Fixed.** Each R14 broken sample has an `expect.txt`; the test checks the message contains it, and was seen to fail on a wrong text. |
| 7 | Should fix | A future check by start date lets `2026-H2` pass on 3 Dec 2026. | **Answered.** Kept consistent with R17 (a period is in the future if it starts after today) and stated in section 5. The draft review checks that each quoted period is one the custodian has published. |
| 8 | Note | Real units are bare `RM`; value lines with a scale fail until `indicators.csv` is updated. | **Answered.** Planned: part 2 writes each scale into `indicators.csv` with the first value quoted from the release. |
| 9 | Note | `\d` accepted non-ASCII digits. | **Fixed.** Numbers and IDs use ASCII digits only; broken sample added. |
| 10 | Note | The review table's sample count was out of date. | **Fixed.** Ticket-review row 5 now gives the count. |
| 11 | Note | No scope creep. | No change needed. |

#### Re-review of the part 1 fixes

The same reviewer re-ran its probes on the fix commit: findings 1–11 resolved, 9 partly. Three new items:

| # | Finding | Resolution |
|---|---|---|
| N1 | A near miss with non-ASCII digits in the ID (`- I٠1 \| …`) was not caught. | **Fixed.** The near-miss test accepts any digits in the ID, so the line fails. |
| N2 | Legitimate prose with a pipe near an ID (`Finding: I05 \| rose`) failed as a near miss. | **Fixed.** Only a line that starts with an indicator ID (after any indent, bullet or table bar) and holds a pipe must be a value line; prose may use `\|`. A Markdown table row of values fails, so values never bypass the checks; stated in section 5, with a broken sample. |
| N3 | Every indicator named in an example needs a value line, which is strict for prose. | **Answered.** Intended: an example names only indicators it shows a value for. Part 2 follows it. |


### Part 2: framework (pull request to follow)

Reviewed by Sonnet, given the part 2 commit, the brief, TICKETS.md, ARCHITECTURE.md section 5, the working rules above and the text of the three releases the builder read on 4 December 2026 (S01 release page, S05 media statement, S11 infographic). `validate.py` passed with R14 active. Every figure was checked against the releases and matches: S01 323.0 RM billion, 3.7 million persons, 8.6 % (2024: 7.8 %), 3.5 % (2024: 4.6 %); S05 state ranks and values; S11 rooms 347,534 and 350,069, guests 48,697,497 and 47,762,984 (printed as "Overall"), AOR 54.1 and 51.2 %. The I10 rename and the unit scales match the releases. No blocking, seven should-fix and five notes. All resolved or answered below.

| # | Severity | Finding | Resolution |
|---|---|---|---|
| 1 | Should fix | "Faster" and "slower" in the PQ1 tests, finding and implication are the builder's comparisons of printed rates, not printed by DOSM. | **Fixed.** Results are "up"; the finding quotes each rate with its printed 2024 figure, with no comparison. |
| 2 | Should fix | The PQ1 implication "tourism growth translated into greater economic value" was circular, as I01 is itself the value measure. | **Fixed.** Now states that tourism's economic value rose in value added and in jobs, and that it answers PQ1 only partially (G04, G01). |
| 3 | Should fix | PQ3 key issue said value added is "not published by state", although Sabah and Sarawak are. | **Fixed.** "Not published for every state (G05, G01)." |
| 4 | Should fix | The tests said "not testable" and "not applicable" results go to `gaps.csv`, and named I13, I11 and the visitor-spending group, yet no T3 rows were added. | **Fixed.** The rule now applies when a test is run in a worked example; the examples no longer name indicators as untestable. The evidence-gap text says every test in the three examples could be applied, so they add no new gap row. |
| 5 | Should fix | The PQ3 "every state" statement is printed for visitor arrivals, tourist trips and receipts, not tourist arrivals as such. | **Fixed.** Quotes DOSM's wording and says the I06 trend rests on the tourist-trips statement. |
| 6 | Should fix | "Receipts cover a wider group than overnight tourists" is not printed. | **Fixed.** Now: I06 counts tourists, I05 is DOSM's domestic tourism receipts, and the release does not say whether they share a base. |
| 7 | Should fix | PQ2 implication "capacity running ahead of demand" read as an interpretation beyond the test, and cited G02, which is unrelated to hotel capacity. | **Fixed.** Restates the printed moves as a potential mismatch in hotels; G02 removed from that line. |
| 8 | Note | Value lines use 2026-H1 while S11's `latest_period` is 2026-Q2. | **Answered.** The example says so; the `YYYY-Hn` convention is in ARCHITECTURE.md section 5. `sources.csv` is a T1 file and stays unchanged; T4 shows the value line's own period. |
| 9 | Note | "Aligned" for value added against jobs, which are not a supply and demand pair. | **Fixed.** The mismatch test says such pairs are compared by direction only; the example says "aligned: same direction". |
| 10 | Note | "Should" in the framework's opening line. | **Fixed.** "It never states an action for the Ministry." |
| 11 | Note | "2024 levels are not printed" was checked only on the release overview. | **Fixed.** Now "not printed in the release overview". |
| 12 | Note | The commit trailer names a model the reviewer did not expect. | **Answered.** The trailer names the model that built T3, as the session's attribution requires; the reviewer is a different model, as the process needs. |

#### Re-review of the part 2 fixes

The same reviewer re-checked the fix commit against the file and the releases: findings 1–11 resolved and 12 answered; checks and tests pass; no blocking or should-fix issue. Five new notes, all fixed:

| # | Finding | Resolution |
|---|---|---|
| N1 | "A state's rank on tourists is not a guide to its rank on receipts" generalised from three-state lists. | **Fixed.** Now limited to the three-state lists DOSM prints. |
| N2 | "Concentrated" and "overnight" are not DOSM's terms. | **Fixed.** Uses "highest number of domestic tourists" and "highest domestic tourism receipts". |
| N3 | The PQ3 implication put the Sabah and Sarawak exception on international arrivals. | **Fixed.** Split to match G05 (arrivals, Sabah only), G03 (air traffic) and G01 (value added, Sabah and Sarawak). |
| N4 | Two reading limits were the builder's reading, not printed. | **Fixed.** Each now quotes the custodian's own label. |
| N5 | "Cannot show whether it persists" read as a forecast caveat. | **Fixed.** "Only one pair of half-year figures is printed." |

Verdict: ready for the owner. No finding is left unresolved.

