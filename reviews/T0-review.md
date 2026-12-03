# Review: T0 Data files and checks

**Reviewer:** a different model from the one that built T0, given the ticket, ARCHITECTURE.md, the brief and CLAUDE.md, and (for the draft review) the diff and the files.
**Date:** 3 December 2026

## Ticket review

Read cold before the build. Three blocking, eleven should-fix and three minor findings. All resolved below.

| # | Severity | Finding | Resolution |
|---|---|---|---|
| 1 | Blocking | The count, lens and linkage rules switch on when `indicators.csv` has rows, so a partial T2 pull request would fail. | **Answered.** ARCHITECTURE.md section 6 now says the indicator set and its linkages land in one T2 pull request. A partial set failing the check is the intended guard. |
| 2 | Blocking | The framework rule's headings, `Data status` format and worked-example boundaries are undefined. | **Answered.** Section 5 already fixes the headings and the two `Data status` values. A worked example is the text under its `### PQn …` heading up to the next heading. R14 checks exactly that; T3 adds the value-line format. |
| 3 | Blocking | A workflow marks a pull request as failing but does not itself block the merge. | **Fixed (owner action).** Section 6 and the workflow say so. The owner makes `validate` a required check on `main` (repository Settings > Branches). |
| 4 | Should fix | Sample files are not in the layout and could look like invented evidence. | **Fixed.** `checks/samples/` and `checks/test_validate.py` added to section 3. Every sample row is marked SAMPLE, and nothing outside `checks/` reads them. |
| 5 | Should fix | "Header-only files" contradicts a filled `lists.csv`. | **Fixed.** Section 4.6 and `data/README.md` say `lists.csv` is the one file with rows from T0. Only group rows wait for T2. |
| 6 | Should fix | File format undefined (encoding, header order, quoting, blanks, trimming). | **Fixed.** "File format" added to section 4: UTF-8 (byte-order mark accepted), exact header and order, quoting, blank lines ignored, values trimmed. |
| 7 | Should fix | Multi-value and case rules undefined. Placeholders ("TBC") would pass as filled. | **Fixed.** Values are split on `;` and trimmed. Empty or repeated items fail (R04). Matching is exact and case-sensitive. Placeholders count as empty. |
| 8 | Should fix | Domain matching ambiguous; lookalike hosts and userinfo tricks. | **Fixed.** `https` only. A URL with `@` in the host part is rejected. The host must equal the domain or end in `.domain`. Tested with `dosm.gov.my.example.com`. A source's custodian is **not** required to match its domain's custodian, because one official body may host another's table. The T1 review checks this. |
| 9 | Should fix | The excluded-URL rule stops a non-official series being recorded as excluded. | **Answered, intended.** `excluded.csv` records series found in the releases of the agreed official custodians (section 4.2). Non-official sources are out of scope and are not mapped at all. |
| 10 | Should fix | "Future" undefined; no fixed date for tests. | **Fixed.** A period is future if it starts after today. Dates and months are validated. `checked_on` and `approved_on` cannot be in the future (R17). `--today` fixes the date for tests. |
| 11 | Should fix | A `none found` gap row could excuse a core lens with no indicator. | **Fixed.** Only a `partial` or `missing` gap row covers a core lens (R10). Tested both ways. |
| 12 | Should fix | No uniqueness check on (policy question, indicator) in linkages; no ID format; `found_in` not listed. | **Fixed.** Repeated linkage rows fail (R15). IDs are a letter plus two or more digits. `found_in` and the approval subject are fixed in the script, as section 4.6 says. |
| 13 | Should fix | Editing `lists.csv` silently widens what counts as official. | **Answered.** Every change goes through a pull request that the owner merges. Section 4.6 says changes to the list are read by the owner. No extra tooling. |
| 14 | Should fix | Output contract: row numbering, report all failures, exit code, root argument, Python version, workflow permissions. | **Fixed.** Rows are numbered as in Excel (header = row 1). Every failure is listed. The script exits 1 on any failure and takes `--root`. It uses the standard library only (Python 3.10+, CI uses 3.12). The workflow has read-only permissions. |
| 15 | Should fix | `lists.csv`: `belongs_to` has several meanings. | **Fixed.** Each list's `belongs_to` is fixed and checked (R02). (list, value) is unique. The checks read a group's policy question from `belongs_to`, not its label. |
| 16 | Should fix | `approvals.csv`: rule undefined; suggest an `approved_by` column. | **Fixed / answered.** Subject must be `indicator_count`. The value must be a whole number equal to the actual count, so a stale approval fails. A justification and a valid, non-future date are required. No `approved_by` column: the owner approves by merging the pull request, which Git records, and the repo avoids personal data. |
| 17 | Minor | T0 and T4 are not in the brief's ticket table. | **Answered.** They are tooling. The owner agreed them in TICKETS.md (3 Dec 2026). |

## Draft review

The reviewer read the diff against the ticket, ran the tests and the script, and tried its own edge cases on copies of the sample set. All five "Done when" items were met, apart from the two the reviewer flagged: the merge block, which is an owner setting (ticket review #3), and this section itself. Four should-fix and four minor findings. All resolved below; the reviewer then checked the fixes.

| # | Severity | Finding | Resolution |
|---|---|---|---|
| 1 | Should fix | A backslash in the host (`https://evil.example\.dosm.gov.my/x`) passed the official-domain check; browsers would go to `evil.example`. | **Fixed.** URLs with a backslash, space or control character are rejected, and the host must be plain letters, digits, dots and hyphens. New broken sample `R05-url-backslash-host`. |
| 2 | Should fix | `latest_period` `0000` crashed the script instead of failing. | **Fixed.** Years before 1900 fail as a format error (R07). New broken sample `R07-period-year-zero`. |
| 3 | Should fix | An approval value like `²` crashed the script. | **Fixed.** Only the digits 0–9 count as a number. New broken sample `R07-approval-value-not-number`. |
| 4 | Should fix | A malformed URL (`https://[bad`) crashed the script. | **Fixed.** A URL that cannot be read fails R05. New broken sample `R05-url-malformed`. |
| 5 | Minor | R13 counted a gap row with a disallowed status or a placeholder basis. | **Fixed.** Only rows with an allowed status and a real basis count. The old `R07-gap-status-not-allowed` sample now rightly fails R13 too, so it was replaced by `R07-gap-found-in-not-allowed`. |
| 6 | Minor | A too-broad domain such as `gov.my` in `lists.csv` would make any `*.gov.my` site count as official. | **Fixed.** A domain must be a bare host name of at least three parts (R02). New broken sample `R02-domain-too-broad`. |
| 7 | Minor | `Data status:` must start its own line; T3 authors need to know. | **Fixed.** ARCHITECTURE.md section 5 now states the exact line shape. |
| 8 | Minor | `splitlines()` splits on unusual line-break characters. | **Fixed.** The file is read with `csv` and `newline=""`, as Python's documentation recommends. |

**Re-check:** the reviewer re-ran its edge cases against the fixes and reported the build clean. It also confirmed that CRLF line endings, quoted line breaks, an explicit `:443` port and an upper-case host all pass. One note, not a finding: a future official domain with only two parts would need the domain rule relaxed then.

No findings are left unresolved.
