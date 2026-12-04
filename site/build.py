#!/usr/bin/env python3
"""Build the read-only web page from data/ and framework/ into site/output/.

Usage:
    python site/build.py                       # build from this repository into site/output/
    python site/build.py --root DIR            # build from another folder with data/ and framework/
    python site/build.py --out DIR             # write somewhere else (a folder this script made, or empty)
    python site/build.py --today 2026-12-04    # fix "today" (used by the tests)

The build first runs checks/validate.py. If any check fails, or a required file is
missing, it prints why, stops, and writes nothing. A table with a header and no rows
is shown as "Not yet available".

The output is plain HTML files with relative links, no web fonts and no network
calls, so it can be opened from disk or shared as a folder. One small inline script
filters the Evidence Map; without it every row shows. Nothing is published:
hosting at a web address needs the owner's approval (ARCHITECTURE.md D6).

Every figure shown comes from a value line in framework/framework.md and links to its
official source with its period, except values in an example marked
"Data status: illustrative", which carry an "Illustrative" label and no source link.
The page computes no figures: it shows only counts of rows in the data files.

Python standard library only, so there is nothing to install.
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import re
import shutil
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlparse

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "checks"))
import validate as V  # noqa: E402  (the checks are the single source of the file rules)

MARKER_FILE = ".built-by-site-build"  # marks an output folder this script may replace
FRAMEWORK = Path("framework") / "framework.md"

STATUS_RANK = {"missing": 0, "partial": 1, "none found": 2}  # most serious first
STATUS_CLASS = {"missing": "st-missing", "partial": "st-partial", "none found": "st-none"}
FOUND_IN_NAME = {"T1": "Evidence Map", "T2": "Indicator set", "T3": "Framework"}
PQ_COLOURS = {"PQ1": "#0B5566", "PQ2": "#2F4B9A", "PQ3": "#6B3FA0"}
STEP_LINKS = {"Organise": ("evidencemap.html", "Evidence map"),
              "Connect": ("linkagematrix.html", "Linkage matrix"),
              "Assess": ("#tests", "The three tests"),
              "Interpret": ("#examples", "Worked examples")}
NOT_YET = "Not yet available."


class BuildError(Exception):
    """A problem that stops the build; the message is shown to the person running it."""


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

def e(text) -> str:
    return html.escape(str(text), quote=True)


def cap(text: str) -> str:
    return text[:1].upper() + text[1:]


def inline(text: str) -> str:
    """Escape, then render the little Markdown the framework uses: `code` and **bold**."""
    out = e(text)
    out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
    out = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", out)
    return out


def tag(text: str, cls: str = "") -> str:
    return f'<span class="tag {cls}">{e(text)}</span>'


def status_tag(status: str) -> str:
    return tag(status, STATUS_CLASS.get(status, "st-none"))


def pq_tag(pq: str, text: str | None = None) -> str:
    return tag(text or pq, pq.lower())


def fmt_value(value: str) -> str:
    """Group the digits of a printed value for reading (347534 -> 347,534). No rounding."""
    sign = "-" if value.startswith("-") else ""
    whole, _, frac = value.lstrip("-").partition(".")
    grouped = f"{int(whole):,}" if whole.isdigit() else whole
    return sign + grouped + ("." + frac if frac else "")


def host(url: str) -> str:
    return urlparse(url).hostname or url


def join_and(items: list[str]) -> str:
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + " and " + items[-1]


def empty_row(cols: int) -> str:
    return f'<tr class="empty"><td colspan="{cols}" class="muted">{NOT_YET}</td></tr>'


def table(head: list[str], rows: list[str], attrs: str = "") -> str:
    ths = "".join(f'<th scope="col">{h}</th>' for h in head)
    body = "".join(rows) if rows else empty_row(len(head))
    return f'<div class="box"><table{attrs}><thead><tr>{ths}</tr></thead><tbody>{body}</tbody></table></div>'


def markdown_block(lines: list[str]) -> str:
    """Paragraphs and (nested) '-' bullets, with inline code and bold. Anything else is text."""
    out, para, depth_stack = [], [], []

    def flush_para():
        if para:
            out.append(f"<p>{inline(' '.join(para))}</p>")
            para.clear()

    def close_lists(to_depth=0):
        while len(depth_stack) > to_depth:
            out.append("</li></ul>")
            depth_stack.pop()

    for line in lines:
        m = re.match(r"^(\s*)- (.*)$", line)
        if m:
            flush_para()
            indent = len(m.group(1).replace("\t", "  "))
            if not depth_stack or indent > depth_stack[-1]:
                out.append("<ul><li>")
                depth_stack.append(indent)
            else:
                while depth_stack and indent < depth_stack[-1]:
                    out.append("</li></ul>")
                    depth_stack.pop()
                out.append("</li><li>")
            out.append(inline(m.group(2)))
        elif not line.strip():
            flush_para()
            close_lists()
        elif depth_stack:
            out.append(" " + inline(line.strip()))  # continuation of a bullet
        else:
            para.append(line.strip())
    flush_para()
    close_lists()
    return "".join(out)


# ---------------------------------------------------------------------------
# Reading the files
# ---------------------------------------------------------------------------

def run_checks(root: Path, today: dt.date) -> None:
    missing = [f"data/{n}.csv" for n in V.TABLES if not (root / "data" / f"{n}.csv").exists()]
    if not (root / FRAMEWORK).exists():
        missing.append(FRAMEWORK.as_posix())
    report = V.validate(root, today)
    lines = [f"  {rule} ({V.RULE_NAMES[rule]}) {where}: {msg}" for rule, where, msg in report.failures]
    if missing or lines:
        parts = []
        if missing:
            parts.append("Required file(s) missing: " + ", ".join(missing))
        if lines:
            parts.append("checks/validate.py found problems:\n" + "\n".join(lines))
        raise BuildError("\n".join(parts) + "\nFix the problems above, then run the build again. "
                         "Nothing was written.")


def load_tables(root: Path) -> dict[str, list[dict]]:
    report = V.Report()
    tables = {name: [row for _, row in V.read_table(root, name, report)[0]] for name in V.TABLES}
    if report.failures:  # cannot happen after run_checks, but never build from a half-read file
        raise BuildError("Could not read the data files: " + str(report.failures))
    return tables


def parse_framework(text: str) -> dict:
    """Split framework.md into its preamble and its ## / ### sections (fences are not headings)."""
    doc = {"preamble": [], "sections": {}}
    current = doc["preamble"]
    h2 = None
    in_fence = False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            current.append(line)
            continue
        m = None if in_fence else re.match(r"^(#{1,6})\s+(.*?)\s*#*\s*$", line)
        if m and len(m.group(1)) == 1 and h2 is None:
            doc["title"] = m.group(2)
            continue
        if m and len(m.group(1)) == 2:
            h2 = m.group(2)
            doc["sections"][h2] = {"intro": [], "subs": {}}
            current = doc["sections"][h2]["intro"]
            continue
        if m and len(m.group(1)) == 3 and h2 is not None:
            current = doc["sections"][h2]["subs"].setdefault(m.group(2), [])
            continue
        current.append(line)
    for h2, sec in doc["sections"].items():  # nothing in framework.md may go unshown
        if h2 not in V.FRAMEWORK_HEADINGS:
            raise BuildError(f"framework/framework.md has a '## {h2}' section the page does not show; "
                             f"the sections are {', '.join(V.FRAMEWORK_HEADINGS)}")
        for h3 in sec["subs"]:
            if h3 not in V.FRAMEWORK_HEADINGS[h2]:
                raise BuildError(f"framework/framework.md has '### {h3}' under '## {h2}', which the page "
                                 f"does not show; expected {', '.join(V.FRAMEWORK_HEADINGS[h2])}")
    return doc


