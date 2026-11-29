"""Own tests for pregreek.synth3 and tools.equated_study (task T-023)."""
import json
from collections import Counter
from pathlib import Path

import pytest

from pregreek.rewrite import load
from pregreek.synth3 import Synth3Config, generate3
from tools import equated_study as es

ROOT = Path(__file__).resolve().parent.parent
RULES = load(ROOT / "rules" / "beekes2007.json")
SMALL = dict(n_flagged=100, n_control=100, n_unlabelled=100)


def make(seed=5, **kw):
    return generate3(Synth3Config(seed=seed, **{**SMALL, **kw}), RULES)


def test_other_partners_respect_stem_length_and_novelty():
    lex = make(other=(.8, .8), partner_labelled=(0.0, 0.0))
    assert lex.links
    stems = Counter(lex.stems)
    for (i, j), t in zip(lex.links, lex.truth):
        assert t == "other" and len(lex.stems[j]) >= 3 and lex.stems[j] != lex.stems[i]
        assert stems[lex.stems[j]] == 1
        assert not lex.entries[j].flags


def test_synonyms_and_relatives_new_forms():
    lex = make(synonym=(.5, .5), relative=(.5, .5))
    words = [e.segments for e in lex.entries]
    assert len(set(words)) == len(words)
    for (i, j), t in zip(lex.links, lex.truth):
        assert (lex.stems[i] == lex.stems[j]) == (t == "relative")


def test_group_rates_differ_by_group():
    lex = make(seed=1, relative=(.9, .0))
    assert all(i < 100 for (i, _) in lex.links) and len(lex.links) > 50


def test_different_seeds_differ():
    assert make(seed=1, rule=(.3, .3)).entries != make(seed=2, rule=(.3, .3)).entries


def test_derive_seed_is_stable_and_distinct():
    assert es.derive_seed("null-equal", 3) == es.derive_seed("null-equal", 3)
    assert es.derive_seed("null-equal", 3) != es.derive_seed("null-equal", 4)
    assert es.derive_seed("null-equal", 3) != es.derive_seed("power-6-3", 3)
    assert es.derive_seed("null-equal", 3) == int.from_bytes(
        __import__("hashlib").sha256(b"null-equal|3").digest()[:8], "big")


def test_wilson():
    lo, hi = es.wilson(5, 100)
    assert lo < .05 < hi and es.wilson(0, 0) is None


def test_scenarios_match_the_card():
    assert len(es.SCENARIOS) == 10
    assert es.SCENARIOS["null-other-uneven"]["other"] == (.25, .05)
    assert es.SCENARIOS["power-10-5-noisy"]["more"] == (.3, .3)
    assert es.SCENARIOS["null-nothing"]["rule"] == (0.0, 0.0)


@pytest.fixture(scope="module")
def parts(tmp_path_factory):
    d = tmp_path_factory.mktemp("parts")
    paths = []
    for first in (0, 1, 2):
        p = d / f"p{first}.json"
        es.main(["--first-seed", str(first), "--seeds", "1", "--jobs", "1", "--raw-out", str(p)])
        paths.append(p)
    return d, paths


def merge(d, files, *extra):
    return es.main(["--merge", *map(str, files), *extra, "--out", str(d / "o.json"), "--md", str(d / "o.md")])


def test_merge_ok_and_refusals(parts):
    d, (p0, p1, p2) = parts
    merge(d, [p2, p0, p1], "--expect-first-seed", "0", "--expect-seeds", "3")
    data = json.loads((d / "o.json").read_text())
    assert data["config"]["seeds"] == 3 and data["config"]["shards"] == 3
    assert "chance_rule" in data["settings"]["all-ending-k2"]
    assert "How to read" in (d / "o.md").read_text()
    with pytest.raises(SystemExit):
        merge(d, [p0, p2])                                     # gap
    with pytest.raises(SystemExit):
        merge(d, [p0, p0])                                     # overlap
    with pytest.raises(SystemExit):
        merge(d, [p1, p2], "--expect-first-seed", "0")         # wrong start
    with pytest.raises(SystemExit):
        merge(d, [p0, p1], "--expect-seeds", "3")              # wrong count
    bad = json.loads(p1.read_text())
    bad["config"]["inputs"]["rules_sha256"] = "0"
    (d / "bad.json").write_text(json.dumps(bad))
    with pytest.raises(SystemExit):
        merge(d, [p0, d / "bad.json"])                         # different inputs
    bad["config"]["inputs"] = p1 and json.loads(p1.read_text())["config"]["inputs"]
    bad["config"]["alpha"] = 0.1
    (d / "bad2.json").write_text(json.dumps(bad))
    with pytest.raises(SystemExit):
        merge(d, [p0, d / "bad2.json"])                        # different settings
