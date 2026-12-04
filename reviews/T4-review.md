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

Read cold before the build. Five blocking, twelve should-fix and three notes. Resolutions are filled in once the owner has agreed the decisions.

| # | Severity | Finding | Suggested resolution | Resolution |
|---|---|---|---|---|
| 1 | Blocking | Figures in framework prose (e.g. "8.6 per cent", "+0.73 per cent", "350,069") have no value line, so no source link or period of their own; TICKETS.md requires every figure shown to link to its source and show its period. | Show each example's value lines as a linked table, and label the prose "Figures in this text are from the sources listed above"; or T3 adds value lines for printed rates. | Pending (decision 1) |
| 2 | Blocking | Period shown is unspecified: value lines use `2026-H1` while `sources.csv` records `2026-Q2`; most indicators have no value line. Links go to the release page, not the figure. | Show the value line's own period next to a value; show the source's `latest_period` as "Source latest" in tables. Fail the build if a value line's source has no URL. State that links go to the release. | Pending |
| 3 | Blocking | Overview tiles (counts, linked indicators per PQ, "sources last checked") are not covered; `checked_on` varies per row. | Allow record counts from CSV rows only; "last checked" = earliest `checked_on`. No tourism totals, shares or averages. | Pending (decision 3) |
| 4 | Blocking | Gap-status tie: PQ2 has two `missing` rows (G02, G08); "its basis is that row's basis" is not deterministic. | Rank missing > partial > none found; tie → latest `found_in`, then highest ID (G08 for PQ2); list the other tied rows. Unit test. | Pending (decision 4) |
| 5 | Blocking | All three real examples are `latest-period`, so the illustrative branch never runs on real files. | Unknown `Data status` stops the build; `build.py --root` lets tests build `checks/samples/good` (which has illustrative examples) and assert the label and no link. | Pending |
| 6 | Should fix | Evidence Map filters need JS or one page per combination; no mockup has a script. | Small inline vanilla JS that only hides rows already on the page; all rows show without JS. | Pending (decision 2) |
| 7 | Should fix | Mockup filter options hardcode three custodians; real data has more (CAAM, BNM in excluded). | Build every option from `lists.csv`. | Pending |
| 8 | Should fix | Mockup group labels (`PQ1-A`…) and indicator pairs do not match the real ones. | Use real labels and wrap cells; "match the mockup" means sections, filters and columns, not wording. | Pending (decision 8) |
| 9 | Should fix | R14 checks headings and marker lines, not the bold-label bullets the page needs. | Tolerant parser keyed on R14 headings and bold labels; stop with a clear message if an expected label is missing; escape all text; reuse `validate.py` patterns by import. | Pending |
| 10 | Should fix | "Required file" is undefined; partial data before T3. | Required: the seven `data/*.csv` and `framework/framework.md`; header-only table → "not yet available"; non-zero exit and no partial output on failure. | Pending (decision 5) |
| 11 | Should fix | How `build.py` runs validation is unspecified. | Import and call `validate`; pass through `--today`; add `--root` and `--out`. T4 does not edit `validate.py`. | Pending |
| 12 | Should fix | Dependencies and tests unspecified. | Python stdlib only; unit tests for gap status, illustrative label, missing file, empty table, escaping and links; smoke-build real and sample files. | Pending (decision 6) |
| 13 | Should fix | CI does not run the build or `site/` tests. | Add both to `validate.yml`; no public artifact upload. | Pending |
| 14 | Should fix | No mechanism for the owner to see the screens without hosting (D6). | Owner opens `site/output/` locally (folder or zip) plus screenshots in the review; Vercel mockups stay placeholder-only; no preview deployment. | Pending (decision 7) |
| 15 | Should fix | Real fields not in mockups (`notes`, `unit`, PQ wording, repeated `why_together`, approvals); mockup's per-custodian "releases checked" line has no data. | Map T1/T2/T3 to Evidence Map/Indicator set/Framework; de-duplicate `why_together`; show `notes` in the detail; drop or derive "releases checked" and say which. | Pending |
| 16 | Should fix | Geography lens has no indicator and no gap row. | Show "none selected, none recorded"; no new data in T4. | Pending (decision 9) |
| 17 | Should fix | Scope traps: computed deltas, sparklines, sub-state detail. | Tables only, no charts, no computed values; state level only; a scope line on each page. | Pending |
| 18 | Note | Mockup PQ statuses and footer differ from real ones. | Compare structure only; real footer "Built from data/ and framework/ on <date>". | Pending |
| 19 | Note | Non-ASCII text, quotes, `%20` in URLs. | UTF-8 (`utf-8-sig` reads), `html.escape` everywhere, `rel="noopener"`. | Pending |
| 20 | Note | Wide tables, print, accessibility. | Keep mockup ARIA markup; `overflow-x`; basic print style. | Pending |
