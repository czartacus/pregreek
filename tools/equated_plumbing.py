"""Feasibility counts for the equated-pairs analysis on the real tables, WITHOUT the rule list.

    python3 -I tools/run_isolated.py tools.equated_plumbing FORMS.csv XREFS.csv LABELS.csv OUT.md

It classifies LSJ's "equals" links by plain nearness in form only (an EMPTY rule set is
used, so no pair is ever tested against the rule list) and counts units per group.
The reserved statistic, how many near pairs the rule list explains, is not computed.
Counts only: no word is written out.
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

from pregreek.equated import equated_test
from pregreek.model import Entry
from pregreek.rewrite import Relation, RewriteSet
from pregreek.stem import GREEK_ENDINGS

GROUPS = {
    "pregreek": lambda r: r["pregreek"] == "1",
    "inherited": lambda r: (r["pie"] == "1" or r["inherited"] == "1") and r["pregreek"] == "0" and r["internal"] == "0",
    "unknown": lambda r: (r["unknown"] == "1" or r["uncertain"] == "1") and r["pregreek"] == "0",
}


def read(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main(forms_csv, xrefs_csv, labels_csv, out_md):
    labels = {r["entry_id"]: r for r in read(labels_csv)}
    index, entries = {}, []
    for r in read(forms_csv):
        if r["orth_index"] != "0" or r["status"] != "ok" or r["capital"] == "1" or r["entry_id"] in index:
            continue
        lab = labels.get(r["entry_id"])
        flags = frozenset(g for g, test in GROUPS.items() if lab is not None and test(lab))
        index[r["entry_id"]] = len(entries)
        entries.append(Entry(id=r["entry_id"], segments=tuple(r["segments"].split()), meaning=0, stratum="", flags=flags))
    links = [(index[r["entry_id"]], index[r["target_ids"]]) for r in read(xrefs_csv)
             if r["kind"] == "eq" and r["n_targets"] == "1" and r["entry_id"] in index and r["target_ids"] in index]
    blind = Relation(RewriteSet("none"), k=1, endings=GREEK_ENDINGS)      # no rules: nothing can be "rule"
    lines = ["# Equated pairs on the real tables: feasibility counts (no rule list involved)", "",
             f"Words (lower-case headwords with a convertible first spelling): {len(entries):,}. "
             f"\"Equals\" links between two such words: {len(links):,}.", ""]
    res = equated_test(entries, links, blind, "pregreek", "inherited")
    k = res.kinds
    assert k["rule"] == 0
    lines += [f"Links by nearness of the two stems: identical stems {k['same']:,}; near in form (one or two plain edits, "
              f"stems of three sounds or more) {k['other']:,}; far (plain synonyms, or stems too short) {k['far']:,}.", "",
              "| Comparison | Units, first group | of which with a near variant | Units, second group | of which with a near variant | Units with both labels (set aside) |",
              "|---|---|---|---|---|---|"]
    for a, b in (("pregreek", "inherited"), ("unknown", "inherited")):
        r = equated_test(entries, links, blind, a, b)
        lines.append(f"| {a} against {b} | {r.units_flag:,} | {r.near_flag:,} ({100 * r.near_flag / max(1, r.units_flag):.0f}%) | "
                     f"{r.units_control:,} | {r.near_control:,} ({100 * r.near_control / max(1, r.units_control):.0f}%) | {r.mixed:,} |")
    lines += ["", "A unit is a labelled word together with everything LSJ equates with it that is near in form. "
              "The analysis proper will ask how many of the units with a near variant contain a difference the rule list describes. "
              "That number is not computed here."]
    Path(out_md).write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:5])
