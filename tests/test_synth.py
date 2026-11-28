"""Unit tests for pregreek.synth (task T-006)."""
import time
from collections import Counter

import pytest

from pregreek.model import OptionalRule, RuleSet
from pregreek.reference import ref_distance
from pregreek.synth import (
    DEFAULT_TRUE_RULES,
    INVENTORY,
    STOPS,
    SynthConfig,
    generate,
)

SMALL = dict(n_inherited=400, n_substrate=100, n_clusters=50, cluster_size=4)


def lex(seed=3, **kw):
    return generate(SynthConfig(**{"seed": seed, **SMALL, **kw}))


def test_constants_exact():
    assert INVENTORY == ("p", "b", "ph", "t", "d", "th", "k", "g", "kh", "m", "n", "l", "r",
                         "s", "h", "a", "e", "i", "o", "u", "ē", "ō")
    assert STOPS == frozenset(INVENTORY[:9])
    r = DEFAULT_TRUE_RULES
    assert r.name == "synthetic-true"
    assert set(r.classes) == {frozenset("pb") | {"ph"}, frozenset("td") | {"th"},
                              frozenset("kg") | {"kh"}, frozenset("ae"), frozenset("ou")}
    assert [o.name for o in r.optional] == ["nasal_before_stop", "initial_a", "initial_s_before_stop"]
    assert r.optional[0].before == STOPS and r.optional[0].position == "any"
    assert r.optional[1].position == "initial" and r.optional[1].before is None
    assert r.optional[2].segments == frozenset({"s"}) and r.optional[2].before == STOPS


def test_ids_sequential():
    out = lex(family_rate=0.1, planted_rate=0.2, confound_rate=0.1)
    assert [e.id for e in out.entries] == [f"w{i:06d}" for i in range(len(out.entries))]


def test_total_count():
    out = lex(family_rate=0.1, planted_rate=0.2, confound_rate=0.1)
    assert len(out.entries) == 500 + 50 + 20 + 40


def test_determinism_full():
    kw = dict(family_rate=0.15, planted_rate=0.3, confound_rate=0.1, max_steps=2)
    a, b = lex(seed=9, **kw), lex(seed=9, **kw)
    assert a == b


def test_base_words_come_first_with_group_order():
    out = lex()
    assert all("inherited" in e.flags for e in out.entries[:400])
    assert all("substrate" in e.flags for e in out.entries[400:500])


def test_stratum_format_and_copy_of_pos_letter():
    out = lex(family_rate=0.2, planted_rate=0.3, confound_rate=0.1)
    for e in out.entries:
        assert e.stratum[0] in "NVA" and e.stratum[1] in "SML"
        n = len(e.segments)
        assert e.stratum[1] == ("S" if n <= 4 else "M" if n <= 6 else "L")
    for b, j in out.planted_pairs + out.confound_pairs + out.family_pairs:
        assert out.entries[b].stratum[0] == out.entries[j].stratum[0]


def test_pos_proportions():
    out = lex(n_inherited=3000, n_substrate=600, family_rate=0.0)
    c = Counter(e.stratum[0] for e in out.entries)
    n = sum(c.values())
    assert abs(c["N"] / n - 0.6) < 0.03
    assert abs(c["V"] / n - 0.25) < 0.03
    assert abs(c["A"] / n - 0.15) < 0.03


def test_base_word_shape():
    out = lex(family_rate=0.0)
    for e in out.entries:
        n = len(e.segments)
        assert 2 <= n <= 12
    lens = Counter(len(e.segments) for e in out.entries)
    assert lens[2] + lens[3] + lens[4] > 0.5 * len(out.entries)   # short words common


def test_at_most_one_derived_and_one_variant_per_base():
    out = lex(family_rate=0.5, planted_rate=0.8, confound_rate=0.5)
    for pairs in (out.family_pairs, out.planted_pairs, out.confound_pairs):
        bases = [b for b, _ in pairs]
        assert len(set(bases)) == len(bases)
        variants = [j for _, j in pairs]
        assert len(set(variants)) == len(variants)
    # derived words and variants are never bases
    all_variants = {j for _, j in out.family_pairs + out.planted_pairs + out.confound_pairs}
    for b, _ in out.family_pairs + out.planted_pairs + out.confound_pairs:
        assert b not in all_variants


