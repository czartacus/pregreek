"""Does the encoded rule list reproduce the source's own examples?

    python3 -I tools/rule_fidelity.py TRANSCRIPTION.csv RULES.json REPORT.md DETAIL_OUT.csv

For every example group in the transcription, each pair of forms is tested
against the rule set. This measures the ENCODING against the source. It is
not a test of the hypothesis and it touches no lexicon.

REPORT.md holds counts only and may be committed. DETAIL_OUT.csv lists the
example pairs and must stay outside the repository.

Two ways of comparing a pair:
  whole   the two forms as printed
  stem    up to three final segments may be dropped from either form first,
          because the author often compares roots and ignores endings
"""
from __future__ import annotations

import csv
import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pregreek.examples import parse_group, read_rows  # noqa: E402
from pregreek.rewrite import RewriteSet, _oriented, distance, explain, load  # noqa: E402

MAX_DROP = 3
MIN_STEM = 2


def top_section(section: str) -> str:
    parts = section.split(".")
    return ".".join(parts[:2]) if section[0].isdigit() else section


def stem_distance(a, b, rules, index):
    """Lowest distance after dropping up to MAX_DROP final segments from each form."""
    best = None
    for da in range(MAX_DROP + 1):
        for db in range(MAX_DROP + 1):
            sa, sb = a[: len(a) - da], b[: len(b) - db]
            if len(sa) < MIN_STEM or len(sb) < MIN_STEM:
                continue
            d = distance(sa, sb, rules, index)
            if d is not None and (best is None or (d, da + db) < best[:2]):
                best = (d, da + db, sa, sb)
    return best


def main(argv: list[str]) -> int:
    if len(argv) != 4:
        print(__doc__)
        return 2
    rows = [r for r in read_rows(argv[0]) if r["kind"] == "example" and r["section"] not in ("B2", "C2")]
    full = load(argv[1])
    literal = RewriteSet(full.name + "-literal", tuple(r for r in full.rules if not r.name.startswith("x:")))
    idx_full, idx_lit = _oriented(full), _oriented(literal)

    stats: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    detail = []
    for row in rows:
        sec = top_section(row["section"])
        s = stats[sec]
        s["groups"] += 1
        forms = parse_group(row["text"])
        if any(not f.segments for f in forms):
            s["groups_with_unreadable_form"] += 1
        good = []
        for f in forms:
            if f.segments and f.segments not in [g.segments for g in good]:
                good.append(f)
        if len(good) < 2:
            s["groups_without_a_pair"] += 1
            continue
        for fa, fb in combinations(good, 2):
            a, b = fa.segments, fb.segments
            s["pairs"] += 1
            d_lit = distance(a, b, literal, idx_lit)
            d_full = distance(a, b, full, idx_full)
            st_lit = stem_distance(a, b, literal, idx_lit)
            st_full = stem_distance(a, b, full, idx_full)
            for k in (1, 2, 3):
                s[f"whole_lit_{k}"] += d_lit is not None and d_lit <= k
                s[f"stem_lit_{k}"] += st_lit is not None and st_lit[0] <= k
            s["whole_full_3"] += d_full is not None and d_full <= 3
            s["stem_full_3"] += st_full is not None and st_full[0] <= 3
            own = False
            used: list[str] = []
            if st_full is not None and st_full[0] <= 3:
                used = explain(st_full[2], st_full[3], full) or []
                own = any((n[2:] if n.startswith("x:") else n).startswith(sec) for n in used)
                s["stem_full_3_uses_own_section"] += own
            else:
                s["unexplained"] += 1
            detail.append({
                "section": row["section"], "page": row["page"], "a": fa.spelling, "b": fb.spelling,
                "whole_literal": "" if d_lit is None else d_lit,
                "whole_full": "" if d_full is None else d_full,
                "stem_literal": "" if st_lit is None else st_lit[0],
                "stem_full": "" if st_full is None else st_full[0],
                "dropped": "" if st_full is None else st_full[1],
                "rules_used": "; ".join(used), "uses_own_section": int(own),
            })

    def pct(n, d):
        return f"{100 * n / d:.0f}%" if d else "n/a"

    lines = ["# Rule-encoding fidelity report", "",
             f"Rule set: `{full.name}` with {len(literal.rules)} literal and {len(full.rules) - len(literal.rules)} extended rules.",
             "",
             "Each example group in the source was parsed into forms, and every pair of forms in a group was tested.",
             "'Whole' compares the forms as printed. 'Stem' first allows up to three final segments to be dropped from either form.",
             "Percentages are of the pairs in that section. Counts only; no example words appear here.", "",
             "| Section | Groups | Pairs | Whole, literal, ≤1 | ≤2 | ≤3 | Stem, literal, ≤1 | ≤2 | ≤3 | Stem, with extended, ≤3 | Of those, using a rule of the same section | Unexplained |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    order = sorted(stats, key=lambda s: (0 if s.startswith("B") else 1, [int(x) if x.isdigit() else 0 for x in s.replace("B", "").split(".")]))
    tot: dict[str, int] = defaultdict(int)
    for sec in order + ["ALL"]:
        s = tot if sec == "ALL" else stats[sec]
        if sec != "ALL":
            for k, v in s.items():
                tot[k] += v
        p = s["pairs"]
        lines.append(
            f"| {sec} | {s['groups']} | {p} | {pct(s['whole_lit_1'], p)} | {pct(s['whole_lit_2'], p)} | {pct(s['whole_lit_3'], p)} "
            f"| {pct(s['stem_lit_1'], p)} | {pct(s['stem_lit_2'], p)} | {pct(s['stem_lit_3'], p)} | {pct(s['stem_full_3'], p)} "
            f"| {pct(s['stem_full_3_uses_own_section'], s['stem_full_3'])} | {s['unexplained']} |")
    lines += ["", f"Groups with a form that could not be converted to segments: {tot['groups_with_unreadable_form']}.",
              f"Groups that gave no pair (a single form): {tot['groups_without_a_pair']}.", ""]
    Path(argv[2]).parent.mkdir(parents=True, exist_ok=True)
    Path(argv[2]).write_text("\n".join(lines) + "\n", encoding="utf-8")
    with open(argv[3], "w", newline="", encoding="utf-8") as fh:
        cols = ["section", "page", "a", "b", "whole_literal", "whole_full", "stem_literal", "stem_full", "dropped",
                "rules_used", "uses_own_section"]
        w = csv.DictWriter(fh, cols, lineterminator="\n")
        w.writeheader()
        w.writerows(detail)
    print(f"pairs: {tot['pairs']}; stem, with extended, within 3: {tot['stem_full_3']}; unexplained: {tot['unexplained']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
