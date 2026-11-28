from pathlib import Path

import pytest

from tools.sources_schema import COLUMNS, validate

ROOT = Path(__file__).resolve().parent.parent
HEADER = ",".join(COLUMNS)

GOOD = (
    "lex1,Some Lexicon,full_lexicon,https://example.org/lex,XML,"
    "CC BY-SA 4.0,https://example.org/licence,1.0,2026-11-28,open,"
)


def write(tmp_path, *lines):
    path = tmp_path / "t.csv"
    path.write_text("\n".join([HEADER, *lines]) + "\n", encoding="utf-8")
    return path


def test_repo_sources_table_is_valid():
    assert validate(ROOT / "data" / "sources.csv") == []


@pytest.mark.parametrize("path", sorted((ROOT / "scout").glob("*.csv")), ids=lambda p: p.name)
def test_scout_outputs_are_valid(path):
    assert validate(path) == []


def test_good_row_passes(tmp_path):
    assert validate(write(tmp_path, GOOD)) == []


def test_empty_table_passes(tmp_path):
    assert validate(write(tmp_path)) == []


def test_wrong_header_fails(tmp_path):
    path = tmp_path / "t.csv"
    path.write_text("id,name\nx,y\n", encoding="utf-8")
    assert validate(path)


@pytest.mark.parametrize(
    "bad",
    [
        # open without licence
        "a,N,full_lexicon,https://e.org,XML,,https://e.org/l,1,2026-11-28,open,",
        # open without licence evidence
        "a,N,full_lexicon,https://e.org,XML,CC0,,1,2026-11-28,open,",
        # open without format
        "a,N,full_lexicon,https://e.org,,CC0,https://e.org/l,1,2026-11-28,open,",
        # unknown without notes
        "a,N,substrate_set,https://e.org,,,,,2026-11-28,unknown,",
        # bad role
        "a,N,dictionary,https://e.org,,,,,2026-11-28,unknown,why",
        # bad status
        "a,N,other,https://e.org,,,,,2026-11-28,maybe,why",
        # bad date
        "a,N,other,https://e.org,,,,,28/11/2026,unknown,why",
        # bad url
        "a,N,other,e.org,,,,,2026-11-28,unknown,why",
        # bad id
        "A 1,N,other,https://e.org,,,,,2026-11-28,unknown,why",
        # short row
        "a,N,other",
    ],
)
def test_bad_rows_fail(tmp_path, bad):
    assert validate(write(tmp_path, bad))


def test_duplicate_id_fails(tmp_path):
    assert validate(write(tmp_path, GOOD, GOOD))
