"""Unit tests for pregreek.contrast3 (task T-018)."""
import random

import pytest

from pregreek.contrast3 import _count_clusters, cluster_contrast_test
from pregreek.model import Entry, RuleSet
from pregreek.stats import flag_contrast_test

RULES = RuleSet("pb", classes=(frozenset({"p", "b", "m"}),))
SAME = lambda a, b: a == b


def entry(n, text, meaning, flagged):
    return Entry(id=f"w{n}", segments=tuple(text.split()), meaning=meaning, stratum="",
                 flags=frozenset({"f"} if flagged else set()))


def lexicon():
    words = [
        ("p a t a", 0, True), ("b a t a", 0, True), ("m a t a", 0, True),
        ("p o l i", 1, True), ("b o l i", 1, True),
        ("s u n e", 4, True), ("t i r o", 5, True),
        ("p a n u", 6, False), ("b a n u", 6, False),
        ("k e l o", 7, False), ("d i s a", 8, False), ("r o m e", 9, False),
    ]
    return [entry(n, *w) for n, w in enumerate(words)]


def test_count_clusters_helper():
    # edges 0-1, 1-2, 0-2 (one set), 3-4 (another), 5-6 not similar
    a, b = [0, 1, 0, 3, 5], [1, 2, 2, 4, 6]
    m = [0, 0, 0, 1, 1, 2, 3, 9]
    assert _count_clusters(a, b, m, SAME) == 2
    assert _count_clusters([], [], m, SAME) == 0
    # chain 0-1-2-3 is one cluster
    assert _count_clusters([0, 1, 2], [1, 2, 3], [5, 5, 5, 5], SAME) == 1


def test_known_cluster_and_pair_counts():
    e = lexicon()
    pairs = flag_contrast_test(e, RULES, 1, SAME, "f", 9, random.Random(0), n_boot=19)
    cl = cluster_contrast_test(e, RULES, 1, SAME, "f", 9, random.Random(0), n_boot=19)
    assert pairs.observed_flagged == 4 and cl.observed_flagged == 2
    assert pairs.observed_unflagged == 1 and cl.observed_unflagged == 1
    assert cl.form_pairs_flagged == pairs.form_pairs_flagged
    assert (cl.n_flagged, cl.n_unflagged) == (7, 5)


def test_reproducible_and_seed_sensitive():
    e = lexicon()
    a = cluster_contrast_test(e, RULES, 1, SAME, "f", 19, random.Random(3), n_boot=49)
    b = cluster_contrast_test(e, RULES, 1, SAME, "f", 19, random.Random(3), n_boot=49)
    c = cluster_contrast_test(e, RULES, 1, SAME, "f", 19, random.Random(4), n_boot=49)
    assert a == b
    assert a.null != c.null


def test_needs_both_groups():
    e = [x for x in lexicon() if "f" in x.flags]
    with pytest.raises(ValueError):
        cluster_contrast_test(e, RULES, 1, SAME, "f", 5, random.Random(0), n_boot=9)


def test_p_value_in_range():
    r = cluster_contrast_test(lexicon(), RULES, 1, SAME, "f", 19, random.Random(0), n_boot=99)
    assert 0 < r.p_value <= 1 and len(r.null) == 99
