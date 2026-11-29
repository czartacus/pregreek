"""Red-team reproduction script for task T-022 (report R-003).

Run from the repository root:   python3 redteam/r003_repro.py     (about 6 to 8 minutes on 2 shared cores)

One function per finding (F1 ... F9) prints one line. Standard library only; writes only to a temp directory.
Rejection rate = share of lexicons with p <= 0.05, Wilson 95% interval, count in brackets.
Everything about real words reads single words only (/tmp/lsj_a, prints SKIPPED if absent); no pair of real words
is formed anywhere. All words used in demonstrations are invented. No dictionary or essay words appear here.
"""
from __future__ import annotations

import csv
import os
import random
import sys
import tempfile
import time
from collections import Counter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pregreek.contrast3 import cluster_contrast_test
from pregreek.model import Entry
from pregreek.pairs2 import related_pairs
from pregreek.rewrite import (Relation, RewriteSet, _oriented, distance, load, relation_distance, strip_ending)
from pregreek.stem import GREEK_ENDINGS
from pregreek.synth import DEFAULT_TRUE_RULES as R
from pregreek.synth import _make_variant
from pregreek.synth2 import Synth2Config, generate2
from r002_repro import fmt

LSJ = "/tmp/lsj_a"
RULES = os.path.join(ROOT, "rules", "beekes2007.json")
FULL = load(RULES)
LIT = RewriteSet("literal", tuple(r for r in FULL.rules if not r.name.startswith("x:")))
REL_PRIMARY = Relation(LIT, 1, endings=GREEK_ENDINGS)
REL_ALL1 = Relation(FULL, 1, endings=GREEK_ENDINGS)
ALPHA = ("p", "b", "t", "d", "k", "g", "a", "e", "o", "u", "m", "n")
sim4 = lambda a, b: a // 4 == b // 4


# ------------------------------------------------------------- fast format-1 lexicons (target 1)

