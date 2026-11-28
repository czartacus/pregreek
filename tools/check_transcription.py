"""Validate a transcription file and summarise it.

    python3 -I tools/check_transcription.py FILE.csv

Exits 1 if the file breaks the format. Conversion problems are reported but
do not fail the check: they are information for the coordinator.
"""
from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pregreek.examples import parse_group, read_rows, validate_rows  # noqa: E402


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("usage: python3 -I tools/check_transcription.py FILE.csv")
        return 2
    errors = validate_rows(argv[0])
    if errors:
        print("\n".join(errors[:40]))
        print(f"{len(errors)} format errors")
        return 1
    rows = read_rows(argv[0])
    per_section = Counter((r["section"], r["kind"]) for r in rows)
    n_forms = n_bad = n_single = 0
    for r in rows:
        if r["kind"] != "example":
            continue
        forms = parse_group(r["text"])
        n_forms += len(forms)
        n_bad += sum(1 for f in forms if not f.segments)
        n_single += len(forms) < 2
    print(f"{argv[0]}: ok, {len(rows)} rows")
    for (section, kind), n in sorted(per_section.items()):
        print(f"  {section:5} {kind:8} {n}")
    print(f"  forms parsed: {n_forms}; not convertible: {n_bad}; example rows with fewer than two forms: {n_single}")
    print(f"  rows marked doubtful: {sum(r['doubt'] == '1' for r in rows)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
