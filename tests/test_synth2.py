"""Unit tests for pregreek.synth2 and tools.permissiveness helpers (task T-015)."""
from pathlib import Path

from pregreek.rewrite import RewriteSet, load
from pregreek.synth2 import Synth2Config, _apply, _overlap, generate2
from tools.permissiveness import SETTING_NAMES, derive_seed, make_relation, rule_sets, wilson

ROOT = Path(__file__).resolve().parent.parent
RULES = load(ROOT / "rules" / "beekes2007.json")
SMALL = dict(n_flagged=60, n_unflagged=240, n_clusters=20, cluster_size=4)


def test_apply_and_overlap():
    s = ("a", "b", "c", "d")
    assert _apply(s, [(1, 2, ("x", "y")), (3, 4, ())]) == ("a", "x", "y", "c")
    assert _apply(s, [(0, 0, ("q",))]) == ("q", "a", "b", "c", "d")
    assert _overlap((0, 2, ()), (1, 3, ()))
    assert not _overlap((0, 1, ()), (1, 2, ()))
    assert _overlap((1, 1, ("a",)), (1, 1, ("b",)))


def test_deterministic_and_distinct():
    cfg = Synth2Config(seed=11, variant_flagged=0.3, family_unflagged=0.1, two_step_share=0.4, **SMALL)
    a, b = generate2(cfg, RULES), generate2(cfg, RULES)
    assert [e.segments for e in a.entries] == [e.segments for e in b.entries]
    assert a.variant_pairs == b.variant_pairs
    assert len({e.segments for e in a.entries}) == len(a.entries)
    assert all(len(s) >= 2 for s in a.stems)


def test_no_variants_without_extended_rules_available():
    # a rule set with nothing in it can plant nothing, and must not crash
    lex = generate2(Synth2Config(seed=2, variant_flagged=0.5, **SMALL), RewriteSet("none", ()))
    assert lex.variant_pairs == () and len(lex.entries) == 300


def test_settings_and_helpers():
    assert len(SETTING_NAMES) == 12 and len(set(SETTING_NAMES)) == 12
    sets = rule_sets(RULES)
    assert len(sets["literal"].rules) < len(sets["all"].rules)
    rel = make_relation("literal-ending-k2", sets)
    assert rel.k == 2 and rel.endings and rel.drop == 0
    assert make_relation("all-trim3-k1", sets).drop == 3
    assert derive_seed("a", "b", 1) == derive_seed("a", "b", 1) != derive_seed("a", "b", 2)
    lo, hi = wilson(5, 10)
    assert 0.2 < lo < 0.5 < hi < 0.8
    assert wilson(0, 0) is None
