"""Red-team reproduction script for task T-009 (report R-001).

Run from the repository root:   python3 redteam/r001_repro.py

One function per finding (F1, F2, ...) returning the measured numbers, and a
few functions (U1, ...) for attacks that did NOT break the code. main() prints
one line per function. Standard library only. Nothing outside redteam/ is
written. All randomness is seeded, so the numbers are reproducible.

Rejection rates are the fraction of lexicons with p <= 0.05, with a Wilson 95%
interval. n is the number of lexicons.
"""
from __future__ import annotations

import itertools
import os
import random
import sys
import time
from dataclasses import replace

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from pregreek.greek import SEGMENTS, to_greek, to_segments
from pregreek.model import Entry, OptionalRule, RuleSet
from pregreek.reference import ref_distance, ref_form_pairs
from pregreek.rules import distance, form_pairs
from pregreek.stats import flag_contrast_test, shuffle_test, specificity_test
from pregreek.synth import (CONSONANTS, DEFAULT_TRUE_RULES, VOWELS, SynthConfig,
                            _make_variant, generate)

R = DEFAULT_TRUE_RULES
GROUPS = (frozenset(CONSONANTS), frozenset(VOWELS))


# ------------------------------------------------------------------ helpers

def wilson(x, n, z=1.96):
    p = x / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5)
    return round((c - h) / d, 3), round((c + h) / d, 3)


def rate(ps, alpha=0.05):
    x = sum(p <= alpha for p in ps)
    return {"rej": x, "n": len(ps), "rate": round(x / len(ps), 3), "ci95": wilson(x, len(ps))}


def fmt(r):
    return f"{r['rate']:.2f} [{r['ci95'][0]:.2f},{r['ci95'][1]:.2f}] ({r['rej']}/{r['n']})"


def base_lex(seed, n_inh=1200, n_sub=300, n_clusters=40, cs=4, family=0.1, **kw):
    return generate(SynthConfig(seed=seed, n_inherited=n_inh, n_substrate=n_sub, n_clusters=n_clusters,
                                cluster_size=cs, family_rate=family, **kw))


def group_of(e):
    return "substrate" if "substrate" in e.flags else "inherited"


