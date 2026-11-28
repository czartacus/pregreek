"""Red-team reproduction script for task T-016 (report R-002).

Run from the repository root:   python3 redteam/r002_repro.py

One function per finding (F1, F2, ...) and per failed attack (U1, ...). main() prints one line per function.
Standard library only; nothing outside redteam/ is written. Randomness is seeded.
Rejection rate = share of lexicons with p <= 0.05, with a Wilson 95% interval.
F-lines about rules and the parser need the reconciled transcription, which lives outside the repository:
/home/claude/beekes/final/transcription.csv (they print SKIPPED if it is missing).
No example words are printed; only counts.
"""
from __future__ import annotations

import os
import random
import re
import sys
import time
from dataclasses import replace
from itertools import combinations

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)

from pregreek.examples import parse_group, read_rows
from pregreek.model import Entry
from pregreek.rewrite import (Relation, RewriteSet, _oriented, distance, load, relation_distance)
from pregreek.stats import flag_contrast_test
from pregreek.synth import DEFAULT_TRUE_RULES as R
from pregreek.synth import SynthConfig, _make_variant, generate

TRANSCRIPTION = "/home/claude/beekes/final/transcription.csv"
RULES = os.path.join(ROOT, "rules", "beekes2007.json")


# ------------------------------------------------------------------ helpers

def wilson(x, n, z=1.96):
    p = x / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5)
    return round((c - h) / d, 2), round((c + h) / d, 2)


def fmt(x, n):
    lo, hi = wilson(x, n)
    return f"{x / n:.2f} [{lo:.2f},{hi:.2f}] ({x}/{n})"


def base_lex(seed, n_inh=1200, n_sub=300):
    return generate(SynthConfig(seed=seed, n_inherited=n_inh, n_substrate=n_sub, n_clusters=40,
                                cluster_size=4, family_rate=0.1))


def group_of(e):
    return "substrate" if "substrate" in e.flags else "inherited"


