# Review: T2 Priority Indicator Set & Linkage Matrix

**Reviewer:** Sonnet, a different model from the one that builds T2, given the ticket, the brief, ARCHITECTURE.md, CLAUDE.md, `checks/validate.py`, the merged T1 files and this file.
**Date:** 4 December 2026

## Agreed at the start of T2

Agreed by the owner on 4 December 2026, on the builder's recommendation.

- **`indicators.csv`:** the columns in ARCHITECTURE.md section 4.3, unchanged (`indicator_id, name, source_id, lens, unit, selection_reason`). IDs I01 upwards. Each indicator's `lens` is one of its source row's lenses. Target 12–14 indicators, so no approval row is needed.
- **`linkages.csv`:** the columns in section 4.4, unchanged. One row per indicator per policy question. Every indicator is linked at least once; every policy question has at least two indicators.
- **Read-with groups in `lists.csv`:** `list` = `read_with_group`; `value` = a short label starting with its policy question (for example `PQ1-national value`); `belongs_to` = the policy question; `description` = the group's one-line purpose.
- **Gaps in `gaps.csv`:** one new row per policy question with `found_in` = T2, giving its status (missing, partial or none found) and a one-line basis, even where a T1 gap already covers it (refined by ticket review finding 1: its status equals the most serious row and never lowers it). The T1 gaps (G01–G06) are re-read and kept as they are.

## Ticket review

Read cold before the build by Sonnet. Two blocking, twelve should-fix and four notes. All resolved below. The owner asked the builder to resolve them on its recommendation (4 December 2026); the resolutions are the working rules the builder follows, and the draft review checks them.

