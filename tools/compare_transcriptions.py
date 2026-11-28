"""Compare two independent transcriptions of the rule source.

    python3 -I tools/compare_transcriptions.py A.csv B.csv DIFFS_OUT.csv [AGREED_OUT.csv]

Rows are aligned section by section. Two rows agree when they are the same
kind and their Greek is the same after accents and smooth breathings are
ignored (the statistics never see accents). The summary is printed; the
differing rows go to DIFFS_OUT for adjudication against the page images.
If AGREED_OUT is given, rows on which both agree are written there in the
transcription format, using A's text.

The outputs contain transcribed material and must stay outside the repository.
"""
from __future__ import annotations

import csv
import difflib
import re
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pregreek.examples import COLUMNS, read_rows, validate_rows  # noqa: E402

_DROP = {"́", "̀", "͂", "̓", "̓", "̆"}   # accents, smooth breathing, breve


def key(row: dict[str, str]) -> str:
    text = unicodedata.normalize("NFD", row["text"].lower())
    text = "".join(ch for ch in text if ch not in _DROP)
    text = text.replace("ς", "σ")
    text = re.sub(r"\s+", "", text)
    return row["kind"] + ":" + unicodedata.normalize("NFC", text)


def section_order(name: str) -> tuple:
    m = re.match(r"^([A-Z]?)(\d+)(?:\.(\d+))?$", name)
    if not m:
        return (9, 0, 0)
    letter, a, b = m.group(1), int(m.group(2)), int(m.group(3) or 0)
    return ({"B": 0, "": 1, "C": 2}.get(letter, 3), a, b)


def main(argv: list[str]) -> int:
    if len(argv) not in (3, 4):
        print(__doc__)
        return 2
    for path in argv[:2]:
        errors = validate_rows(path)
        if errors:
            print(f"{path}: {len(errors)} format errors, first: {errors[0]}")
            return 1
    a_rows, b_rows = read_rows(argv[0]), read_rows(argv[1])
    by_a: dict[str, list[dict[str, str]]] = defaultdict(list)
    by_b: dict[str, list[dict[str, str]]] = defaultdict(list)
    for r in a_rows:
        by_a[r["section"]].append(r)
    for r in b_rows:
        by_b[r["section"]].append(r)

    diffs: list[dict[str, str]] = []
    agreed: list[dict[str, str]] = []
    print(f"{'section':8} {'A':>5} {'B':>5} {'agree':>6} {'differ':>7} {'onlyA':>6} {'onlyB':>6}")
    totals = [0, 0, 0, 0, 0, 0]
    for section in sorted(set(by_a) | set(by_b), key=section_order):
        ra, rb = by_a.get(section, []), by_b.get(section, [])
        ka, kb = [key(r) for r in ra], [key(r) for r in rb]
        matcher = difflib.SequenceMatcher(a=ka, b=kb, autojunk=False)
        n_agree = n_differ = n_only_a = n_only_b = 0
        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            if tag == "equal":
                n_agree += i2 - i1
                agreed.extend(ra[i1:i2])
                continue
            block_a, block_b = ra[i1:i2], rb[j1:j2]
            paired = min(len(block_a), len(block_b)) if tag == "replace" else 0
            for n in range(paired):
                n_differ += 1
                diffs.append({"section": section, "page_a": block_a[n]["page"], "page_b": block_b[n]["page"],
                              "kind": "differ", "text_a": block_a[n]["text"], "text_b": block_b[n]["text"]})
            for r in block_a[paired:]:
                n_only_a += 1
                diffs.append({"section": section, "page_a": r["page"], "page_b": "", "kind": "only_a",
                              "text_a": r["text"], "text_b": ""})
            for r in block_b[paired:]:
                n_only_b += 1
                diffs.append({"section": section, "page_a": "", "page_b": r["page"], "kind": "only_b",
                              "text_a": "", "text_b": r["text"]})
        row = [len(ra), len(rb), n_agree, n_differ, n_only_a, n_only_b]
        totals = [t + v for t, v in zip(totals, row)]
        print(f"{section:8} {row[0]:5} {row[1]:5} {row[2]:6} {row[3]:7} {row[4]:6} {row[5]:6}")
    print(f"{'TOTAL':8} {totals[0]:5} {totals[1]:5} {totals[2]:6} {totals[3]:7} {totals[4]:6} {totals[5]:6}")
    share = totals[2] / max(1, max(totals[0], totals[1]))
    print(f"agreement: {100 * share:.1f}% of the longer transcription")

    with open(argv[2], "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, ["section", "page_a", "page_b", "kind", "text_a", "text_b"], lineterminator="\n")
        w.writeheader()
        w.writerows(diffs)
    if len(argv) == 4:
        counter: dict[str, int] = defaultdict(int)
        with open(argv[3], "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, COLUMNS, lineterminator="\n")
            w.writeheader()
            for r in sorted(agreed, key=lambda r: section_order(r["section"])):
                counter[r["section"]] += 1
                w.writerow({**r, "item": counter[r["section"]]})
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