def parse_example(lines: list[str]) -> dict:
    """A worked example: intro text, data status, value lines, the four marker lines, notes."""
    ex = {"intro": [], "status": None, "values": [], "markers": {}, "notes": []}
    para: list[str] = []
    started = False  # True once the data status or a value line has been seen

    def flush():
        if para:
            (ex["notes"] if started else ex["intro"]).append(" ".join(para))
            para.clear()

    for raw in lines:
        line = raw.rstrip()
        stripped = line.strip()
        if not stripped:
            flush()
            continue
        m = V.DATA_STATUS.match(stripped)
        if m:
            flush()
            ex["status"], started = m.group(1), True
            continue
        v = V.VALUE_LINE.match(line)
        if v:
            flush()
            started = True
            fields = [f.strip() for f in v.group(2).split("|")]
            ex["values"].append({"indicator_id": v.group(1), "value": fields[0], "unit": fields[1],
                                 "source_id": fields[2], "period": fields[3],
                                 "state": fields[4] if len(fields) > 4 else ""})
            continue
        marker = next((mk for mk in V.EXAMPLE_MARKERS if line == mk or line.startswith(mk + " ")), None)
        if marker:
            flush()
            ex["markers"][marker[:-1]] = line[len(marker):].strip()
            continue
        para.append(stripped)
    flush()
    if ex["status"] not in V.DATA_STATUS_VALUES:
        raise BuildError(f"a worked example has 'Data status: {ex['status']}'; it must be one of "
                         f"{', '.join(sorted(V.DATA_STATUS_VALUES))}")
    return ex


class Data:
    """Everything the pages need, read once from the files."""

    def __init__(self, root: Path):
        t = load_tables(root)
        self.sources = t["sources"]
        self.source = {s["source_id"]: s for s in self.sources}
        self.excluded = t["excluded"]
        self.indicators = t["indicators"]
        self.indicator = {i["indicator_id"]: i for i in self.indicators}
        self.linkages = t["linkages"]
        self.gaps = t["gaps"]
        self.approvals = t["approvals"]
        lists = t["lists"]
        self.custodians = [r["value"] for r in lists if r["list"] == "custodian"]
        self.lenses = [(r["value"], r["belongs_to"]) for r in lists if r["list"] == "lens"]
        self.pqs = [(r["value"], *split_question(r["description"])) for r in lists
                    if r["list"] == "policy_question"]
        self.groups = [r for r in lists if r["list"] == "read_with_group"]
        self.framework = parse_framework((root / FRAMEWORK).read_text(encoding="utf-8-sig"))
        examples = self.framework["sections"].get("Worked examples", {"subs": {}})["subs"]
        self.examples = {}
        for pq, short, _ in self.pqs:
            body = examples.get(f"{pq} {short}")
            if body is not None:
                self.examples[pq] = parse_example(body)
        for pq, ex in self.examples.items():  # every figure must reach an official link
            for val in ex["values"]:
                src = self.source.get(val["source_id"])
                if ex["status"] == "latest-period" and (src is None or not src["url"].startswith("https://")):
                    raise BuildError(f"{pq} worked example: {val['indicator_id']} cites "
                                     f"{val['source_id']}, which has no official https link in "
                                     "data/sources.csv")

    def pq_short(self, pq: str) -> str:
        return next((s for p, s, _ in self.pqs if p == pq), pq)

    def pq_name(self, pq: str) -> str:
        return f"{pq} {self.pq_short(pq)}"

    def linked(self, pq: str) -> list[str]:
        out = []
        for row in self.linkages:
            if row["policy_question"] == pq and row["indicator_id"] not in out:
                out.append(row["indicator_id"])
        return out


def split_question(description: str) -> tuple[str, str]:
    """'Value: Is tourism ...?' -> ('Value', 'Is tourism ...?')."""
    short, sep, question = description.partition(": ")
    return (short, question) if sep else (description, description)


def gap_status(gaps: list[dict], pq: str):
    """A policy question's status row: the most serious; on a tie the latest found_in, then the
    highest gap ID (decision 4). Returns (row or None, other rows with the same status)."""
    rows = [g for g in gaps if g["policy_question"] == pq]
    if not rows:
        return None, []

    def key(g):
        number = int(g["gap_id"][1:]) if g["gap_id"][1:].isdigit() else 0
        found = int(g["found_in"][1:]) if g["found_in"][1:].isdigit() else 0
        return (STATUS_RANK.get(g["status"], 99), -found, -number)

    rows = sorted(rows, key=key)
    top = rows[0]
    return top, [g for g in rows[1:] if g["status"] == top["status"]]


# ---------------------------------------------------------------------------
# Page parts
# ---------------------------------------------------------------------------

