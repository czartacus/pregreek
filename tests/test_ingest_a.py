"""Unit tests for ingest.lsj_a (builder A, task card T-010)."""
import xml.etree.ElementTree as ET

from ingest.lsj_a import clean, collapse, entry_row, form_rows, part_of_speech, spell


def _entry(xml):
    return ET.fromstring(xml)


def test_collapse_and_clean():
    assert collapse("  a \n\t b  ") == "a b"
    assert clean(" step by step, ") == "step by step"
    assert clean("Zeus.") == "Zeus"
    assert clean("a;:") == "a"


def test_homograph_from_trailing_digits():
    row = entry_row(_entry('<entryFree id="x" key="le/gw2" type="main"/>'), "2")
    assert row["homograph"] == "2"
    row = entry_row(_entry('<entryFree id="x" key="le/gw" type="main"/>'), "2")
    assert row["homograph"] == ""


def test_missing_attributes_are_empty():
    row = entry_row(_entry("<entryFree/>"), "7")
    assert row["entry_id"] == "" and row["key"] == "" and row["entry_type"] == ""
    assert row["pos"] == "unknown" and row["file_no"] == "7"


def _pos(*labels):
    return [ET.fromstring("<pos>%s</pos>" % label) for label in labels]


def test_pos_rules_in_order():
    assert part_of_speech("*zeu/s", _pos("Adj."), "o(", "on") == "name"
    assert part_of_speech("a)", _pos("Subst."), "", "") == "noun"
    assert part_of_speech("a)", _pos("Pron.", "Adv."), "", "") == "adv"
    assert part_of_speech("a)", _pos("Pron."), "o(", "") == "noun"
    assert part_of_speech("a)", [], "", "on") == "adj"
    assert part_of_speech("le/gw2", [], "", "") == "verb"
    assert part_of_speech("de/xomai", [], "", "") == "verb"
    assert part_of_speech("ti/qhmi", [], "", "") == "verb"
    assert part_of_speech("tetra/ϟonta", [], "", "") == "unknown"


def test_pos_tags_only_direct_children():
    row = entry_row(
        _entry('<entryFree key="a)"><sense><pos>Adj.</pos></sense><pos>Adv.</pos></entryFree>'),
        "1",
    )
    assert row["pos_tags"] == "Adv." and row["pos"] == "adv"


def test_gloss_and_glosses_use_document_order():
    row = entry_row(
        _entry(
            "<entryFree><sense><tr> one, </tr><tr>two</tr></sense>"
            "<sense><tr>three</tr><tr>four</tr><tr>five</tr><tr>six</tr></sense></entryFree>"
        ),
        "1",
    )
    assert row["gloss"] == "one"
    assert row["n_tr"] == "6"
    assert row["glosses"] == "one | two | three | four | five"


def test_authors_and_dialects_are_distinct_in_order():
    row = entry_row(
        _entry(
            "<entryFree><bibl><author>B.</author></bibl><bibl><author>A.</author></bibl>"
            "<bibl><author>B.</author></bibl>"
            '<gramGrp><gram type="dialect">Att.</gram></gramGrp>'
            '<gram type="other">x</gram><gram type="dialect">Att.</gram></entryFree>'
        ),
        "1",
    )
    assert row["authors"] == "B.|A."
    assert row["dialects"] == "Att."
    assert row["n_bibl"] == "3"


def test_spell_statuses():
    assert spell("")["status"] == "empty"
    assert spell("a)-")["status"] == "affix"
    assert spell("a)ll' h)/,")["status"] == "multiword"
    assert spell("tetra/ϟonta")["status"] == "unsupported"
    assert spell("tetra/ϟonta")["error"] != ""
    ok = spell("*zeu/s:")
    assert ok["status"] == "ok" and ok["capital"] == "1" and ok["hyphenated"] == "*zeu/s"
    assert ok["segments"] == "zd eu s"


def test_spell_bracket_and_hyphen_fields():
    b = spell("a)gleu<ki>ta/s:")
    assert b["bracketed"] == "1" and b["hyphenated"] == "a)gleukita/s" and b["beta"] == "a)gleukita/s"
    h = spell("ti/-qhmi")
    assert h["hyphenated"] == "ti/-qhmi" and h["beta"] == "ti/qhmi" and h["bracketed"] == "0"


def test_empty_spelling_keeps_capital_and_bracketed_zero():
    e = spell("")
    assert (e["capital"], e["bracketed"]) == ("0", "0")
    assert all(e[k] == "" for k in ("hyphenated", "beta", "unicode", "canonical", "segments", "error"))


def test_local_walk_stops_at_next_orth_and_nested_parent():
    el = _entry(
        "<entryFree id='e' key='k'>"
        "<orth>a</orth>, <foreign>f1</foreign>"
        "<sense><tr>inside</tr><orth>b</orth><tr>after nested</tr></sense>"
        "<orth>c</orth><tr>not reached</tr>"
        "</entryFree>"
    )
    rows = {r["form_id"]: r for r in form_rows(el, "e", "", "k")}
    assert rows["e.0"]["local_foreign"] == "f1"
    assert rows["e.0"]["local_tr"] == "inside"
    assert rows["e.1"]["nested"] == "1"
    assert rows["e.1"]["local_tr"] == "after nested"
    assert rows["e.2"]["local_tr"] == "not reached"  # direct tr after c, which is not a stop
    stop = _entry("<entryFree id='s' key='k'><orth>a</orth><orth>b</orth><tr>x</tr></entryFree>")
    srows = {r["form_id"]: r for r in form_rows(stop, "s", "", "k")}
    assert srows["s.0"]["local_tr"] == ""   # the walk stops at the next orth
    assert srows["s.1"]["local_tr"] == "x"