def test_derived_unrelated_under_confound_rules_too():
    confound = RuleSet("c", classes=(frozenset({"i", "o", "u"}), frozenset({"l", "r"})),
                       optional=(OptionalRule("any_s", frozenset({"s", "h", "n"}), "any", None),))
    out = lex(family_rate=0.5, confound_rules=confound)
    for b, j in out.family_pairs:
        base, der = out.entries[b].segments, out.entries[j].segments
        assert ref_distance(base, der, DEFAULT_TRUE_RULES) is None
        assert ref_distance(base, der, confound) is None


def test_confound_variants_use_confound_rules():
    confound = RuleSet("c", classes=(frozenset({"l", "r"}), frozenset({"i", "e"})),
                       optional=(OptionalRule("h_any", frozenset({"h"}), "any", None),))
    out = lex(confound_rate=0.1, max_steps=2, confound_rules=confound)
    assert len(out.confound_pairs) == 40
    for b, j in out.confound_pairs:
        d = ref_distance(out.entries[b].segments, out.entries[j].segments, confound)
        assert d is not None and 1 <= d <= 2
        assert out.sim(out.entries[b].meaning, out.entries[j].meaning)


def test_planted_variants_use_optional_edits_sometimes():
    out = lex(planted_rate=1.0, max_steps=2)
    lengths = Counter(len(out.entries[j].segments) - len(out.entries[b].segments)
                      for b, j in out.planted_pairs)
    assert lengths[0] > 0 and (lengths[1] + lengths[-1]) > 0


def test_too_many_variants_raises():
    with pytest.raises(ValueError):
        lex(planted_rate=1.5)


def test_meaning_independent_of_form_group_means():
    # With nothing planted, the mean meaning must not depend on the first segment.
    out = lex(n_inherited=3000, n_substrate=600, n_clusters=100, family_rate=0.0)
    top = 100 * 4
    by_first = {}
    for e in out.entries:
        by_first.setdefault(e.segments[0], []).append(e.meaning)
    for seg, ms in by_first.items():
        if len(ms) >= 150:
            assert abs(sum(ms) / len(ms) - top / 2) < 0.2 * top, seg


def test_meaning_clusters_not_linked_to_form_when_nothing_planted():
    # Pairs of forms at distance 1 should be in the same cluster only at chance rate.
    out = lex(n_inherited=1200, n_substrate=300, n_clusters=40, family_rate=0.0)
    from pregreek.reference import ref_form_pairs
    forms = [e.segments for e in out.entries]
    pairs = ref_form_pairs(forms, DEFAULT_TRUE_RULES, 1)
    assert len(pairs) > 100
    same = sum(out.sim(out.entries[i].meaning, out.entries[j].meaning) for i, j, _ in pairs)
    assert abs(same / len(pairs) - 1 / 40) < 0.05


def test_speed_1650_entries():
    cfg = SynthConfig(seed=1, n_inherited=1320, n_substrate=330, n_clusters=100,
                      family_rate=0.0)
    t = time.perf_counter()
    out = generate(cfg)
    assert len(out.entries) == 1650
    assert time.perf_counter() - t < 2.0


def test_does_not_touch_global_random():
    import random
    random.seed(123)
    before = random.getstate()
    lex(planted_rate=0.2, confound_rate=0.1, family_rate=0.1)
    assert random.getstate() == before


def test_random_counts_is_deterministic_and_default_is_off():
    from pregreek.synth import SynthConfig, generate
    assert SynthConfig(seed=1).random_counts is False
    kw = dict(seed=3, n_inherited=200, n_substrate=60, n_clusters=20, planted_rate=0.2, confound_rate=0.1,
              random_counts=True)
    assert generate(SynthConfig(**kw)).entries == generate(SynthConfig(**kw)).entries