| # | Severity | Finding | Resolution |
|---|---|---|---|
| 1 | Blocking | One T2 gap row per policy question cannot change any status: a PQ's status is its most serious row, and the T1 rows already give PQ1 partial (G04), PQ2 missing (G02) and PQ3 partial (G01, G03, G05). A "none found" T2 row would contradict them. | **Fixed (working rule).** Each T2 row is a policy-question summary. Its status equals the most serious gap row for that question, counting any new gap T2 finds; T2 can raise a status but never lower one. Its basis names the gap IDs it rests on rather than restating them. New gaps T2 finds get their own rows. |
| 2 | Blocking | PQ2 reads "missing" only because of G02, a sustainability gap on a supporting lens; the real capacity gap is G06 (partial). | **Answered.** G02 stays under PQ2, as decided in the T1 post-merge review (P7), and T2 keeps G01–G06 unchanged. The PQ2 summary row's basis says the "missing" status comes from sustainability evidence (G02) and that capacity evidence itself is partial (G06), so the headline is not read as "no capacity evidence". Flagged to the owner in the pull request. |
| 3 | Should fix | A PQ-level gap row needs one lens, and R10 lets any partial or missing row excuse its lens, so a summary row could hide a core lens with no indicator. | **Fixed (working rule).** A summary row carries the lens of the gap that sets its status. Every core lens must be covered by at least one actual indicator; the builder confirms this by hand and the draft review re-checks it. |
| 4 | Should fix | "Indicator" is loosely defined; several source rows list many measures, some without a custodian definition, and S14 combines domestic and international traffic. | **Fixed (working rule).** An indicator is one measure the custodian prints, in one table or line of one source row. `name` uses the custodian's label for it. `unit` is filled for every row although the check leaves it optional. Combined measures are split or one is chosen (S14: domestic and international are separate). |
| 5 | Should fix | No rule on several indicators from one source row; a one-per-source rule would force in stale rows. | **Fixed (working rule).** Up to three indicators per source row, each a distinct published measure, with the reason in `selection_reason`. S04 and S06 are one survey at two frequencies and S05 is its state edition: the same measure is not picked from more than one of them. |
| 6 | Should fix | "Compatible" is not testable and `why_together` is optional; periods and definitions differ (for example S01, S07 and S10 inbound spending are on different bases). | **Fixed (working rule).** `why_together` is filled on every linkage row. It names the shared coverage and the latest common period, and says outright where frequency, period or definition differ. Compatibility is judged in review, not by script. S01, S07 and S10 spending are never grouped as if they were one measure. |
| 7 | Should fix | Stale or one-off series (S03 2018, S08 census, S12 2023) give no trend, which PQ1 needs. | **Fixed (working rule).** Current (2025 or later), repeating series are preferred. Any older series picked states its age in `selection_reason`. S03 is not picked; G01 remains the state value gap. |
| 8 | Should fix | No check that a linkage's PQ is among its source row's `policy_questions` tags. | **Fixed (working rule).** A linkage's PQ must be one of its source's tags; if a new tag is justified, `sources.csv` is updated first (T1 updated first). The draft review checks every linkage row against its source. No new check is added, to keep ARCHITECTURE.md section 6 unchanged. |
| 9 | Should fix | Nothing stops a read-with group with one indicator or a listed group with no linkage rows. | **Fixed (working rule).** Each group has at least two indicators, and every group in `lists.csv` has linkage rows. Checked by hand and in the draft review. |
| 10 | Should fix | PQ3 and PQ2 evidence is thin; S02 is Sabah only, S09 and S14 are national. | **Answered.** At least two indicators per question are feasible without stretching. A single-state series is described as such, never as state coverage, and the limits appear in the T2 summary rows. |
| 11 | Should fix | S14 passenger traffic is not tourism-only; S13 homestay is a small subset of accommodation. | **Fixed (working rule).** If S14 is picked, `selection_reason` says it is all air passenger traffic (connectivity throughput), not capacity and not tourism-only; OAG seat capacity and load factor are not used (G06). S13 is described as a registered subset, not total capacity. |
| 12 | Should fix | Derived or estimated indicators are not explicitly banned (ratios, per-visitor spend, our own growth rates, state totals from sub-state data). | **Fixed (working rule).** Every indicator is a figure the custodian prints. Ratios and growth rates we would compute are not indicators. Nothing below state level is used (S09 points of entry, S11 localities, S13 clusters). |
| 13 | Should fix | The KPI 2025 report is still "could not be verified" and may hold hotel supply newer than S12. | **Answered.** Not reopened; the owner accepted it in T1 (R3) and the T2 recheck confirmed it. If S12 is picked, its `selection_reason` says the newer report could not be read in full. If it becomes readable, T1 is updated first. |
| 14 | Should fix | S07 sits at 2026-Q2 although Q3 2026 was released. | **Answered.** S07 is used with its recorded 2026-Q2 period, as set at the T2 recheck. The period changes only through a T1 update. |
| 15 | Note | Live pages need rechecking only if the build slips past 4 December 2026 or for flagged rows (S07, S02). | **Answered.** The build runs on 4 December 2026, the `checked_on` date of every row. A later build re-opens the selected rows first. |
| 16 | Note | Several definitions are descriptions, not the custodian's wording; T2 must not claim definitional compatibility for them. | **Fixed (working rule).** Folded into rule 6: no claim of shared definitions where the T1 notes say the custodian gives none. |
| 17 | Note | A source with several lenses lets the builder pick a lens that makes a core lens look covered. | **Fixed (working rule).** Each indicator's lens is the one its measure directly answers, stated in `selection_reason` where the source has several. Core-lens coverage is checked by hand (rule 3). |
| 18 | Note | "None found" never excuses a lens, consistent with section 6; the `## Ticket review` heading was missing. | No change needed beyond adding this section. |

## Draft review

Reviewed after the build by Sonnet, given the diff against `main`, the brief, TICKETS.md, ARCHITECTURE.md, the T1 review and the working rules above. `validate.py` passed. Every Done-when item and working rule was checked by hand: 13 indicators from 8 source rows; each core lens has actual indicators (demand: I06, I07, I10; economic value: I01–I05, I12, I13; supply and connectivity: I08, I09, I11); each policy question has six indicators; every linkage's PQ is among its source's tags; at most three indicators per source row; six groups of three, each listed and used; G07–G09 match the most serious existing row and cite G-IDs; nothing derived, estimated, forecast or below state level. No blocking, seven should-fix and six notes. All resolved or answered below, with one open item (I10, finding 7).

