# Simple Integrated Tourism Evidence Framework

A capstone project by the Services Industry Division, Ministry of Economy, Malaysia.

Official tourism evidence already exists across DOSM, MOTAC and Tourism Malaysia, but it is not connected into one macro-level view. This project organises that evidence and links it to three policy questions:

- **PQ1 Value:** Is tourism growth translating into greater economic value?
- **PQ2 Capacity:** Is capacity aligned with tourism demand?
- **PQ3 Geography:** Where are demand, value and capacity concentrated?

## Outputs

1. **Evidence Map:** what official tourism evidence exists, who holds it and what it measures.
2. **Priority Indicator Set & Linkage Matrix:** about 12–14 indicators, and which ones are read together for each policy question.
3. **Framework:** how to Organise, Connect, Assess and Interpret the evidence, ending in a finding, a key issue and a policy implication.

## Where things are

| Path | What it is |
|---|---|
| [`brief/project-brief.md`](brief/project-brief.md) | The governing brief: purpose, scope, outputs and definition of done |
| [`ARCHITECTURE.md`](ARCHITECTURE.md) | How the outputs are built, checked and reviewed |
| [`TICKETS.md`](TICKETS.md) | The five build tickets (T0–T4), their order and definition of done |
| [`CLAUDE.md`](CLAUDE.md) | Standing rules for the AI agent |
| `data/` | Evidence tables as CSV files (T1, T2) |
| `framework/` | The framework document (T3) |
| `checks/` | The script that checks the files on every pull request |
| `site/` | The script that builds a read-only web page |
| `reviews/` | Independent review findings for each ticket |
| `mockups/` | Static mockups of the web page (placeholder data only) |

## Status

Set-up stage. The brief, architecture and tickets are in place. No data or outputs have been added yet. Next: T0, data files and checks.

## Ground rules

- Official, published evidence only. Gaps are recorded, never filled with estimates.
- No new indicators are invented, and no policy solutions are prescribed.
- Every change goes through a pull request and is reviewed before it is merged.
