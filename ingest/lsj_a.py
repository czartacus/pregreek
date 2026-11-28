"""LSJ ingest, builder A (task card T-010).

Reads the Perseus LSJ XML files and writes entries.csv (one row per
<entryFree>) and forms.csv (one row per <orth>).  Standard library plus
pregreek.greek only.

    python3 -I tools/run_isolated.py ingest.lsj_a LSJ_DIR OUT_DIR
"""
import csv
import os
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from pregreek.greek import beta_to_unicode, normalise, to_segments

ENTRY_COLUMNS = [
    "entry_id", "file_no", "key", "homograph", "entry_type", "pos", "pos_tags", "gen", "itype",
    "gloss", "n_tr", "glosses", "authors", "n_bibl", "dialects", "etym", "n_orth", "n_sense",
]
FORM_COLUMNS = [
    "form_id", "entry_id", "orth_index", "nested", "entry_type", "key", "orth_raw", "status",
    "hyphenated", "beta", "capital", "bracketed", "unicode", "canonical", "segments",
    "local_tr", "local_foreign", "error",
]

FILE_RE = re.compile(r"^grc\.lsj\.perseus-eng([0-9]+)\.xml$")
POS_MAP = {"Adv.": "adv", "Adj.": "adj", "Subst.": "noun"}
BRACKETS_RE = re.compile(r"[<>\[\]]")


# ---------------------------------------------------------------- text helpers

def text_of(element):
    return "".join(element.itertext())


def collapse(text):
    return re.sub(r"\s+", " ", text).strip()


def clean(text):
    return collapse(text).rstrip(" ,;:.")


def _unique_join(values):
    """Distinct values, first appearance kept, joined with a bar."""
    return "|".join(dict.fromkeys(values))


# ---------------------------------------------------------------- files

def lsj_files(lsj_dir):
    """(N, file name) for each grc.lsj.perseus-eng<N>.xml, in numeric order of N."""
    found = []
    for name in os.listdir(lsj_dir):
        m = FILE_RE.match(name)
        if m:
            found.append((int(m.group(1)), m.group(1), name))
    found.sort(key=lambda t: t[0])
    return [(digits, name) for _, digits, name in found]


# ---------------------------------------------------------------- entries

def part_of_speech(key, direct_pos, gen, itype):
    if key.startswith("*"):
        return "name"
    for p in direct_pos:
        label = collapse(text_of(p))
        if label in POS_MAP:
            return POS_MAP[label]
    if gen:
        return "noun"
    if itype:
        return "adj"
    letters = re.sub(r"[^a-z]", "", re.sub(r"[0-9]+\Z", "", key))
    if letters.endswith(("w", "mai", "mi")):
        return "verb"
    return "unknown"


def entry_row(el, file_no):
    key = el.get("key", "")
    m = re.search(r"([0-9]+)\Z", key)
    homograph = m.group(1) if m else ""

    direct = list(el)
    direct_pos = [c for c in direct if c.tag == "pos"]
    pos_tags = "|".join(collapse(text_of(c)) for c in direct_pos)
    gen = "|".join(collapse(text_of(c)) for c in direct if c.tag == "gen")
    itype = "|".join(collapse(text_of(c)) for c in direct if c.tag == "itype")

    trs = list(el.iter("tr"))
    gloss = clean(text_of(trs[0])) if trs else ""
    glosses = " | ".join(clean(text_of(t)) for t in trs[:5])

    authors = _unique_join(collapse(text_of(a)) for a in el.iter("author"))
    dialects = _unique_join(
        collapse(text_of(g)) for g in el.iter("gram") if g.get("type") == "dialect"
    )
    etyms = list(el.iter("etym"))
    etym = collapse(text_of(etyms[0])) if etyms else ""

    return {
        "entry_id": el.get("id", ""),
        "file_no": file_no,
        "key": key,
        "homograph": homograph,
        "entry_type": el.get("type", ""),
        "pos": part_of_speech(key, direct_pos, gen, itype),
        "pos_tags": pos_tags,
        "gen": gen,
        "itype": itype,
        "gloss": gloss,
        "n_tr": str(len(trs)),
        "glosses": glosses,
        "authors": authors,
        "n_bibl": str(sum(1 for _ in el.iter("bibl"))),
        "dialects": dialects,
        "etym": etym,
        "n_orth": str(sum(1 for _ in el.iter("orth"))),
        "n_sense": str(sum(1 for _ in el.iter("sense"))),
    }