| # | Severity | Finding | Resolution |
|---|---|---|---|
| 1 | Should fix | `PQ1-tourism value added` claimed "one set of DOSM concepts", though DOSM gives no formal definitions (G04). | **Fixed.** Now "same account (S01)" and says DOSM gives no formal definition (G04). |
| 2 | Should fix | `PQ1-visitor spending` called all three "national", but I05 is resident spending by state and I04 and I13 are inbound. | **Fixed.** `why_together` names who spends and the coverage of each. |
| 3 | Should fix | I05 was called a "household survey", which `sources.csv` does not say. | **Fixed.** Now "Domestic Tourism Survey S05". |
| 4 | Should fix | I11 was described as "all air passengers" and "quarterly", but it is international traffic and S14 is ad hoc. | **Fixed.** Now "all international passengers at licensed aerodromes" and "ad hoc issues, latest 2026-Q1". |
| 5 | Should fix | I12 sized registered homestays as "a small part of accommodation", a fact not in the Evidence Map. | **Fixed.** Now "registered homestay programme only, not total accommodation or capacity". |
| 6 | Should fix | Multi-lens sources did not say which lens each measure answers (working rule 17). | **Fixed.** I03, I05, I06, I08, I09, I10 and I12 now name their lens; I08 as utilisation of room stock. |
| 7 | Should fix | I10 "Hotel guests (domestic and international)" may be a combined measure (working rule 4). | **Answered, open item flagged to the owner.** The S11 infographic could not be opened from this session on 4 Dec 2026 (the host did not resolve), so whether a total is printed could not be confirmed. I10 keeps the T1 wording, its reason says the printed form is to be confirmed, and T3 confirms it before any figure is quoted. If only separate figures are printed, I10 is split or one is chosen then. |
| 8 | Note | I08's reason overclaimed AOR as "the direct test" of capacity keeping pace with demand. | **Fixed.** Now "how much of the available hotel room supply is taken up", with the cumulative Jan–Jun 2026 period. |
| 9 | Note | `unit` gives "RM" with no scale. | **Answered.** `sources.csv` records no scale and the column is optional; the printed scale is added when T3 first quotes a value. |
| 10 | Note | Names follow the T1 `measures` wording, not a re-read custodian label. | **Answered.** Accepted for the draft; names are checked against the releases when T3 or T4 quotes figures. |
| 11 | Note | The PQ2 flows group called all three "national" and mixed populations without saying so. | **Fixed.** `why_together` names each population, coverage and period. |
| 12 | Note | S01's internal tourism expenditure was not picked, and the choice was not recorded. | **Fixed.** I02's reason now says why. |
| 13 | Note | G09 restated the T1 gaps and repeated "Partial:". | **Fixed.** G07 and G09 now start "Set by G…" and keep one line. |

### Re-review of the fixes

The same reviewer re-checked the fix commit: findings 1–6 and 8–13 resolved in the files; finding 7 accepted as answered, with I10 an open item flagged to the owner in the pull request. Four new notes:

| # | Finding | Resolution |
|---|---|---|
| N1 | The summary said "All resolved", but finding 7 is answered with an open item. | **Fixed.** Summary now says one open item (I10). |
| N2 | I01, I02, I04, I11 and I13 come from multi-lens sources but did not name their lens (working rule 17). | **Fixed.** Each now names its lens. |
| N3 | I02 said spending is covered "from more current series", but only I04 is more current. | **Fixed.** Now "as I04, I05 and I13 cover spending on other bases". |
| N4 | I10's reason carried process text that the web page would display. | **Fixed.** Shortened to "printed form to be confirmed"; the process stays in this file (finding 7). |

Verdict: ready for the owner, with the I10 open item flagged. No blocking or should-fix issue left.
