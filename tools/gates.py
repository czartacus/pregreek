"""Report which project gates are open. Prints Markdown.

    python -m tools.gates            # report only, always exits 0
    python -m tools.gates --strict   # exit 1 if any gate is blocked
"""
from __future__ import annotations

import sys
from pathlib import Path

from tools.sources_schema import read_rows

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ROOT / "data" / "sources.csv"

# Phase 0 passes when each of these roles has at least one open source.
REQUIRED_ROLES = ["substrate_set", "full_lexicon", "inherited_control", "rule_list"]


def phase0() -> list[tuple[str, str, str]]:
    rows = read_rows(SOURCES)
    out = []
    for role in REQUIRED_ROLES:
        mine = [r for r in rows if r["role"] == role]
        open_ids = [r["id"] for r in mine if r["status"] == "open"]
        if open_ids:
            out.append((role, "ready", ", ".join(open_ids)))
        elif mine:
            detail = "; ".join(f"{r['id']} ({r['status']})" for r in mine)
            out.append((role, "blocked", detail))
        else:
            out.append((role, "blocked", "no source recorded"))
    return out


def main(argv: list[str]) -> int:
    results = phase0()
    print("## Phase 0: access and rights")
    print()
    print("| Role | State | Sources |")
    print("|---|---|---|")
    for role, state, detail in results:
        print(f"| {role} | {state} | {detail} |")
    blocked = [r for r in results if r[1] != "ready"]
    print()
    print(f"{len(results) - len(blocked)} of {len(results)} roles ready.")
    if "--strict" in argv and blocked:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
