"""Permutation tests for form-meaning association (task T-008).

Three tests: a shuffle test (are similar-meaning words more often related in
form than chance?), a specificity test (is a rule set special compared with
random rule sets of the same shape?) and a flag contrast test (is the effect
stronger among flagged words?).

Nothing here sorts by id or reads flags, except the one flag named in
flag_contrast_test. All randomness comes from the rng passed in and is
consumed in a fixed order.
"""
from __future__ import annotations

import math
import random
from collections.abc import Callable, Hashable, Sequence
from dataclasses import dataclass

from pregreek.model import Entry, OptionalRule, RuleSet
from pregreek.rewrite import Relation
from pregreek.rules import form_pairs

Sim = Callable[[int, int], bool]

_TOL = 1e-12


# ------------------------------------------------------------------ shuffling

def _groups(keys: Sequence[Hashable]) -> list[list[int]]:
    """Index lists per key, groups in order of first appearance, indices ascending."""
    index: dict[Hashable, list[int]] = {}
    for n, key in enumerate(keys):
        if key in index:
            index[key].append(n)
        else:
            index[key] = [n]
    return list(index.values())


def _shuffled(meanings: list[int], groups: list[list[int]], rng: random.Random) -> list[int]:
    out = list(meanings)
    for idx in groups:
        vals = [meanings[i] for i in idx]
        rng.shuffle(vals)
        for i, v in zip(idx, vals):
            out[i] = v
    return out


def shuffle_meanings(entries: Sequence[Entry], rng: random.Random) -> list[int]:
    """The entries' meanings, permuted at random within each stratum."""
    return _shuffled([e.meaning for e in entries], _groups([e.stratum for e in entries]), rng)


def _count_similar(pairs_a: list[int], pairs_b: list[int], meanings: list[int], sim: Sim) -> int:
    return sum(1 for i, j in zip(pairs_a, pairs_b) if sim(meanings[i], meanings[j]))


def _form_pairs(forms, rules, k: int):
    """Related form pairs; `rules` may be a format 1 RuleSet or a format 2 Relation (k is then ignored)."""
    if isinstance(rules, Relation):
        from pregreek.pairs2 import related_pairs
        return related_pairs(forms, rules)
    return form_pairs(forms, rules, k)


def _pairs(entries: Sequence[Entry], rules: RuleSet, k: int) -> tuple[list[int], list[int]]:
    fp = _form_pairs([e.segments for e in entries], rules, k)
    return [p[0] for p in fp], [p[1] for p in fp]


# ------------------------------------------------------------------ shuffle test

@dataclass(frozen=True)
class ShuffleResult:
    n_form_pairs: int
    observed: int
    null: tuple[int, ...]
    expected: float
    p_value: float
    z: float


def _shuffle_test_from_pairs(entries, pa, pb, sim, n_shuffles, rng) -> ShuffleResult:
    meanings = [e.meaning for e in entries]
    groups = _groups([e.stratum for e in entries])
    observed = _count_similar(pa, pb, meanings, sim)
    null = []
    for _ in range(n_shuffles):
        null.append(_count_similar(pa, pb, _shuffled(meanings, groups, rng), sim))
    if n_shuffles > 0:
        expected = sum(null) / n_shuffles
        var = sum((x - expected) ** 2 for x in null) / n_shuffles
    else:
        expected, var = 0.0, 0.0
    sd = var ** 0.5
    ge = sum(1 for x in null if x >= observed)
    return ShuffleResult(
        n_form_pairs=len(pa),
        observed=observed,
        null=tuple(null),
        expected=expected,
        p_value=(1 + ge) / (1 + n_shuffles),
        z=(observed - expected) / max(sd, 0.5),
    )


def shuffle_test(entries: Sequence[Entry], rules: RuleSet, k: int, sim: Sim,
                 n_shuffles: int, rng: random.Random) -> ShuffleResult:
    pa, pb = _pairs(entries, rules, k)
    return _shuffle_test_from_pairs(entries, pa, pb, sim, n_shuffles, rng)