CSS = """
body{margin:0;background:#F5F6F8;color:#18212B;font-family:system-ui,-apple-system,'Segoe UI',Roboto,Arial,sans-serif;font-size:15px;line-height:1.5}
a{color:#0B5566}a:hover{color:#063845}
.wrap{max-width:1200px;margin:0 auto;padding:0 24px;box-sizing:border-box}
.top{background:#0F2A33;color:#fff}
.topin{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px;padding-top:10px;padding-bottom:10px}
.brand{color:#fff;text-decoration:none;font-weight:600;font-size:16px;line-height:1.3}
.brand:hover{color:#fff}
.brand span{display:block;font-weight:400;font-size:12px;color:#B9C7CC}
.nav{display:flex;flex-wrap:wrap;gap:2px}
.nav a{color:#DCE6E9;text-decoration:none;padding:0 12px;border-radius:6px;font-size:14px;min-height:44px;display:inline-flex;align-items:center}
.nav a:hover{background:#1C3F4A;color:#fff}
.nav a.on{background:#fff;color:#0F2A33;font-weight:600}
h1{font-size:30px;line-height:1.2;margin:0}
h2{font-size:20px;line-height:1.3;margin:0}
h3{font-size:16px;line-height:1.3;margin:0}
p{margin:0}
main.wrap{padding-top:36px;display:flex;flex-direction:column;gap:32px}
section{display:flex;flex-direction:column;gap:12px}
.lede{color:#4A5563;max-width:780px;margin-top:8px;font-size:16px}
.card{background:#fff;border:1px solid #D9DEE5;border-radius:10px;padding:20px;box-sizing:border-box}
.box{overflow-x:auto;background:#fff;border:1px solid #D9DEE5;border-radius:10px}
table{border-collapse:collapse;width:100%;font-size:14px}
th{text-align:left;font-weight:600;background:#EEF1F4;padding:10px 12px;border-bottom:1px solid #D9DEE5;white-space:nowrap}
td{padding:10px 12px;border-bottom:1px solid #E6E9ED;vertical-align:top}
tbody th{background:#fff;font-weight:500;white-space:normal}
.tag{display:inline-block;font-size:12px;line-height:18px;padding:1px 8px;border-radius:999px;background:#E3F0F2;color:#0B4552;margin:0 4px 4px 0;white-space:nowrap;font-weight:500}
[hidden]{display:none!important}
.sr-only{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.tag.long{white-space:normal}
td.mono{white-space:nowrap}
#sources td{min-width:90px}#sources td:nth-child(2){min-width:170px}#sources td:nth-child(4){min-width:260px}#sources td:first-child{min-width:0}
.card>.tag{align-self:flex-start}
.pq1{background:#DCEFF2;color:#0B4552}.pq2{background:#E1E7F6;color:#253C7E}.pq3{background:#ECE3F5;color:#55307F}
.st-partial{background:#FBE3C2;color:#6E3A00}.st-missing{background:#8A3A10;color:#fff}.st-none{background:#E6E9ED;color:#333B45}
.latest{background:#E3F0F2;color:#0B4552;border:1px solid #9CC3CB}
.illus{background:#FFF4DB;color:#5C3B00;border:1px solid #E5B85C;font-weight:700}
.illus-note{background:#FFF4DB;border:1px solid #E5B85C;color:#5C3B00;border-radius:8px;padding:10px 14px}
.muted{color:#4A5563}
.small{font-size:13px}
.mono,code{font-family:ui-monospace,SFMono-Regular,Consolas,'Liberation Mono',monospace;font-size:13px}
.eyebrow{font-size:12px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:#4A5563}
.foot{border-top:1px solid #D9DEE5;margin-top:48px;padding-top:20px;padding-bottom:32px;color:#4A5563;font-size:13px;display:flex;flex-direction:column;gap:4px}
.go{display:inline-flex;align-items:center;min-height:44px;font-weight:600;text-decoration:none}
.grid{display:grid;gap:16px}
.steps{list-style:none;margin:0;padding:0}
.prose ul{margin:4px 0;padding-left:20px}.prose li{margin:2px 0}.prose p+p{margin-top:6px}
.marks{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px}
.marks li{background:#F5F6F8;border-radius:8px;padding:14px;display:flex;flex-direction:column;gap:6px}
.example{display:flex;flex-direction:column;gap:14px}
.examplehead{display:flex;flex-wrap:wrap;gap:8px;justify-content:space-between;align-items:center}
details summary{cursor:pointer;color:#0B5566;font-weight:600;min-height:28px}
details[open] summary{margin-bottom:6px}
.filters{display:flex;flex-wrap:wrap;gap:16px;align-items:flex-end;padding:16px}
.filters div{display:flex;flex-direction:column;gap:4px;flex:1 1 180px}
.filters input,.filters select{min-height:44px;padding:0 10px;border:1px solid #B8C0CA;border-radius:6px;font:inherit;background:#fff}
.pills{display:flex;flex-wrap:wrap;gap:8px}
.pills a{min-height:44px;display:inline-flex;align-items:center;padding:0 18px;border-radius:999px;border:2px solid #B8C0CA;background:#fff;color:#18212B;font-weight:500;text-decoration:none}
.pills a[aria-current]{border-color:#0F2A33;background:#0F2A33;color:#fff;font-weight:600}
.tile{text-decoration:none;color:#18212B;display:flex;flex-direction:column;gap:4px}
.tile .num{font-size:32px;font-weight:700}
:target{scroll-margin-top:12px;outline:2px solid #E5B85C}
@media print{.top .nav,.filters,.go{display:none}body{background:#fff;font-size:11pt}.box{overflow:visible;border:0}
 .card{break-inside:avoid;border-color:#999}th,td{padding:4px 6px}details>*{display:block}a{color:#000}}
"""

NAV = [("index.html", "Overview"), ("evidencemap.html", "Evidence map"),
       ("indicatorset.html", "Indicator set"), ("linkagematrix.html", "Linkage matrix"),
       ("framework.html", "Framework"), ("pq1.html", "Policy questions"),
       ("gaps.html", "Evidence gaps")]


def page(title: str, active: str, body: str, today: dt.date, script: str = "") -> str:
    nav = "".join(
        f'<a class="on" aria-current="page" href="{href}">{e(label)}</a>' if label == active
        else f'<a href="{href}">{e(label)}</a>' for href, label in NAV)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{e(title)} · Tourism Evidence Framework</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<style>{CSS}</style>
