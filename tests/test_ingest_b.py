import csv
import xml.etree.ElementTree as ET

from ingest import lsj_b


def test_clean_helpers():
    assert lsj_b.collapse("  a \n b  ") == "a b"
    assert lsj_b.clean(" x ,; ") == "x"


def test_spelling_rules():
    assert lsj_b._spelling("")["status"] == "empty"
    assert lsj_b._spelling("a)ll' h)/,")["status"] == "multiword"
    s = lsj_b._spelling("-w=s")
    assert s["status"] == "affix" and s["beta"] == "w=s"
    s = lsj_b._spelling("a)gleu<ki>ta/s:")
    assert s["bracketed"] == "1" and s["beta"] == "a)gleukita/s"
    assert lsj_b._spelling("*zeu/s")["capital"] == "1"
    assert lsj_b._spelling("xϟ")["status"] == "unsupported"


def test_pos_rules():
    assert lsj_b._pos("*a", [], [], []) == "name"
    assert lsj_b._pos("le/gw2", [], [], []) == "verb"
    assert lsj_b._pos("x", ["Adj."], ["o("], []) == "adj"
    assert lsj_b._pos("x", [], [], ["on"]) == "adj"
    assert lsj_b._pos("de/xomai", [], [], []) == "verb"
    assert lsj_b._pos("pa=s", [], [], []) == "unknown"


def test_local_lookup_stops_at_next_orth():
    e = ET.fromstring(
        "<e><orth>a</orth><x><tr>one</tr></x><orth>b</orth><tr>two;</tr></e>")
    o = list(e.iter("orth"))
    assert lsj_b._local(o[0], e, "tr") == "one"
    assert lsj_b._local(o[1], e, "tr") == "two"
    assert lsj_b._local(o[0], e, "foreign") == ""


def test_ingest_small(tmp_path):
    d = tmp_path / "in"
    d.mkdir()
    (d / "grc.lsj.perseus-eng10.xml").write_text(
        '<T><entryFree id="b" key="x"><orth>x</orth></entryFree></T>', encoding="utf-8")
    (d / "grc.lsj.perseus-eng2.xml").write_text(
        '<T><entryFree id="a" key="le/gw1"><orth>le/gw</orth></entryFree></T>', encoding="utf-8")
    out = tmp_path / "out"
    assert lsj_b.ingest(d, out) == {"entries": 2, "forms": 2}
    rows = list(csv.DictReader(open(out / "entries.csv", encoding="utf-8")))
    assert [r["entry_id"] for r in rows] == ["a", "b"]
    assert rows[0]["homograph"] == "1" and rows[0]["pos"] == "verb"