# ---------------------------------------------------------------- forms

def spell(orth_raw):
    """Status and conversion fields for one spelling (raw is already collapsed)."""
    out = {
        "status": "", "hyphenated": "", "beta": "", "capital": "0", "bracketed": "0",
        "unicode": "", "canonical": "", "segments": "", "error": "",
    }
    if orth_raw == "":
        out["status"] = "empty"
        return out

    cleaned = orth_raw.rstrip(" ,;:.").lstrip(" ")
    out["capital"] = "1" if cleaned.startswith("*") else "0"

    if " " in cleaned or "," in cleaned:
        out["status"] = "multiword"
        out["hyphenated"] = cleaned
        return out

    out["bracketed"] = "1" if BRACKETS_RE.search(cleaned) else "0"
    c2 = BRACKETS_RE.sub("", cleaned)
    out["hyphenated"] = c2
    beta = c2.replace("-", "")
    out["beta"] = beta

    if c2.startswith("-") or c2.endswith("-"):
        out["status"] = "affix"
        return out

    try:
        u = beta_to_unicode(beta)
        segs = to_segments(u)
        canon = normalise(u)
    except ValueError as exc:
        out["status"] = "unsupported"
        out["error"] = str(exc)
        return out

    out["status"] = "ok"
    out["unicode"] = u
    out["canonical"] = canon
    out["segments"] = " ".join(segs)
    return out


def local_text(orth, parent, tag):
    """Clean text of the first <tag> found after orth among its parent's children."""
    kids = list(parent)
    start = next(i for i, c in enumerate(kids) if c is orth)
    for child in kids[start + 1:]:
        if child.tag == "orth":
            break
        if child.tag == tag:
            return clean(text_of(child))
        for inner in child.iter(tag):
            return clean(text_of(inner))
    return ""


def form_rows(el, entry_id, entry_type, key):
    parents = {child: parent for parent in el.iter() for child in parent}
    rows = []
    for idx, orth in enumerate(el.iter("orth")):
        parent = parents[orth]
        orth_raw = collapse(text_of(orth))
        row = {
            "form_id": f"{entry_id}.{idx}",
            "entry_id": entry_id,
            "orth_index": str(idx),
            "nested": "0" if parent is el else "1",
            "entry_type": entry_type,
            "key": key,
            "orth_raw": orth_raw,
        }
        row.update(spell(orth_raw))
        row["local_tr"] = local_text(orth, parent, "tr")
        row["local_foreign"] = local_text(orth, parent, "foreign")
        rows.append(row)
    return rows


# ---------------------------------------------------------------- driver

def ingest(lsj_dir, out_dir):
    lsj_dir = Path(lsj_dir)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    n_entries = 0
    n_forms = 0
    with open(out_dir / "entries.csv", "w", newline="", encoding="utf-8") as ef, \
            open(out_dir / "forms.csv", "w", newline="", encoding="utf-8") as ff:
        ew = csv.DictWriter(ef, fieldnames=ENTRY_COLUMNS, lineterminator="\n")
        fw = csv.DictWriter(ff, fieldnames=FORM_COLUMNS, lineterminator="\n")
        ew.writeheader()
        fw.writeheader()
        for file_no, name in lsj_files(lsj_dir):
            root = ET.parse(lsj_dir / name).getroot()
            for el in root.iter("entryFree"):
                erow = entry_row(el, file_no)
                ew.writerow(erow)
                n_entries += 1
                for frow in form_rows(el, erow["entry_id"], erow["entry_type"], erow["key"]):
                    fw.writerow(frow)
                    n_forms += 1
    return {"entries": n_entries, "forms": n_forms}


def main(argv):
    if len(argv) != 2:
        raise SystemExit("usage: python3 -I tools/run_isolated.py ingest.lsj_a LSJ_DIR OUT_DIR")
    counts = ingest(argv[0], argv[1])
    print(f"entries: {counts['entries']} forms: {counts['forms']}")


if __name__ == "__main__":
    main(sys.argv[1:])
