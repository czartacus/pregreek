"""Compare two ingest outputs cell by cell.

    python3 tools/compare_tables.py DIR_A DIR_B [--examples 5]

Exits 0 when both tables in both directories are identical, 1 otherwise.
Prints, per table: row counts, number of differing rows, and for each column
the number of differing cells with a few examples.
"""
from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

TABLES = ("entries.csv", "forms.csv")


def read(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        rows = list(reader)
        return list(reader.fieldnames or []), rows


def compare(a_dir: Path, b_dir: Path, n_examples: int) -> bool:
    same = True
    for table in TABLES:
        cols_a, rows_a = read(a_dir / table)
        cols_b, rows_b = read(b_dir / table)
        print(f"== {table}: {len(rows_a)} rows vs {len(rows_b)} rows")
        if cols_a != cols_b:
            same = False
            print(f"   columns differ: {cols_a} vs {cols_b}")
            continue
        key = cols_a[0]
        if [r[key] for r in rows_a] != [r[key] for r in rows_b]:
            same = False
            ids_a, ids_b = [r[key] for r in rows_a], [r[key] for r in rows_b]
            only_a = sorted(set(ids_a) - set(ids_b))[:n_examples]
            only_b = sorted(set(ids_b) - set(ids_a))[:n_examples]
            print(f"   row ids or their order differ; only in A: {only_a}; only in B: {only_b}")
        index_b = {r[key]: r for r in rows_b}
        per_column: Counter[str] = Counter()
        examples: dict[str, list[tuple[str, str, str]]] = defaultdict(list)
        differing_rows = 0
        for row in rows_a:
            other = index_b.get(row[key])
            if other is None:
                continue
            row_differs = False
            for col in cols_a:
                if row[col] != other[col]:
                    row_differs = True
                    per_column[col] += 1
                    if len(examples[col]) < n_examples:
                        examples[col].append((row[key], row[col], other[col]))
            differing_rows += row_differs
        if differing_rows:
            same = False
        print(f"   differing rows: {differing_rows}")
        for col, count in per_column.most_common():
            print(f"   {col}: {count} cells differ")
            for rid, va, vb in examples[col]:
                print(f"      {rid}: A={va!r} B={vb!r}")
        if (a_dir / table).read_bytes() != (b_dir / table).read_bytes() and not differing_rows and cols_a == cols_b:
            same = False
            print("   same cells but different bytes (quoting or line endings)")
    return same


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("dir_a")
    ap.add_argument("dir_b")
    ap.add_argument("--examples", type=int, default=5)
    args = ap.parse_args(argv)
    same = compare(Path(args.dir_a), Path(args.dir_b), args.examples)
    print("IDENTICAL" if same else "DIFFERENT")
    return 0 if same else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
