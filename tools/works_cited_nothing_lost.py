#!/usr/bin/env python3
"""Prove a regenerated works-cited page lost nothing the committed page carried.

Reads the entry lines (`- *Title* (imprint) — LOCI`) of a BASELINE page (default:
`book/Z-02-works-cited.md` at git rev 737fb81, the last page before the F7 repair)
and of the CURRENT page on disk. Every baseline (title, imprint, locus) row must be

  * present on the current page: an entry with the SAME title string carrying that
    locus, whose imprint carries every year the baseline imprint carried (the rest
    of the imprint may differ — it is what the endnote says today; the year may not,
    because *Science* (2013) and *Science* (2000) at one locus are two papers), or
  * named in DROPPED below with a reason, as a deliberate removal.

Anything else is LOST and the script exits 1. Rows only on the current page are
listed as GAINED, for information. Nothing is matched fuzzily: a retitled entry
must be declared in DROPPED, which is the point.

usage:  python tools/works_cited_nothing_lost.py [--rev 737fb81] [--quiet]
"""
from __future__ import annotations

import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PAGE = os.path.join(ROOT, "book", "Z-02-works-cited.md")
ENTRY = re.compile(r"^- \*(?P<title>.+?)\* \((?P<imprint>.*)\) — (?P<loci>[IVXC][IVXC.0-9, ]*?)(?: ⚠.*| ‡)?$")
YEAR = re.compile(r"\b(1[4-9]\d\d|20[0-2]\d)\b")

# (title, baseline years, locus) -> reason. A baseline row named here may be absent from
# the new page. Every reason was checked against the chapter at 737fb81 (whitespace-
# flattened search of book/*.md for the title) and against the commit that changed it.
_GONE = ("the second edition's endnotes no longer cite it: no chapter carries the title "
         "(whitespace-flattened search of book/*.md); ")
DROPPED = {
    ("Angst", ("1927",), "VII.5"):
        "not a title. The first edition's note read 'the analysis of *Angst* in *Being and "
        "Time* (1927)', and the extractor let *Angst* take the year across the *Being and Time* "
        "run; the gap may no longer cross an italic run. The work, *Being and Time* (1927), "
        "is on the page at VII.5",
    ("Books", ("1870",), "V.10"):
        _GONE + "the Emerson note '*Books* (Society and Solitude, 1870)' was cut from V.10 in "
                "27cbca8 (2026-12-03, '2nd ed. mechanical: V.10')",
    ("Silent Spring", ("1962",), "III.5"):
        _GONE + "'Rachel Carson quotes it in *Silent Spring* (1962), p. 17' was cut from III.5 "
                "in 5fb1001 (2026-12-03, '2nd ed. mechanical: III.5')",
    ("The Outer Limits", ("1964",), "V.9"):
        _GONE + "the *Outer Limits* / 'The Bellero Shield' (10 February 1964) note was cut from "
                "V.9 in 5365386 (2026-12-03, '2nd ed. mechanical: V.9')",
    ("The Celestial and Ecclesiastical Hierarchy of Dionysius the Areopagite", ("1894",), "IV.8"):
        _GONE + "cut from IV.8 in 89b8dd2 (2026-12-03, '2nd ed. mechanical: IV.8')",
    ("The Rediscovery of the Mind", ("1992",), "IV.6"):
        _GONE + "'Searle's restatement in *The Rediscovery of the Mind* (MIT Press, 1992), ch. 9' "
                "was cut from IV.6 in 724f8a0 (2026-12-03, '2nd ed. mechanical: IV.6')",
    ("Science", ("2013",), "IV.3"):
        "the second edition's IV.3 no longer cites it: the bumblebee floral-electric-fields "
        "paper, '*Science* 340 (2013): 66–69', was cut from IV.3 in da2eeb5 (2026-12-03, '2nd "
        "ed. mechanical: IV.3'); *Science* (2000) and (2010) at IV.3 are other papers",
    ("The Reasons of Love", ("2004",), "VII.7"):
        "VII.7's endnotes no longer cite it: '*The Reasons of Love* (2004) as the foil whose "
        "conferral thesis the no-NPC rule refuses' was cut from VII.7 in dca0d6a (2026-12-03, "
        "'2nd ed. mechanical: VII.7'); the VII.6 citation stands and is on the page",
}


def rows(text: str) -> list[tuple[str, tuple, str, str]]:
    out = []
    for line in text.splitlines():
        m = ENTRY.match(line)
        if not m:
            continue
        years = tuple(sorted(set(YEAR.findall(m.group("imprint")))))
        for locus in (x.strip() for x in m.group("loci").split(",") if x.strip()):
            out.append((m.group("title"), years, locus, m.group("imprint")))
    return out


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    rev = "737fb81"
    if "--rev" in sys.argv:
        rev = sys.argv[sys.argv.index("--rev") + 1]
    quiet = "--quiet" in sys.argv
    old_text = subprocess.run(
        ["git", "show", f"{rev}:book/Z-02-works-cited.md"], cwd=ROOT,
        capture_output=True, encoding="utf-8", check=True).stdout
    new_text = open(PAGE, encoding="utf-8").read()
    old, new = rows(old_text), rows(new_text)
    n_old_lines = sum(1 for l in old_text.splitlines() if l.startswith("- *"))
    n_new_lines = sum(1 for l in new_text.splitlines() if l.startswith("- *"))
    parsed_old = sum(1 for l in old_text.splitlines() if ENTRY.match(l))
    parsed_new = sum(1 for l in new_text.splitlines() if ENTRY.match(l))
    print(f"baseline {rev}: {n_old_lines} entry lines ({parsed_old} parsed), {len(old)} (title, locus) rows")
    print(f"current page : {n_new_lines} entry lines ({parsed_new} parsed), {len(new)} (title, locus) rows")
    if parsed_old != n_old_lines or parsed_new != n_new_lines:
        print("✗ an entry line did not parse; this script cannot vouch for it")
        return 1
    kept = lost = dropped = 0
    report, used = [], set()
    for title, years, locus, imprint in sorted(old, key=lambda r: (r[0].lower(), r[2])):
        hit = [r for r in new if r[0] == title and r[2] == locus and set(years) <= set(r[1])]
        key = (title, years, locus)
        if hit:
            kept += 1
            if hit[0][3] != imprint and not quiet:
                report.append(f"  KEPT     *{title}* — {locus}  (imprint now: {hit[0][3]})")
        elif key in DROPPED:
            dropped += 1
            used.add(key)
            report.append(f"  DROPPED  *{title}* ({imprint}) — {locus}: {DROPPED[key]}")
        else:
            lost += 1
            report.append(f"  LOST     *{title}* ({imprint}) — {locus}")
    unused = [k for k in DROPPED if k not in used]
    gained = sorted({(t, l) for t, y, l, _ in new} - {(t, l) for t, y, l, _ in old})
    print(f"baseline rows: {kept} kept, {dropped} dropped with a reason, {lost} LOST")
    for r in report:
        print(r)
    for k in unused:
        print(f"  ✗ DROPPED names a row that is not dropped: {k}")
    print(f"gained on the current page: {len(gained)} (title, locus) pairs not on the baseline")
    if not quiet:
        for t, l in gained:
            print(f"  +  *{t}* — {l}")
    ok = lost == 0 and not unused
    print("✓ nothing lost" if ok else "✗ LOSS — see above")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
