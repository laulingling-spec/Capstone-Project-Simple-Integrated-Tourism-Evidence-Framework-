# Review: T4 Read-only web page

**Reviewer:** Sonnet, a different model from the one that builds T4, given the ticket, the brief, CLAUDE.md, ARCHITECTURE.md, `checks/validate.py`, the merged data and framework files, the mockups and the T1–T3 reviews.
**Date:** 4 December 2026

## Agreed at the start of T4

Agreed by the owner on 4 December 2026, on the builder's recommendation, after the ticket review below.

1. **Figures in the framework text:** each worked example shows its value lines as a table with the official source link and period. A note under the table says the figures in the example's text come from the sources listed in it. T3 is not reopened.
2. **Evidence Map filters:** a small inline script, no libraries and no network calls, that only hides rows already on the page. Without the script every row shows and the filter form is hidden.
3. **Overview counts:** counts of rows in the data files only, and the earliest `checked_on` in `sources.csv` ("every source last checked on or after"). No tourism totals, shares or averages anywhere.
4. **Gap status:** most serious row (missing, then partial, then none found); on a tie, the latest `found_in`, then the highest gap ID. The other rows with the same status are listed beside it ("Also missing: G02").
5. **Required files:** the seven `data/*.csv` files and `framework/framework.md`. If one is missing, or `checks/validate.py` fails, the build stops with a clear message and writes nothing. A table with a header and no rows shows "Not yet available".
6. **Technology:** Python standard library only. Tests in `site/test_build.py`; CI runs them and the build.
7. **How the owner sees the screens:** `site/output/` opened from disk (folder or zip), plus screenshots in the review. The Vercel mockups keep their placeholder data. No preview deployment and no CI upload of the built page.
8. **Match the mockup:** the same sections, filters and columns; wording, group labels, counts and statuses come from the real files.
9. **Geography lens:** shown as "0 · none selected, none recorded". No new data in T4.

## Ticket review

Read cold before the build. Five blocking, twelve should-fix and three notes. Each is resolved by the decisions agreed above; the draft review checked them.

