"""Unit tests for pregreek.pairs2 (T-014)."""
import random

from pregreek.model import Entry
from pregreek.pairs2 import related_pairs
from pregreek.rewrite import Relation, Rewrite, RewriteSet, ref_related_pairs
from pregreek.stats import flag_contrast_test, shuffle_test


def f(text):
    return tuple(text.split())


def rs(*rules):
    return RewriteSet("t", tuple(rules))


def test_conditions_are_not_applied_during_candidate_generation():
    # a p t ~ z b t needs two rewrites; conditions are read on the two original forms.
    rules = rs(Rewrite("pb", ("p",), ("b",), after=frozenset({"a", "z"})), Rewrite("az", ("a",), ("z",)))
    forms = [f("a p t"), f("z b t"), f("a b t"), f("z p t")]
    for k in (1, 2):
        rel = Relation(rules, k=k, drop=0)
        got = related_pairs(forms, rel)
        assert got == ref_related_pairs(forms, rel)
    rel = Relation(rules, k=2, drop=0)
    assert (0, 1, 2) in related_pairs(forms, rel)


def test_both_directions_and_insertions_at_ends():
    rules = rs(Rewrite("ins", (), ("s",)))
    forms = [f("a t"), f("s a t"), f("a t s"), f("a s t"), f("s a t s")]
    for k in (1, 2):
        rel = Relation(rules, k=k, drop=0)
        assert related_pairs(forms, rel) == ref_related_pairs(forms, rel)
    rel1 = Relation(rules, k=1, drop=0)
    got = {(i, j) for i, j, _ in related_pairs(forms, rel1)}
    assert (0, 1) in got and (0, 2) in got and (0, 3) in got


def test_one_against_two_and_doubled_consonants():
    rules = rs(Rewrite("k/sk", ("k",), ("s", "k")), Rewrite("tt/t", ("t", "t"), ("t",)),
               Rewrite("kt/ks", ("k", "t"), ("ks",)))
    forms = [f("a k a"), f("a s k a"), f("a t t a"), f("a t a"), f("a ks a"), f("a k t a")]
    for k in (1, 2):
        rel = Relation(rules, k=k, drop=0)
        assert related_pairs(forms, rel) == ref_related_pairs(forms, rel)
    assert (2, 3, 1) in related_pairs(forms, Relation(rules, 1, 0))
    assert (4, 5, 1) in related_pairs(forms, Relation(rules, 1, 0))


def test_drop_zero_distance_means_unrelated_and_shared_stem():
    rules = rs(Rewrite("pb", ("p",), ("b",)))
    forms = [f("k a p o s"), f("k a p i s"), f("k a b i s"), f("k a p o s")]
    rel = Relation(rules, k=1, drop=2)
    got = related_pairs(forms, rel)
    assert got == ref_related_pairs(forms, rel)
    assert (0, 1, 1) not in got and (0, 3, 1) not in got
    assert (0, 2, 1) in got and (1, 2, 1) in got and (2, 3, 1) in got


def test_duplicates_expand_and_identical_never_pair():
    rules = rs(Rewrite("pb", ("p",), ("b",)))
    forms = [f("p a"), f("b a"), f("p a"), f("b a")]
    rel = Relation(rules, 1, 0)
    assert related_pairs(forms, rel) == [(0, 1, 1), (0, 3, 1), (1, 2, 1), (2, 3, 1)]


def test_k3_falls_back_to_reference():
    rules = rs(Rewrite("pb", ("p",), ("b",)))
    forms = [f("p p p"), f("b b b"), f("p b b")]
    rel = Relation(rules, 3, 0)
    assert related_pairs(forms, rel) == ref_related_pairs(forms, rel)
    assert (0, 1, 3) in related_pairs(forms, rel)


def test_random_small_alphabet_with_empty_sides_and_drop():
    alpha = ("a", "b", "c")
    rng = random.Random(4)
    for k in (1, 2):
        for drop in (0, 1, 3):
            for _ in range(12):
                rules = []
                for n in range(rng.randint(1, 5)):
                    left = tuple(rng.choice(alpha) for _ in range(rng.randint(0, 2)))
                    right = tuple(rng.choice(alpha) for _ in range(rng.randint(0, 2)))
                    if left == right:
                        continue
                    rules.append(Rewrite(f"r{n}", left, right, rng.choice(["any", "any", "initial", "final"]),
                                         frozenset({"a"}) if rng.random() < 0.2 else None))
                forms = [tuple(rng.choice(alpha) for _ in range(rng.randint(2, 5))) for _ in range(40)]
                rel = Relation(RewriteSet("r", tuple(rules)), k, drop)
                assert related_pairs(forms, rel) == ref_related_pairs(forms, rel)


def test_statistics_accept_a_relation():
    rules = rs(Rewrite("pb", ("p",), ("b",)))
    rel = Relation(rules, 1, 0)
    rng = random.Random(2)
    forms = [tuple(rng.choice("pbtak") for _ in range(rng.randint(2, 4))) for _ in range(120)]
    entries = [Entry(id=f"w{n}", segments=s, meaning=rng.randrange(10), stratum="N",
                     flags=frozenset({"x"} if n < 30 else set())) for n, s in enumerate(forms)]
    sim = lambda a, b: a == b
    res = shuffle_test(entries, rel, 99, sim, 9, random.Random(1))
    assert res.n_form_pairs == len(related_pairs(forms, rel))
    flag_contrast_test(entries, rel, 99, sim, "x", 9, random.Random(1), n_boot=19)
