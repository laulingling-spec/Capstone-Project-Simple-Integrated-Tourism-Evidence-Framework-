# Architecture: Simple Integrated Tourism Evidence Framework

**Services Industry Division, Ministry of Economy, Malaysia**
Status: agreed · updated 3 December 2026 to match [`TICKETS.md`](TICKETS.md) · Owner: Lau Ling Ling

The [project brief](brief/project-brief.md) says *what* we are building and *why*. This document says *how*: where the evidence is kept, how the three outputs are produced from it, how changes are checked, and what we are deliberately not building. If this document and the brief ever disagree, the brief wins.

---

## 1. Decisions at a glance

| # | Decision | Why | What we gave up |
|---|---|---|---|
| D1 | The evidence map, indicator set, matrix and gaps are kept in **plain CSV tables**. | One source of truth that opens in Excel, is easy to review line by line, and needs no database. | No live editing screen. Changes are made in the files and reviewed. |
| D2 | The **framework is written in Markdown**. | It is prose with tables. Markdown is readable on GitHub and converts to Word or PDF. | Less layout control than Word. |
| D3 | A **read-only web page** is generated from the CSV and Markdown files by one short script. | Policymakers can browse the evidence map, the matrix and the framework in one place. | One small script to maintain. |
| D4 | **No database, no sign-in, no personal data.** | Everything is published official statistics, so there is nothing private to protect. | No per-user views or comments on the page itself. |
| D5 | **GitHub** holds the files and their history. Every change goes through a pull request (a proposed change that is reviewed before it is accepted). | Every change is reviewable and can be undone. | One more tool for the team to learn. |
| D6 | **No public deployment until Lau Ling Ling approves it.** Until then the page is built locally and shared as files. The mockups in `mockups/` are the one exception: they hold placeholder data only, and the owner approved hosting them on Vercel on that basis. | This is Ministry work, and a public page is hard to take back. | Sharing the page by link waits for that approval. |
| D7 | **One language, Python,** for both the checks and the page. | One thing to install and learn; Python is common in statistics teams. | Less polished web tooling than a full web framework. |

**What the repo holds.** Mostly *metadata about* the evidence (who publishes what, how it is defined, how often, for which areas), not the statistics themselves. The only figures in the repo are the few values used in the framework's worked examples, each with its source and period (section 5).

## 2. How the pieces fit

```
Official releases (DOSM TSA, MOTAC, Tourism Malaysia, other official government bodies)
        │  reviewed by hand; we do not collect new data
        ▼
data/sources.csv + data/excluded.csv ──► T1 Evidence Map
        │
        ▼
data/indicators.csv + data/linkages.csv ──► T2 Priority Indicator Set & Linkage Matrix
        │
        ▼
framework/framework.md ──► T3 Framework (Organise, Connect, Assess, Interpret)

data/gaps.csv  ◄── gaps recorded at every step (T1, T2, T3)

checks/validate.py  ──► runs on every pull request; blocks a merge that breaks a rule
site/build.py       ──► builds the read-only web page from all of the above
```

Each output builds on the one before it, matching the brief's ticket order (T1, then T2, then T3). T0 sets up the files and checks first; T4 builds the page last. See [`TICKETS.md`](TICKETS.md). Nothing flows backwards: an indicator can only exist if its source is in the Evidence Map. If T2 or T3 needs a new source, T1 is updated first, so the Evidence Map stays the single record of sources.

## 3. Repository layout

```
README.md               What this is and how to open it
ARCHITECTURE.md         This document
TICKETS.md              The five build tickets (T0–T4), their order and definition of done
CLAUDE.md               Standing rules for the AI agent (scope, definitions of done, review step)
brief/
  project-brief.md      The governing brief (the only copy in the repo)
.github/
  workflows/validate.yml  Runs checks/validate.py on every pull request (T0)
data/                   All files created empty in T0, filled in T1–T3
  sources.csv           Evidence Map (T1)
  excluded.csv          Series checked and left out, with reasons (T1)
  indicators.csv        Priority Indicator Set (T2)
  linkages.csv          Linkage Matrix (T2)
  gaps.csv              Evidence gaps (T1, T2, T3)
  lists.csv             Allowed values (section 4)
  approvals.csv         Owner approvals the checks rely on, e.g. an indicator count outside 12–14
framework/
  framework.md          The framework (T3), including the three worked examples
checks/
  validate.py           Checks the files against the rules in section 6
  test_validate.py      Tests every rule both ways on the sample files
  samples/              Test-only sample files marked SAMPLE (never real evidence; nothing else reads them)
site/
  build.py              Builds the read-only web page into site/output/ (T4)
mockups/                Static mockups of the 7 screens, placeholder data only
reviews/
  T0-review.md ... T4-review.md   Independent review findings for each ticket, and how each was resolved
```

