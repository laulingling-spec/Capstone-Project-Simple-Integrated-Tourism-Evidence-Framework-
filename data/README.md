# data/

The evidence tables, kept as plain CSV files that open in Excel. See `ARCHITECTURE.md` section 4 for every column.

| File | Holds | Output |
|---|---|---|
| `sources.csv` | Evidence Map | T1 |
| `excluded.csv` | Series checked and left out, with reasons | T1 |
| `indicators.csv` | Priority Indicator Set | T2 |
| `linkages.csv` | Linkage Matrix | T2 |
| `gaps.csv` | Evidence gaps | T1, T2, T3 |
| `lists.csv` | Allowed values | All |
| `approvals.csv` | Owner approvals the checks rely on | T2 |

T0 creates every file with its column headers only, except `lists.csv`, which holds the allowed values from the start (ARCHITECTURE.md section 4.6). T1–T3 fill the rest, each after its structure is agreed with the owner. Run `python checks/validate.py` after any change.
