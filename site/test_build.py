"""Tests for site/build.py.

Run:  python -m unittest discover -s site -v

They build the repository's real files and the checks' good sample set
(checks/samples/good, SAMPLE data only, which holds illustrative worked examples)
into temporary folders, and check the rules in TICKETS.md T4 and the decisions
recorded in reviews/T4-review.md.
"""

import datetime as dt
import re
import shutil
import tempfile
import unittest
from pathlib import Path

import build

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
GOOD = REPO / "checks" / "samples" / "good"
SAMPLE_TODAY = dt.date(2026, 12, 3)  # the checks' tests use the same fixed date
PAGES = ["evidencemap.html", "framework.html", "gaps.html", "index.html", "indicatorset.html",
         "linkagematrix.html", "pq1.html", "pq2.html", "pq3.html"]


def copy_set(src: Path, tmp: str) -> Path:
    root = Path(tmp) / "set"
    shutil.copytree(src / "data", root / "data")
    shutil.copytree(src / "framework", root / "framework")
    return root


def examples(text: str) -> dict[str, str]:
    """Each worked-example card in a page, by its id."""
    return dict(re.findall(r'<article class="card example" id="(example-pq\d)"(.*?)</article>', text, re.S))


class TestGapStatus(unittest.TestCase):
    def rows(self, *specs):
        return [{"gap_id": g, "policy_question": "PQ1", "status": s, "found_in": f, "basis": ""}
                for g, s, f in specs]

    def test_most_serious_wins(self):
        top, others = build.gap_status(self.rows(("G01", "partial", "T3"), ("G02", "missing", "T1")), "PQ1")
        self.assertEqual(top["gap_id"], "G02")
        self.assertEqual(others, [])

    def test_tie_takes_latest_found_in_then_highest_id(self):
        gaps = self.rows(("G02", "missing", "T1"), ("G08", "missing", "T2"), ("G06", "partial", "T3"))
        top, others = build.gap_status(gaps, "PQ1")
        self.assertEqual(top["gap_id"], "G08")
        self.assertEqual([g["gap_id"] for g in others], ["G02"])
        top, _ = build.gap_status(self.rows(("G03", "partial", "T2"), ("G04", "partial", "T2")), "PQ1")
        self.assertEqual(top["gap_id"], "G04")

    def test_no_rows(self):
        self.assertEqual(build.gap_status([], "PQ1"), (None, []))


