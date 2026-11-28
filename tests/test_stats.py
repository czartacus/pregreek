"""Fast unit tests for pregreek.stats."""
import random

import pytest

from pregreek.model import Entry, OptionalRule, RuleSet
from pregreek.stats import (
    flag_contrast_test,
    random_ruleset,
    shuffle_meanings,
    shuffle_test,
    specificity_test,
)

RULES = RuleSet("r", classes=(frozenset({"p", "b"}),))
GROUPS = (frozenset("pbtdkg"), frozenset("aeiou"))


def E(i, form, meaning, stratum="x", flags=()):
    return Entry(str(i), tuple(form), meaning, stratum, frozenset(flags))


def test_shuffle_meanings_strata_order_and_ids():
    entries = [E(0, "pa", 1, "A"), E(1, "ta", 2, "B"), E(2, "ka", 3, "A"), E(3, "sa", 4, "B")]
    out = shuffle_meanings(entries, random.Random(3))
    assert sorted(out[0::2]) == [1, 3] and sorted(out[1::2]) == [2, 4]
    # expected result by the spec, with the same rng
    rng = random.Random(3)
    a = [1, 3]; rng.shuffle(a)
    b = [2, 4]; rng.shuffle(b)
    assert out == [a[0], b[0], a[1], b[1]]


def test_shuffle_test_small_by_hand():
    # pa/ba related; ta/da not related (no class). meanings: pa,ba similar.
    entries = [E(0, "pa", 0), E(1, "ba", 0), E(2, "ta", 1), E(3, "ka", 2)]
    res = shuffle_test(entries, RULES, 1, lambda a, b: a == b, 9, random.Random(1))
    assert res.n_form_pairs == 1 and res.observed == 1
    assert len(res.null) == 9
    assert res.p_value == (1 + sum(n >= 1 for n in res.null)) / 10


def test_zero_shuffles():
    entries = [E(0, "pa", 0), E(1, "ba", 0)]
    res = shuffle_test(entries, RULES, 1, lambda a, b: a == b, 0, random.Random(1))
    assert res.null == () and res.p_value == 1.0


def test_random_ruleset_template_with_before_and_name():
    tmpl = RuleSet("t", (frozenset("pb"), frozenset("ae")),
                   (OptionalRule("o", frozenset("t"), "initial", frozenset("ao")),))
    rs = random_ruleset(tmpl, GROUPS, random.Random(2))
    assert rs.name == "random-of-t"
    assert rs.classes[0] <= GROUPS[0] and rs.classes[1] <= GROUPS[1]
    assert rs.optional[0].name == "o" and rs.optional[0].position == "initial"
    assert rs.optional[0].before <= GROUPS[1] and len(rs.optional[0].before) == 2
    assert random_ruleset(tmpl, GROUPS, random.Random(2)) == rs


def test_random_ruleset_no_reuse_across_classes():
    tmpl = RuleSet("t", (frozenset("pb"), frozenset("td")))
    for s in range(30):
        rs = random_ruleset(tmpl, GROUPS, random.Random(s))
        assert not (rs.classes[0] & rs.classes[1])


def test_random_ruleset_union_when_no_group_fits():
    tmpl = RuleSet("t", (frozenset("pa"),))
    rs = random_ruleset(tmpl, GROUPS, random.Random(0))
    assert len(rs.classes[0]) == 2 and rs.classes[0] <= GROUPS[0] | GROUPS[1]


def test_specificity_max_tries_and_shape():
    entries = [E(i, f, i % 3) for i, f in enumerate(["pa", "ba", "ta", "da", "ka", "ga", "pi", "bi"])]
    res = specificity_test(entries, RULES, 1, lambda a, b: a == b, GROUPS, 3, 5, random.Random(1),
                           pair_ratio=(0.0, 100.0))
    assert len(res.others) == len(res.rulesets) == 3
    assert res.n_candidates >= 3
    assert 0 < res.p_value <= 1
    with pytest.raises(RuntimeError):
        specificity_test(entries, RULES, 1, lambda a, b: a == b, GROUPS, 3, 5, random.Random(1),
                         pair_ratio=(50.0, 60.0), max_tries=10)


def test_flag_contrast_basics_and_errors():
    entries = [E(0, "pa", 0, flags="f"), E(1, "ba", 0, flags="f"),
               E(2, "pi", 1), E(3, "bi", 2), E(4, "ta", 3, flags="f"), E(5, "ti", 4)]
    res = flag_contrast_test(entries, RULES, 1, lambda a, b: a == b, "f", 19, random.Random(1))
    assert (res.n_flagged, res.n_unflagged) == (3, 3)
    assert (res.observed_flagged, res.observed_unflagged) == (1, 0)
    assert (res.form_pairs_flagged, res.form_pairs_unflagged) == (1, 1)
    assert 0 <= res.chance_flagged <= 1 and res.pooled_rate >= 0
    assert res.observed == pytest.approx(res.rate_flagged - res.rate_unflagged)
    assert len(res.null) == 999 and 0 < res.p_value <= 1
    small = flag_contrast_test(entries, RULES, 1, lambda a, b: a == b, "f", 0, random.Random(1), n_boot=7)
    assert small.chance_flagged == 0.0 and len(small.null) == 7
    with pytest.raises(ValueError):
        flag_contrast_test(entries, RULES, 1, lambda a, b: a == b, "nope", 5, random.Random(1))


def test_poisson_basics():
    from pregreek.stats import poisson
    rng = random.Random(5)
    assert poisson(rng, 0) == 0
    with pytest.raises(ValueError):
        poisson(rng, -1)
    xs = [poisson(random.Random(i), 60.0) for i in range(400)]
    assert abs(sum(xs) / 400 - 60) < 2.5