def add_variants(lex, rng, p_inh, p_sub, m=1):
    """Each base word, with the group's probability, gets m variants (one allowed edit each)
    whose meaning lies in the base's cluster. The variant takes its base's group."""
    ents = list(lex.entries)
    taken = {e.segments for e in ents}
    for e in list(lex.entries):
        if "derived" in e.flags:
            continue
        g = group_of(e)
        if rng.random() < (p_sub if g == "substrate" else p_inh):
            for _ in range(m):
                f = _make_variant(rng, e.segments, R, 1, taken)
                if f is None:
                    continue
                taken.add(f)
                ents.append(Entry(f"v{len(ents):06d}", f, (e.meaning // 4) * 4 + rng.randrange(4),
                                  e.stratum, frozenset({g})))
    return ents


def rejections(n, build, n_shuffles=49):
    x = 0
    for s in range(n):
        lex, ents = build(s)
        p = flag_contrast_test(ents, R, 1, lex.sim, "substrate", n_shuffles, random.Random(s)).p_value
        x += p <= 0.05
    return x, n


# ------------------------------------------------------------------ target 1

def F1_clustered_variants():
    """Equal rate per base word in both groups, but variants come in clusters of m per base word."""
    out = []
    for label, n, m, p, ni, ns in (("m=1 control, 50/50, p=.05", 100, 1, .05, 750, 750),
                                    ("m=4, 50/50, p=.02", 200, 4, .02, 750, 750),
                                    ("m=8, 50/50, p=.01", 100, 8, .01, 750, 750),
                                    ("m=4, 20/80 (flagged 300 of 1500), p=.02", 100, 4, .02, 1200, 300)):
        def build(s, m=m, p=p, ni=ni, ns=ns):
            lex = base_lex(s, ni, ns)
            return lex, add_variants(lex, random.Random(900 + s), p, p, m)
        x, nn = rejections(n, build)
        out.append(f"{label}: {fmt(x, nn)}")
    return "; ".join(out)


def F2_random_flag_majority():
    """No substrate at all; one variant rate everywhere; the flag is attached to words at random with
    probability f, independently of variants. A variant pair counts only if both members carry the flag."""
    out = []
    for f in (0.8, 0.5):
        def build(s, f=f):
            lex = base_lex(s, 1500, 1)
            ents = add_variants(lex, random.Random(900 + s), .05, .05, 1)
            rr = random.Random(77 + s)
            ents = [replace(e, flags=frozenset({"substrate"}) if rr.random() < f else frozenset({"other"}))
                    for e in ents]
            return lex, ents
        x, nn = rejections(100, build)
        out.append(f"flag on {int(f * 100)}% of words: {fmt(x, nn)}")
    return "; ".join(out)


def F3_power_loss():
    """Where the test has little power (true flagged rate = 2x unflagged rate, Bernoulli variants)."""
    out = []
    for label, ni, ns, pi, ps in (("300 flagged, .10 vs .05", 1200, 300, .05, .10),
                                   ("300 flagged, .04 vs .02", 1200, 300, .02, .04),
                                   ("30 flagged, .30 vs .05", 1470, 30, .05, .30)):
        def build(s, ni=ni, ns=ns, pi=pi, ps=ps):
            lex = base_lex(s, ni, ns)
            return lex, add_variants(lex, random.Random(900 + s), pi, ps, 1)
        x, nn = rejections(100, build)
        out.append(f"{label}: {fmt(x, nn)}")
    return "; ".join(out)


def U1_attacks_that_held():
    """Unequal sizes (flagged 2%), few shuffles, flagged at half the rate with clusters, graded similarity."""
    out = []

    def mk(pi, ps, m, ni, ns):
        def build(s):
            lex = base_lex(s, ni, ns)
            return lex, add_variants(lex, random.Random(900 + s), pi, ps, m)
        return build
    x, n = rejections(100, mk(.05, .05, 1, 1470, 30))
    out.append(f"flagged 2%, equal Bernoulli: {fmt(x, n)}")
    x, n = rejections(100, mk(.02, .005, 4, 1200, 300))
    out.append(f"clusters m=4, flagged at 1/4 of the rate: {fmt(x, n)}")
    x = 0
    for s in range(100):
        lex, ents = mk(.05, .05, 1, 1200, 300)(s)
        x += flag_contrast_test(ents, R, 1, lambda a, b: abs(a - b) <= 2, "substrate", 5,
                                random.Random(s)).p_value <= 0.05
    out.append(f"graded similarity |dm|<=2 and 5 shuffles: {fmt(x, 100)}")
    return "; ".join(out)


# ------------------------------------------------------------------ target 2 and 3 (rules, parser)

def _rows():
    if not os.path.exists(TRANSCRIPTION):
        return None
    return [r for r in read_rows(TRANSCRIPTION) if r["kind"] == "example" and r["section"] not in ("B2", "C2")]


def _pairs(rows):
    out = []
    for row in rows:
        good = []
        for f in parse_group(row["text"]):
            if f.segments and f.segments not in [g.segments for g in good]:
                good.append(f)
        for a, b in combinations(good, 2):
            out.append((row["section"], a.segments, b.segments))
    return out


def _stem_min(a, b, rules, ix, drop=3):
    best = None
    for da in range(drop + 1):
        for db in range(drop + 1):
            sa, sb = a[:len(a) - da], b[:len(b) - db]
            if len(sa) < 2 or len(sb) < 2:
                continue
            d = distance(sa, sb, rules, ix)
            if d is not None and (best is None or d < best):
                best = d
    return best


def _sets():
    full = load(RULES)
    lit = RewriteSet("lit", tuple(r for r in full.rules if not r.name.startswith("x:")))
    return full, lit, _oriented(full), _oriented(lit)


def F4_fidelity_counts_identical_stems():
    rows = _rows()
    if rows is None:
        return "SKIPPED (no transcription)"
    full, lit, ifull, ilit = _sets()
    pairs = _pairs(rows)
    out = [f"{len(pairs)} pairs"]
    for name, rs, ix in (("literal", lit, ilit), ("literal+extended", full, ifull)):
        for k in (1, 3):
            tool = rel = zero = 0
            for _, a, b in pairs:
                d = _stem_min(a, b, rs, ix)
                tool += d is not None and d <= k
                zero += d == 0
                rel += d is not None and 1 <= d <= k
            out.append(f"{name} k<={k}: signed-off measure {100 * tool / len(pairs):.1f}%, "
                       f"Relation definition (d>=1) {100 * rel / len(pairs):.1f}% (identical-stem pairs: {zero})")
    return "; ".join(out)


def F5_drop_removes_end_alternations():
    rows = _rows()
    if rows is None:
        return "SKIPPED (no transcription)"
    full, lit, ifull, ilit = _sets()
    pairs = _pairs(rows)
    whole = killed = 0
    for _, a, b in pairs:
        d0 = distance(a, b, lit, ilit)
        if d0 is not None and 1 <= d0 <= 3:
            whole += 1
            if relation_distance(a, b, Relation(lit, 3, 3), ilit) == 0:
                killed += 1
    toy = (relation_distance(("k", "a", "l", "o", "s"), ("k", "a", "r", "o", "s"), Relation(lit, 1, 0), ilit),
           relation_distance(("k", "a", "l", "o", "s"), ("k", "a", "r", "o", "s"), Relation(lit, 1, 3), ilit))
    return (f"of {whole} source pairs related by literal rules within 3 steps on whole forms, {killed} get distance 0 "
            f"(not related) under Relation(k=3, drop=3); toy l/r pair: drop=0 -> {toy[0]}, drop=3 -> {toy[1]}")


def F6_labial_F_missing():
    rows = _rows()
    if rows is None:
        return "SKIPPED (no transcription)"
    full, lit, ifull, ilit = _sets()
    sec = [(a, b) for s, a, b in _pairs(rows) if s.startswith("5.4")]
    un = sum(1 for a, b in sec if (_stem_min(a, b, full, ifull) is None or _stem_min(a, b, full, ifull) > 3))
    toy = (distance(("t", "a", "p", "o", "s"), ("t", "a", "w", "o", "s"), full),
           distance(("t", "a", "b", "o", "s"), ("t", "a", "u", "o", "s"), full))
    names = [r.name for r in full.rules if r.section == "5.4"]
    return (f"5.4 pairs {len(sec)}, unexplained with ALL rules, stems, <=3 steps: {un}; rules 5.4 with zero side: "
            f"{[n for n in names if n.endswith('/0')]}; spelled-upsilon is the vowel u in to_segments; "
            f"toy p/w d={toy[0]} but b/u d={toy[1]}")


def F7_rough_breathing_blocks_initial_rules():
    rows = _rows()
    if rows is None:
        return "SKIPPED (no transcription)"
    full, lit, ifull, ilit = _sets()
    toy = (distance(("e", "k", "a"), ("a", "k", "a"), full), distance(("h", "e", "k", "a"), ("a", "k", "a"), full),
           distance(("a", "k", "a"), ("k", "a"), full), distance(("h", "a", "k", "a"), ("k", "a"), full))
    pairs = _pairs(rows)
    hp = [(s, a, b) for s, a, b in pairs if (a[0] == "h") != (b[0] == "h")]
    un = sum(1 for s, a, b in hp if (lambda d: d is None or d > 3)(_stem_min(a, b, full, ifull)))
    s59 = [(a, b) for s, a, b in pairs if s.startswith("5.9")]
    l59 = sum(1 for a, b in s59 if (lambda d: d is not None and 1 <= d <= 3)(_stem_min(a, b, lit, ilit)))
    return (f"toy: e/a initial d={toy[0]}, with h before e d={toy[1]}; +a initial d={toy[2]}, with h d={toy[3]}; "
            f"source pairs where exactly one form starts with h: {len(hp)}, unexplained even with all rules: {un}; "
            f"5.9 pairs {len(s59)}, reproduced by literal rules: {l59}")


def F8_section_6_1_1i_uses_long_a_only():
    rows = _rows()
    if rows is None:
        return "SKIPPED (no transcription)"
    full, lit, ifull, ilit = _sets()
    sec = [(a, b) for s, a, b in _pairs(rows) if s == "6.1.1i" or s == "6.1" and False]
    # the transcription numbers 6.1 items continuously; take the three groups of sub-heading 1i by item number
    rr = [r for r in read_rows(TRANSCRIPTION) if r["kind"] == "example" and r["section"] == "6.1"]
    items = {int(r["item"]) for r in rr}
    grp = [r for r in rr if int(r["item"]) in (43, 44, 45)]
    n_pairs = un = 0
    for p in _pairs(grp):
        n_pairs += 1
        d = _stem_min(p[1], p[2], full, ifull)
        un += d is None or d > 3
    toy = (distance(("l", "ē", "t", "o", "s"), ("l", "ai", "t", "o", "s"), full),
           distance(("l", "ā", "t", "o", "s"), ("l", "ai", "t", "o", "s"), full))
    return f"6.1 items 43-45 (the 1i examples): {n_pairs} pairs, unexplained with all rules: {un}; toy e-long/ai d={toy[0]}, a-long/ai d={toy[1]}"


def F9_parser_drops_parenthesised_variants():
    rows = _rows()
    if rows is None:
        return "SKIPPED (no transcription)"
    full, lit, ifull, ilit = _sets()
    rows_aff = extra = rel = 0
    for row in rows:
        base = [f for f in parse_group(row["text"]) if f.segments]
        dropped = []
        for member in re.split(r"[/:]", row["text"]):
            for m in re.finditer(r"\s\(([^()]*)\)", member.strip()):
                if m.group(1).startswith("-"):
                    continue
                for piece in m.group(1).split(","):
                    piece = piece.strip()
                    if piece.startswith("-") or piece.endswith("-"):
                        continue
                    dropped += [f for f in parse_group(piece) if f.segments and len(f.segments) >= 3]
        if not dropped:
            continue
        rows_aff += 1
        for d in dropped:
            for b in base:
                if b.segments != d.segments:
                    extra += 1
                    v = _stem_min(b.segments, d.segments, full, ifull)
                    rel += v is not None and 1 <= v <= 3
    return (f"rows where a printed parenthesised variant form (after a space) is dropped by parse_group: {rows_aff}; "
            f"pairs that never enter the fidelity count: {extra}, of which related by all rules: {rel}")


def F10_no_composition_on_one_segment():
    full, lit, ifull, ilit = _sets()
    a, b = ("k", "r", "ou", "n"), ("g", "r", "ū", "n")
    steps = (distance(("k", "r", "ou", "n"), ("g", "r", "ou", "n"), full), distance(("g", "r", "ou", "n"), ("g", "r", "u", "n"), full),
             distance(("g", "r", "u", "n"), ("g", "r", "ū", "n"), full))
    return f"three single steps each d={steps}, but composed: d={distance(a, b, full)} (None = unrelated at any k)"


def U2_explain_distance_agree():
    full = load(RULES)
    rng = random.Random(1)
    segs = ['p', 'b', 't', 'd', 'k', 'g', 's', 'a', 'e', 'o', 'u', 'r', 'l', 'n', 'm', 'i', 'ai', 'ps', 'ks', 'th',
            'ph', 'kh', 'ō', 'ā', 'w', 'h', 'ŋ']
    from pregreek.rewrite import explain
    bad = 0
    for _ in range(3000):
        a = tuple(rng.choice(segs) for _ in range(rng.randint(1, 6)))
        b = list(a)
        for _ in range(rng.randint(0, 2)):
            op, i = rng.random(), rng.randrange(len(b) + 1)
            if op < .4 and b:
                b[min(i, len(b) - 1)] = rng.choice(segs)
            elif op < .7:
                b.insert(i, rng.choice(segs))
            elif b:
                del b[min(i, len(b) - 1)]
        b = tuple(b)
        d, e = distance(a, b, full), explain(a, b, full)
        bad += (d is None) != (e is None) or (d is not None and d != len(e)) or d != distance(b, a, full)
    return f"3000 random near-pairs: distance/explain/symmetry mismatches {bad}"


# ------------------------------------------------------------------ main

def main():
    t0 = time.time()
    for fn in (F1_clustered_variants, F2_random_flag_majority, F3_power_loss, U1_attacks_that_held,
               F4_fidelity_counts_identical_stems, F5_drop_removes_end_alternations, F6_labial_F_missing,
               F7_rough_breathing_blocks_initial_rules, F8_section_6_1_1i_uses_long_a_only,
               F9_parser_drops_parenthesised_variants, F10_no_composition_on_one_segment,
               U2_explain_distance_agree):
        t = time.time()
        print(f"{fn.__name__}: {fn()}  [{time.time() - t:.0f}s]", flush=True)
    print(f"total {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