</head>
<body>
<header class="top"><div class="wrap topin">
<a class="brand" href="index.html">Tourism Evidence Framework<span>Ministry of Economy · Services Industry Division</span></a>
<nav class="nav" aria-label="Main">{nav}</nav>
</div></header>
<main class="wrap">
{body}
</main>
<footer class="wrap foot">
<p>Read-only page built on {today.isoformat()} from data/*.csv and framework/framework.md, after every check in checks/validate.py passed.</p>
<p>Official evidence only · missing evidence is recorded as a gap, never estimated · no forecasts or modelling · nothing below state level.</p>
</footer>
{script}
</body>
</html>
"""


def heading(eyebrow: str, title: str, lede: str) -> str:
    return (f'<section style="gap:8px"><p class="eyebrow">{e(eyebrow)}</p><h1>{e(title)}</h1>'
            f'<p class="lede">{lede}</p></section>')


def status_block(d: Data, pq: str, with_link: bool = False) -> str:
    top, others = gap_status(d.gaps, pq)
    if top is None:
        return f'<p class="small muted">No gap row recorded yet.</p>'
    also = ""
    if others:
        links = ", ".join(f'<a class="mono" href="gaps.html#{e(g["gap_id"])}">{e(g["gap_id"])}</a>'
                          for g in others)
        also = f'<p class="small muted">Also {e(top["status"])}: {links}</p>'
    link = (f'<a class="small" href="gaps.html#{e(pq.lower())}">See gaps for this question</a>'
            if with_link else "")
    return (f'<span style="align-self:flex-start">{status_tag(top["status"])} '
            f'<a class="mono small" href="gaps.html#{e(top["gap_id"])}">{e(top["gap_id"])}</a></span>'
            f'<p class="small">{e(top["basis"])}</p>{also}{link}')


def indicator_ref(d: Data, iid: str) -> str:
    ind = d.indicator.get(iid)
    name = f' {e(ind["name"])}' if ind else ""
    return f'<a class="mono" href="indicatorset.html#{e(iid)}">{e(iid)}</a>{name}'


def source_ref(sid: str) -> str:
    return f'<a class="mono" href="evidencemap.html#{e(sid)}">{e(sid)}</a>' if sid else '<span class="muted">—</span>'


def example_card(d: Data, pq: str) -> str:
    ex = d.examples.get(pq)
    colour = PQ_COLOURS.get(pq, "#0B5566")
    title = f"{d.pq_name(pq)}: worked example"
    if ex is None:
        return (f'<article class="card example" style="border-top:4px solid {colour}"><h3>{e(title)}</h3>'
                f'<p class="muted">{NOT_YET}</p></article>')
    illustrative = ex["status"] == "illustrative"
    badge = (tag("Illustrative", "illus") if illustrative
             else tag("Data status: latest period", "latest"))
    intro = "".join(f'<p class="small muted">{inline(p)}</p>' for p in ex["intro"])
    tests = ex["markers"].get("Tests applied", "")
    marks = "".join(
        f'<li><p class="eyebrow">{n} · {e(label)}</p><p class="small">{inline(ex["markers"].get(label, ""))}</p></li>'
        for n, label in enumerate(["Finding", "Key issue", "Policy implication"], start=1))
    rows = []
    for val in ex["values"]:
        src = d.source.get(val["source_id"], {})
        if illustrative:
            value_cell = f'{e(fmt_value(val["value"]))} {tag("Illustrative", "illus")}'
            source_cell = '<span class="muted">No source: illustrative value</span>'
        else:
            value_cell = e(fmt_value(val["value"]))
            source_cell = (f'{source_ref(val["source_id"])} · <a href="{e(src["url"])}" rel="noopener">'
                           f'official source ({e(host(src["url"]))})</a>')
        rows.append(f'<tr class="value-row"><td>{indicator_ref(d, val["indicator_id"])}</td>'
                    f'<td class="mono">{value_cell}</td><td>{e(val["unit"])}</td>'
                    f'<td>{e(val["state"]) or "National"}</td><td class="mono">{e(val["period"])}</td>'
                    f'<td>{source_cell}</td></tr>')
    if illustrative:
        note = ('<p class="small illus-note"><strong>Illustrative figures, not official statistics.</strong> '
                'Every value in this example, in the table and in the text, is illustrative and has no source link.</p>')
    else:
        note = ('<p class="small muted">Figures quoted in the text of this example come from the sources '
                'listed in this table. Comparison periods and growth rates quoted in the text are the '
                'custodian\'s own, as printed in the same release.</p>')
    notes = "".join(f'<p class="small">{inline(p)}</p>' for p in ex["notes"])
    values = table(["Indicator", "Value", "Unit", "Coverage", "Period", "Source"], rows)
    return f"""<article class="card example" id="example-{e(pq.lower())}" data-status="{e(ex['status'])}" style="border-top:4px solid {colour}">
<div class="examplehead"><h3 style="font-size:18px">{e(title)}</h3>{badge}</div>
{intro}
<p class="small muted"><strong>Tests applied:</strong> {inline(tests)}</p>
<ol class="marks">{marks}</ol>
<div style="display:flex;flex-direction:column;gap:6px"><p class="small" style="font-weight:600">Values cited</p>{values}{note}</div>
{notes}
</article>"""


# ---------------------------------------------------------------------------
# The pages
# ---------------------------------------------------------------------------

def overview(d: Data, today: dt.date) -> str:
    used = [c for c in d.custodians if any(s["custodian"] == c for s in d.sources)]
    cards = []
    for pq, short, question in d.pqs:
        top, _ = gap_status(d.gaps, pq)
        st = status_tag(top["status"]) if top else '<span class="muted">none recorded</span>'
        cards.append(f"""<div class="card" style="display:flex;flex-direction:column;gap:10px;border-top:4px solid {PQ_COLOURS.get(pq, '#0B5566')}">
{pq_tag(pq, f'{pq} {short}')}
<h3 style="font-size:18px">{e(question)}</h3>
<p class="small muted">Linked indicators: <span class="mono">{len(d.linked(pq))}</span> · Gap status: {st}</p>
<a class="go" href="{e(pq.lower())}.html">Open {e(pq)} view</a></div>""")
    steps = [("Organise", "Priority evidence with its custodian, definition, frequency and coverage.", "evidencemap.html", "Evidence map"),
             ("Connect", "Compatible indicators grouped together for each policy question.", "linkagematrix.html", "Linkage matrix"),
             ("Assess", "Trends, potential mismatches and evidence gaps, using three stated tests.", "framework.html#tests", "The three tests"),
             ("Interpret", "A finding, a key issue and a policy implication for each question.", "framework.html#examples", "Worked examples")]
    step_html = "".join(f'<li class="card" style="display:flex;flex-direction:column;gap:6px"><p class="eyebrow">Step {n}</p>'
                        f'<h3>{name}</h3><p class="small muted">{text}</p><a class="go small" href="{href}">{link}</a></li>'
                        for n, (name, text, href, link) in enumerate(steps, start=1))
    tiles = [(len(d.sources), "Official sources mapped", "From " + join_and(used) if used else NOT_YET, "evidencemap.html"),
             (len(d.excluded), "Series checked and left out", "Each with a reason", "evidencemap.html#excluded"),
             (len(d.indicators), "Priority indicators", "Target range 12–14", "indicatorset.html"),
             (len(d.gaps), "Evidence gaps recorded", "Missing, partial or none found", "gaps.html")]
    tile_html = "".join(f'<a class="card tile" href="{href}"><span class="num mono">{n}</span>'
                        f'<span style="font-weight:600">{label}</span><span class="small muted">{e(sub)}</span></a>'
                        for n, label, sub, href in tiles)
    checked = min((s["checked_on"] for s in d.sources), default="")
    checked_text = (f"Every source was last checked on or after {e(checked)}." if checked
                    else "Sources: not yet available.")
    body = f"""{heading('Read-only · national and state level', 'Simple Integrated Tourism Evidence Framework',
    f'Official tourism evidence from {e(join_and(used)) or "official bodies"}, organised in one place and linked to three policy questions. Every figure links to its official source and shows its period.')}
<section><h2>Start from a policy question</h2><div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(280px,1fr))">{''.join(cards) or f'<p class="muted">{NOT_YET}</p>'}</div></section>
<section><h2>How the framework works</h2><ol class="steps grid" style="grid-template-columns:repeat(auto-fit,minmax(220px,1fr))">{step_html}</ol></section>
<section><h2>What the evidence base holds</h2><div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(200px,1fr))">{tile_html}</div>
<p class="small muted">Counts of rows in the project's data files. The page computes no tourism figures.</p></section>
<section class="card" style="gap:8px;background:#EEF1F4"><h2 style="font-size:16px">About this page</h2>
<ul class="small muted" style="margin:0;padding-left:20px;display:flex;flex-direction:column;gap:4px">
<li>Built from the project's data files. {checked_text}</li>
<li>Official evidence only. Where evidence is missing, a gap is recorded; nothing is estimated.</li>
<li>No forecasts, no modelling and no analysis below state level.</li>
<li>Implications describe what the evidence means. They do not prescribe policy.</li></ul></section>"""
    return page("Overview", "Overview", body, today)


FILTER_SCRIPT = """<script>
(function () {
  var form = document.getElementById('filters');
  form.hidden = false;
  var q = document.getElementById('q'), cust = document.getElementById('cust'),
      lens = document.getElementById('lens'), pq = document.getElementById('pq'),
      shown = document.getElementById('shown'), none = document.getElementById('nomatch');
  var rows = document.querySelectorAll('#sources tbody tr[data-custodian]');
  function has(list, v) { return !v || list.split(';').indexOf(v) >= 0; }
  function apply() {
    var text = q.value.trim().toLowerCase(), n = 0;
    rows.forEach(function (r) {
      var ok = (!text || r.getAttribute('data-title').indexOf(text) >= 0) &&
               (!cust.value || r.getAttribute('data-custodian') === cust.value) &&
               has(r.getAttribute('data-lenses'), lens.value) && has(r.getAttribute('data-pqs'), pq.value);
      r.hidden = !ok; if (ok) { n++; }
    });
    shown.textContent = n; none.hidden = n > 0;
  }
  [q, cust, lens, pq].forEach(function (el) { el.addEventListener('input', apply); el.addEventListener('change', apply); });
  form.addEventListener('submit', function (ev) { ev.preventDefault(); });
})();
</script>"""


def evidence_map(d: Data, today: dt.date) -> str:
    def options(values):
        return "".join(f'<option value="{e(v)}">{e(label)}</option>' for v, label in values)

    form = f"""<form id="filters" class="card filters" aria-label="Filter sources" hidden>
<div><label for="q" class="small" style="font-weight:600">Search titles and measures</label><input id="q" type="search" placeholder="e.g. occupancy"></div>
<div><label for="cust" class="small" style="font-weight:600">Custodian</label><select id="cust"><option value="">All custodians</option>{options((c, c) for c in d.custodians)}</select></div>
<div><label for="lens" class="small" style="font-weight:600">Lens</label><select id="lens"><option value="">All lenses</option>{options((l, cap(l)) for l, _ in d.lenses)}</select></div>
<div><label for="pq" class="small" style="font-weight:600">Policy question</label><select id="pq"><option value="">All questions</option>{options((p, f'{p} {s}') for p, s, _ in d.pqs)}</select></div>
</form>"""
    rows = []
    for s in d.sources:
        sid = s["source_id"]
        lenses = V.split_multi(s["lenses"])
        pqs = V.split_multi(s["policy_questions"])
        used_by = [i["indicator_id"] for i in d.indicators if i["source_id"] == sid]
        gaps = [g["gap_id"] for g in d.gaps if g["related_source_id"] == sid]
        detail = (f'<details><summary>Definition and notes</summary><div class="prose small">'
                  f'<p><strong>Definition:</strong> {e(s["definition"])}</p>'
                  + (f'<p><strong>Notes:</strong> {e(s["notes"])}</p>' if s["notes"] else "")
                  + f'<p class="muted">Used by indicators: '
                  + (", ".join(f'<a class="mono" href="indicatorset.html#{e(i)}">{e(i)}</a>' for i in used_by) or "none")
                  + " · Related gaps: "
                  + (", ".join(f'<a class="mono" href="gaps.html#{e(g)}">{e(g)}</a>' for g in gaps) or "none")
                  + "</p></div></details>")
        rows.append(
            f'<tr id="{e(sid)}" data-title="{e((s["title"] + " " + s["measures"]).lower())}" data-custodian="{e(s["custodian"])}" '
            f'data-lenses="{e(";".join(lenses))}" data-pqs="{e(";".join(pqs))}">'
            f'<td class="mono">{e(sid)}</td><td>{e(s["title"])}</td><td>{e(s["custodian"])}</td>'
            f'<td class="small">{e(s["measures"])}</td><td class="small" style="min-width:220px">{detail}</td>'
            f'<td>{e(cap(s["frequency"]))}</td><td>{e(s["geographic_coverage"])}</td>'
            f'<td class="mono">{e(s["latest_period"])}</td>'
            f'<td>{"".join(tag(cap(l)) for l in lenses)}</td><td>{"".join(pq_tag(p) for p in pqs)}</td>'
            f'<td class="mono">{e(s["checked_on"])}</td>'
            f'<td><a href="{e(s["url"])}" rel="noopener">{e(host(s["url"]))}</a></td></tr>')
    if rows:
        rows.append('<tr id="nomatch" hidden><td colspan="12" class="muted">No source matches these filters.</td></tr>')
    sources = table(["ID", "Title", "Custodian", "Measures", "Definition", "Frequency", "Coverage",
                     "Latest period", "Lenses", "PQs", "Checked", "Source"], rows, ' id="sources"')
    n = len(d.sources)

    latest = []
    for c in d.custodians:
        dates = [r["checked_on"] for r in d.sources + d.excluded if r["custodian"] == c]
        if dates:
            latest.append(f'{e(c)} <span class="mono">{e(max(dates))}</span>')
    ex_rows = [f'<tr><td>{e(x["title"])}</td><td>{e(x["custodian"])}</td><td class="small">{e(x["reason"])}</td>'
               f'<td class="mono">{e(x["checked_on"])}</td><td><a href="{e(x["url"])}" rel="noopener">{e(host(x["url"]))}</a></td></tr>'
               for x in d.excluded]
    gap_rows = [f'<tr><td><a class="mono" href="gaps.html#{e(g["gap_id"])}">{e(g["gap_id"])}</a></td>'
                f'<td>{pq_tag(g["policy_question"])}</td><td>{e(cap(g["lens"]))}</td><td>{status_tag(g["status"])}</td>'
                f'<td class="small">{e(g["basis"])}</td></tr>' for g in d.gaps if g["found_in"] == "T1"]
    body = f"""{heading('Output 1 · Organise', 'Evidence Map', 'What official tourism evidence exists, who holds it and what it measures, with its definition, frequency, coverage and latest period.')}
{form}
<section><div style="display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px;align-items:baseline"><h2>Sources</h2>
<p class="small muted" aria-live="polite">Showing <span id="shown">{n}</span> of {n} · open "Definition and notes" in a row for the full definition, notes, indicators and gaps</p></div>
{sources}</section>
<section id="excluded"><h2>Series checked and left out</h2>
<p class="small muted">Latest check of each custodian's releases: {' · '.join(latest) or NOT_YET}</p>
{table(['Title', 'Custodian', 'Reason left out', 'Checked', 'Where found'], ex_rows)}</section>
<section><h2>Gaps found while mapping</h2>
{table(['Gap', 'Question', 'Lens', 'Status', 'Basis'], gap_rows)}
<a class="go small" href="gaps.html">All evidence gaps</a></section>"""
    return page("Evidence Map", "Evidence map", body, today, FILTER_SCRIPT)


def indicator_set(d: Data, today: dt.date) -> str:
    coverage = []
    for lens, kind in d.lenses:
        count = sum(1 for i in d.indicators if i["lens"] == lens)
        if count:
            coverage.append(tag(f"{cap(lens)} · {count}", "" if kind == "core" else "st-none"))
        else:
            gaps = [g["gap_id"] for g in d.gaps if g["lens"] == lens]
            text = f"{cap(lens)} · 0, gap {', '.join(gaps)}" if gaps else f"{cap(lens)} · 0, none selected, none recorded"
            coverage.append(tag(text, "st-partial long" if gaps else "st-none long"))

    def ind_row(i, with_lens=False):
        src = d.source.get(i["source_id"], {})
        lens_cell = f'<td>{e(cap(i["lens"]))}</td>' if with_lens else ""
        freq = "" if with_lens else f'<td>{e(cap(src.get("frequency", "")))}</td>'
        return (f'<tr id="{e(i["indicator_id"])}"><td class="mono">{e(i["indicator_id"])}</td><td>{e(i["name"])}</td>'
                f'{lens_cell}<td>{source_ref(i["source_id"])}</td>'
                + ("" if with_lens else f'<td>{e(i["unit"]) or "—"}</td>')
                + f'{freq}<td>{e(src.get("geographic_coverage", ""))}</td><td class="mono">{e(src.get("latest_period", ""))}</td>'
                f'<td class="small">{e(i["selection_reason"])}</td></tr>')

    sections = []
    for lens, kind in d.lenses:
        if kind != "core":
            continue
        rows = [ind_row(i) for i in d.indicators if i["lens"] == lens]
        sections.append(f'<section><h2>{e(cap(lens))} <span class="small muted" style="font-weight:400">core lens</span></h2>'
                        + table(["ID", "Indicator", "Source", "Unit", "Frequency", "Coverage", "Latest", "Why selected"], rows)
                        + "</section>")
    sup_rows = []
    for lens, kind in d.lenses:
        if kind == "core":
            continue
        inds = [i for i in d.indicators if i["lens"] == lens]
        sup_rows += [ind_row(i, with_lens=True) for i in inds]
        if not inds:
            gaps = [g for g in d.gaps if g["lens"] == lens]
            why = ("Recorded as gap " + ", ".join(f'<a class="mono" href="gaps.html#{e(g["gap_id"])}">{e(g["gap_id"])}</a> ({e(g["status"])})' for g in gaps)
                   if gaps else "None selected, none recorded")
            sup_rows.append(f'<tr><td class="mono">—</td><td class="muted">No official indicator selected</td><td>{e(cap(lens))}</td>'
                            f'<td>—</td><td>—</td><td>—</td><td class="small">{why}</td></tr>')
    body = f"""{heading('Output 2 · Organise', 'Priority Indicator Set', 'A focused set of about 12–14 indicators, each drawn from the Evidence Map. Frequency, coverage and latest period are read from the linked source, so they always match it.')}
<section class="card" style="flex-direction:row;flex-wrap:wrap;gap:24px;align-items:center">
<div style="display:flex;flex-direction:column"><span class="mono" style="font-size:32px;font-weight:700">{len(d.indicators)}</span><span class="small muted">indicators · target 12–14</span></div>
<div style="display:flex;flex-direction:column;gap:6px;flex:1 1 480px"><p class="small" style="font-weight:600">Lens coverage</p><div>{''.join(coverage)}</div>
<p class="small muted">A lens with no indicator shows its recorded gaps instead of a count.</p></div></section>
{''.join(sections)}
<section><h2>Supporting lenses</h2>
{table(['ID', 'Indicator', 'Lens', 'Source', 'Coverage', 'Latest', 'Why selected'], sup_rows)}
<p class="small muted">Indicator IDs are stable, so they stay in the order they were added.</p></section>"""
    return page("Priority Indicator Set", "Indicator set", body, today)


def why_together(d: Data, group: str) -> str:
    texts = []
    for row in d.linkages:
        if row["read_with_group"] == group and row["why_together"] not in [t for _, t in texts]:
            texts.append((row["indicator_id"], row["why_together"]))
    if len(texts) <= 1:
        return e(texts[0][1]) if texts else ""
    return "".join(f'<p><span class="mono">{e(i)}</span>: {e(t)}</p>' for i, t in texts)


def linkage_matrix(d: Data, today: dt.date) -> str:
    pqs = [p for p, _, _ in d.pqs]
    head = ["Indicator", "Lens"] + [pq_tag(p, d.pq_name(p)) for p in pqs]
    rows = []
    for i in d.indicators:
        cells = []
        for p in pqs:
            groups = [r["read_with_group"] for r in d.linkages
                      if r["indicator_id"] == i["indicator_id"] and r["policy_question"] == p]
            cells.append(f'<td>{"".join(tag(g, p.lower() + " long") for g in groups)}</td>' if groups
                         else '<td class="muted"><span aria-hidden="true">·</span><span class="sr-only">Not linked</span></td>')
        rows.append(f'<tr><th scope="row">{indicator_ref(d, i["indicator_id"])}</th>'
                    f'<td class="small">{e(cap(i["lens"]))}</td>{"".join(cells)}</tr>')
    ths = "".join(f'<th scope="col">{h}</th>' for h in head)
    foot = ('<tfoot><tr style="background:#EEF1F4"><th scope="row" colspan="2">Indicators linked</th>'
            + "".join(f'<td class="mono" style="font-weight:600">{len(d.linked(p))}</td>' for p in pqs)
            + '</tr><tr style="background:#EEF1F4"><th scope="row" colspan="2">Gap status</th>'
            + "".join(f'<td style="max-width:280px"><div style="display:flex;flex-direction:column;gap:4px">{status_block(d, p)}</div></td>' for p in pqs)
            + "</tr></tfoot>")
    matrix = (f'<div class="box"><table><thead><tr>{ths}</tr></thead><tbody>'
              f'{"".join(rows) or empty_row(len(head))}</tbody>{foot}</table></div>')
    group_rows = []
    for g in d.groups:
        members = [r["indicator_id"] for r in d.linkages if r["read_with_group"] == g["value"]]
        group_rows.append(f'<tr><td>{tag(g["value"], g["belongs_to"].lower() + " long")}</td><td>{e(g["description"])}</td>'
                          f'<td class="mono">{" ".join(e(m) for m in members)}</td><td class="small">{why_together(d, g["value"])}</td></tr>')
    body = f"""{heading('Output 2 · Connect', 'Linkage Matrix', 'Which priority indicators are read together for each policy question. A cell names the read-with group the indicator belongs to; an empty cell means it is not used for that question.')}
<section>{matrix}
<p class="small muted">Counts and gap status are generated from the data files. A question's gap status is its most serious gap row (missing, then partial, then none found; on a tie, the row found latest). Details are on <a href="gaps.html">Evidence gaps</a>.</p></section>
<section><h2>Read-with groups</h2>
<p class="small muted">Indicators in one group can be read together. The last column states what they share and how they differ; the framework's tests compare them only on that basis.</p>
{table(['Group', 'Purpose', 'Indicators', 'Why they can be read together'], group_rows)}</section>"""
    return page("Linkage Matrix", "Linkage matrix", body, today)


def framework_page(d: Data, today: dt.date) -> str:
    fw = d.framework
    sec = fw["sections"]
    pre = ([f"**{fw['title']}**"] if fw.get("title") else []) + [line for line in fw["preamble"] if line.strip()]
    preamble = "".join(f"<p>{inline(line.strip())}</p>" for line in pre)  # each line as written
    steps = sec.get("Steps", {"intro": [], "subs": {}})
    step_cards = []
    for n, name in enumerate(V.FRAMEWORK_HEADINGS["Steps"], start=1):
        lines = steps["subs"].get(name)
        href, label = STEP_LINKS[name]
        content = markdown_block(lines) if lines else f'<p class="muted">{NOT_YET}</p>'
        step_cards.append(f'<li class="card prose" style="display:flex;flex-direction:column;gap:10px"><p class="eyebrow">Step {n}</p>'
                          f'<h3 style="font-size:18px">{e(name)}</h3><div class="small">{content}</div>'
                          f'<a class="go small" href="{href}">{label}</a></li>')
    tests = sec.get("Tests", {"intro": [], "subs": {}})
    test_rows = []
    labels = ["Which indicators go in", "What is compared", "What result means what"]
    for name in V.FRAMEWORK_HEADINGS["Tests"]:
        lines = tests["subs"].get(name)
        if lines is None:
            test_rows.append(f'<tr><th scope="row">{e(name)}</th><td colspan="3" class="muted">{NOT_YET}</td></tr>')
            continue
        cells, extra = split_labelled(lines, labels)
        if all(cells[label] for label in labels):
            last = cells[labels[2]] + extra
            test_rows.append(f'<tr><th scope="row">{e(name)}</th>'
                             + "".join(f'<td class="small prose">{markdown_block(c)}</td>' for c in (cells[labels[0]], cells[labels[1]], last))
                             + "</tr>")
        else:  # not in the labelled form: show the text as written
            test_rows.append(f'<tr><th scope="row">{e(name)}</th><td colspan="3" class="small prose">{markdown_block(lines)}</td></tr>')
    tests_intro = markdown_block(tests["intro"])
    examples_intro = markdown_block(sec.get("Worked examples", {"intro": []})["intro"])
    cards = "".join(example_card(d, p) for p, _, _ in d.pqs)
    body = f"""{heading('Output 3', 'The Framework', 'How the evidence is organised, connected, assessed and interpreted, so that each policy question ends in a finding, a key issue and a policy implication.')}
{f'<section class="card prose small" style="gap:6px">{preamble}</section>' if preamble else ''}
<section><h2>Four steps</h2><ol class="steps grid" style="grid-template-columns:repeat(auto-fit,minmax(250px,1fr))">{''.join(step_cards)}</ol></section>
<section id="tests"><h2>Three tests</h2><div class="small muted prose">{tests_intro}</div>
<div class="box"><table><thead><tr><th scope="col">Test</th><th scope="col">Which indicators go in</th><th scope="col">What is compared</th><th scope="col">What the result means</th></tr></thead>
<tbody>{''.join(test_rows)}</tbody></table></div></section>
<section><h2 id="examples">Worked examples</h2>
<p class="small muted">One per policy question, using only priority indicators. Each also appears on its policy question view.</p>
{f'<div class="small muted prose">{examples_intro}</div>' if examples_intro else ''}
{cards or f'<p class="muted">{NOT_YET}</p>'}</section>
<section class="card" style="background:#EEF1F4;gap:6px"><h2 style="font-size:16px">Scope</h2>
<p class="small">Official evidence only, at national and state level. Missing evidence is recorded as a gap, never estimated. No forecasting or modelling. A policy implication describes what the evidence means; it does not say what the Ministry should do.</p></section>"""
    return page("Framework", "Framework", body, today)


def split_labelled(lines: list[str], labels: list[str]):
    """Group a test's lines under its '- **Label:**' bullets. Lines under no known label
    (for example a closing bullet) are returned separately, so nothing is dropped."""
    cells = {label: [] for label in labels}
    extra: list[str] = []
    current = None
    for line in lines:
        m = re.match(r"^- \*\*(.+?):\*\*\s*(.*)$", line)
        if m and m.group(1) in cells:
            current = m.group(1)
            if m.group(2):
                cells[current].append(m.group(2))
            continue
        if re.match(r"^- ", line):  # another top-level bullet ends the labelled one
            current = None
        if current:
            cells[current].append(line[2:] if line.startswith("  ") else line)
        elif line.strip():
            extra.append(line)
    return cells, extra


def pq_page(d: Data, pq: str, today: dt.date) -> str:
    short = d.pq_short(pq)
    question = next(q for p, _, q in d.pqs if p == pq)
    pills = "".join(
        f'<a aria-current="page" href="{e(p.lower())}.html">{e(p)} {e(s)}</a>' if p == pq
        else f'<a href="{e(p.lower())}.html">{e(p)} {e(s)}</a>' for p, s, _ in d.pqs)
    ex = d.examples.get(pq)
    periods: dict[str, list[str]] = {}
    if ex:
        for val in ex["values"]:
            periods.setdefault(val["indicator_id"], [])
            if val["period"] not in periods[val["indicator_id"]]:
                periods[val["indicator_id"]].append(val["period"])
    group_cards = []
    for g in d.groups:
        if g["belongs_to"] != pq:
            continue
        rows = []
        for r in d.linkages:
            if r["read_with_group"] != g["value"]:
                continue
            iid = r["indicator_id"]
            src_id = d.indicator.get(iid, {}).get("source_id", "")
            if iid in periods:
                period = (f'<span class="mono">{e(" and ".join(periods[iid]))}</span> '
                          f'<span class="small muted">(worked example)</span>')
            else:
                period = (f'<span class="mono">{e(d.source.get(src_id, {}).get("latest_period", ""))}</span> '
                          f'<span class="small muted">(latest in source)</span>')
            rows.append(f'<tr><td>{indicator_ref(d, iid)}</td><td>{period}</td><td>{source_ref(src_id)}</td></tr>')
        group_cards.append(f"""<div class="card" style="display:flex;flex-direction:column;padding:0;overflow:hidden">
<div style="padding:14px 16px;background:#EEF1F4;display:flex;flex-direction:column;gap:2px"><span class="mono" style="font-weight:600">{e(g['value'])}</span><span class="small">{e(g['description'])}</span></div>
{table(['Indicator', 'Period compared', 'Source'], rows).replace('class="box"', 'style="overflow-x:auto"', 1)}
<p class="small muted" style="padding:10px 16px">{why_together(d, g['value'])}</p></div>""")
    body = f"""{heading('Policy question view · Connect, Assess, Interpret', f'{pq} {short}', 'Start from a question: the indicators read together for it, its evidence gap status, and its worked example from finding to policy implication.')}
<nav class="pills" aria-label="Policy questions">{pills}</nav>
<section class="card" style="flex-direction:row;flex-wrap:wrap;gap:16px;justify-content:space-between;align-items:flex-start;border-top:4px solid {PQ_COLOURS.get(pq, '#0B5566')}">
<div style="display:flex;flex-direction:column;gap:6px;flex:1 1 520px"><p class="eyebrow">The question</p><h2 style="font-size:24px">{e(question)}</h2></div>
<div style="display:flex;flex-direction:column;gap:4px;flex:0 1 340px"><p class="small" style="font-weight:600">Evidence gap status</p>{status_block(d, pq, with_link=True)}</div></section>
<section><h2>Connect: indicators read together</h2>
<div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(340px,1fr))">{''.join(group_cards) or f'<p class="muted">{NOT_YET}</p>'}</div>
<p class="small muted">"Period compared" is the period of the values in the worked example below; for other indicators it is the latest period in the source. Definitions, frequency and coverage are on the <a href="indicatorset.html">Indicator set</a>.</p></section>
<section><h2>Assess and interpret</h2>{example_card(d, pq)}
<p class="small muted">Values appear only in worked examples, each with its source ID, period and official link. The same example is shown on the <a href="framework.html#examples">Framework</a> page.</p></section>"""
    return page(f"{pq} {short}", "Policy questions", body, today)


def gaps_page(d: Data, today: dt.date) -> str:
    cards = "".join(
        f'<div class="card" id="{e(p.lower())}" style="display:flex;flex-direction:column;gap:8px;border-top:4px solid {PQ_COLOURS.get(p, "#0B5566")}">'
        f'{pq_tag(p, f"{p} {s}")}{status_block(d, p)}</div>' for p, s, _ in d.pqs)
    rows = [f'<tr id="{e(g["gap_id"])}"><td class="mono">{e(g["gap_id"])}</td><td>{pq_tag(g["policy_question"])}</td>'
            f'<td>{e(cap(g["lens"]))}</td><td>{status_tag(g["status"])}</td><td class="small">{e(g["basis"])}</td>'
            f'<td>{source_ref(g["related_source_id"])}</td><td>{e(FOUND_IN_NAME.get(g["found_in"], g["found_in"]))}</td></tr>'
            for g in d.gaps]
    body = f"""{heading('Recorded at every step', 'Evidence gaps', 'Where official evidence is partial, missing or none found. A gap is a record, never an estimate: we do not fill missing evidence with our own figures.')}
<section class="grid" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr))">{cards}</section>
<section><div class="small" style="display:flex;flex-wrap:wrap;gap:8px 20px;align-items:center">
<span>{status_tag('partial')} some official evidence, but incomplete</span><span>{status_tag('missing')} no official evidence found</span><span>{status_tag('none found')} checked, and no gap was found</span></div>
<p class="small muted">Each question's status above is its most serious gap row: missing, then partial, then none found. On a tie it is the row found latest, and the others with the same status are listed under it.</p>
{table(['Gap', 'Question', 'Lens', 'Status', 'Basis', 'Related source', 'Found in'], rows)}</section>"""
    return page("Evidence gaps", "Evidence gaps", body, today)


# ---------------------------------------------------------------------------
# Building
# ---------------------------------------------------------------------------

def render(d: Data, today: dt.date) -> dict[str, str]:
    pages = {"index.html": overview(d, today), "evidencemap.html": evidence_map(d, today),
             "indicatorset.html": indicator_set(d, today), "linkagematrix.html": linkage_matrix(d, today),
             "framework.html": framework_page(d, today), "gaps.html": gaps_page(d, today)}
    for pq, _, _ in d.pqs:
        pages[f"{pq.lower()}.html"] = pq_page(d, pq, today)
    return pages


def write_output(pages: dict[str, str], out: Path) -> None:
    """Write into a new folder, then swap it in, so a failed build leaves the old output alone.
    An existing folder is replaced only if this script made it or it is empty."""
    out = out.resolve()
    if out.exists():
        if not out.is_dir() or (any(out.iterdir()) and not (out / MARKER_FILE).exists()):
            raise BuildError(f"{out} already exists and was not made by this script; "
                             "choose another --out folder or empty it first.")
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix=".build-", dir=out.parent))
    tmp.chmod(0o755)
    try:
        for name, text in pages.items():
            (tmp / name).write_text(text, encoding="utf-8")
        (tmp / MARKER_FILE).write_text("Built by site/build.py; safe to delete.\n", encoding="utf-8")
        old = None
        if out.exists():  # move the old output aside, swap the new one in, then delete the old
            old = out.with_name(f".old-{out.name}-{tmp.name}")
            out.rename(old)
        try:
            tmp.rename(out)
        except BaseException:
            if old is not None:
                old.rename(out)
            raise
        if old is not None:
            shutil.rmtree(old, ignore_errors=True)
    except BaseException:
        shutil.rmtree(tmp, ignore_errors=True)
        raise


def build(root: Path, out: Path, today: dt.date) -> list[str]:
    run_checks(root, today)
    pages = render(Data(root), today)
    write_output(pages, out)
    return sorted(pages)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=REPO, type=Path,
                    help="folder holding data/ and framework/ (default: this repository)")
    ap.add_argument("--out", default=None, type=Path, help="output folder (default: site/output under --root)")
    ap.add_argument("--today", type=dt.date.fromisoformat, default=dt.date.today(),
                    help="date treated as today, YYYY-MM-DD (default: the real date)")
    args = ap.parse_args(argv)
    out = args.out or args.root / "site" / "output"
    try:
        names = build(args.root, out, args.today)
    except BuildError as err:
        print(f"Build stopped.\n{err}", file=sys.stderr)
        return 1
    print(f"Built {len(names)} pages into {out}: {', '.join(names)}")
    print(f"Open {out / 'index.html'} in a browser. Nothing has been published.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
