"""Tests for rule format 2 (pregreek.rewrite). Written by the coordinator.

The key property: a rule set written in format 1 and converted to format 2
gives exactly the same distances as the format 1 reference.
"""
import random

import pytest

from pregreek.model import OptionalRule, RuleSet
from pregreek.reference import ref_distance
from pregreek.rewrite import Rewrite, RewriteSet, distance, dump, explain, from_dict, from_ruleset, load, to_dict

STOPS = frozenset({"p", "b", "ph", "t", "d", "th", "k", "g", "kh"})
INVENTORY = ("p", "b", "ph", "t", "d", "th", "k", "g", "kh", "m", "n", "l", "r", "s", "h",
             "a", "e", "i", "o", "u", "ē", "ō")


def f(text):
    return tuple(text.split())


def random_ruleset(rng):
    segs = list(INVENTORY)
    rng.shuffle(segs)
    classes = []
    for _ in range(rng.randint(0, 4)):
        size = rng.randint(2, 3)
        classes.append(frozenset(segs[:size]))
        segs = segs[size:]
    optional = []
    for n in range(rng.randint(0, 3)):
        members = frozenset(rng.sample(INVENTORY, rng.randint(1, 3)))
        position = rng.choice(["initial", "any"])
        before = None if rng.random() < 0.4 else frozenset(rng.sample(INVENTORY, rng.randint(1, 6)))
        optional.append(OptionalRule(f"o{n}", members, position, before))
    return RuleSet("random", tuple(classes), tuple(optional))


def test_format_2_agrees_with_format_1_on_random_rule_sets():
    rng = random.Random(42)
    small = ("p", "b", "m", "a", "e", "s", "t", "d")
    checked = related = 0
    for _ in range(400):
        old = random_ruleset(rng)
        new = from_ruleset(old)
        for _ in range(30):
            a = tuple(rng.choice(small) for _ in range(rng.randint(0, 5)))
            b = tuple(rng.choice(small) for _ in range(rng.randint(0, 5)))
            expected = ref_distance(a, b, old)
            assert distance(a, b, new) == expected, (a, b, old)
            checked += 1
            related += expected is not None
    # the comparison is not vacuous: several hundred of the pairs are related
    assert checked == 12_000 and related > 300


RULES = RewriteSet("hand", (
    Rewrite("p/b", ("p",), ("b",), section="5.1"),
    Rewrite("p/pt", ("p",), ("p", "t"), section="5.5"),
    Rewrite("kt/ks", ("k", "t"), ("ks",), section="5.5"),
    Rewrite("ps/sp", ("ps",), ("s", "p"), section="5.5"),
    Rewrite("sk/ss", ("s", "k"), ("s", "s"), section="5.5"),
    Rewrite("t/tt", ("t",), ("t", "t"), section="5.8"),
    Rewrite("nasal before stop", (), ("n",), before=STOPS, section="5.2"),
    Rewrite("s- before consonant", (), ("s",), position="initial", before=STOPS, section="5.9"),
    Rewrite("final -s", (), ("s",), position="final"),
    Rewrite("d/l after vowel", ("d",), ("l",), after=frozenset({"a", "e", "i", "o", "u"})),
))


@pytest.mark.parametrize(
    "a, b, expected",
    [
        ("l u p a", "l u p a", 0),
        ("l u p a", "l u b a", 1),
        ("l u p a", "l u p t a", 1),           # one segment against two
        ("l u b a", "l u p t a", None),        # rewrites do not chain on the same segment
        ("a k t a", "a ks a", 1),              # two against one
        ("o ps i", "o s p i", 1),              # metathesis written as a rule
        ("i s k a", "i s s a", 1),             # two against two
        ("a t a", "a t t a", 1),               # single against double
        ("a t a", "a t t t a", None),          # only one doubling per run
        ("l a t a", "l a n t a", 1),           # nasal before a stop
        ("l a l a", "l a n l a", None),        # not before a stop
        ("t a", "s t a", 1),                   # initial s before a stop
        ("a t a", "a s t a", None),            # s is not initial
        ("l a", "l a s", 1),                   # final condition
        ("l a", "l s a", None),
        ("a d a", "a l a", 1),                 # d/l after a vowel: holds in both forms
        ("d a", "l a", None),                  # nothing before the run
        ("l u p a", "l u b t a", None),
        ("p a t a", "b a t t a", 2),           # two rules, not overlapping
        ("", "s", 1),                          # final -s on a one-segment form
        ("", "", 0),
    ],
)
def test_hand_cases(a, b, expected):
    assert distance(f(a), f(b), RULES) == expected
    assert distance(f(b), f(a), RULES) == expected


def test_explain_names_the_rules_used():
    assert explain(f("p a t a"), f("b a t t a"), RULES) == ["p/b", "t/tt"]
    assert explain(f("l u p a"), f("l u p a"), RULES) == []
    assert explain(f("l u b a"), f("l u p t a"), RULES) is None
    used = explain(f("a k t a"), f("a ks a"), RULES)
    assert used == ["kt/ks"]


def test_explain_cost_matches_distance():
    rng = random.Random(3)
    small = ("p", "b", "t", "k", "ks", "ps", "s", "n", "a", "d", "l")
    for _ in range(3000):
        a = tuple(rng.choice(small) for _ in range(rng.randint(0, 5)))
        b = tuple(rng.choice(small) for _ in range(rng.randint(0, 5)))
        d = distance(a, b, RULES)
        used = explain(a, b, RULES)
        assert (used is None) == (d is None)
        if d is not None:
            assert len(used) == d
        assert distance(b, a, RULES) == d


def test_bad_rules_are_rejected():
    with pytest.raises(ValueError):
        Rewrite("empty", (), ())
    with pytest.raises(ValueError):
        Rewrite("same", ("p",), ("p",))
    with pytest.raises(ValueError):
        Rewrite("long", ("p", "t", "k", "s"), ("p",))
    with pytest.raises(ValueError):
        Rewrite("pos", ("p",), ("b",), position="medial")
    with pytest.raises(ValueError):
        Rewrite("ctx", ("p",), ("b",), before=frozenset())


def test_file_round_trip(tmp_path):
    assert from_dict(to_dict(RULES)) == RULES
    path = tmp_path / "rules.json"
    dump(RULES, path)
    assert load(path) == RULES
    first = path.read_bytes()
    dump(load(path), path)
    assert path.read_bytes() == first
    with pytest.raises(ValueError):
        from_dict({"name": "x", "rules": [{"name": "r"}]})
    with pytest.raises(ValueError):
        from_dict({"name": "x", "rules": [to_dict(RULES)["rules"][0]] * 2})   # duplicate names
