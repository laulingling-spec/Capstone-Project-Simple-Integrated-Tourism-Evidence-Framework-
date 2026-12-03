# House rules for this project

- Read `brief/project-brief.md` first. Anything it lists as out of scope stays out. If this file and the brief disagree, the brief wins.
- Read `ARCHITECTURE.md` before changing any file; keep to its layout and data model.
- Work one ticket at a time from `TICKETS.md` (T0–T4), in its order, and stay within that ticket's scope.
- Agree the structure of each output with the owner before drafting it.
- Official, published evidence only (DOSM, MOTAC, Tourism Malaysia, or another official government body such as Bank Negara Malaysia; no industry, company, media or academic sources). Every source has a link on an official domain.
- Never invent or estimate an indicator. Missing evidence becomes a row in `data/gaps.csv`.
- An implication says what the evidence means, never what the Ministry should do.
- Nothing below state level, no forecasting, no econometric modelling.
- No personal data, unpublished or embargoed material, passwords, keys or tokens.
- Every change goes on its own branch and through a pull request. Never push to `main`.
- Run `checks/validate.py` before opening a pull request, once it exists.
- Before the owner sees a draft, a different model reviews it against the brief's definition of done and scope. Save the findings, and how each was resolved, in `reviews/`.