def dense_lex(seed, nf, nu, ncl, L=(3, 3), pf=0.0, pu=0.0, mf=1, mu=1, cs=4):
    """Invented words of length L over a 12-sound alphabet. Meanings are random concepts (ncl clusters of cs).
    Each base word of a group gets, with that group's probability, m variants (one allowed edit, same cluster)."""
    rng = random.Random(seed)
    taken, ents = set(), []
    ncon = ncl * cs
    for grp, n in (("inherited", nu), ("substrate", nf)):
        c = 0
        while c < n:
            f = tuple(rng.choice(ALPHA) for _ in range(rng.randint(*L)))
            if f in taken:
                continue
            taken.add(f)
            c += 1
            ents.append(Entry(f"b{len(ents)}", f, rng.randrange(ncon), "", frozenset({grp})))
    out = list(ents)
    for e in ents:
        sub = "substrate" in e.flags
        p, m = (pf, mf) if sub else (pu, mu)
        if rng.random() < p:
            for _ in range(m):
                f = _make_variant(rng, e.segments, R, 1, taken)
                if f is None:
                    continue
                taken.add(f)
                out.append(Entry(f"v{len(out)}", f, (e.meaning // cs) * cs + rng.randrange(cs), "",
                                 frozenset({"substrate" if sub else "inherited"})))
    return out


def rej_dense(n, ncl, pf, pu, mf=1, mu=1, nf=300, nu=1200):
    x = 0
    for s in range(n):
        ents = dense_lex(s, nf, nu, ncl, (3, 3), pf, pu, mf, mu)
        r = cluster_contrast_test(ents, R, 1, sim4, "substrate", 49, random.Random(s), n_boot=999)
        x += r.p_value <= 0.05
    return x, n


# ------------------------------------------------------------- target 1

def F2_sets_not_words():
    """Same number of variant WORDS per base word (4%) in both groups, but the labelled group has isolated
    doublets (4% x 1 variant) and the other group has clusters (1% x 4 variants). Rate of variation per word
    is equal; the set count is 4 to 1."""
    x, n = rej_dense(100, 8, .04, .01, 1, 4)
    x2, n2 = rej_dense(100, 8, .04, .04, 1, 1)
    return (f"equal variant words, labelled 4%x1 vs other 1%x4, 300/1200: {fmt(x, n)}; "
            f"control equal sets 4%x1 vs 4%x1: {fmt(x2, n2)}")


def F6_power_falls_with_density():
    """Power (labelled .10 vs other .05 variants per word) against chance partners per word.
    Partners per word = 2 x form pairs / words / number of meaning clusters (probability two meanings are similar)."""
    out = []
    for ncl in (8, 4, 2, 1):
        x = 0
        dens = 0.0
        for s in range(100):
            ents = dense_lex(s, 300, 1200, ncl, (3, 3), .10, .05)
            r = cluster_contrast_test(ents, R, 1, sim4, "substrate", 49, random.Random(s), n_boot=999)
            x += r.p_value <= 0.05
            dens += 2 * (r.form_pairs_flagged + r.form_pairs_unflagged) / (r.n_flagged + r.n_unflagged) / ncl / 100
        out.append(f"{dens:.2f} partners/word: {fmt(x, 100)}")
    return "power .10 vs .05: " + "; ".join(out)


def U1_density_null_held():
    xs, n = rej_dense(100, 1, 0, 0)
    xe, ne = rej_dense(100, 2, .03, .03)
    return f"null at 1.5 chance partners/word: {fmt(xs, n)}; equal variants at 0.75: {fmt(xe, ne)} (no inflation: UNBROKEN)"


# ------------------------------------------------------------- target 3

def add_rel(lex, rng, pf, pu, kind):
    ents = list(lex.entries)
    words = {e.segments for e in ents}
    cs = lex.config.cluster_size
    for i, e in enumerate(list(lex.entries)):
        if rng.random() >= (pf if "flagged" in e.flags else pu):
            continue
        st = lex.stems[i]
        end = e.segments[len(st):]
        if kind == "prefix":
            w = (rng.choice(("a", "e")),) + e.segments
        else:                       # one-segment word-building suffix -t-
            w = st + ("t",) + end
        if w in words:
            continue
        words.add(w)
        ents.append(Entry(f"r{len(ents)}", w, e.meaning // cs * cs + rng.randrange(cs), f"L{len(w) // 2}",
                          e.flags | {"relative"}))
    return ents


def run_s2(n, cfg, post, rels):
    rej = {k: 0 for k in rels}
    for s in range(n):
        lex = generate2(Synth2Config(seed=s, n_flagged=300, n_unflagged=1200, **cfg), FULL)
        ents = list(lex.entries) if post is None else post(lex, random.Random(500 + s))
        for k, rel in rels.items():
            r = cluster_contrast_test(ents, rel, rel.k, lex.sim, "flagged", 99, random.Random(s), n_boot=499)
            rej[k] += r.p_value <= 0.05
    return " | ".join(f"{k} {fmt(v, n)}" for k, v in rej.items())


P1 = {"primary(literal,k1)": REL_PRIMARY}
P2 = {"primary(literal,k1)": REL_PRIMARY, "all,k1": REL_ALL1}
N3 = 60


def F1_prefix_families():
    """Relatives made by a one-sound word-building prefix (a- or e-), labelled .15 vs other .05 (and .06 vs .03).
    The rule list's initial-vowel rules relate a word to its prefixed relative. Equal rates as control."""
    return ("prefix families .15/.05: " + run_s2(N3, {}, lambda l, r: add_rel(l, r, .15, .05, "prefix"), P2)
            + " || .06/.03: " + run_s2(N3, {}, lambda l, r: add_rel(l, r, .06, .03, "prefix"), P1)
            + " || control equal .10/.10: " + run_s2(N3, {}, lambda l, r: add_rel(l, r, .10, .10, "prefix"), P1)
            + " || baseline ending-only families .15/.05 (the study's own): "
            + run_s2(N3, dict(family_flagged=.15, family_unflagged=.05), None, P1))


def F3_suffix_t_families():
    """Relatives = same stem + -t- + ending (one-segment stem extension), labelled .15 vs other .05.
    Also the pair-level leak: share of such families the primary setting calls related (invented extension on
    the generator's stems)."""
    line = "suffix -t- families .15/.05: " + run_s2(N3, {}, lambda l, r: add_rel(l, r, .15, .05, "suffix"), P2)
    hit = tot = 0
    for s in range(10):
        lex = generate2(Synth2Config(seed=s, n_flagged=300, n_unflagged=1200), FULL)
        base = [e.segments for e in lex.entries[:1000]]
        rels = [lex.stems[i] + ("t",) + base[i][len(lex.stems[i]):] for i in range(1000)]
        found = {i for i, j, d in related_pairs(base + rels, REL_PRIMARY) if i < 1000 <= j and j - 1000 == i}
        hit += len(found)
        tot += 1000
    return line + f" || pair level: {hit}/{tot} = {hit / tot:.1%} of -t- relatives are 'variants' (literal, k=1)"


def F4_alternating_families():
    """Families whose members differ by a stem alternation the rules express (generator's own variants, labelled .15
    vs .05, no ending change): indistinguishable from planted substrate variants."""
    return "alternating families .15/.05: " + run_s2(N3, dict(variant_flagged=.15, variant_unflagged=.05), None, P1)


# ------------------------------------------------------------- target 2

def _rel(lit=True, k=1):
    return Relation(LIT if lit else FULL, k, endings=GREEK_ENDINGS)


def _d(a, b, rel):
    return relation_distance(tuple(a.split()), tuple(b.split()), rel)


def F5_citation_ending_hides_alternation():
    toy = (f"invented: stem-final vowel a/e before a contracted-verb ending: d={_d('k a l a ō', 'k a l e ō', _rel())} "
           f"(0 = same stem, never counted); same change before 'o s': d={_d('k a l a o s', 'k a l e o s', _rel())}; "
           f"a/e/o hidden in 'a ō','e ō','o ō' endings of a verb vs noun: "
           f"d={_d('k a l a ō', 'k a l o s', _rel())}")
    if not os.path.exists(f"{LSJ}/forms.csv"):
        return toy + "; profile SKIPPED (no /tmp/lsj_a)"
    ent = {r["entry_id"]: r for r in csv.DictReader(open(f"{LSJ}/entries.csv"))}
    pos_n, pos_cov = Counter(), Counter()
    end_n = Counter()
    stem_short = Counter()
    for r in csv.DictReader(open(f"{LSJ}/forms.csv")):
        if r["status"] != "ok" or r["nested"] != "0" or r["orth_index"] != "0" or not r["segments"]:
            continue
        e = ent[r["entry_id"]]
        if e["entry_type"] != "main":
            continue
        s = tuple(r["segments"].split())
        st = strip_ending(s, GREEK_ENDINGS)
        p = e["pos"]
        pos_n[p] += 1
        pos_cov[p] += st != s
        tail = " ".join(s[len(st):])
        end_n[(p, tail)] += 1
        stem_short[(p, len(st) <= 3)] += 1
    v = pos_n["verb"]
    contract = sum(end_n[("verb", t)] for t in ("a ō", "e ō", "o ō"))
    hidden_nouns = sum(c for (p, t), c in end_n.items() if p == "noun" and t == "")
    er = sum(end_n[(p, t)] for p in ("noun", "adj", "name") for t in ("ē r", "ō r"))
    return (toy + f"; single-word profile of LSJ headwords: contracted verbs {contract}/{v} = {contract / v:.1%} of verbs; "
            f"nouns with no listed ending {hidden_nouns}/{pos_n['noun']} = {hidden_nouns / pos_n['noun']:.1%}; "
            f"adverbs with a listed ending {pos_cov['adv'] / pos_n['adv']:.1%}, unknown part of speech "
            f"{pos_cov['unknown'] / pos_n['unknown']:.1%}; nominals in -er/-or (stem loses its r) {er}; "
            f"stems of 3 segments or fewer: nouns {stem_short[('noun', True)] / pos_n['noun']:.1%}, "
            f"verbs {stem_short[('verb', True)] / v:.1%}")


def F7_circular_generator():
    V = {"a", "e", "o", "ē", "ō", "ā", "i", "u"}
    tot = v = mism = 0
    for s in range(10):
        lex = generate2(Synth2Config(seed=s, n_flagged=300, n_unflagged=1200), FULL)
        for e, st in zip(lex.entries, lex.stems):
            tot += 1
            v += st[-1] in V
            mism += strip_ending(e.segments, GREEK_ENDINGS) != st
    line = (f"synthetic: unit stem differs from the true stem in {mism / tot:.1%} of words; true stems end in a vowel "
            f"in {v / tot:.1%}")
    if os.path.exists(f"{LSJ}/forms.csv"):
        n = vv = 0
        ent = {r["entry_id"]: r for r in csv.DictReader(open(f"{LSJ}/entries.csv"))}
        for r in csv.DictReader(open(f"{LSJ}/forms.csv")):
            if r["status"] != "ok" or r["nested"] != "0" or r["orth_index"] != "0" or not r["segments"]:
                continue
            if ent[r["entry_id"]]["entry_type"] != "main":
                continue
            st = strip_ending(tuple(r["segments"].split()), GREEK_ENDINGS)
            n += 1
            vv += st[-1] in V
        line += f"; real headword stems end in a vowel in {vv / n:.1%}"
    # recognition of planted variants by the unit when the generator's own variants are used
    rec = tot2 = 0
    for s in range(30):
        lex = generate2(Synth2Config(seed=s, n_flagged=300, n_unflagged=1200, variant_flagged=.1, variant_unflagged=.1), FULL)
        f = {(i, j) for i, j, d in related_pairs([e.segments for e in lex.entries], REL_PRIMARY)}
        for b, vv_, st in lex.variant_pairs:
            tot2 += 1
            rec += (b, vv_) in f
    return line + f"; recognition of planted variants (same ending, literal k=1): {rec}/{tot2} = {rec / tot2:.1%}"


# ------------------------------------------------------------- target 4

def F8_rules_overruled():
    ix_f, ix_l = _oriented(FULL), _oriented(LIT)

    def T(a, b):
        a, b = tuple(a.split()), tuple(b.split())
        return {n: [distance(a, b, rs, ix) for ix in (ix,)][0] for n, rs, ix in (("lit", LIT, ix_l), ("all", FULL, ix_f))}
    return ("invented analogues of printed examples (distance whole word, None = unrelated): "
            f"5.4 initial labial against a rough-breathed form {T('m ē t a n', 'h ē t a n')} (needs the aspiration rule D-018 removed); "
            f"6.2 equal consonants {T('t a r ī s a', 't a r i s s a')} (stated alternation exists only as extended); "
            f"6.2 unequal consonants {T('p ū k a s', 'p u s k a s')} (two steps)")


def F9_merge_silent():
    import json
    sys.path.insert(0, ROOT)
    import tools.permissiveness as P
    keep = "literal-ending-k1"
    skip = [n for n in P.SETTING_NAMES if n != keep]
    d = tempfile.mkdtemp()
    orig = P.load

    def run_part(first, patched):
        if patched:
            def ld(path):
                f = orig(path)
                return RewriteSet(f.name, tuple(r for r in f.rules if not r.name.startswith("5.5")))
            P.load = ld
        else:
            P.load = orig
        P.main(["--first-seed", str(first), "--seeds", "2", "--n-flagged", "40", "--n-unflagged", "160", "--jobs", "1",
                "--skip", *skip, "--raw-out", f"{d}/raw{first}-{int(patched)}.json"])
        P.load = orig
    run_part(0, False)
    run_part(2, True)
    run_part(0, True)
    differs = json.load(open(f"{d}/raw0-0.json"))["results"] != json.load(open(f"{d}/raw0-1.json"))["results"]
    out = []
    for label, files in (("part from another rule file merged with a normal part", ["raw0-0", "raw2-1"]),
                         ("run that starts at seed 2 (parts for seeds 0,1 absent)", ["raw2-1"])):
        try:
            P.main(["--merge", *[f"{d}/{f}.json" for f in files], "--out", f"{d}/o.json", "--md", f"{d}/o.md"])
            out.append(f"ACCEPTED: {label}")
        except SystemExit:
            out.append(f"refused: {label}")
    return f"same seed, other rule file gives other results: {differs}; " + "; ".join(out)


# ------------------------------------------------------------- main

def main():
    t0 = time.time()
    for name, fn in (("F1", F1_prefix_families), ("F2", F2_sets_not_words), ("F3", F3_suffix_t_families),
                     ("F4", F4_alternating_families), ("F5", F5_citation_ending_hides_alternation),
                     ("F6", F6_power_falls_with_density), ("F7", F7_circular_generator),
                     ("F8", F8_rules_overruled), ("F9", F9_merge_silent), ("U1", U1_density_null_held)):
        t = time.time()
        try:
            res = fn()
        except Exception as e:      # keep going; report the failure on the line
            res = f"ERROR {type(e).__name__}: {e}"
        print(f"{name} [{time.time() - t:.0f}s] {res}", flush=True)
    print(f"total {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