| # | Severity | Finding | Suggested resolution | Resolution |
|---|---|---|---|---|
| 1 | Blocking | Figures in framework prose (e.g. "8.6 per cent", "+0.73 per cent", "350,069") have no value line, so no source link or period of their own; TICKETS.md requires every figure shown to link to its source and show its period. | Show each example's value lines as a linked table, and label the prose "Figures in this text are from the sources listed above"; or T3 adds value lines for printed rates. | **Fixed (decision 1).** Each example's values are a table with source link and period; a note under it says the text's figures come from those sources, and that comparison periods and growth rates in the text are the custodian's own (draft review 2). |
| 2 | Blocking | Period shown is unspecified: value lines use `2026-H1` while `sources.csv` records `2026-Q2`; most indicators have no value line. Links go to the release page, not the figure. | Show the value line's own period next to a value; show the source's `latest_period` as "Source latest" in tables. Fail the build if a value line's source has no URL. State that links go to the release. | **Fixed.** The value line's own period is shown beside each value; tables show the source's `latest_period`; the PQ pages say which ("worked example" or "latest in source"). The build stops if a value's source has no https link. The README says links go to the release. |
| 3 | Blocking | Overview tiles (counts, linked indicators per PQ, "sources last checked") are not covered; `checked_on` varies per row. | Allow record counts from CSV rows only; "last checked" = earliest `checked_on`. No tourism totals, shares or averages. | **Fixed (decision 3).** Row counts only, with a line saying the page computes no tourism figures; "every source last checked on or after" the earliest `checked_on`. |
| 4 | Blocking | Gap-status tie: PQ2 has two `missing` rows (G02, G08); "its basis is that row's basis" is not deterministic. | Rank missing > partial > none found; tie → latest `found_in`, then highest ID (G08 for PQ2); list the other tied rows. Unit test. | **Fixed (decision 4).** Tie-break by latest `found_in`, then highest ID; PQ2 shows G08 with "Also missing: G02". Unit tests cover it. |
| 5 | Blocking | All three real examples are `latest-period`, so the illustrative branch never runs on real files. | Unknown `Data status` stops the build; `build.py --root` lets tests build `checks/samples/good` (which has illustrative examples) and assert the label and no link. | **Fixed.** An unknown data status stops the build. `--root` builds `checks/samples/good`, and the tests check the illustrative label, the note and that no link appears. |
| 6 | Should fix | Evidence Map filters need JS or one page per combination; no mockup has a script. | Small inline vanilla JS that only hides rows already on the page; all rows show without JS. | **Fixed (decision 2).** Inline script, no libraries or network calls; the form is hidden without it and every row shows (draft review 1). |
| 7 | Should fix | Mockup filter options hardcode three custodians; real data has more (CAAM, BNM in excluded). | Build every option from `lists.csv`. | **Fixed.** Custodian, lens and policy-question options come from `lists.csv`; the Overview names the custodians actually used. |
| 8 | Should fix | Mockup group labels (`PQ1-A`…) and indicator pairs do not match the real ones. | Use real labels and wrap cells; "match the mockup" means sections, filters and columns, not wording. | **Fixed (decision 8).** Real group labels everywhere, cells wrap; mockup wording, groups and pairs are not carried over. |
| 9 | Should fix | R14 checks headings and marker lines, not the bold-label bullets the page needs. | Tolerant parser keyed on R14 headings and bold labels; stop with a clear message if an expected label is missing; escape all text; reuse `validate.py` patterns by import. | **Fixed.** The page renders the text under each heading as written (bullets, bold, code), escaped; the Tests table uses the bold labels when all three are present, otherwise the text as written. Any `##` or `###` section the page would not show stops the build, so nothing is dropped. Patterns are imported from `validate.py`. |
| 10 | Should fix | "Required file" is undefined; partial data before T3. | Required: the seven `data/*.csv` and `framework/framework.md`; header-only table → "not yet available"; non-zero exit and no partial output on failure. | **Fixed (decision 5).** Required: the seven CSVs and `framework.md`. A failed build exits 1 and leaves any earlier output untouched. |
| 11 | Should fix | How `build.py` runs validation is unspecified. | Import and call `validate`; pass through `--today`; add `--root` and `--out`. T4 does not edit `validate.py`. | **Fixed.** `build.py` imports `validate` and passes `--today`; `--root` and `--out` added. `validate.py` is unchanged. |
| 12 | Should fix | Dependencies and tests unspecified. | Python stdlib only; unit tests for gap status, illustrative label, missing file, empty table, escaping and links; smoke-build real and sample files. | **Fixed (decision 6).** Standard library only; 27 tests in `site/test_build.py`. |
| 13 | Should fix | CI does not run the build or `site/` tests. | Add both to `validate.yml`; no public artifact upload. | **Fixed.** CI runs the `site/` tests and the build; nothing is uploaded. |
| 14 | Should fix | No mechanism for the owner to see the screens without hosting (D6). | Owner opens `site/output/` locally (folder or zip) plus screenshots in the review; Vercel mockups stay placeholder-only; no preview deployment. | **Fixed (decision 7).** The owner opens `site/output/` from disk; screenshots are shared with her directly and not committed, because the repository is public. The Vercel mockups are unchanged. |
| 15 | Should fix | Real fields not in mockups (`notes`, `unit`, PQ wording, repeated `why_together`, approvals); mockup's per-custodian "releases checked" line has no data. | Map T1/T2/T3 to Evidence Map/Indicator set/Framework; de-duplicate `why_together`; show `notes` in the detail; drop or derive "releases checked" and say which. | **Fixed.** Found in is shown as Evidence Map / Indicator set / Framework; repeated `why_together` lines are shown once; `notes` are in each source's "Definition and notes"; the "releases checked" line is derived as the latest `checked_on` per custodian across `sources.csv` and `excluded.csv`, and labelled so. |
| 16 | Should fix | Geography lens has no indicator and no gap row. | Show "none selected, none recorded"; no new data in T4. | **Fixed (decision 9).** "Geography · 0, none selected, none recorded"; Sustainability shows G02 and G08. |
| 17 | Should fix | Scope traps: computed deltas, sparklines, sub-state detail. | Tables only, no charts, no computed values; state level only; a scope line on each page. | **Fixed.** Tables only, no charts and no computed values; a scope line is in every page footer. |
| 18 | Note | Mockup PQ statuses and footer differ from real ones. | Compare structure only; real footer "Built from data/ and framework/ on <date>". | **Fixed.** Real statuses and a real footer naming the build date and that the checks passed; no mockup banner. |
| 19 | Note | Non-ASCII text, quotes, `%20` in URLs. | UTF-8 (`utf-8-sig` reads), `html.escape` everywhere, `rel="noopener"`. | **Fixed.** UTF-8 throughout, every text and attribute escaped (tested), external links `rel="noopener"`. |
| 20 | Note | Wide tables, print, accessibility. | Keep mockup ARIA markup; `overflow-x`; basic print style. | **Fixed.** Mockup ARIA markup kept, wide tables scroll, a print style added. |

