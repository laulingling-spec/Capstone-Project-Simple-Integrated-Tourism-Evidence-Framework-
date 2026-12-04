# site/

`build.py` builds the read-only web page (ticket T4) from the files in `data/` and `framework/` into `site/output/`. The output is not kept in the repo. See `ARCHITECTURE.md` section 7 and the T4 decisions in `reviews/T4-review.md`.

```bash
python site/build.py
```

Then open `site/output/index.html` in a browser. To share the page, send the `site/output/` folder (or a zip of it). It opens from disk: relative links only, no web fonts and no network calls.

- **Checks first.** The build runs `checks/validate.py`. If a check fails, or one of the seven `data/*.csv` files or `framework/framework.md` is missing, it prints why, stops and writes nothing.
- **Figures.** Values come only from the value lines of the worked examples in `framework/framework.md`. Each value links to its official source and shows its period. Values in an example marked `Data status: illustrative` carry an "Illustrative" label and no source link. The page computes no figures; the Overview shows counts of rows in the data files.
- **Empty tables** show "Not yet available".
- **Filters.** The Evidence Map filters use a small inline script that only hides rows already on the page. Without it, every row shows.
- **Tests:** `python -m unittest discover -s site -v`. CI runs them and the build, and does not upload the output.

**No hosting at a web address until the owner approves it** (ARCHITECTURE.md D6). The mockups on Vercel hold placeholder data only and are not replaced by this build.
