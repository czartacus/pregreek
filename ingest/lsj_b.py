"""LSJ ingest, builder B (task T-010). Standard library plus pregreek.greek."""
import csv
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from pregreek.greek import beta_to_unicode, normalise, to_segments

ENTRY_COLUMNS = [
    "entry_id", "file_no", "key", "homograph", "entry_type", "pos", "pos_tags", "gen", "itype",
    "gloss", "n_tr", "glosses", "authors", "n_bibl", "dialects", "etym", "n_orth", "n_sense",
]
# Column order follows tests/acceptance/test_ingest_acceptance.py (the card's table
# lists "error" before local_tr; the acceptance test puts it last).
FORM_COLUMNS = [
    "form_id", "entry_id", "orth_index", "nested", "entry_type", "key", "orth_raw", "status",
    "hyphenated", "beta", "capital", "bracketed", "unicode", "canonical", "segments",
    "local_tr", "local_foreign", "error",
]

_FILE_RE = re.compile(r"^grc\.lsj\.perseus-eng(\d+)\.xml$")


def text_of(el):
    return "".join(el.itertext())


def collapse(s):
    return " ".join(s.split())


def clean(s):
    return collapse(s).rstrip(" ,;:.")


def _ctext(el):
    return collapse(text_of(el))


def _dedupe(items):
    seen = []
    for x in items:
        if x not in seen:
            seen.append(x)
    return seen


def _pos(key, pos_tags, gen, itype):
    if key.startswith("*"):
        return "name"
    for t in pos_tags:
        if t == "Adv.":
            return "adv"
        if t == "Adj.":
            return "adj"
        if t == "Subst.":
            return "noun"
    if gen:
        return "noun"
    if itype:
        return "adj"
    stem = re.sub(r"[^a-z]", "", re.sub(r"\d+$", "", key))
    if stem.endswith(("w", "mai", "mi")):
        return "verb"
    return "unknown"


def _entry_row(entry, file_no):
    key = entry.get("key", "")
    m = re.search(r"\d+$", key)
    direct = list(entry)
    pos_tags = [_ctext(c) for c in direct if c.tag == "pos"]
    gens = [_ctext(c) for c in direct if c.tag == "gen"]
    itypes = [_ctext(c) for c in direct if c.tag == "itype"]
    trs = list(entry.iter("tr"))
    etym = next(entry.iter("etym"), None)
    return {
        "entry_id": entry.get("id", ""),
        "file_no": file_no,
        "key": key,
        "homograph": m.group(0) if m else "",
        "entry_type": entry.get("type", ""),
        "pos": _pos(key, pos_tags, gens, itypes),
        "pos_tags": "|".join(pos_tags),
        "gen": "|".join(gens),
        "itype": "|".join(itypes),
        "gloss": clean(text_of(trs[0])) if trs else "",
        "n_tr": len(trs),
        "glosses": " | ".join(clean(text_of(t)) for t in trs[:5]),
        "authors": "|".join(_dedupe(_ctext(a) for a in entry.iter("author"))),
        "n_bibl": sum(1 for _ in entry.iter("bibl")),
        "dialects": "|".join(_dedupe(
            _ctext(g) for g in entry.iter("gram") if g.get("type") == "dialect")),
        "etym": _ctext(etym) if etym is not None else "",
        "n_orth": sum(1 for _ in entry.iter("orth")),
        "n_sense": sum(1 for _ in entry.iter("sense")),
    }


def _spelling(raw):
    r = dict(status="", hyphenated="", beta="", capital="0", bracketed="0",
             unicode="", canonical="", segments="", error="")
    if raw == "":
        r["status"] = "empty"
        return r
    cleaned = raw.rstrip(" ,;:.").lstrip(" ")
    r["capital"] = "1" if cleaned.startswith("*") else "0"
    if " " in cleaned or "," in cleaned:
        r["status"] = "multiword"
        r["hyphenated"] = cleaned
        return r
    r["bracketed"] = "1" if any(ch in cleaned for ch in "<>[]") else "0"
    c2 = cleaned
    for ch in "<>[]":
        c2 = c2.replace(ch, "")
    r["hyphenated"] = c2
    r["beta"] = c2.replace("-", "")
    if c2.startswith("-") or c2.endswith("-"):
        r["status"] = "affix"
        return r
    try:
        u = beta_to_unicode(r["beta"])
        segs = to_segments(u)
        canon = normalise(u)
    except ValueError as exc:
        r["status"] = "unsupported"
        r["error"] = str(exc)
        return r
    r["status"] = "ok"
    r["unicode"] = u
    r["canonical"] = canon
    r["segments"] = " ".join(segs)
    return r


def _local(orth, parent, tag):
    kids = list(parent)
    start = None
    for i, k in enumerate(kids):
        if k is orth:
            start = i + 1
            break
    if start is None:
        return ""
    for k in kids[start:]:
        if k.tag == "orth":
            break
        if k.tag == tag:
            return clean(text_of(k))
        found = next(k.iter(tag), None)
        if found is not None:
            return clean(text_of(found))
    return ""


def _form_rows(entry, erow):
    parents = {c: p for p in entry.iter() for c in p}
    rows = []
    for idx, orth in enumerate(entry.iter("orth")):
        parent = parents[orth]
        row = {
            "form_id": "%s.%d" % (erow["entry_id"], idx),
            "entry_id": erow["entry_id"],
            "orth_index": idx,
            "nested": 0 if parent is entry else 1,
            "entry_type": erow["entry_type"],
            "key": erow["key"],
            "orth_raw": _ctext(orth),
        }
        row.update(_spelling(row["orth_raw"]))
        row["local_tr"] = _local(orth, parent, "tr")
        row["local_foreign"] = _local(orth, parent, "foreign")
        rows.append(row)
    return rows


def ingest(lsj_dir, out_dir):
    lsj_dir, out_dir = Path(lsj_dir), Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    files = []
    for p in lsj_dir.iterdir():
        m = _FILE_RE.match(p.name)
        if m:
            files.append((int(m.group(1)), p))
    files.sort(key=lambda t: t[0])
    n_e = n_f = 0
    with open(out_dir / "entries.csv", "w", newline="", encoding="utf-8") as fe, \
            open(out_dir / "forms.csv", "w", newline="", encoding="utf-8") as ff:
        we = csv.DictWriter(fe, ENTRY_COLUMNS, lineterminator="\n")
        wf = csv.DictWriter(ff, FORM_COLUMNS, lineterminator="\n")
        we.writeheader()
        wf.writeheader()
        for no, path in files:
            root = ET.parse(path).getroot()
            for entry in root.iter("entryFree"):
                erow = _entry_row(entry, no)
                we.writerow(erow)
                n_e += 1
                for frow in _form_rows(entry, erow):
                    wf.writerow(frow)
                    n_f += 1
    return {"entries": n_e, "forms": n_f}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 2:
        raise SystemExit("usage: ingest.lsj_b LSJ_DIR OUT_DIR")
    res = ingest(argv[0], argv[1])
    print("%d entries, %d forms written" % (res["entries"], res["forms"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