## Draft review

Reviewed by Sonnet against TICKETS.md T4, the brief's definition of done and scope rules, CLAUDE.md, ARCHITECTURE.md section 7 and D6, decisions 1–9 and ticket-review findings 1–20. It built the real files and the sample set, ran every test and the checks, compared each page with its mockup and `framework.html` with `framework.md` line by line, and loaded the pages with and without JavaScript. No network requests, no computed figures, no sub-state content, no prescriptive wording added by the build, no placeholder text.

| # | Severity | Finding | Resolution |
|---|---|---|---|
| 1 | Should fix | Without JavaScript the filter form showed and did nothing: `.filters{display:flex}` overrode `hidden`. | **Fixed.** `[hidden]{display:none!important}`; checked in a browser with JavaScript off (form hidden, all 14 rows shown) and by a test. |
| 2 | Should fix | The note "for the periods shown" overclaimed: PQ1 text quotes 2024 rates and PQ2 printed changes not in the table. | **Fixed.** The note now says comparison periods and growth rates in the text are the custodian's own, printed in the same release. |
| 3 | Should fix | Output swap deleted the old folder before renaming the new one in. | **Fixed.** The old output is moved aside, the new one renamed in, then the old deleted; restored if the rename fails. Tested. |
| 4 | Note | Gap links work. | No change. |
| 5 | Should fix | No test of the filter attributes or of an unknown data status. | **Fixed.** Tests check each row's custodian, lens, policy-question and search attributes against the CSV, and that an unknown status stops the build. The filters themselves were also run in a browser. |
| 6 | Note | The mockup's "Selected entry" card is an inline "Definition and notes" per row; "Releases checked" is the latest check date per custodian. | **Answered.** Same content; both stated in the owner summary. |
| 7 | Note | The framework title was dropped, and an unexpected `##` section would be dropped silently. | **Fixed.** The title is shown; any `##` or `###` the page does not show stops the build. Tested. |
| 8 | Note | No `aria-live` on the row count; `aria-label` on a plain cell is ignored. | **Fixed.** `aria-live="polite"` on the count; "Not linked" is visually hidden text. |
| 9 | Note | An example heading not matching a policy question would show "Not yet available" silently. | **Fixed** by 7: an unknown `###` under Worked examples stops the build. |
| 10 | Note | Build-added text is descriptive only. | No change. |

#### Re-review of the fixes

The same reviewer re-checked the fix commit: findings 1–10 resolved, no new issue. It rebuilt the real files and the sample set, re-ran all tests and the checks, confirmed in a browser that the filter form is hidden without JavaScript (all 14 rows shown) and works with it, and checked the new note wording against `framework.md` (accurate for PQ1 and PQ2; generic but not wrong for PQ3, which quotes no rates).

Verdict: ready for the owner. No finding is left unresolved.
