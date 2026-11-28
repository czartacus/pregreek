"""Contrast test, third design (task T-018): count clusters of variants, not pairs.

Identical to pregreek.stats.flag_contrast_test except for what is counted in a
group: the number of connected sets of two or more words, where two words are
joined when they are a form pair of the group and their meanings are similar.
One word with four variants is then one cluster, not up to ten pairs.

Everything imported from pregreek.stats (poisson, _groups, _shuffled,
_form_pairs, ContrastResult, _TOL); nothing is copied. Random numbers are used
in the same order as in flag_contrast_test.
"""
from __future__ import annotations

import random
from collections.abc import Sequence

from pregreek.model import Entry, RuleSet
from pregreek.stats import (ContrastResult, Sim, _TOL, _form_pairs, _groups, _shuffled,
                            poisson)


def _count_clusters(pairs_a: list[int], pairs_b: list[int], meanings: list[int], sim: Sim) -> int:
    """Number of connected sets (two or more words) joined by similar form pairs."""
    parent: dict[int, int] = {}

    def find(x: int) -> int:
        root = x
        while parent[root] != root:
            root = parent[root]
        while parent[x] != root:
            parent[x], x = root, parent[x]
        return root

    for i, j in zip(pairs_a, pairs_b):
        if sim(meanings[i], meanings[j]):
            parent.setdefault(i, i)
            parent.setdefault(j, j)
            ri, rj = find(i), find(j)
            if ri != rj:
                parent[ri] = rj
    return sum(1 for x in parent if parent[x] == x)


def cluster_contrast_test(entries: Sequence[Entry], rules: RuleSet, k: int, sim: Sim, flag: str,
                          n_shuffles: int, rng: random.Random, n_boot: int = 999) -> ContrastResult:
    """flag_contrast_test, counting clusters instead of similar pairs.

    In the returned ContrastResult, observed_flagged / observed_unflagged hold
    the observed cluster counts and chance_flagged / chance_unflagged the mean
    cluster counts over the shuffles. form_pairs_* still hold the number of
    form pairs (not clusters). Rates, pooled rate and the Poisson null are as
    in flag_contrast_test, with clusters in place of pairs.
    """
    is_flagged = [flag in e.flags for e in entries]
    fl_idx = [n for n, f in enumerate(is_flagged) if f]
    un_idx = [n for n, f in enumerate(is_flagged) if not f]
    if not fl_idx or not un_idx:
        raise ValueError("cluster_contrast_test needs entries both with and without the flag")
    n_fl, n_un = len(fl_idx), len(un_idx)

    def group_pairs(idx: list[int]) -> tuple[list[int], list[int]]:
        fp = _form_pairs([entries[n].segments for n in idx], rules, k)
        return [idx[p[0]] for p in fp], [idx[p[1]] for p in fp]

    fa, fb = group_pairs(fl_idx)
    ua, ub = group_pairs(un_idx)
    meanings = [e.meaning for e in entries]
    groups = _groups([(e.stratum, f) for e, f in zip(entries, is_flagged)])

    obs_fl = _count_clusters(fa, fb, meanings, sim)
    obs_un = _count_clusters(ua, ub, meanings, sim)
    tot_fl = tot_un = 0
    for _ in range(n_shuffles):
        m = _shuffled(meanings, groups, rng)
        tot_fl += _count_clusters(fa, fb, m, sim)
        tot_un += _count_clusters(ua, ub, m, sim)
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
