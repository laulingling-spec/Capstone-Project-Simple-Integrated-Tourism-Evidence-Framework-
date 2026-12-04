"""Tests for checks/validate.py: every rule is tested both ways.

Run:  python -m unittest discover -s checks -v

- samples/good/              a complete, correct set (SAMPLE data only, not real evidence). Must pass.
- samples/pass/<name>/       files laid over the good set that must still pass.
- samples/broken/<Rnn-...>/  files laid over the good set that must fail rule Rnn, and only Rnn;
                             an optional expect.txt holds text the failure message must contain.
- The repository's own data/ (empty tables until T1) must pass.
"""

import datetime as dt
import shutil
import tempfile
import unittest
from pathlib import Path

import validate

HERE = Path(__file__).resolve().parent
SAMPLES = HERE / "samples"
TODAY = dt.date(2026, 12, 3)  # fixed, so the future-date rules give the same answer every day


def run_overlay(overlay):
    """Copy the good set, lay the overlay's files over it, validate, return failed rule ids."""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "set"
        shutil.copytree(SAMPLES / "good", root)
        if overlay is not None:
            shutil.copytree(overlay, root, dirs_exist_ok=True)
        report = validate.validate(root, TODAY)
    return report, {rule for rule, _, _ in report.failures}


class TestRules(unittest.TestCase):
    def test_good_set_passes_with_every_rule_active(self):
        report, failed = run_overlay(None)
        self.assertEqual(failed, set(), report.failures)
        self.assertEqual(report.active, {rid for rid, _, _ in validate.RULES})

    def test_pass_overlays(self):
        for overlay in sorted((SAMPLES / "pass").iterdir()):
            with self.subTest(overlay.name):
                report, failed = run_overlay(overlay)
                self.assertEqual(failed, set(), report.failures)

    def test_each_broken_set_fails_only_its_rule(self):
        broken = sorted((SAMPLES / "broken").iterdir())
        targeted = {b.name[:3] for b in broken}
        # every rule has at least one broken sample
        self.assertEqual(targeted, {rid for rid, _, _ in validate.RULES})
        for overlay in broken:
            with self.subTest(overlay.name):
                report, failed = run_overlay(overlay)
                self.assertEqual(failed, {overlay.name[:3]}, report.failures)
                # where given, the failure must be for the stated reason, not another one
                expect = overlay / "expect.txt"
                if expect.exists():
                    wanted = expect.read_text(encoding="utf-8").strip()
                    self.assertTrue(any(wanted in m for _, _, m in report.failures),
                                    f"expected '{wanted}' in {report.failures}")
                # each failure names a file, and a row where the problem is on a row
                for rule, where, message in report.failures:
                    self.assertTrue(where.startswith(("data/", "framework/")), where)

    def test_repository_data_passes(self):
        report = validate.validate(HERE.parent, dt.date.today())
        self.assertEqual(report.failures, [])


if __name__ == "__main__":
    unittest.main()
