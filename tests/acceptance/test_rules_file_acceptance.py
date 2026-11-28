"""Acceptance tests for the encoded rule list (task card T-013). Written by the coordinator.

These check the form of the file. Whether the encoding is a fair reading of
the source is checked separately by the coordinator against the source pages
(Gate 2, D-012) and against the source's own examples.
"""
import re
from pathlib import Path

import pytest

from pregreek.greek import SEGMENTS
from pregreek.rewrite import distance, load

ROOT = Path(__file__).resolve().parent.parent.parent
RULES = ROOT / "rules" / "beekes2007.json"
NOTES = ROOT / "rules" / "beekes2007-notes.md"

SECTION = re.compile(r"^(B3|B4|5\.(1[0-3]|[1-9])(\.[0-9]+[a-z]?)?|6\.[1-5](\.[0-9]+[a-z]?)?)$")

pytestmark = pytest.mark.skipif(not RULES.exists(), reason="rule list not encoded yet")


@pytest.fixture(scope="module")
def rules():
    return load(RULES)


def test_loads_and_is_not_trivial(rules):
    assert rules.name == "beekes2007"
    assert len(rules.rules) >= 60


def test_names_sections_and_segments(rules):
    names = [r.name for r in rules.rules]
    assert len(set(names)) == len(names)
    inventory = set(SEGMENTS)
    for r in rules.rules:
        assert SECTION.match(r.section), (r.name, r.section)
        body = r.name[2:] if r.name.startswith("x:") else r.name
        assert body.startswith(r.section + " "), r.name
        used = set(r.left) | set(r.right) | set(r.before or ()) | set(r.after or ())
        assert used <= inventory, (r.name, sorted(used - inventory))


def test_core_sections_are_present(rules):
    sections = {r.section.split(".")[0] + "." + r.section.split(".")[1] if r.section[0].isdigit() else r.section
                for r in rules.rules}
    for needed in ("B3", "B4", "5.1", "5.2", "5.3", "5.4", "5.5", "5.6", "5.7", "5.8", "5.9", "5.10", "5.11", "6.1"):
        assert needed in sections, needed


def test_literal_rules_exist_without_the_extended_ones(rules):
    literal = [r for r in rules.rules if not r.name.startswith("x:")]
    assert len(literal) >= 50


def test_a_few_alternations_everyone_agrees_are_stated(rules):
    def f(text):
        return tuple(text.split())

    # 5.1: voiceless, voiced and aspirated stops of one place alternate
    assert distance(f("p a"), f("b a"), rules) == 1
    assert distance(f("k a"), f("kh a"), rules) == 1
    assert distance(f("t a"), f("d a"), rules) == 1
    # 5.2: a nasal may appear before a stop
    assert distance(f("a t a"), f("a n t a"), rules) == 1
    assert distance(f("a p a"), f("a m p a"), rules) == 1
    # identical forms are at distance 0
    assert distance(f("l o g o s"), f("l o g o s"), rules) == 0


def test_notes_exist_and_do_not_quote_greek_words():
    text = NOTES.read_text(encoding="utf-8")
    assert "|" in text and len(text) > 500
    # formulas in segment names only: no Greek script in the notes or the rule file
    greek = re.compile(r"[Ͱ-Ͽἀ-῿]")
    assert not greek.search(text)
    assert not greek.search(RULES.read_text(encoding="utf-8"))
