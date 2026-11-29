import csv
import json
import subprocess
import sys
from pathlib import Path

from tools.meaning_report import wilson, build_report, build_markdown, parse_cap

ROOT = Path(__file__).resolve().parent.parent


def _write(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)


def _fixture(tmp_path):
    e = tmp_path / "e.csv"; x = tmp_path / "x.csv"
    _write(e, ["entry_id", "entry_type", "pos", "glosses"],
           [("a", "main", "noun", "trench, pit"), ("b", "main", "noun", "trench"), ("c", "main", "verb", "to dig"),
            ("d", "main", "noun", ""), ("e", "gloss", "noun", ""), ("f", "main", "noun", "")])
    _write(x, ["entry_id", "order", "kind", "label", "target_text", "target_key", "n_targets", "target_ids"],
           [("d", 0, "eq", "=", "", "", 1, "a"), ("e", 0, "gloss", "", "", "", 1, "c"),
            ("b", 0, "see", "", "", "", 1, "a"), ("c", 0, "see", "", "", "", 1, "a")])
    return e, x


def test_wilson():
    assert wilson(0, 0) == [None, None]
    lo, hi = wilson(50, 100)
    assert abs(lo - 0.4038) < 1e-3 and abs(hi - 0.5962) < 1e-3
    lo, hi = wilson(0, 10)
    assert lo == 0.0 and 0.25 < hi < 0.35


def test_parse_cap():
    assert parse_cap("none") is None and parse_cap("25") == 25


def test_counts_and_recall(tmp_path):
    e, x = _fixture(tmp_path)
    rep = build_report(e, x, [None, 1], 500, 3)
    full = rep["caps"]["none"]
    assert (full["with_own"], full["inherited_eq"], full["inherited_gloss"], full["without"]) == (3, 1, 1, 1)
    assert full["by_entry_type"]["gloss"]["inherited_gloss"] == 1
    assert full["recall_see_pairs"] == 2 and full["recall_see_similar"] == 1   # b~a share trench; c~a do not
    assert full["recall_pairs"] == 0 and full["recall"] is None
    one = rep["caps"]["1"]       # "trench" occurs in 2 entries and is dropped; b has nothing left
    assert (one["with_own"], one["inherited_eq"], one["inherited_gloss"], one["without"]) == (2, 1, 1, 2)
    assert one["recall_see_similar"] == 0
    assert full["random_pairs"] == 500 and one["random_rate"] <= full["random_rate"]
    assert [d["word"] for d in one["dropped_examples"]] == ["trench"]
    assert full["dropped_examples"] == []


def test_same_output_twice(tmp_path):
    e, x = _fixture(tmp_path)
    assert build_report(e, x, [None, 1], 300, 7) == build_report(e, x, [None, 1], 300, 7)


def test_command_line_and_markdown(tmp_path):
    e, x = _fixture(tmp_path)
    out, md = tmp_path / "o.json", tmp_path / "o.md"
    subprocess.run([sys.executable, "-m", "tools.meaning_report", "--entries", str(e), "--xrefs", str(x),
                    "--caps", "1", "none", "--pairs", "100", "--out", str(out), "--md", str(md)], cwd=ROOT, check=True)
    data = json.loads(out.read_text(encoding="utf-8"))
    assert list(data["caps"]) == ["1", "none"] and data["settings"]["pairs"] == 100
    text = md.read_text(encoding="utf-8")
    assert "same pairs are used for every cap" in text and text.count("\n| ") >= 3
