# Review: ticket list and architecture alignment

**Reviewed:** `TICKETS.md` (new) and the aligning changes to `ARCHITECTURE.md`, `brief/project-brief.md`, `CLAUDE.md` and the folder READMEs.
**Reviewer:** a different model from the one that drafted the change, reading the files and the raw diff against `main`.
**Checked against:** the brief (scope rules and definition of done), ARCHITECTURE.md, and the Build With Me guide's ticket practice (outcome, acceptance criteria, out of scope, data touched, risk).
**Date:** 3 December 2026

Reviewer's summary: every section of ARCHITECTURE.md maps to a ticket, the brief's per-output definition of done is carried into T1–T3, and no scope rule is broken. Two blocking and twelve other findings, all resolved below.

| # | Severity | Finding | Resolution |
|---|---|---|---|
| 1 | Blocking | `lists.csv` and `approvals.csv` have no defined columns, but T0 is told to create them from section 4. | **Fixed.** T0 now starts by agreeing both layouts with the owner and adding them as ARCHITECTURE.md sections 4.6 and 4.7, with the minimum fields each must hold. |
| 2 | Blocking | Illustrative worked-example values contradict T4's "every figure links to its official source". | **Fixed.** T4 shows illustrative values with a visible "Illustrative" label and no source link; they are the only exemption. |
| 3 | Should fix | Brief gives T1 "Depends on: Brief agreed"; TICKETS.md says T0. Diagram showed T4 detached from T0. | **Fixed.** Brief now says T1 depends on T0; diagram redrawn with T4 under T0. |
| 4 | Should fix | "Other official government bodies" is open-ended and not covered by T1's done criteria. | **Fixed.** Defined as Malaysian federal or state ministries, departments, agencies, statutory bodies and the central bank. The list is agreed with the owner at the start of T1; its releases are checked and logged in the T1 review. Companies (including government-linked) and international organisations are out of scope. |
| 5 | Should fix | No defined line format for worked-example values, so T0 and T4 cannot check or extract them. | **Fixed.** T3 agrees a fixed line format at its start, adds it to ARCHITECTURE.md section 5, and extends `validate.py` to check it. |
| 6 | Should fix | The pre-build ticket review has no place to be recorded. | **Fixed.** Both reviews go in `reviews/Tn-review.md`, under `## Ticket review` and `## Draft review`. |
| 7 | Should fix | Per-question gap status is ambiguous when a question has several gap rows. | **Fixed.** ARCHITECTURE.md section 4.5 now says the status is the most serious row and the basis is that row's basis. |
| 8 | Should fix | T4 acceptance criteria weak: "match the mockups" untestable, no failure cases, "no placeholder content" impossible before T3. | **Fixed.** T4 now requires the sections, filters and columns of each mockup; the build stops on invalid input and shows "not yet available" for empty tables; the final check is after T3 is merged. |
| 9 | Should fix | The brief's "for every output" clause (structure agreed, review clean) is not in each "Done when". | **Fixed.** TICKETS.md states that clause is part of every ticket's "Done when". |
| 10 | Minor | Empty data files would fail rules that need content. | **Fixed.** T0 states when each rule becomes active (rows present, T2, T3). |
| 11 | Minor | Some integrity checks are missing (unique IDs, `related_source_id`, excluded URL domain, future periods). | **Fixed.** Added to T0 and to ARCHITECTURE.md section 6. |
| 12 | Minor | CLAUDE.md says `validate.py` runs "once it exists". | **Answered, no change.** That wording stays correct until T0 is merged. |
| 13 | Minor | ARCHITECTURE.md section 8 names `reviews/` loosely. | **Fixed.** Now names `reviews/Tn-review.md`. |
| 14 | Minor | T4's risk mentions "placeholder content", which belongs to the mockups. | **Fixed.** Risk reworded to an illustrative value read as real. |

No findings are left unresolved.