class TestRealFiles(unittest.TestCase):
    """The repository's own files, as merged after T3."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls.tmp.name) / "output"
        build.build(REPO, cls.out, dt.date.today())
        cls.pages = {p: (cls.out / p).read_text(encoding="utf-8") for p in PAGES}
        cls.data = build.Data(REPO)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_builds_the_nine_files(self):
        self.assertEqual(sorted(p.name for p in self.out.glob("*.html")), PAGES)

    def test_no_mockup_placeholder_text(self):
        for name, text in self.pages.items():
            with self.subTest(name):
                for bad in ["[YYYY", "[One-line", "[Series", "class=\"ph\"", "Mockup", "placeholder data",
                            "not for circulation", "PQ1-A", "PQ2-B", "Output 1/"]:
                    self.assertNotIn(bad, text)
                body = re.sub(r"<script>.*?</script>", "", text.split("<body>", 1)[1], flags=re.S)  # CSS and script use [attribute] selectors
                self.assertIsNone(re.search(r"\[[A-Za-z][^\]<]*\]", body), "bracketed placeholder")

    def test_no_network_or_fonts(self):
        for name, text in self.pages.items():
            with self.subTest(name):
                self.assertNotIn("fonts.googleapis", text)
                self.assertNotRegex(text, r'<(script|link|img)[^>]+(src|href)="https?:')
                self.assertNotIn("fetch(", text)

    def test_every_value_links_to_its_source_and_shows_its_period(self):
        for pq, ex in self.data.examples.items():
            self.assertEqual(ex["status"], "latest-period")
            for page in ("framework.html", f"{pq.lower()}.html"):
                card = examples(self.pages[page])[f"example-{pq.lower()}"]
                rows = re.findall(r'<tr class="value-row">(.*?)</tr>', card, re.S)
                self.assertEqual(len(rows), len(ex["values"]), page)
                for row, val in zip(rows, ex["values"]):
                    url = build.e(self.data.source[val["source_id"]]["url"])
                    self.assertIn(f'href="{url}"', row)
                    self.assertIn(f'>{val["period"]}<', row)
                    self.assertIn(build.fmt_value(val["value"]), row)
                self.assertIn("come from the sources listed in this table", card)
                self.assertNotIn("Illustrative", card)

    def test_markers_shown_verbatim(self):
        for pq, ex in self.data.examples.items():
            card = examples(self.pages["framework.html"])[f"example-{pq.lower()}"]
            for label in ("Finding", "Key issue", "Policy implication", "Tests applied"):
                self.assertIn(build.inline(ex["markers"][label]), card)

    def test_gap_status_per_question(self):
        expected = {"PQ1": ("partial", "G07"), "PQ2": ("missing", "G08"), "PQ3": ("partial", "G09")}
        for pq, (status, gap) in expected.items():
            page = self.pages[f"{pq.lower()}.html"]
            self.assertRegex(page, rf'{status}</span> <a class="mono small" href="gaps.html#{gap}">')
        self.assertIn('Also missing: <a class="mono" href="gaps.html#G02">', self.pages["pq2.html"])

    def test_counts_are_row_counts(self):
        index = self.pages["index.html"]
        for n in (len(self.data.sources), len(self.data.excluded), len(self.data.indicators), len(self.data.gaps)):
            self.assertIn(f'<span class="num mono">{n}</span>', index)
        earliest = min(s["checked_on"] for s in self.data.sources)
        self.assertIn(f"last checked on or after {earliest}", index)

    def test_filters_built_from_lists(self):
        page = self.pages["evidencemap.html"]
        for c in self.data.custodians:
            self.assertIn(f'<option value="{build.e(c)}">', page)
        for lens, _ in self.data.lenses:
            self.assertIn(f'<option value="{lens}">', page)
        self.assertIn('<form id="filters" class="card filters" aria-label="Filter sources" hidden>', page)

    def test_filter_form_hidden_without_script(self):
        page = self.pages["evidencemap.html"]
        self.assertIn("[hidden]{display:none!important}", page)  # beats .filters{display:flex}
        self.assertIn("form.hidden = false;", page)

    def test_filter_attributes_match_the_csv(self):
        page = self.pages["evidencemap.html"]
        for s in self.data.sources:
            with self.subTest(s["source_id"]):
                row = re.search(rf'<tr id="{s["source_id"]}"([^>]*)>', page).group(1)
                self.assertIn(f'data-custodian="{build.e(s["custodian"])}"', row)
                self.assertIn(f'data-lenses="{build.e(";".join(build.V.split_multi(s["lenses"])))}"', row)
                self.assertIn(f'data-pqs="{build.e(";".join(build.V.split_multi(s["policy_questions"])))}"', row)
                self.assertIn(build.e(s["title"].lower()), row)

    def test_geography_lens_notice(self):
        self.assertIn("Geography · 0, none selected, none recorded", self.pages["indicatorset.html"])

    def test_real_group_labels(self):
        for g in self.data.groups:
            self.assertIn(build.e(g["value"]), self.pages["linkagematrix.html"])


class TestSampleSet(unittest.TestCase):
    """The checks' good sample set: two illustrative worked examples and one latest-period."""

    def build_sample(self, tmp, mutate=None):
        root = copy_set(GOOD, tmp)
        if mutate:
            mutate(root)
        out = Path(tmp) / "output"
        build.build(root, out, SAMPLE_TODAY)
        return {p: (out / p).read_text(encoding="utf-8") for p in PAGES}

    def test_illustrative_values_are_labelled_and_unlinked(self):
        with tempfile.TemporaryDirectory() as tmp:
            pages = self.build_sample(tmp)
        cards = examples(pages["framework.html"])
        for pq in ("example-pq1", "example-pq2"):
            card = cards[pq]
            self.assertIn('data-status="illustrative"', card)
            self.assertIn('<span class="tag illus">Illustrative</span>', card)
            self.assertIn("Illustrative figures, not official statistics", card)
            self.assertNotIn("official source", card)
            self.assertNotRegex(card, r'href="https?:')
            for row in re.findall(r'<tr class="value-row">(.*?)</tr>', card, re.S):
                self.assertIn("Illustrative", row)
        self.assertIn("official source", cards["example-pq3"])
        self.assertNotIn("Illustrative", cards["example-pq3"])
        self.assertIn('<span class="tag illus">Illustrative</span>', examples(pages["pq1.html"])["example-pq1"])

    def test_empty_table_shows_not_yet_available(self):
        def empty_excluded(root):
            (root / "data" / "excluded.csv").write_text("title,custodian,url,reason,checked_on\n", encoding="utf-8")
        with tempfile.TemporaryDirectory() as tmp:
            pages = self.build_sample(tmp, empty_excluded)
        section = pages["evidencemap.html"].split('id="excluded"')[1].split("</section>")[0]
        self.assertIn(build.NOT_YET, section)
        self.assertIn('<span class="num mono">0</span>', pages["index.html"])

    def test_text_is_escaped(self):
        def nasty_title(root):
            path = root / "data" / "sources.csv"
            text = path.read_text(encoding="utf-8")
            path.write_text(text.replace("SAMPLE source one (test data only)",
                                         '"SAMPLE <script>alert(1)</script> & ""quoted"""', 1), encoding="utf-8")
        with tempfile.TemporaryDirectory() as tmp:
            pages = self.build_sample(tmp, nasty_title)
        page = pages["evidencemap.html"]
        self.assertNotIn("<script>alert", page)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt; &amp; &quot;quoted&quot;", page)


