"""LSJ cross-references and Greek glosses, builder B (task T-019). Standard library only."""
import csv
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

COLUMNS = ["entry_id", "order", "kind", "label", "target_text", "target_key", "n_targets", "target_ids"]
_FILE_RE = re.compile(r"^grc\.lsj\.perseus-eng(\d+)\.xml$")
_ARTICLES = {"o(", "h(", "to/", "oi(", "ai(", "ta/"}
_STRIP = ".,;:·()[]"
_KINDS = {"=": "eq", "v.": "see", "cf.": "cf", "": "none"}


def _collapse(s):
    return " ".join(s.split())


def _finish(word):
    return word.strip(_STRIP).replace("-", "")


def _ref_key(text):
    words = text.split()
    return _finish(words[0]) if words else ""


def _gloss_key(text):
    words = text.split()
    if words and words[0] in _ARTICLES:
        words = words[1:]
    return _finish(words[0]) if len(words) == 1 else ""


def _rows_for_entry(entry):
    """Yield (kind, label, target_text, target_key) in document order."""
    gloss_el = None
    if entry.get("type") == "gloss":
        kids = list(entry)
        for i, k in enumerate(kids):
            if (k.tag == "foreign" and k.get("lang") == "greek" and i > 0
                    and kids[i - 1].tag == "orth"):
                gloss_el = k
                break
    out = []

    def walk(el):
        if el is gloss_el:
            text = "".join(el.itertext())
            for part in text.split(","):
                part = part.strip()
                if part:
                    out.append(("gloss", "", part, _gloss_key(part)))
        if el.tag == "xr" or True:
            lbl = ""
            for c in el:
                if c.tag == "lbl" and el.tag == "xr":
                    lbl = "".join(c.itertext()).strip()
                elif c.tag == "ref" and c.get("lang") == "greek":
                    label = lbl if el.tag == "xr" else ""
                    kind = _KINDS.get(label, "other")
                    text = _collapse("".join(c.itertext()))
                    out.append((kind, label, text, _ref_key(text)))
                    walk_children(c)
                else:
                    walk(c)

    def walk_children(el):
        for c in el:
            walk(c)

    # the entry itself is never a ref or the gloss element
    walk(entry)
    return out


def extract(lsj_dir, entries_csv, out_csv):
    lsj_dir = Path(lsj_dir)
    index = {}
    with open(entries_csv, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            stem = re.sub(r"\d+$", "", r["key"])
            index.setdefault(stem, []).append(r["entry_id"])
    files = []
    for p in lsj_dir.iterdir():
        m = _FILE_RE.match(p.name)
        if m:
            files.append((int(m.group(1)), p))
    files.sort(key=lambda t: t[0])
    n = 0
    with open(out_csv, "w", encoding="utf-8", newline="") as fo:
        w = csv.writer(fo, lineterminator="\n")
        w.writerow(COLUMNS)
        for _, path in files:
            root = ET.parse(path).getroot()
            for entry in root.iter("entryFree"):
                eid = entry.get("id", "")
                for order, (kind, label, text, key) in enumerate(_rows_for_entry(entry)):
                    ids = index.get(key, []) if key else []
                    w.writerow([eid, order, kind, label, text, key, len(ids), "|".join(ids)])
                    n += 1
    return n


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 3:
        raise SystemExit("usage: ingest.xref_b LSJ_DIR ENTRIES_CSV OUT_CSV")
    print("%d rows written" % extract(*argv))
    return 0


if __name__ == "__main__":
    sys.exit(main())
