import json
import random

import pytest

from pregreek.model import OptionalRule, RuleSet
from pregreek.reference import ref_distance, ref_form_pairs
from pregreek.rules import (
    distance, dump_ruleset, form_pairs, load_ruleset, ruleset_from_dict, ruleset_to_dict,
)


def test_segment_both_in_class_and_optional():
    # a ~ e substitute, and a is optional: forms "a t" / "e t" / "t" must all be found
    rules = RuleSet("x", (frozenset({"a", "e"}),), (OptionalRule("oa", frozenset({"a"}), "any", None),))
    forms = [("a", "t"), ("e", "t"), ("t",)]
    assert form_pairs(forms, rules, 2) == ref_form_pairs(forms, rules, 2)
    assert form_pairs(forms, rules, 2) == [(0, 1, 1), (0, 2, 1)]


def test_random_small_alphabet_against_reference():
    rng = random.Random(5)
    alpha = ("a", "e", "p", "b", "t")
    for _ in range(150):
        classes, pool = [], list(alpha)
        rng.shuffle(pool)
        for _ in range(rng.randint(0, 2)):
            if len(pool) >= 2:
                classes.append(frozenset(pool[:2]))
                pool = pool[2:]
        opt = tuple(
            OptionalRule(f"o{n}", frozenset(rng.sample(alpha, rng.randint(1, 2))),
                         rng.choice(["initial", "any"]),
                         rng.choice([None, frozenset(rng.sample(alpha, 2))]))
            for n in range(rng.randint(0, 3))
        )
        rules = RuleSet("r", tuple(classes), opt)
        forms = [tuple(rng.choice(alpha) for _ in range(rng.randint(0, 4))) for _ in range(40)]
        for k in (1, 3):
            assert form_pairs(forms, rules, k) == ref_form_pairs(forms, rules, k)
        for a in forms[:10]:
            for b in forms[:10]:
                assert distance(a, b, rules) == ref_distance(a, b, rules)


def test_no_forms():
    assert form_pairs([], RuleSet("e"), 2) == []


def test_round_trip_preserves_order_and_before(tmp_path):
    rules = RuleSet("n", (frozenset({"p", "b"}), frozenset({"a", "e"})),
                    (OptionalRule("z", frozenset({"s"}), "initial", frozenset({"t", "p"})),
                     OptionalRule("y", frozenset({"a"}), "any", None)))
    d = ruleset_to_dict(rules)
    assert d["optional"][0]["before"] == ["p", "t"]
    assert d["optional"][1]["before"] is None
    assert ruleset_from_dict(json.loads(json.dumps(d))) == rules
    path = tmp_path / "r.json"
    dump_ruleset(rules, path)
    assert path.read_text(encoding="utf-8").endswith("\n")
    assert load_ruleset(path) == rules


def test_non_ascii_written_unescaped(tmp_path):
    rules = RuleSet("g", (frozenset({"ē", "e"}),))
    path = tmp_path / "r.json"
    dump_ruleset(rules, path)
    assert "ē" in path.read_text(encoding="utf-8")


@pytest.mark.parametrize("bad", [
    {"name": "x", "classes": []},
    {"name": "x", "classes": [], "optional": [{"name": "o", "segments": ["a"], "position": "any"}]},
    {"name": "x", "classes": [], "optional": [{"name": "o", "segments": ["a"], "position": "any", "before": None, "z": 1}]},
    {"name": "x", "classes": [["a"]], "optional": []},
    {"name": "x", "classes": [], "optional": [{"name": "o", "segments": ["a"], "position": "middle", "before": None}]},
    {"name": "x", "classes": [], "optional": [{"name": "o", "segments": ["a"], "position": "any", "before": []}]},
    {"name": "x", "classes": [], "optional": [{"name": "o", "segments": [], "position": "any", "before": None}]},
])
def test_bad_dicts_rejected(bad):
    with pytest.raises(ValueError):
        ruleset_from_dict(bad)