# ------------------------------------------------------------------ random rule sets

def _group_for(segs, groups: Sequence[frozenset[str]], union: list[str]) -> list[str]:
    """Sorted members of the first group containing all of segs, else the union."""
    need = frozenset(segs)
    for g in groups:
        if need <= g:
            return sorted(g)
    return union


def random_ruleset(template: RuleSet, groups: Sequence[frozenset[str]], rng: random.Random) -> RuleSet:
    union = sorted(set().union(*groups)) if groups else []
    for _attempt in range(10_000):
        classes: list[frozenset[str]] = []
        used: set[str] = set()
        ok = True
        for cls in template.classes:
            pool = [s for s in _group_for(cls, groups, union) if s not in used]
            if len(pool) < len(cls):
                ok = False
                break
            chosen = frozenset(rng.sample(pool, len(cls)))
            classes.append(chosen)
            used |= chosen
        if not ok:
            continue
        optional: list[OptionalRule] = []
        for rule in template.optional:
            pool = _group_for(rule.segments, groups, union)
            if len(pool) < len(rule.segments):
                ok = False
                break
            segs = frozenset(rng.sample(pool, len(rule.segments)))
            if rule.before is None:
                before = None
            else:
                bpool = _group_for(rule.before, groups, union)
                if len(bpool) < len(rule.before):
                    ok = False
                    break
                before = frozenset(rng.sample(bpool, len(rule.before)))
            optional.append(OptionalRule(rule.name, segs, rule.position, before))
        if not ok:
            continue
        return RuleSet("random-of-" + template.name, tuple(classes), tuple(optional))
    raise RuntimeError("could not draw a random rule set of this shape from these groups")


# ------------------------------------------------------------------ specificity test

@dataclass(frozen=True)
class SpecificityResult:
    target: ShuffleResult
    others: tuple[ShuffleResult, ...]
    rulesets: tuple[RuleSet, ...]
    n_candidates: int
    p_value: float


def _same_rules(a: RuleSet, b: RuleSet) -> bool:
    """Equal apart from the name (a random candidate never carries the target's name)."""
    return frozenset(a.classes) == frozenset(b.classes) and frozenset(a.optional) == frozenset(b.optional)


def specificity_test(entries: Sequence[Entry], rules: RuleSet, k: int, sim: Sim,
                     groups: Sequence[frozenset[str]], n_rulesets: int, n_shuffles: int,
                     rng: random.Random, pair_ratio: tuple[float, float] = (0.5, 2.0),
                     max_tries: int | None = None) -> SpecificityResult:
    if max_tries is None:
        max_tries = 200 * n_rulesets
    target = shuffle_test(entries, rules, k, sim, n_shuffles, rng)
    lo, hi = pair_ratio[0] * target.n_form_pairs, pair_ratio[1] * target.n_form_pairs
    others: list[ShuffleResult] = []
    accepted: list[RuleSet] = []
    n_candidates = 0
    while len(others) < n_rulesets:
        if n_candidates >= max_tries:
            raise RuntimeError(
                f"only {len(others)} of {n_rulesets} comparable rule sets found in {max_tries} tries")
        cand = random_ruleset(rules, groups, rng)
        n_candidates += 1
        if _same_rules(cand, rules):
            continue
        pa, pb = _pairs(entries, cand, k)
        if target.n_form_pairs and not (lo <= len(pa) <= hi):
            continue
        others.append(_shuffle_test_from_pairs(entries, pa, pb, sim, n_shuffles, rng))
        accepted.append(cand)
    ge = sum(1 for o in others if o.z >= target.z)
    return SpecificityResult(target, tuple(others), tuple(accepted), n_candidates,
                             (1 + ge) / (1 + n_rulesets))


# ------------------------------------------------------------------ flag contrast test

