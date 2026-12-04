# checks/

`validate.py` checks the data and framework files against the rules in `ARCHITECTURE.md` section 6. It runs on every pull request (`.github/workflows/validate.yml`); a failure marks the pull request as failing.

Run it yourself (Python 3.10 or later, nothing to install):

```
python checks/validate.py
```

It prints one line per problem, naming the file, the row (as numbered in Excel) and the rule, then the state of every rule R01–R17: pass, FAIL, or not active yet. Rules switch on as the tickets fill the tables (see ARCHITECTURE.md section 6).

Test the checks themselves:

```
python -m unittest discover -s checks -v
```

- `samples/good/` is a complete, correct set that must pass with every rule active.
- `samples/pass/` holds files laid over the good set that must still pass (e.g. 11 indicators with an owner approval).
- `samples/broken/Rnn-…/` holds files laid over the good set that must fail rule Rnn and only that rule. Every rule has at least one. An optional `expect.txt` in a broken set holds text the failure message must contain, so the set fails for its stated reason.

All sample rows are marked SAMPLE. They are test data only, not evidence, and nothing outside `checks/` reads them.
