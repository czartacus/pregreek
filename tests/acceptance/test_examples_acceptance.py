"""Tests for the example-group parser (pregreek.examples). Written by the coordinator.

The Greek here is ordinary vocabulary chosen for the tests, not material from
any source being studied.
"""
from pregreek.examples import COLUMNS, parse_group, validate_rows


def spellings(text):
    return [f.spelling for f in parse_group(text)]


def segments(text):
    return [" ".join(f.segments) for f in parse_group(text)]


def test_members_are_split_on_slash_and_colon():
    assert spellings("θάλασσα / θάλαττα") == ["θάλασσα", "θάλαττα"]
    assert spellings("λόγος : λέγω : λογίζομαι") == ["λόγος", "λέγω", "λογίζομαι"]
    assert segments("θάλασσα / θάλαττα") == ["th a l a s s a", "th a l a t t a"]


def test_stems_and_endings():
    forms = parse_group("λογ- / λεγ-")
    assert [f.spelling for f in forms] == ["λογ", "λεγ"]
    assert all(f.is_stem for f in forms)
    # a genitive ending printed after the word is dropped
    assert spellings("φύλαξ -κος / φυλακή") == ["φύλαξ", "φυλακή"]


def test_optional_letters_give_both_forms():
    assert spellings("κόρ(ρ)η / κούρη") == ["κόρη", "κόρρη", "κούρη"]
    assert spellings("(ἀ)στήρ") == ["στήρ", "ἀστήρ"]


def test_tags_and_marks_are_ignored():
    assert spellings("λύκος (ῡ) / λύκη") == ["λύκος", "λύκη"]
    assert spellings("*λύκος / λύκη?") == ["λύκος", "λύκη"]
    # the same form is not listed twice
    assert spellings("λύκος / λύκος") == ["λύκος"]


def test_unconvertible_forms_are_kept_with_the_reason():
    forms = parse_group("λύκος / λυ̣κος")
    assert forms[0].segments and forms[0].error == ""
    assert forms[1].segments == () and forms[1].error


def test_validate_rows(tmp_path):
    good = tmp_path / "good.csv"
    good.write_text(
        ",".join(COLUMNS) + "\n"
        "5.1,14,1,example,θάλασσα / θάλαττα,0\n"
        "5.1,14,2,formula,π/β,0\n"
        "C2,26,1,formula,-αβ-,1\n",
        encoding="utf-8",
    )
    assert validate_rows(good) == []
    bad = tmp_path / "bad.csv"
    bad.write_text(
        ",".join(COLUMNS) + "\n"
        "5.1,14,1,example,no greek here,0\n"      # an example needs Greek
        "5.1,14,3,formula,π/β,0\n"                # item should be 2
        "7.1,14,1,formula,π/β,0\n"                # no such section
        "5.2,99,1,formula,π/β,2\n",               # bad page and doubt
        encoding="utf-8",
    )
    errors = validate_rows(bad)
    assert len(errors) >= 5


def test_a_whole_form_in_parentheses_is_a_member_of_the_group():
    # red-team finding R-002 F9: "X (Y)" used to lose Y
    assert spellings("λόγος (λέγω)") == ["λόγος", "λέγω"]
    assert spellings("λόγος (λέγω, λογίζομαι) / λύκος") == ["λόγος", "λέγω", "λογίζομαι", "λύκος"]
    assert spellings("λόγος (-ου)") == ["λόγος"]                 # an ending, not a form
    assert len(parse_group("λό(γ)ος")) == 2                      # optional letter: still two forms of one member
