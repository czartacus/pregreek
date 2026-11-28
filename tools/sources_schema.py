"""Schema and validator for source tables.

Used for data/sources.csv and for scout outputs in scout/*.csv.

Run as a script to validate one or more files:

    python -m tools.sources_schema scout/T-001.csv
"""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

COLUMNS = [
    "id",
    "name",
    "role",
    "url",
    "format",
    "licence",
    "licence_evidence_url",
    "version",
    "retrieved",
    "status",
    "notes",
]

# What the source is for in this project.
ROLES = {
    "substrate_set",      # words alleged to be pre-Greek loans
    "full_lexicon",       # whole Ancient Greek lexicon with glosses
    "inherited_control",  # securely inherited Greek words
    "rule_list",          # published alternations and markers
    "other",
}

# open       = licence found, permits reuse, evidence URL recorded
# restricted = located, but licence forbids or limits reuse
# unknown    = not located, or licence not established
STATUSES = {"open", "restricted", "unknown"}

_ID = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_URL = re.compile(r"^https?://\S+$")


def read_rows(path: str | Path) -> list[dict[str, str]]:
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def validate(path: str | Path) -> list[str]:
    """Return a list of human-readable errors. Empty list means valid."""
    path = Path(path)
    errors: list[str] = []
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames != COLUMNS:
            return [f"{path}: header must be exactly: {','.join(COLUMNS)}"]
        seen: set[str] = set()
        for line, row in enumerate(reader, start=2):
            where = f"{path}:{line}"
            if None in row or any(v is None for v in row.values()):
                errors.append(f"{where}: wrong number of fields")
                continue
            row = {k: v.strip() for k, v in row.items()}

            if not _ID.match(row["id"]):
                errors.append(f"{where}: id must be lowercase letters, digits, _ or -")
            elif row["id"] in seen:
                errors.append(f"{where}: duplicate id {row['id']!r}")
            seen.add(row["id"])

            if not row["name"]:
                errors.append(f"{where}: name is empty")
            if row["role"] not in ROLES:
                errors.append(f"{where}: role {row['role']!r} not in {sorted(ROLES)}")
            if not _URL.match(row["url"]):
                errors.append(f"{where}: url must be an http(s) URL")
            if not _DATE.match(row["retrieved"]):
                errors.append(f"{where}: retrieved must be YYYY-MM-DD")
            if row["status"] not in STATUSES:
                errors.append(f"{where}: status {row['status']!r} not in {sorted(STATUSES)}")

            if row["status"] == "open":
                if not row["licence"]:
                    errors.append(f"{where}: open source needs a licence")
                if not _URL.match(row["licence_evidence_url"]):
                    errors.append(f"{where}: open source needs licence_evidence_url")
                if not row["format"]:
                    errors.append(f"{where}: open source needs a format")
            elif row["status"] in {"restricted", "unknown"}:
                if not row["notes"]:
                    errors.append(f"{where}: {row['status']} source needs notes saying why")
    return errors


def main(argv: list[str]) -> int:
    if not argv:
        print("usage: python -m tools.sources_schema FILE.csv [FILE.csv ...]")
        return 2
    failed = False
    for name in argv:
        errors = validate(name)
        if errors:
            failed = True
            print("\n".join(errors))
        else:
            print(f"{name}: ok ({len(read_rows(name))} rows)")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