def add_bernoulli_variants(lex, rng, rate_inh, rate_sub, rules=R):
    """Each non-derived word independently, with the given probability, gets one
    variant (one allowed edit) whose meaning is in the base's cluster."""
    cs = lex.config.cluster_size
    ents = list(lex.entries)
    taken = {e.segments for e in ents}
    for e in list(lex.entries):
        if "derived" in e.flags:
            continue
        g = group_of(e)
        if rng.random() < (rate_sub if g == "substrate" else rate_inh):
            f = _make_variant(rng, e.segments, rules, 1, taken)
            if f is None:
                continue
            taken.add(f)
            m = (e.meaning // cs) * cs + rng.randrange(cs)
            ents.append(Entry(f"v{len(ents):06d}", f, m, e.stratum, frozenset({g})))
    return ents


# ------------------------------------------------------------------ F1

def F1_contrast_fires_on_equal_rates(n=100):
    """Flag contrast with the SAME per-word variant rate in both groups, but a
    random (Bernoulli) number of variants, as in any real lexicon."""
    out = {}
    for label, r in (("bernoulli 0.05/0.05", 0.05), ("bernoulli 0.10/0.10", 0.10)):
        ps = []
        for s in range(n):
            lex = base_lex(s)
            ents = add_bernoulli_variants(lex, random.Random(900 + s), r, r)
            ps.append(flag_contrast_test(ents, R, 1, lex.sim, "substrate", 99, random.Random(s)).p_value)
        out[label] = rate(ps)
    # control: exactly what the shipped 'equal' calibration scenario does (fixed counts)
    ps = []
    for s in range(n):
        lex = base_lex(s, planted_rate=0.08, confound_rate=0.08)
        ps.append(flag_contrast_test(lex.entries, R, 1, lex.sim, "substrate", 99, random.Random(s)).p_value)
    out["fixed counts 0.08/0.08 (shipped scenario)"] = rate(ps)
    return out


def line_F1(o):
    return ("equal variant rate in both groups: contrast rejects "
            + "; ".join(f"{k}: {fmt(v)}" for k, v in o.items()))


# ------------------------------------------------------------------ F2

T1 = RuleSet("one-vowel-class", (frozenset("ae"),))


def F2_specificity_small_pool(n=160):
    """Specificity test with a narrow target (one class {a,e}) on null lexicons.
    The comparison rule sets collapse onto a handful of distinct sets."""
    ps, distinct = [], []
    for s in range(n):
        lex = base_lex(1000 + s, n_inh=500, n_sub=120)
        r = specificity_test(lex.entries, T1, 1, lex.sim, GROUPS, 19, 99, random.Random(s))
        ps.append(r.p_value)
        distinct.append(len({frozenset(x.classes) for x in r.rulesets}))
    # for contrast: how many distinct comparison sets with the DEFAULT target shape
    dd = []
    for s in range(5):
        lex = base_lex(2000 + s, n_inh=500, n_sub=120)
        r = specificity_test(lex.entries, R, 1, lex.sim, GROUPS, 19, 19, random.Random(s))
        dd.append(len({(frozenset(x.classes), frozenset(x.optional)) for x in r.rulesets}))
    return {"rate": rate(ps), "mean_distinct_of_19": round(sum(distinct) / n, 2),
            "min_distinct": min(distinct), "default_target_distinct_of_19": dd}


def line_F2(o):
    return (f"specificity null rejection, target = single class {{a,e}}: {fmt(o['rate'])} vs nominal 0.05; "
            f"mean distinct comparison sets among 19 = {o['mean_distinct_of_19']} "
            f"(default-shape target: {o['default_target_distinct_of_19']})")


# ------------------------------------------------------------------ F3

def pos_lex(seed):
    """Null lexicon (no association with meaning EXCEPT through part of speech):
    verbs end in o/u, nouns in a/e; meaning fields differ by part of speech."""
    lex = base_lex(seed)
    rng = random.Random(321 + seed)
    out = []
    for e in lex.entries:
        p = e.stratum[0]
        f = e.segments
        if p == "V":
            f = f[:-1] + (rng.choice("ou"),)
        elif p == "N":
            f = f[:-1] + (rng.choice("ae"),)
        lo, hi = {"N": (0, 24), "V": (24, 34), "A": (34, 40)}[p]
        out.append(replace(e, segments=f, meaning=rng.randrange(lo, hi) * 4 + rng.randrange(4)))
    return lex, out


def _band(n):
    return "S" if n <= 4 else "M" if n <= 6 else "L"


def F3_missing_pos_stratum(n=100):
    a, b = [], []
    for s in range(n):
        lex, ents = pos_lex(s)
        a.append(shuffle_test(ents, R, 1, lex.sim, 99, random.Random(s)).p_value)
        e2 = [replace(e, stratum=_band(len(e.segments))) for e in ents]
        b.append(shuffle_test(e2, R, 1, lex.sim, 99, random.Random(s)).p_value)
    return {"with POS+length strata": rate(a), "length band only": rate(b)}


def line_F3(o):
    return ("meaning field and ending both depend on part of speech, no other link: shuffle test rejects "
            f"{fmt(o['with POS+length strata'])} with POS in the strata, {fmt(o['length band only'])} without")


# ------------------------------------------------------------------ F4

SW = {"a": "e", "e": "a", "o": "u", "u": "o"}


def add_doublets(lex, rng, r):
    """Inflectional/dialect doublets: with probability r a word with a final a/e/o/u
    gets a twin with the vowel swapped inside R's classes, same concept cluster.
    Equal rate in both flag groups; no substrate anywhere."""
    cs = lex.config.cluster_size
    ents = list(lex.entries)
    taken = {e.segments for e in ents}
    for e in list(lex.entries):
        if "derived" in e.flags:
            continue
        if e.segments[-1] in SW and rng.random() < r:
            f = e.segments[:-1] + (SW[e.segments[-1]],)
            if f in taken:
                continue
            taken.add(f)
            ents.append(Entry(f"d{len(ents):06d}", f, (e.meaning // cs) * cs + rng.randrange(cs),
                              e.stratum, frozenset({group_of(e)})))
    return ents


def F4_doublets(n=100):
    a, b, c = [], [], []
    for s in range(n):
        lex = base_lex(s, n_inh=500, n_sub=120)
        ents = add_doublets(lex, random.Random(77 + s), 0.1)
        a.append(shuffle_test(ents, R, 1, lex.sim, 99, random.Random(s)).p_value)
        b.append(flag_contrast_test(ents, R, 1, lex.sim, "substrate", 99, random.Random(s)).p_value)
        c.append(specificity_test(ents, R, 1, lex.sim, GROUPS, 19, 49, random.Random(s)).p_value)
    return {"shuffle": rate(a), "contrast": rate(b), "specificity": rate(c)}


def line_F4(o):
    return ("lexicon with only a/e, o/u final-vowel doublets (10% of words, same rate in both groups): "
            f"shuffle {fmt(o['shuffle'])}; contrast {fmt(o['contrast'])}; specificity {fmt(o['specificity'])}")


# ------------------------------------------------------------------ F5

CLS = {s: n for n, c in enumerate(R.classes) for s in c}


def _h(x):
    return 10 + sum(ord(c) * (i + 3) for i, c in enumerate(x)) % 90


def _feat(e, kind):
    f = e.segments
    if kind == "final_class":
        return CLS.get(f[-1], _h(f[-1]))
    if kind == "length":
        return len(f)
    return _h("".join(f[:2]))   # first two segments (shared first element)


def reassign_by_feature(lex, rng, kind, q=0.3, n_clusters=40):
    out = []
    for e in lex.entries:
        m = e.meaning
        if rng.random() < q:
            m = (_feat(e, kind) % n_clusters) * 4 + rng.randrange(4)
        out.append(replace(e, meaning=m))
    return out


def F5_meaning_tracks_form_feature(n=100):
    out = {}
    for kind in ("final_class", "length", "first2"):
        a, b = [], []
        for s in range(n):
            lex = base_lex(s)
            ents = reassign_by_feature(lex, random.Random(5000 + s), kind)
            a.append(shuffle_test(ents, R, 1, lex.sim, 99, random.Random(s)).p_value)
            b.append(flag_contrast_test(ents, R, 1, lex.sim, "substrate", 99, random.Random(s)).p_value)
        out[kind] = {"shuffle": rate(a), "contrast": rate(b)}
    return out


def line_F5(o):
    return ("30% of words take their meaning field from a form feature (no substrate variants): shuffle rejects "
            + "; ".join(f"{k}: {fmt(v['shuffle'])}" for k, v in o.items())
            + " | contrast rejects " + "; ".join(f"{k}: {fmt(v['contrast'])}" for k, v in o.items()))


# ------------------------------------------------------------------ F6

def F6_circular_flag(n=100):
    """Null lexicon; the 'substrate' flag is handed to words that take part in a
    form-related pair with similar meaning (how an alleged-substrate list could
    arise), or to words in any form-related pair (control)."""
    out = {}
    for mode in ("meaning-similar variant pairs", "any variant pair (control)"):
        ps, nf = [], []
        for s in range(n):
            lex = base_lex(s)
            ents = [replace(e, flags=frozenset()) for e in lex.entries]
            fp = form_pairs([e.segments for e in ents], R, 1)
            if mode.startswith("meaning"):
                cand = sorted({x for i, j, _ in fp if lex.sim(ents[i].meaning, ents[j].meaning) for x in (i, j)})
            else:
                cand = sorted({x for i, j, _ in fp for x in (i, j)})
            random.Random(s).shuffle(cand)
            pick = set(cand[:300])
            nf.append(len(pick))
            ents = [replace(e, flags=frozenset({"substrate"})) if k in pick else e for k, e in enumerate(ents)]
            ps.append(flag_contrast_test(ents, R, 1, lex.sim, "substrate", 99, random.Random(s)).p_value)
        out[mode] = {**rate(ps), "mean_flagged": round(sum(nf) / n, 1)}
    return out


def line_F6(o):
    return ("flag chosen because a word shows a meaning-similar variant pair (null lexicon): contrast rejects "
            + "; ".join(f"{k}: {fmt(v)}, mean flagged {v['mean_flagged']}" for k, v in o.items()))


# ------------------------------------------------------------------ F7

def F7_pvalue_depends_on_entry_order(n=40):
    """Entry order must not change n_form_pairs / observed (it does not), but with
    a fixed rng seed it changes the null draws and so the p-value."""
    same_obs, dps = 0, []
    for s in range(n):
        lex = base_lex(s)
        ents = list(lex.entries)
        perm = ents[:]
        random.Random(s).shuffle(perm)
        a = shuffle_test(ents, R, 1, lex.sim, 199, random.Random(1))
        b = shuffle_test(perm, R, 1, lex.sim, 199, random.Random(1))
        same_obs += (a.n_form_pairs, a.observed) == (b.n_form_pairs, b.observed)
        dps.append(abs(a.p_value - b.p_value))
    return {"observed_and_pairs_identical": f"{same_obs}/{n}", "max_abs_dp": round(max(dps), 3),
            "mean_abs_dp": round(sum(dps) / n, 3)}


def line_F7(o):
    return (f"entry order: n_form_pairs/observed identical in {o['observed_and_pairs_identical']}, but p at a fixed "
            f"seed moves by mean {o['mean_abs_dp']} / max {o['max_abs_dp']} (199 shuffles)")


# ------------------------------------------------------------------ F8 (Greek)

def F8_greek():
    rejected = {}
    for name, w in (("elision mark ἀπ᾽", "ἀπ᾽"), ("ascii apostrophe", "ἀπ'"), ("koppa ϙ", "ϙ"),
                    ("san ϻ", "ϻ"), ("hyphenated compound", "ἀ-β"), ("two words", "ἀ β")):
        try:
            to_segments(w)
            rejected[name] = False
        except ValueError:
            rejected[name] = True
    long_read_short = {w: to_segments(w) for w in ("πᾶς", "νῦν", "φῖλος")}
    rho = to_segments("ῥόδον") == to_segments("ρόδον")
    sigma_mid = to_segments("ἀςα")
    # round trips: exhaustive up to length 3 over all 42 segments
    n = ok = bad = 0
    for L in (1, 2, 3):
        for s in itertools.product(SEGMENTS, repeat=L):
            n += 1
            try:
                g = to_greek(s)
            except ValueError:
                continue
            ok += 1
            bad += to_segments(g) != s
    return {"rejected_valid_spellings": rejected, "circumflex_vowels_read": long_read_short,
            "rough_rho_equals_plain_rho": rho, "medial_final_sigma_accepted": sigma_mid,
            "roundtrip_tuples_checked": n, "roundtrip_writable": ok, "roundtrip_failures": bad}


def line_F8(o):
    return (f"to_segments rejects valid spellings {[k for k, v in o['rejected_valid_spellings'].items() if v]}; "
            f"circumflex alpha/iota/upsilon (always long) read short {o['circumflex_vowels_read']}; "
            f"ῥ == ρ: {o['rough_rho_equals_plain_rho']}; round-trip failures "
            f"{o['roundtrip_failures']}/{o['roundtrip_writable']} writable tuples (len<=3)")


# ------------------------------------------------------------------ unbroken attacks

def U1_engine(trials=1200):
    """Structured fuzz: small alphabet, classes overlapping optional segments, several
    optional rules on one segment, empty and one-segment forms, near-copies, long forms, k up to 12."""
    rng = random.Random(5)
    A = list("abcdef")
    bad = n = 0
    for _ in range(trials):
        pool = A[:]
        rng.shuffle(pool)
        cl = []
        while len(pool) >= 2 and rng.random() < 0.7:
            m = rng.randint(2, min(3, len(pool)))
            cl.append(frozenset(pool[:m]))
            pool = pool[m:]
        opt = tuple(OptionalRule(f"o{i}", frozenset(rng.sample(A, rng.randint(1, 3))),
                                 rng.choice(["initial", "any"]),
                                 None if rng.random() < .5 else frozenset(rng.sample(A, rng.randint(1, 3))))
                    for i in range(rng.randint(0, 4)))
        rs = RuleSet("x", tuple(cl), opt)
        forms = [tuple(rng.choice(A) for _ in range(rng.choice([0, 1, 1, 2, 3, 4, 6, 9]))) for _ in range(rng.randint(2, 20))]
        for f in list(forms)[:5]:
            if f:
                forms += [f[:-1], f + (rng.choice(A),), (rng.choice(A),) + f]
        for k in (1, 2, 5, 12):
            n += 1
            bad += form_pairs(forms, rs, k) != ref_form_pairs(forms, rs, k)
        for f in forms[:5]:
            for g in forms[:5]:
                bad += distance(f, g, rs) != ref_distance(f, g, rs)
        f = tuple(rng.choice(A) for _ in range(rng.randint(20, 50)))
        g = list(f)
        for _ in range(rng.randint(0, 8)):
            p = rng.randrange(len(g) + 1)
            op = rng.choice("sid")
            if op == "s" and p < len(g):
                g[p] = rng.choice(A)
            elif op == "i":
                g.insert(p, rng.choice(A))
            elif op == "d" and p < len(g):
                del g[p]
        bad += distance(f, tuple(g), rs) != ref_distance(f, tuple(g), rs)
    return {"form_pairs_comparisons": n, "mismatches": bad}


def U2_generator_null(n=100):
    """Null lexicons from generate() at extreme settings: sizes, n_clusters, cluster_size, family_rate, k."""
    out = {}
    settings = [
        ("n_clusters=600", dict(n_clusters=600), 1), ("n_clusters=4", dict(n_clusters=4), 1),
        ("family_rate=1.0", dict(family=1.0), 1), ("cluster_size=30,n_clusters=10", dict(cs=30, n_clusters=10), 1),
        ("only 12 flagged", dict(n_inh=300, n_sub=12), 1),
        ("k=3", dict(), 3),
    ]
    for label, kw, k in settings:
        a, b = [], []
        for s in range(n):
            lex = base_lex(s, **kw)
            a.append(shuffle_test(lex.entries, R, k, lex.sim, 49, random.Random(s)).p_value)
            b.append(flag_contrast_test(lex.entries, R, k, lex.sim, "substrate", 49, random.Random(s)).p_value)
        out[label] = (rate(a), rate(b))
    return out


def U3_skewed_meanings_and_strata(n=100):
    """Zipf-like synonymy (one concept holds 30% of words), one huge stratum plus
    many singleton strata, flagged group confined to 5 of 40 semantic fields."""
    out = {}
    a, b, c = [], [], []
    for s in range(n):
        lex = base_lex(s)
        rng = random.Random(40 + s)
        zipf = [replace(e, meaning=0 if rng.random() < 0.3 else int(160 * rng.random() ** 3)) for e in lex.entries]
        a.append(shuffle_test(zipf, R, 1, lex.sim, 99, random.Random(s)).p_value)
        skew = [replace(e, stratum="big" if rng.random() < 0.7 else f"tiny{k}") for k, e in enumerate(lex.entries)]
        b.append(shuffle_test(skew, R, 1, lex.sim, 99, random.Random(s)).p_value)
        conc = [replace(e, meaning=rng.randrange(5) * 4 + rng.randrange(4)) if "substrate" in e.flags else e
                for e in lex.entries]
        c.append(flag_contrast_test(conc, R, 1, lex.sim, "substrate", 99, random.Random(s)).p_value)
    return {"zipf synonymy (shuffle)": rate(a), "huge+tiny strata (shuffle)": rate(b),
            "flagged group in 5 semantic fields (contrast)": rate(c)}


def U4_specificity_default_null(n=100):
    ps = []
    for s in range(n):
        lex = base_lex(s, n_inh=500, n_sub=120)
        ps.append(specificity_test(lex.entries, R, 1, lex.sim, GROUPS, 19, 49, random.Random(s)).p_value)
    # specificity with meaning following the final-vowel class (should stay quiet: random sets find it too)
    qs = []
    for s in range(n):
        lex = base_lex(s, n_inh=500, n_sub=120)
        ents = reassign_by_feature(lex, random.Random(5000 + s), "final_class")
        qs.append(specificity_test(ents, R, 1, lex.sim, GROUPS, 19, 49, random.Random(s)).p_value)
    return {"null": rate(ps), "meaning follows final class": rate(qs)}


# ------------------------------------------------------------------ main

def main():
    t_all = time.time()
    plan = [
        ("F1", "false alarm risk", F1_contrast_fires_on_equal_rates, line_F1),
        ("F2", "false alarm risk", F2_specificity_small_pool, line_F2),
        ("F3", "false alarm risk", F3_missing_pos_stratum, line_F3),
        ("F4", "false alarm risk", F4_doublets, line_F4),
        ("F5", "false alarm risk", F5_meaning_tracks_form_feature, line_F5),
        ("F6", "false alarm risk", F6_circular_flag, line_F6),
        ("F7", "nit", F7_pvalue_depends_on_entry_order, line_F7),
        ("F8", "limitation", F8_greek, line_F8),
    ]
    for tag, sev, fn, line in plan:
        t = time.time()
        res = fn()
        print(f"{tag} [{sev}] {line(res)} ({time.time() - t:.0f}s)", flush=True)
    t = time.time()
    r = U1_engine()
    print(f"U1 [not broken] engine vs reference: {r['mismatches']} mismatches in {r['form_pairs_comparisons']} "
          f"form_pairs comparisons ({time.time() - t:.0f}s)", flush=True)
    t = time.time()
    r = U2_generator_null()
    print("U2 [not broken] generator null, shuffle/contrast rejection: "
          + "; ".join(f"{k}: {v[0]['rate']:.2f}/{v[1]['rate']:.2f}" for k, v in r.items())
          + f" (max upper CI {max(max(v[0]['ci95'][1], v[1]['ci95'][1]) for v in r.values()):.2f}) ({time.time() - t:.0f}s)", flush=True)
    t = time.time()
    r = U3_skewed_meanings_and_strata()
    print("U3 [not broken] " + "; ".join(f"{k}: {fmt(v)}" for k, v in r.items()) + f" ({time.time() - t:.0f}s)", flush=True)
    t = time.time()
    r = U4_specificity_default_null()
    print("U4 [not broken] specificity, default rules: " + "; ".join(f"{k}: {fmt(v)}" for k, v in r.items())
          + f" ({time.time() - t:.0f}s)", flush=True)
    print(f"total {time.time() - t_all:.0f}s")


if __name__ == "__main__":
    main()
