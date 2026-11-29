"""Sizes and overlaps of the etymology labels joined to LSJ (coordinator's tool).

    python3 -I tools/run_isolated.py tools.label_report LABELS.csv ENTRIES.csv FORMS.csv OUT.md

Counts only: no word from either source is written out.
"""
from __future__ import annotations

import csv
import sys
from collections import Counter
from pathlib import Path


def read(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


GROUPS = {
    "labelled Pre-Greek": lambda r: r["pregreek"] == "1",
    "Pre-Greek and nothing else": lambda r: r["pregreek"] == "1" and r["pie"] == "0" and r["inherited"] == "0" and not r["loan_langs"],
    "inherited (from Proto-Indo-European or Proto-Hellenic)": lambda r: r["inherited"] == "1",
    "inherited or derived from Proto-Indo-European": lambda r: r["pie"] == "1" or r["inherited"] == "1",
    "the same, not also Pre-Greek, not formed inside Greek": lambda r: (r["pie"] == "1" or r["inherited"] == "1") and r["pregreek"] == "0" and r["internal"] == "0",
    "loan from a named language": lambda r: bool(r["loan_langs"]),
    "unknown or uncertain etymology": lambda r: r["unknown"] == "1" or r["uncertain"] == "1",
    "unspecified substrate": lambda r: r["substrate_other"] == "1",
    "formed inside Greek (compound or affix)": lambda r: r["internal"] == "1",
    "any label at all": lambda r: True,
}


def main(labels_csv, entries_csv, forms_csv, out_md):
    entries = {r["entry_id"]: r for r in read(entries_csv)}
    capital = {}
    for r in read(forms_csv):
        if r["orth_index"] == "0":
            capital[r["entry_id"]] = r["capital"] == "1"
    labels = read(labels_csv)
    lines = ["# Etymology labels joined to LSJ: sizes and overlaps", "",
             f"LSJ entries: {len(entries):,}. Entries that at least one Wiktionary lemma record matches: {len(labels):,} "
             f"({100 * len(labels) / len(entries):.1f}%).", "",
             "| Group | Entries | Matched by one record only | Not a proper name | With an English gloss of its own | Noun / adjective / verb |",
             "|---|---|---|---|---|---|"]
    for name, test in GROUPS.items():
        rows = [r for r in labels if test(r)]
        n = len(rows)
        unique = sum(r["n_lsj_same_key"] == "1" and r["n_wikt"] == "1" for r in rows)
        common = sum(not capital.get(r["entry_id"], False) for r in rows)
        gloss = sum(bool(entries[r["entry_id"]]["glosses"]) for r in rows)
        pos = Counter(entries[r["entry_id"]]["pos"] for r in rows)
        lines.append(f"| {name} | {n:,} | {unique:,} | {common:,} | {gloss:,} | {pos['noun']:,} / {pos['adj']:,} / {pos['verb']:,} |")
    pg = [r for r in labels if r["pregreek"] == "1"]
    lines += ["", "## Overlaps of the Pre-Greek label", "",
              f"- also inherited or derived from Proto-Indo-European: {sum(r['pie'] == '1' or r['inherited'] == '1' for r in pg):,}",
              f"- also marked unknown or uncertain: {sum(r['unknown'] == '1' or r['uncertain'] == '1' for r in pg):,}",
              f"- also formed inside Greek (a derivative of a Pre-Greek word): {sum(r['internal'] == '1' for r in pg):,}",
              f"- also a loan from a named language: {sum(bool(r['loan_langs']) for r in pg):,}", ""]
    Path(out_md).write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:5])