## 4. Data model

Each table has one row per item. IDs are short and stable (for example `S01`, `I01`, `G01`) so that tables can point at each other. Columns marked **DoD** are required by the brief's definition of done and must not be empty.

**File format** (checked by `validate.py`, rule R01 onwards):
- CSV, comma-separated, saved as UTF-8 (Excel's "CSV UTF-8" is fine; its byte-order mark is accepted). A value containing a comma goes in double quotes.
- The header row holds exactly the columns below, in the same order. Blank lines are ignored; spaces around a value are ignored.
- An empty cell, or one holding only a placeholder (`TBC`, `TBD`, `n/a`, `-`, `?`, `unknown` and the like), counts as empty.
- IDs are a letter and at least two digits: `S01`, `I01`, `G01`, `A01`.
- Columns that take several values (`lenses`, `policy_questions`) separate them with `;`, with no empty or repeated items.
- Values must match `lists.csv` exactly, including capitals (`National and State`, `none found`).
- A URL is `https://` and its host is an official domain or one of its subdomains (`data.tourism.gov.my` counts for `tourism.gov.my`; `dosm.gov.my.example.com` does not).
- A period is "in the future" if it starts after today: in December 2026, `2026` and `2026-Q4` are allowed, `2027` is not.

**Allowed values** (kept in `data/lists.csv`, so they can be changed without touching the script):
- **Custodian:** DOSM, MOTAC, Tourism Malaysia. Other official government bodies (for example Bank Negara Malaysia or the Civil Aviation Authority of Malaysia) are added, with their official domain, when T1 first uses them. Non-official sources (industry bodies, companies, media, academic papers) stay out (open question 1, resolved).
- **Official domains:** `dosm.gov.my`, `motac.gov.my`, `tourism.gov.my` (including subdomains such as `data.tourism.gov.my`). Others added with their custodian.
- **Lens:** demand and visitor profile, economic value, supply and connectivity (the three **core** lenses); geography, sustainability (supporting).
- **Policy question:** PQ1 Value, PQ2 Capacity, PQ3 Geography.
- **Geographic coverage:** National, State, National and State. Anything below state level is out of scope and goes to `excluded.csv`.
- **Frequency:** annual, quarterly, monthly, ad hoc.
- **Gap status:** partial, missing, none found.
- **Read-with groups** (added in T2): each group's label, its policy question and a one-line purpose, e.g. `PQ2-A | PQ2 | demand vs accommodation supply`.

### 4.1 `sources.csv` — Evidence Map (T1)

| Column | Meaning | DoD |
|---|---|---|
| source_id | Stable ID, e.g. `S01` | ✓ |
| title | Name of the publication, table or dataset | ✓ |
| custodian | Who holds it (allowed value) | ✓ |
| measures | What it measures, in one line | |
| definition | The custodian's own definition, quoted or closely paraphrased | ✓ |
| frequency | Allowed value (annual, quarterly, monthly, ad hoc) | ✓ |
| geographic_coverage | Allowed value | ✓ |
| latest_period | Latest period available, written `YYYY`, `YYYY-Qn` or `YYYY-MM` | ✓ |
| lenses | One or more lenses, separated by `;` | ✓ |
| policy_questions | One or more of PQ1, PQ2, PQ3, separated by `;` | ✓ |
| url | Link to the official source, on an official domain | ✓ |
| checked_on | Date the link and latest period were last checked, `YYYY-MM-DD` | ✓ |
| notes | Caveats, such as breaks in series or definition changes | |

### 4.2 `excluded.csv` — Series left out (T1)

The brief requires that the tourism releases of all three custodians are checked and that anything left out is listed with a reason.

| Column | Meaning | DoD |
|---|---|---|
| title | Name of the series or table | ✓ |
| custodian | Who publishes it | ✓ |
| url | Where it was found | ✓ |
| reason | Why it was left out (e.g. below state level, superseded, duplicate of S03, not tourism-specific) | ✓ |
| checked_on | Date it was reviewed | ✓ |

Whether *every* release was looked at cannot be proven by a script. It is confirmed in the T1 review, which lists the release pages checked and their dates.

### 4.3 `indicators.csv` — Priority Indicator Set (T2)

| Column | Meaning | DoD |
|---|---|---|
| indicator_id | Stable ID, e.g. `I01` | ✓ |
| name | Indicator name as the custodian publishes it | ✓ |
| source_id | The Evidence Map entry it comes from (must exist in `sources.csv`) | ✓ |
| lens | Its main lens, which must be one of its source's lenses | ✓ |
| unit | e.g. RM million, % of GDP, persons, rooms | |
| selection_reason | One or two sentences on why it was chosen | ✓ |

Definition, frequency, coverage and latest period are **not** repeated here. They are read from the linked source row, so they cannot drift apart. The set holds 12–14 rows; a different count needs a written justification and an owner approval row in `approvals.csv`.

### 4.4 `linkages.csv` — Linkage Matrix (T2)

One row per indicator per policy question. An indicator may appear under several policy questions.

| Column | Meaning | DoD |
|---|---|---|
| policy_question | PQ1, PQ2 or PQ3 | ✓ |
| indicator_id | Must exist in `indicators.csv` | ✓ |
| read_with_group | A group label from `lists.csv` that belongs to the same policy question | ✓ |
| why_together | One line on why these indicators are compatible (same coverage, period, definitions) | |

The matrix on the web page (indicators down the side, PQ1–PQ3 across the top, group labels in the cells) is drawn from this table.

### 4.5 `gaps.csv` — Evidence gaps (T1, T2, T3)

| Column | Meaning | DoD |
|---|---|---|
| gap_id | Stable ID, e.g. `G01` | ✓ |
| policy_question | PQ1, PQ2 or PQ3 | ✓ |
| lens | The lens affected | ✓ |
| status | partial, missing, or none found | ✓ |
| basis | One line explaining the status: what is missing or incomplete, or why none was found | ✓ |
| related_source_id | The source it relates to, if any | |
| found_in | T1, T2 or T3 | ✓ |

The T1 "gaps listed separately" list is the rows where `found_in` is T1. A policy question's gap status is its most serious gap row (missing, then partial, then none found), and its one-line basis is that row's basis. A gap is a record, never an estimate. If official evidence is missing, we write a gap row; we do not fill the hole with our own figures (brief, out of scope).

### 4.6 `lists.csv` — Allowed values (T0; groups added in T2)

All allowed values in one table, one row per value. It is the only data file with rows from T0; read-with group rows are added in T2. Changing it changes what the checks accept, for example which domains count as official, so every change to it is read by the owner in the pull request.

| Column | Meaning | Required |
|---|---|---|
| list | Which list the value belongs to: `custodian`, `domain`, `lens`, `policy_question`, `coverage`, `frequency`, `gap_status` or `read_with_group` | ✓ |
| value | The allowed value, exactly as it is written in the other tables | ✓ |
| belongs_to | For a `domain`: its custodian. For a `lens`: `core` or `supporting`. For a `read_with_group`: its policy question. Empty for every other list. | as stated |
| description | A plain description, e.g. a custodian's full name or a policy question's wording. For a `read_with_group`, its one-line purpose (required). | for groups |

Example rows: `domain,dosm.gov.my,DOSM,Includes subdomains` · `lens,economic value,core,` · `read_with_group,PQ2-A,PQ2,demand vs accommodation supply`.
Each (list, value) pair appears once, every custodian has at least one domain, and the checks read a group's policy question from `belongs_to`, never from its label. `found_in` (T1, T2, T3) and the approval subject (`indicator_count`) are fixed by this design, so they are in the script rather than the list.

### 4.7 `approvals.csv` — Owner approvals (T2, only if needed)

One row per owner approval that a check relies on. Today there is one kind: an indicator count outside 12–14 (brief, T2 definition of done).

| Column | Meaning | Required |
|---|---|---|
| approval_id | Stable ID, e.g. `A01` | ✓ |
| subject | What was approved. Allowed: `indicator_count` | ✓ |
| value | The count or item approved, e.g. `15` | ✓ |
| justification | The written justification the owner approved | ✓ |
| approved_on | Date of the approval, `YYYY-MM-DD` | ✓ |

The count check passes only if `value` equals the actual number of indicators, so an approval goes stale, and the check fails, if the count changes. The owner approves the row by merging the pull request that adds it; the row records what was approved and why.

## 5. The framework document (T3)

`framework/framework.md` uses these exact headings, so it can be checked against the definition of done: `## Steps` (with `### Organise`, `### Connect`, `### Assess`, `### Interpret`), `## Tests` (with `### Trend test`, `### Mismatch test`, `### Evidence-gap test`) and `## Worked examples` (with `### PQ1 Value`, `### PQ2 Capacity`, `### PQ3 Geography`).

1. **The four steps.** For each of Organise, Connect, Assess and Interpret: its inputs (which tables or earlier step), what it does, and what it produces.
2. **The three tests.** Each is written as a rule that can be applied to the priority indicators, in the same shape: *which indicators go in*, *what is compared*, and *what result means what*.
   - **Trend test:** how a change over time in one indicator is read.
   - **Mismatch test:** how two indicators in the same read-with group are compared.
   - **Evidence-gap test:** when evidence counts as partial, missing or none found.
   The exact rules are agreed in T3, not here. T3 is not done if a rule cannot be applied to the actual priority indicators.
3. **Three worked examples**, one per policy question. Each runs finding → key issue → policy implication and:
   - cites only indicators in `indicators.csv`, by ID;
   - shows each value on its own **value line** (agreed at the start of T3):

     ```
     - I01 | 323.0 | RM billion | S01 | 2025
     - I05 | [value] | RM million | S05 | 2025 | Sabah
     ```

     The fields are indicator ID, value, unit, source ID and period, with an optional sixth field naming the state for a state value. The value is a plain number as the custodian prints it (no commas, no computed figures). The unit is exactly the indicator's `unit` in `indicators.csv`, including its scale (`RM billion`, not `RM`). The source ID is the indicator's own `source_id`. The period is written as in section 4 (`YYYY`, `YYYY-Qn`, `YYYY-MM`), or `YYYY-H1` / `YYYY-H2` for a half-year cumulative figure, and is not in the future. An indicator may have several value lines, one per period, for the trend test. A value line starts at the left margin with `- ` and uses the plain `|` character; it is never indented or inside a code block, and any line that starts with an indicator ID (after any indent, bullet or table bar) and holds a `|` must be a value line, so values cannot sit in tables or loose bullets. A period counts as in the future by its first day, as in section 4. Every indicator the example cites by ID has at least one value line;
   - carries a line `Data status: latest-period` or `Data status: illustrative`, so illustrative values are never mistaken for real ones. The line starts with `Data status:` and stands on its own (no bold, bullet or quote marks), exactly once per example. Real and illustrative values are never mixed in one example;
   - has four fixed lines, each once, at the start of its own line (exact spelling and capitals, no bold or bullet), followed by a space and text: `Finding:`, `Key issue:`, `Policy implication:` and `Tests applied:`. The web page reads the example from these lines.

   An implication describes what the evidence means; it does not say what the Ministry should do.

## 6. Checks

`checks/validate.py` runs on every pull request and can be run by anyone. A failure blocks the merge. It checks the rules a computer can check:

| Rule | Comes from |
|---|---|
| Every source row has all DoD columns filled, including URL and `checked_on` | T1 DoD |
| Every source has at least one lens and one policy question | T1 DoD |
| Every URL in `sources.csv` is on an allowed official domain | T1 DoD, official evidence only |
| Every excluded series has a custodian, URL, reason and date | T1 DoD |
| Every list value is allowed; periods and dates are in the right format | Data model |
| Every `indicators.source_id` exists in `sources.csv`, and the indicator's lens is one of its source's lenses | T2 DoD, no invented indicators |
| There are 12–14 indicators, or an owner approval for the actual count is in `approvals.csv`; each has a selection reason | T2 DoD |
| Each core lens has at least one indicator, or a gap row for that lens | T2 DoD |
| Every indicator appears in `linkages.csv` at least once, and every policy question has at least two distinct indicators | T2 DoD |
| Every `read_with_group` is a listed group belonging to the same policy question | Data model |
| Each policy question has at least one gap row with a status and a basis | T2 DoD |
| `framework.md` has all required headings; each worked example cites only priority indicator IDs, has one `Data status` line and one each of the `Finding:`, `Key issue:`, `Policy implication:` and `Tests applied:` lines, and every value line matches the section 5 format, its indicator's source ID and unit, with a valid period that is not in the future; every cited indicator has a value line | T3 DoD |
| IDs are unique; every `related_source_id` exists; every excluded URL is on an official domain; no `latest_period` is in the future | Data model |

**How the rules are numbered and when they apply.** `validate.py` numbers the rules R01–R17 and prints each one's state (pass, FAIL or not active yet). A rule about a table's rows applies once that table has rows. The indicator-count, lens-coverage, linkage and per-question gap rules (R09, R10, R11, R13) apply once `indicators.csv` has rows, so the indicator set and its linkages land in one pull request in T2. The framework rule (R14) applies once `framework/framework.md` exists. R01 (files and exact columns) and R02 (`lists.csv` well formed) always apply. A core lens is covered by a gap row only if that row's status is `partial` or `missing`. Every failure names the file, the row (as numbered in Excel, header = row 1) and the rule, and the script exits with an error so the pull request shows as failing. The merge is blocked once the owner makes the `validate` check required on `main`.

Some things a script cannot judge: whether every release was checked, whether a definition is faithful to its source, whether a test rule really works on the data, whether worked-example values really are the printed, latest-period figures when they say so, whether a test result is read correctly from the values, whether an implication strays into prescribing policy, or whether the right indicators were chosen. Those are covered by the independent review (section 8).

## 7. The read-only web page

- **What it shows:** the 7 screens agreed with the owner and drawn in `mockups/`: Overview; Evidence Map (filterable by custodian, lens and policy question, with excluded series listed); Priority Indicator Set; Linkage Matrix; Framework (with the three worked examples inline); a Policy Question page, one each for PQ1, PQ2 and PQ3; and Evidence Gaps. Gaps also appear on each page where they apply. A policy question's gap status is its most serious gap row (missing, then partial, then none found).
- **How it is built:** `site/build.py` reads the CSV and Markdown files and writes plain HTML files into `site/output/`. There is no server code, no database and no form. The guide's full web stack (TanStack Start, Neon, sign-in) is not needed, because nothing is ever written back.
- **Where it runs:** opened locally, or the HTML files shared directly. **No hosting at a web address until Lau Ling Ling approves it** (D6). The placeholder mockups on Vercel do not count as that approval. If she does, the same files can go on a static host such as Vercel, with access limited to Ministry staff if needed. That is a hosting setting, not a change to this design.
- **Every figure shown links to its official source** and shows its period, so readers can check it.

The page is ticket T4. It can start after T1 using the data then available, and finishes last, after T3. T1 and T2 are useful as CSV files on their own.

## 8. How work is done

This follows the Build With Me method and the project's standing rules.

1. **Five tickets** (full detail in [`TICKETS.md`](TICKETS.md)): T0 Data files and checks; then one ticket per output, T1 Evidence Map, T2 Priority Indicator Set & Linkage Matrix, T3 Framework; then T4 the web page.
   Each ticket is reviewed by a different model before it is built (ticket review).
2. **Discuss before building:** the structure of each output is agreed with Lau Ling Ling before it is drafted.
3. **Small pull requests:** each ticket lands as one or more small, reviewable changes on its own branch.
4. **Checks pass:** `checks/validate.py` reports no failures (from T0 onwards; it runs automatically on every pull request).
5. **Independent review:** a different model reviews the draft against the brief's definition of done and scope rules. Its findings, and how each was fixed or answered, are saved in `reviews/Tn-review.md`. The owner sees the draft only when no issue is left unresolved.
6. **Lau Ling Ling signs off and merges.**

`CLAUDE.md` in the repo holds the standing rules for the AI agent: read the brief first, stay in scope, official evidence only, record gaps, no invented indicators, no prescribed policy, and run the review step.

## 9. Security and data handling

- Only published official statistics and their metadata are stored. No personal data, no unpublished Ministry material, no embargoed figures.
- No passwords, keys or tokens in the repo or in chat.
- The repo is private and limited to the project team until there is a decision to publish.
- Public deployment is a decision for Lau Ling Ling (D6).

## 10. Not built (on purpose)

- No database, sign-in, or editing screens (D4).
- No automated downloading or scraping of source data. Entries are made by hand from official releases and checked in review; we can revisit this if updates become frequent.
- No tables of statistics beyond the worked-example values (section 1).
- No charts that forecast, model or estimate (brief, out of scope).
- No analysis below state level (brief, out of scope).
- No AI features in the web page.

## 11. Open questions

1. ~~**Other official bodies**~~ **Resolved 3 Dec 2026:** other official government bodies may be cited, each recorded in the Evidence Map with its custodian and official domain. Non-official sources stay out.
2. **Upkeep:** who updates the data after the project, and how often should `checked_on` be refreshed?
3. **Audience of the web page:** internal Ministry only, or public later? This decides the hosting setting under D6.

## Glossary

- **Custodian:** the official body that publishes a statistic.
- **Lens:** one of the five angles the evidence is grouped by (three core, two supporting).
- **Read-with group:** a set of indicators that are compatible and read together to answer one policy question.
- **Pull request:** a proposed change to the files, reviewed and approved before it is accepted.
- **CSV:** a plain table file that opens in Excel.