def poisson(rng: random.Random, mean: float) -> int:
    """Exact Poisson draw using only rng.random() (Knuth, split into chunks of mean 25)."""
    if mean < 0:
        raise ValueError("mean must be non-negative")
    if mean == 0:
        return 0
    if mean <= 25:
        return _knuth(rng, mean)
    whole = int(mean // 25)
    total = sum(_knuth(rng, 25.0) for _ in range(whole))
    rest = mean - 25.0 * whole
    if rest > 0:
        total += _knuth(rng, rest)
    return total


def _knuth(rng: random.Random, mean: float) -> int:
    limit = math.exp(-mean)
    prod = 1.0
    n = 0
    while True:
        prod *= rng.random()
        n += 1
        if prod <= limit:
            return n - 1


@dataclass(frozen=True)
class ContrastResult:
    n_flagged: int
    n_unflagged: int
    form_pairs_flagged: int
    form_pairs_unflagged: int
    observed_flagged: int
    observed_unflagged: int
    chance_flagged: float
    chance_unflagged: float
    rate_flagged: float
    rate_unflagged: float
    observed: float
    pooled_rate: float
    null: tuple[float, ...]
    p_value: float


def flag_contrast_test(entries: Sequence[Entry], rules: RuleSet, k: int, sim: Sim, flag: str,
                       n_shuffles: int, rng: random.Random, n_boot: int = 999) -> ContrastResult:
    """Do flagged words have more true variant pairs per word than unflagged words?

    Per group the excess of similar form pairs over the meaning-shuffle chance
    level, per word, estimates the rate of true variant pairs. The null draws
    each group's similar-pair count as chance level plus a Poisson number of
    true pairs at the pooled rate, so it has the sampling variation of how many
    variants each group happens to contain.
    """
    is_flagged = [flag in e.flags for e in entries]
    fl_idx = [n for n, f in enumerate(is_flagged) if f]
    un_idx = [n for n, f in enumerate(is_flagged) if not f]
    if not fl_idx or not un_idx:
        raise ValueError("flag_contrast_test needs entries both with and without the flag")
    n_fl, n_un = len(fl_idx), len(un_idx)

    def group_pairs(idx: list[int]) -> tuple[list[int], list[int]]:
        fp = _form_pairs([entries[n].segments for n in idx], rules, k)
        return [idx[p[0]] for p in fp], [idx[p[1]] for p in fp]

    fa, fb = group_pairs(fl_idx)
    ua, ub = group_pairs(un_idx)
    meanings = [e.meaning for e in entries]
    groups = _groups([(e.stratum, f) for e, f in zip(entries, is_flagged)])

    obs_fl = _count_similar(fa, fb, meanings, sim)
    obs_un = _count_similar(ua, ub, meanings, sim)
    tot_fl = tot_un = 0
    for _ in range(n_shuffles):
        m = _shuffled(meanings, groups, rng)
        tot_fl += _count_similar(fa, fb, m, sim)
        tot_un += _count_similar(ua, ub, m, sim)
    chance_fl = tot_fl / n_shuffles if n_shuffles > 0 else 0.0
    chance_un = tot_un / n_shuffles if n_shuffles > 0 else 0.0

    rate_fl = (obs_fl - chance_fl) / n_fl
    rate_un = (obs_un - chance_un) / n_un
    observed = rate_fl - rate_un
    pooled = max(0.0, (obs_fl - chance_fl + obs_un - chance_un) / (n_fl + n_un))

    null = []
    for _ in range(n_boot):
        xf = poisson(rng, chance_fl + pooled * n_fl)
        xu = poisson(rng, chance_un + pooled * n_un)
        null.append((xf - chance_fl) / n_fl - (xu - chance_un) / n_un)
    ge = sum(1 for x in null if x >= observed - _TOL)
    return ContrastResult(n_fl, n_un, len(fa), len(ua), obs_fl, obs_un, chance_fl, chance_un,
                          rate_fl, rate_un, observed, pooled, tuple(null), (1 + ge) / (1 + n_boot))
