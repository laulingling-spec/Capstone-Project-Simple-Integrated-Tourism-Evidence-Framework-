#!/usr/bin/env python3
"""Check the data and framework files against ARCHITECTURE.md section 6.

Usage:
    python checks/validate.py                  # check this repository
    python checks/validate.py --root DIR       # check another folder with data/ and framework/
    python checks/validate.py --today 2026-12-03   # fix "today" (used by the tests)

Every failure names the file, the row (the line number as Excel shows it,
the header being row 1), the rule, and what is wrong. The script exits with
1 if anything fails, so a pull request with a failure cannot be merged.

Each rule says when it becomes active:
  - "always"           : from T0 onwards
  - "when <file> has rows": as soon as that table has at least one row
  - "from T2"          : once data/indicators.csv has rows
  - "from T3"          : once framework/framework.md exists
A rule that is not yet active is listed as "not active yet" and cannot fail.

Python standard library only, so there is nothing to install.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import io
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

# ---------------------------------------------------------------------------
# The data model (ARCHITECTURE.md section 4). Columns must appear in exactly
# this order. Required columns are the ones marked DoD.
# ---------------------------------------------------------------------------

TABLES = {
    "sources": {
        "columns": ["source_id", "title", "custodian", "measures", "definition",
                    "frequency", "geographic_coverage", "latest_period", "lenses",
                    "policy_questions", "url", "checked_on", "notes"],
        "required": ["source_id", "title", "custodian", "definition", "frequency",
                     "geographic_coverage", "latest_period", "lenses",
                     "policy_questions", "url", "checked_on"],
    },
    "excluded": {
        "columns": ["title", "custodian", "url", "reason", "checked_on"],
        "required": ["title", "custodian", "url", "reason", "checked_on"],
    },
    "indicators": {
        "columns": ["indicator_id", "name", "source_id", "lens", "unit",
                    "selection_reason"],
        "required": ["indicator_id", "name", "source_id", "lens", "selection_reason"],
    },
    "linkages": {
        "columns": ["policy_question", "indicator_id", "read_with_group", "why_together"],
        "required": ["policy_question", "indicator_id", "read_with_group"],
    },
    "gaps": {
        "columns": ["gap_id", "policy_question", "lens", "status", "basis",
                    "related_source_id", "found_in"],
        "required": ["gap_id", "policy_question", "lens", "status", "basis", "found_in"],
    },
    "lists": {
        "columns": ["list", "value", "belongs_to", "description"],
        "required": ["list", "value"],
    },
    "approvals": {
        "columns": ["approval_id", "subject", "value", "justification", "approved_on"],
        "required": ["approval_id", "subject", "value", "justification", "approved_on"],
    },
}

# Lists that must exist in lists.csv, and what belongs_to means for each (section 4.6).
LIST_NAMES = {
    "custodian": None,              # belongs_to empty
    "domain": "custodian",          # belongs_to = a listed custodian
    "lens": {"core", "supporting"},  # belongs_to = core or supporting
    "policy_question": None,
    "coverage": None,
    "frequency": None,
    "gap_status": None,
    "read_with_group": "policy_question",  # belongs_to = a listed policy question
}
REQUIRED_LISTS = [name for name in LIST_NAMES if name != "read_with_group"]  # groups arrive in T2

FOUND_IN = {"T1", "T2", "T3"}
APPROVAL_SUBJECTS = {"indicator_count"}  # section 4.7
INDICATOR_RANGE = (12, 14)

ID_PATTERNS = {
    "source_id": re.compile(r"^S\d{2,}$"),
    "indicator_id": re.compile(r"^I\d{2,}$"),
    "gap_id": re.compile(r"^G\d{2,}$"),
    "approval_id": re.compile(r"^A\d{2,}$"),
}
PERIOD = re.compile(r"^(\d{4})(?:-Q([1-4])|-(0[1-9]|1[0-2]))?$")
HOST = re.compile(r"^[a-z0-9-]+(\.[a-z0-9-]+)+$")
DOMAIN_VALUE = re.compile(r"^[a-z0-9-]+(\.[a-z0-9-]+){2,}$")  # e.g. dosm.gov.my, never gov.my
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

# framework/framework.md (section 5): each level-2 heading and the level-3 headings under it.
FRAMEWORK_HEADINGS = {
    "Steps": ["Organise", "Connect", "Assess", "Interpret"],
    "Tests": ["Trend test", "Mismatch test", "Evidence-gap test"],
    "Worked examples": ["PQ1 Value", "PQ2 Capacity", "PQ3 Geography"],
}
INDICATOR_REF = re.compile(r"\bI[0-9]{2,}\b", re.ASCII)
DATA_STATUS = re.compile(r"^Data status:\s*(.*?)\s*$")
DATA_STATUS_VALUES = {"latest-period", "illustrative"}
# Fixed lines in each worked example (section 5): each once, on its own line, with text after it.
EXAMPLE_MARKERS = ["Finding:", "Key issue:", "Policy implication:", "Tests applied:"]
# A value line (section 5): "- I01 | 323.0 | RM billion | S01 | 2025", optionally "| <state>".
# It starts at the left margin with "- " (no indent, no other bullet) and uses the ASCII "|".
VALUE_LINE = re.compile(r"^- (I[0-9]{2,})\s*\|(.*)$", re.ASCII)
# A line that starts (after any indent, bullet or table bar) with an indicator-like ID and holds
# a pipe-like character must be a proper value line, so a near miss (other bullet, lower case,
# indent, table row, look-alike pipe or digits) cannot skip the checks. Prose that does not
# start with an ID may use "|" freely.
LOOKS_LIKE_VALUE = re.compile(r"^\s*(?:[-*+\u2022|\uff5c\u2502]\s*)?I\d+\b.*[|\uff5c\u2502\u00a6\u2223]",
                              re.IGNORECASE)
NUMBER = re.compile(r"^-?[0-9]+(\.[0-9]+)?$", re.ASCII)
# Value-line periods: as PERIOD, plus a half year (YYYY-H1, YYYY-H2) for cumulative figures.
VALUE_PERIOD = re.compile(r"^(\d{4})-H([12])$")

# The rules, in the order of ARCHITECTURE.md section 6. (id, short name, active when)
RULES = [
    ("R01", "files and columns", "always"),
    ("R02", "allowed-values list is well formed", "always"),
    ("R03", "source rows complete", "when sources.csv has rows"),
    ("R04", "source has a lens and a policy question", "when sources.csv has rows"),
    ("R05", "URL on an official domain", "when sources.csv or excluded.csv has rows"),
    ("R06", "excluded rows complete", "when excluded.csv has rows"),
    ("R07", "allowed values and formats", "when any table has rows"),
    ("R08", "indicator drawn from the Evidence Map", "when indicators.csv has rows"),
    ("R09", "12-14 indicators or an owner approval", "from T2"),
    ("R10", "each core lens has an indicator or a gap", "from T2"),
    ("R11", "linkage coverage", "from T2"),
    ("R12", "read-with group belongs to the same question", "when linkages.csv has rows"),
    ("R13", "each policy question has a gap status", "from T2"),
    ("R14", "framework headings and worked examples", "from T3"),
    ("R15", "IDs are unique", "when any table has rows"),
    ("R16", "related_source_id exists", "when gaps.csv has rows"),
    ("R17", "no period or date in the future", "when any table has rows"),
]
RULE_NAMES = {rid: name for rid, name, _ in RULES}


class Report:
    def __init__(self):
        self.failures: list[tuple[str, str, str]] = []  # (rule, where, message)
        self.active: set[str] = set()

    def activate(self, rule: str):
        self.active.add(rule)

    def fail(self, rule: str, where: str, message: str):
        self.active.add(rule)
        self.failures.append((rule, where, message))


def split_multi(value: str) -> list[str]:
    """Split a ';'-separated cell into trimmed, non-empty values."""
    return [v.strip() for v in value.split(";") if v.strip()]


def read_table(root: Path, name: str, report: Report):
    """Return (rows, path) where each row is (row_number, dict). R01 checks the header."""
    path = root / "data" / f"{name}.csv"
    rel = f"data/{name}.csv"
    if not path.exists():
        report.fail("R01", rel, "file is missing")
        return [], rel
    try:
        text = path.read_text(encoding="utf-8-sig")  # tolerate Excel's byte-order mark
    except UnicodeDecodeError:
        report.fail("R01", rel, "file is not saved as UTF-8 (in Excel: Save As > CSV UTF-8)")
        return [], rel
    reader = csv.reader(io.StringIO(text, newline=""))
    header = next(reader, None)
    expected = TABLES[name]["columns"]
    if header is None:
        report.fail("R01", rel, f"file is empty; it needs the header row: {','.join(expected)}")
        return [], rel
    header = [h.strip() for h in header]
    if header != expected:
        report.fail("R01", f"{rel} row 1",
                    f"columns are {','.join(header)}; expected exactly {','.join(expected)}")
        return [], rel
    rows = []
    for line_no, cells in enumerate(reader, start=2):
        if not any(c.strip() for c in cells):
            continue  # blank lines are ignored
        if len(cells) != len(expected):
            report.fail("R01", f"{rel} row {line_no}",
                        f"has {len(cells)} cells; expected {len(expected)} "
                        "(a comma inside a value needs the value in double quotes)")
            continue
        rows.append((line_no, {k: v.strip() for k, v in zip(expected, cells)}))
    return rows, rel


PLACEHOLDERS = {"tbc", "tbd", "n/a", "na", "-", "--", "?", "todo", "xxx", "unknown"}


def check_required(rows, rel, name, rule, report):
    for n, row in rows:
        for col in TABLES[name]["required"]:
            if not row[col]:
                report.fail(rule, f"{rel} row {n}", f"'{col}' is empty")
            elif row[col].lower() in PLACEHOLDERS:
                report.fail(rule, f"{rel} row {n}", f"'{col}' holds a placeholder "
                            f"('{row[col]}'), not a value")


def period_start(value: str):
    m = PERIOD.match(value)
    if not m:
        return None
    year = int(m.group(1))
    if year < 1900:
        return None
    if m.group(2):
        return dt.date(year, 3 * (int(m.group(2)) - 1) + 1, 1)
    if m.group(3):
        return dt.date(year, int(m.group(3)), 1)
    return dt.date(year, 1, 1)


def parse_date(value: str):
    if not DATE.match(value):
        return None
    try:
        return dt.date.fromisoformat(value)
    except ValueError:
        return None


def host_allowed(url: str, domains: set[str]) -> bool:
    # No backslashes, spaces or control characters: browsers read "\\" as "/".
    if any(c == "\\" or c.isspace() or ord(c) < 32 for c in url):
        return False
    try:
        parsed = urlparse(url)
        host = parsed.hostname
    except ValueError:
        return False
    if parsed.scheme != "https" or not host or "@" in parsed.netloc:
        return False
    host = host.lower().rstrip(".")
    if not HOST.match(host):
        return False
    return any(host == d or host.endswith("." + d) for d in domains)


# ---------------------------------------------------------------------------


def validate(root: Path, today: dt.date) -> Report:
    report = Report()
    t = {name: read_table(root, name, report) for name in TABLES}
    report.activate("R01")
    report.activate("R02")

    # --- R02 lists.csv ------------------------------------------------------
    lists_rows, lists_rel = t["lists"]
    allowed: dict[str, dict[str, str]] = {name: {} for name in LIST_NAMES}
    for n, row in lists_rows:
        where = f"{lists_rel} row {n}"
        lst, val, parent = row["list"], row["value"], row["belongs_to"]
        if not lst or not val:
            report.fail("R02", where, "'list' and 'value' must both be filled")
            continue
        if lst not in LIST_NAMES:
            report.fail("R02", where, f"unknown list '{lst}'; allowed: {', '.join(LIST_NAMES)}")
            continue
        if lst == "domain" and not DOMAIN_VALUE.match(val):
            report.fail("R02", where, f"domain '{val}' should be a bare host name with at "
                        "least three parts, e.g. dosm.gov.my (no https://, no /, not gov.my)")
        if ";" in val:
            report.fail("R02", where, f"value '{val}' must not contain ';'")
        if val in allowed[lst]:
            report.fail("R02", where, f"'{val}' is listed twice under '{lst}'")
        allowed[lst][val] = parent
    for lst, rule in LIST_NAMES.items():
        for val, parent in allowed[lst].items():
            n = next(n for n, r in lists_rows if r["list"] == lst and r["value"] == val)
            where = f"{lists_rel} row {n}"
            if rule is None and parent:
                report.fail("R02", where, f"'belongs_to' must be empty for list '{lst}'")
            elif isinstance(rule, set) and parent not in rule:
                report.fail("R02", where, f"'belongs_to' must be one of {sorted(rule)} for a lens")
            elif isinstance(rule, str) and parent not in allowed[rule]:
                report.fail("R02", where,
                            f"'belongs_to' must be a listed {rule}; '{parent}' is not")
        if lst == "read_with_group":
            for val in allowed[lst]:
                n = next(n for n, r in lists_rows if r["list"] == lst and r["value"] == val)
                row = dict(lists_rows)[n]
                if not row["description"]:
                    report.fail("R02", f"{lists_rel} row {n}",
                                "a read-with group needs a one-line purpose in 'description'")
    for lst in REQUIRED_LISTS:
        if not allowed[lst]:
            report.fail("R02", lists_rel, f"list '{lst}' has no values")
    if allowed["lens"] and "core" not in allowed["lens"].values():
        report.fail("R02", lists_rel, "no lens is marked 'core'")
    for cust in allowed["custodian"]:
        if cust not in allowed["domain"].values():
            report.fail("R02", lists_rel, f"custodian '{cust}' has no official domain listed")

    custodians = set(allowed["custodian"])
    domains = {d.lower() for d in allowed["domain"]}
    lenses = set(allowed["lens"])
    core_lenses = [l for l, kind in allowed["lens"].items() if kind == "core"]
    pqs = set(allowed["policy_question"])
    coverages = set(allowed["coverage"])
    frequencies = set(allowed["frequency"])
    statuses = set(allowed["gap_status"])
    groups = allowed["read_with_group"]  # label -> policy question

    def check_value(rule_where, col, value, options, label=None):
        if value and value not in options:
            report.fail("R07", rule_where,
                        f"{label or col} '{value}' is not an allowed value "
                        f"({', '.join(sorted(options)) or 'none listed'})")

    def check_id(where, col, value):
        if value and not ID_PATTERNS[col].match(value):
            report.fail("R07", where, f"{col} '{value}' should look like "
                        f"{ID_PATTERNS[col].pattern[1]}01")

    def check_date(where, col, value):
        if not value:
            return
        d = parse_date(value)
        if d is None:
            report.fail("R07", where, f"{col} '{value}' is not a date written YYYY-MM-DD")
        elif d > today:
            report.fail("R17", where, f"{col} {value} is in the future")

    any_rows = any(rows for rows, _ in t.values() if rows is not lists_rows)
    if any_rows:
        for r in ("R07", "R15", "R17"):
            report.activate(r)

    # --- sources.csv: R03, R04, R05, R07, R17 ----------------------------------
    src_rows, src_rel = t["sources"]
    sources: dict[str, dict] = {}
    if src_rows:
        for r in ("R03", "R04", "R05"):
            report.activate(r)
    for n, row in src_rows:
        where = f"{src_rel} row {n}"
        # lenses and policy_questions are checked by R04, so a blank one fails once
        for col in TABLES["sources"]["required"]:
            if col in ("lenses", "policy_questions"):
                continue
            if not row[col]:
                report.fail("R03", where, f"'{col}' is empty")
            elif row[col].lower() in PLACEHOLDERS:
                report.fail("R03", where, f"'{col}' holds a placeholder ('{row[col]}'), not a value")
        check_id(where, "source_id", row["source_id"])
        check_value(where, "custodian", row["custodian"], custodians)
        check_value(where, "frequency", row["frequency"], frequencies)
        check_value(where, "geographic_coverage", row["geographic_coverage"], coverages)
        if row["latest_period"]:
            start = period_start(row["latest_period"])
            if start is None:
                report.fail("R07", where, f"latest_period '{row['latest_period']}' "
                            "should be written YYYY, YYYY-Qn or YYYY-MM")
            elif start > today:
                report.fail("R17", where, f"latest_period {row['latest_period']} is in the future")
        check_date(where, "checked_on", row["checked_on"])
        row_lenses = split_multi(row["lenses"])
        row_pqs = split_multi(row["policy_questions"])
        if not row_lenses:
            report.fail("R04", where, "needs at least one lens")
        if not row_pqs:
            report.fail("R04", where, "needs at least one policy question")
        for v in row_lenses:
            check_value(where, "lenses", v, lenses, "lens")
        for v in row_pqs:
            check_value(where, "policy_questions", v, pqs, "policy question")
        if row["url"] and not host_allowed(row["url"], domains):
            report.fail("R05", where, f"url '{row['url']}' is not an https link on an "
                        "allowed official domain")
        for col, vals in (("lenses", row_lenses), ("policy_questions", row_pqs)):
            if vals and (len(vals) != len(set(vals)) or len(vals) != len(row[col].split(";"))):
                report.fail("R04", where, f"'{col}' has an empty or repeated item")
        if row["source_id"] in sources:
            report.fail("R15", where, f"source_id {row['source_id']} is used twice")
        elif row["source_id"]:
            sources[row["source_id"]] = {"lenses": set(row_lenses)}

    # --- excluded.csv: R05, R06, R07, R17 --------------------------------------
    exc_rows, exc_rel = t["excluded"]
    if exc_rows:
        report.activate("R05")
        report.activate("R06")
    for n, row in exc_rows:
        where = f"{exc_rel} row {n}"
        check_required([(n, row)], exc_rel, "excluded", "R06", report)
        check_value(where, "custodian", row["custodian"], custodians)
        check_date(where, "checked_on", row["checked_on"])
        if row["url"] and not host_allowed(row["url"], domains):
            report.fail("R05", where, f"url '{row['url']}' is not an https link on an "
                        "allowed official domain")

    # --- indicators.csv: R08, R07, R15 -----------------------------------------
    ind_rows, ind_rel = t["indicators"]
    indicators: dict[str, dict] = {}
    if ind_rows:
        report.activate("R08")
    for n, row in ind_rows:
        where = f"{ind_rel} row {n}"
        check_required([(n, row)], ind_rel, "indicators", "R08", report)
        check_id(where, "indicator_id", row["indicator_id"])
        check_value(where, "lens", row["lens"], lenses)
        sid = row["source_id"]
        if sid and sid not in sources:
            report.fail("R08", where, f"source_id {sid} is not in data/sources.csv")
        elif sid and row["lens"] and row["lens"] not in sources[sid]["lenses"]:
            report.fail("R08", where, f"lens '{row['lens']}' is not one of source {sid}'s lenses "
                        f"({'; '.join(sorted(sources[sid]['lenses']))})")
        if row["indicator_id"] in indicators:
            report.fail("R15", where, f"indicator_id {row['indicator_id']} is used twice")
        elif row["indicator_id"]:
            indicators[row["indicator_id"]] = row

    # --- approvals.csv: R07, R15, R17 ------------------------------------------
    apr_rows, apr_rel = t["approvals"]
    approved_counts: set[int] = set()
    seen_apr: set[str] = set()
    for n, row in apr_rows:
        where = f"{apr_rel} row {n}"
        check_required([(n, row)], apr_rel, "approvals", "R07", report)
        check_id(where, "approval_id", row["approval_id"])
        check_value(where, "subject", row["subject"], APPROVAL_SUBJECTS)
        check_date(where, "approved_on", row["approved_on"])
        if row["subject"] == "indicator_count" and row["value"]:
            if re.fullmatch(r"[0-9]+", row["value"]):
                approved_counts.add(int(row["value"]))
            else:
                report.fail("R07", where, f"value '{row['value']}' must be a whole number "
                            "for an indicator_count approval")
        if row["approval_id"] in seen_apr:
            report.fail("R15", where, f"approval_id {row['approval_id']} is used twice")
        seen_apr.add(row["approval_id"])

    # --- linkages.csv: R12, R07 ------------------------------------------------
    lnk_rows, lnk_rel = t["linkages"]
    linked: dict[str, set[str]] = {}  # pq -> indicator ids
    linked_ids: set[str] = set()
    seen_links: set[tuple[str, str]] = set()
    if lnk_rows:
        report.activate("R12")
    for n, row in lnk_rows:
        where = f"{lnk_rel} row {n}"
        check_required([(n, row)], lnk_rel, "linkages", "R12", report)
        pq, iid, grp = row["policy_question"], row["indicator_id"], row["read_with_group"]
        check_value(where, "policy_question", pq, pqs)
        if iid and iid not in indicators:
            report.fail("R12", where, f"indicator_id {iid} is not in data/indicators.csv")
        if grp and grp not in groups:
            report.fail("R12", where, f"read_with_group '{grp}' is not listed in data/lists.csv")
        elif grp and pq and groups[grp] != pq:
            report.fail("R12", where, f"read_with_group '{grp}' belongs to {groups[grp]}, not {pq}")
        if (pq, iid) in seen_links:
            report.fail("R15", where, f"{iid} is linked to {pq} twice")
        seen_links.add((pq, iid))
        if pq and iid in indicators:
            linked.setdefault(pq, set()).add(iid)
            linked_ids.add(iid)

    # --- gaps.csv: R07, R15, R16 -----------------------------------------------
    gap_rows, gap_rel = t["gaps"]
    gaps_by_pq: dict[str, list] = {}
    gap_lenses: set[str] = set()
    seen_gaps: set[str] = set()
    if gap_rows:
        report.activate("R16")
    for n, row in gap_rows:
        where = f"{gap_rel} row {n}"
        check_required([(n, row)], gap_rel, "gaps", "R07", report)
        check_id(where, "gap_id", row["gap_id"])
        check_value(where, "policy_question", row["policy_question"], pqs)
        check_value(where, "lens", row["lens"], lenses)
        check_value(where, "status", row["status"], statuses)
        check_value(where, "found_in", row["found_in"], FOUND_IN)
        rsid = row["related_source_id"]
        if rsid and rsid not in sources:
            report.fail("R16", where, f"related_source_id {rsid} is not in data/sources.csv")
        if row["gap_id"] in seen_gaps:
            report.fail("R15", where, f"gap_id {row['gap_id']} is used twice")
        seen_gaps.add(row["gap_id"])
        if row["status"] in statuses and row["basis"] and row["basis"].lower() not in PLACEHOLDERS:
            gaps_by_pq.setdefault(row["policy_question"], []).append(row)
        if row["lens"] and row["status"] in ("partial", "missing"):
            gap_lenses.add(row["lens"])  # "none found" does not excuse a lens (R10)

    # --- T2 rules: R09, R10, R11, R13 -----------------------------------------
    if ind_rows:
        for r in ("R09", "R10", "R11", "R13"):
            report.activate(r)
        count = len(ind_rows)
        lo, hi = INDICATOR_RANGE
        if not lo <= count <= hi and count not in approved_counts:
            report.fail("R09", ind_rel, f"holds {count} indicators; the set needs {lo}-{hi}, "
                        f"or an owner approval for {count} in data/approvals.csv")
        for lens in core_lenses:
            has_ind = any(r["lens"] == lens for _, r in ind_rows)
            if not has_ind and lens not in gap_lenses:
                report.fail("R10", ind_rel,
                            f"core lens '{lens}' has no indicator and no 'partial' or 'missing' "
                            "gap row in data/gaps.csv")
        for iid in indicators:
            if iid not in linked_ids:
                n = next(n for n, r in ind_rows if r["indicator_id"] == iid)
                report.fail("R11", f"{ind_rel} row {n}",
                            f"{iid} is not linked to any policy question in data/linkages.csv")
        for pq in sorted(pqs):
            if len(linked.get(pq, ())) < 2:
                report.fail("R11", lnk_rel, f"{pq} is linked to {len(linked.get(pq, ()))} "
                            "distinct indicator(s); it needs at least 2")
            if not gaps_by_pq.get(pq):
                report.fail("R13", gap_rel,
                            f"{pq} has no gap row with a status and a basis")

    # --- T3 rules: R14 -----------------------------------------------------------
    fw = root / "framework" / "framework.md"
    if fw.exists():
        report.activate("R14")
        check_framework(fw, indicators, today, report)

    return report


def value_period_start(value: str):
    """Start of a value-line period: a section 4 period, or a half year YYYY-Hn."""
    m = VALUE_PERIOD.match(value)
    if m:
        year = int(m.group(1))
        return dt.date(year, 1 if m.group(2) == "1" else 7, 1) if year >= 1900 else None
    return period_start(value)


def check_value_line(k: int, iid: str, rest: str, indicators: dict[str, dict],
                     today: dt.date, report: Report):
    """One value line: ID | value | unit | source_id | period [| state]."""
    where = f"framework/framework.md line {k}"
    fields = [f.strip() for f in rest.split("|")]
    if len(fields) not in (4, 5):
        report.fail("R14", where, "a value line needs 'ID | value | unit | source_id | period', "
                    f"optionally '| state' (found {len(fields) + 1} fields)")
        return
    names = ["value", "unit", "source_id", "period", "state"]
    empty = [names[n] for n, f in enumerate(fields) if not f]
    if empty:
        report.fail("R14", where, f"value line has an empty field: {', '.join(empty)}")
        return
    value, unit, source_id, period = fields[:4]
    if not NUMBER.match(value):
        report.fail("R14", where, f"value '{value}' must be a plain number (no commas or units)")
    row = indicators.get(iid)
    if row is None:
        return  # reported once per example as a non-priority indicator
    if source_id != row["source_id"]:
        report.fail("R14", where, f"{iid} comes from {row['source_id']} in data/indicators.csv, "
                    f"not {source_id}")
    if unit != row["unit"]:
        report.fail("R14", where, f"unit '{unit}' does not match {iid}'s unit in "
                    f"data/indicators.csv ('{row['unit']}')")
    start = value_period_start(period)
    if start is None:
        report.fail("R14", where, f"period '{period}' must be YYYY, YYYY-Qn, YYYY-Hn or YYYY-MM")
    elif start > today:
        report.fail("R14", where, f"period {period} is in the future")


def check_framework(path: Path, indicators: dict[str, dict], today: dt.date, report: Report):
    indicator_ids = set(indicators)
    rel = "framework/framework.md"
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    headings = []  # (line_no, level, text)
    in_fence = False
    for i, line in enumerate(lines, start=1):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = re.match(r"^(#{1,6})\s+(.*?)\s*#*\s*$", line)
        if m:
            headings.append((i, len(m.group(1)), m.group(2)))

    # Each required ## appears once; each required ### appears once, under its ##.
    parent = None
    found: dict[tuple, list[int]] = {}
    for i, level, text in headings:
        if level <= 2:
            parent = text if level == 2 else None
            if level == 2:
                found.setdefault((text, None), []).append(i)
        elif level == 3:
            found.setdefault((parent, text), []).append(i)
    for h2, h3s in FRAMEWORK_HEADINGS.items():
        if len(found.get((h2, None), [])) != 1:
            report.fail("R14", rel, f"needs exactly one '## {h2}' heading "
                        f"(found {len(found.get((h2, None), []))})")
        for h3 in h3s:
            hits = found.get((h2, h3), [])
            if len(hits) != 1:
                report.fail("R14", rel, f"needs exactly one '### {h3}' under '## {h2}' "
                            f"(found {len(hits)})")

    # Worked examples: the text under each "### PQn ..." up to the next heading of level <= 3.
    for idx, (i, level, text) in enumerate(headings):
        if level != 3 or text not in FRAMEWORK_HEADINGS["Worked examples"]:
            continue
        end = next((j for j, lvl, _ in headings[idx + 1:] if lvl <= 3), len(lines) + 1)
        body = lines[i:end - 1]
        where = f"{rel} '### {text}' (line {i})"
        cited = set()
        statuses = []
        markers = {m: [] for m in EXAMPLE_MARKERS}
        valued = set()
        fenced = False
        for k, line in enumerate(body, start=i + 1):
            cited.update(INDICATOR_REF.findall(line))
            stripped = line.strip()
            if stripped.startswith("```"):
                fenced = not fenced
                continue
            looks = LOOKS_LIKE_VALUE.search(line)
            if fenced:
                if looks:
                    report.fail("R14", f"{rel} line {k}", "a value line must not be inside a "
                                "code block")
                continue
            m = DATA_STATUS.match(stripped)
            if m:
                statuses.append((k, m.group(1)))
            raw = line.rstrip()
            for marker in EXAMPLE_MARKERS:
                if raw == marker or raw.startswith(marker + " "):
                    markers[marker].append((k, raw[len(marker):].strip()))
            v = VALUE_LINE.match(raw)
            if v:
                valued.add(v.group(1))
                check_value_line(k, v.group(1), v.group(2), indicators, today, report)
            elif looks:
                report.fail("R14", f"{rel} line {k}", "looks like a value line but is not in the "
                            "format '- I01 | value | unit | source_id | period' (starting at the "
                            "left margin with '- ', an upper-case ID and the '|' character)")
        for marker, hits in markers.items():
            if len(hits) != 1:
                report.fail("R14", where, f"needs exactly one '{marker}' line (found {len(hits)})")
            elif not hits[0][1]:
                report.fail("R14", f"{rel} line {hits[0][0]}", f"'{marker}' has no text after it")
        if not cited:
            report.fail("R14", where, "cites no priority indicator by ID")
        for iid in sorted(cited - indicator_ids):
            report.fail("R14", where, f"cites {iid}, which is not in data/indicators.csv")
        for iid in sorted((cited & indicator_ids) - valued):
            report.fail("R14", where, f"cites {iid} but gives no value line for it")
        if len(statuses) != 1:
            report.fail("R14", where, f"needs exactly one 'Data status:' line (found {len(statuses)})")
        for k, value in statuses:
            if value not in DATA_STATUS_VALUES:
                report.fail("R14", f"{rel} line {k}", f"Data status '{value}' must be "
                            f"one of {', '.join(sorted(DATA_STATUS_VALUES))}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=Path(__file__).resolve().parent.parent, type=Path,
                    help="folder holding data/ and framework/ (default: this repository)")
    ap.add_argument("--today", type=dt.date.fromisoformat, default=dt.date.today(),
                    help="date treated as today, YYYY-MM-DD (default: the real date)")
    args = ap.parse_args(argv)

    report = validate(args.root, args.today)
    for rule, where, message in report.failures:
        print(f"FAIL {rule} ({RULE_NAMES[rule]}) {where}: {message}")
    print()
    failed_rules = {r for r, _, _ in report.failures}
    for rid, name, when in RULES:
        if rid in failed_rules:
            state = "FAIL"
        elif rid in report.active:
            state = "pass"
        else:
            state = "not active yet"
        print(f"  {rid} {name:<46} {state:<15} ({when})")
    print()
    if report.failures:
        print(f"{len(report.failures)} problem(s) found in {len(failed_rules)} rule(s).")
        return 1
    print("All active checks pass.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