class TestStops(unittest.TestCase):
    def test_unknown_data_status_stops(self):
        with self.assertRaises(build.BuildError):
            build.parse_example(["Data status: estimated", "- I01 | 1 | RM | S01 | 2025"])

    def test_unshown_framework_section_stops(self):
        with self.assertRaises(build.BuildError):
            build.parse_framework("# T\n## Steps\n### Organise\nx\n## Annex\ntext\n")
        with self.assertRaises(build.BuildError):
            build.parse_framework("# T\n## Worked examples\n### PQ4 Jobs\ntext\n")

    def test_rebuild_replaces_output_and_leaves_no_temporary_folders(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "output"
            build.build(GOOD, out, SAMPLE_TODAY)
            (out / "stale.html").write_text("old", encoding="utf-8")
            build.build(GOOD, out, SAMPLE_TODAY)
            self.assertFalse((out / "stale.html").exists())
            self.assertEqual(sorted(p.name for p in Path(tmp).iterdir()), ["output"])

    def assert_stops(self, mutate, wanted):
        with tempfile.TemporaryDirectory() as tmp:
            root = copy_set(GOOD, tmp)
            mutate(root)
            out = Path(tmp) / "output"
            with self.assertRaises(build.BuildError) as ctx:
                build.build(root, out, SAMPLE_TODAY)
            self.assertIn(wanted, str(ctx.exception))
            self.assertIn("Nothing was written", str(ctx.exception))
            self.assertFalse(out.exists())

    def test_missing_data_file(self):
        self.assert_stops(lambda r: (r / "data" / "linkages.csv").unlink(), "data/linkages.csv")

    def test_missing_framework(self):
        self.assert_stops(lambda r: (r / "framework" / "framework.md").unlink(), "framework/framework.md")

    def test_checks_fail(self):
        def bad_url(root):
            path = root / "data" / "sources.csv"
            path.write_text(path.read_text(encoding="utf-8").replace("https://www.dosm.gov.my/sample-1",
                                                                     "http://example.com/x"), encoding="utf-8")
        self.assert_stops(bad_url, "R05")

    def test_failed_build_keeps_old_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = copy_set(GOOD, tmp)
            out = Path(tmp) / "output"
            build.build(root, out, SAMPLE_TODAY)
            (root / "data" / "gaps.csv").unlink()
            with self.assertRaises(build.BuildError):
                build.build(root, out, SAMPLE_TODAY)
            self.assertTrue((out / "index.html").exists())

    def test_will_not_replace_a_folder_it_did_not_make(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = copy_set(GOOD, tmp)
            out = Path(tmp) / "precious"
            out.mkdir()
            (out / "keep.txt").write_text("mine", encoding="utf-8")
            with self.assertRaises(build.BuildError):
                build.build(root, out, SAMPLE_TODAY)
            self.assertEqual((out / "keep.txt").read_text(encoding="utf-8"), "mine")

    def test_main_exit_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = copy_set(GOOD, tmp)
            (root / "data" / "gaps.csv").unlink()
            self.assertEqual(build.main(["--root", str(root), "--today", "2026-12-03"]), 1)
            self.assertEqual(build.main(["--root", str(GOOD), "--out", str(Path(tmp) / "o"),
                                         "--today", "2026-12-03"]), 0)


if __name__ == "__main__":
    unittest.main()
