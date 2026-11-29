"""LSJ cross-references and Greek-language glosses, builder A (task card T-019).

Reads the Perseus LSJ XML files and writes one row per reference (<ref lang="greek">)
and one row per Greek gloss part (entries of type "gloss") to a CSV table.
Standard library only.

    python3 -I tools/run_isolated.py ingest.xref_a LSJ_DIR ENTRIES_CSV OUT_CSV
"""
import csv
import os
import re
import sys
from pathlib import Path
import xml.etree.ElementTree as ET

COLUMNS = ["entry_id", "order", "kind", "label", "target_text", "target_key", "n_targets", "target_ids"]

FILE_RE = re.compile(r"^grc\.lsj\.perseus-eng([0-9]+)\.xml$")
ARTICLES = {"o(", "h(", "to/", "oi(", "ai(", "ta/"}
PUNCT = ".,;:·()[]"
LABEL_KINDS = {"=": "eq", "v.": "see", "cf.": "cf", "": "none"}


def collapse(text):
    return re.sub(r"\s+", " ", text).strip()


def lsj_files(lsj_dir):
    """File names matching grc.lsj.perseus-eng<N>.xml, in numeric order of N."""
    found = []
    for name in os.listdir(lsj_dir):
        m = FILE_RE.match(name)
        if m:
            found.append((int(m.group(1)), name))
    found.sort(key=lambda t: t[0])
    return [name for _, name in found]


def clean_key(word):
    return word.strip(PUNCT).replace("-", "")


def ref_label(ref, parents):
    """Stripped text of the nearest <lbl> before ref among the children of its <xr> parent."""
    parent = parents.get(ref)
    if parent is None or parent.tag != "xr":
        return ""
    before = []
    for child in parent:
        if child is ref:
            break
        before.append(child)
    for child in reversed(before):
        if child.tag == "lbl":
            return collapse("".join(child.itertext()))
    return ""


def reference_row(ref, parents):
    label = ref_label(ref, parents)
    target_text = collapse("".join(ref.itertext()))
    words = target_text.split()
    key = clean_key(words[0]) if words else ""
    return {"kind": LABEL_KINDS.get(label, "other"), "label": label,
            "target_text": target_text, "target_key": key}


def gloss_gate(el):
    """The one Greek gloss element of a gloss entry, or None (first match in document order)."""
    if el.get("type") != "gloss":
        return None
    children = list(el)
    for i, child in enumerate(children):
        if child.tag != "foreign" or child.get("lang") != "greek":
            continue
        if i == 0 or children[i - 1].tag != "orth":
            continue
        return child
    return None


def gloss_rows(foreign):
    rows = []
    for part in "".join(foreign.itertext()).split(","):
        text = part.strip()
        if not text:
            continue
        words = text.split()
        if words and words[0] in ARTICLES:
            words = words[1:]
        key = clean_key(words[0]) if len(words) == 1 else ""
        rows.append({"kind": "gloss", "label": "", "target_text": text, "target_key": key})
    return rows


def entry_rows(el, parents):
    """All rows of one entry, in document order (refs and the gloss interleaved as met)."""
    gate = gloss_gate(el)
    rows = []
    for node in el.iter():
        if node is gate:
            rows.extend(gloss_rows(node))
        elif node.tag == "ref" and node.get("lang") == "greek":
            rows.append(reference_row(node, parents))
    return rows


def read_entries_index(entries_csv):
    """Map from a key with its trailing digits removed to the entry_ids, in file order."""
    index = {}
    with open(entries_csv, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            base = re.sub(r"[0-9]+\Z", "", row["key"])
            index.setdefault(base, []).append(row["entry_id"])
    return index


def extract(lsj_dir, entries_csv, out_csv):
    lsj_dir = Path(lsj_dir)
    index = read_entries_index(entries_csv)
    Path(out_csv).parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with open(out_csv, "w", newline="", encoding="utf-8") as out:
        writer = csv.DictWriter(out, fieldnames=COLUMNS, lineterminator="\n")
        writer.writeheader()
        for name in lsj_files(lsj_dir):
            root = ET.parse(lsj_dir / name).getroot()
            parents = {child: parent for parent in root.iter() for child in parent}
            for el in root.iter("entryFree"):
                entry_id = el.get("id", "")
                rows = entry_rows(el, parents)
                for order, row in enumerate(rows):
                    ids = index.get(row["target_key"], []) if row["target_key"] else []
                    writer.writerow({
                        "entry_id": entry_id,
                        "order": str(order),
                        "kind": row["kind"],
                        "label": row["label"],
                        "target_text": row["target_text"],
                        "target_key": row["target_key"],
                        "n_targets": str(len(ids)),
                        "target_ids": "|".join(ids),
                    })
                    count += 1
    return count


def main(argv):
    if len(argv) != 3:
        raise SystemExit("usage: python3 -I tools/run_isolated.py ingest.xref_a LSJ_DIR ENTRIES_CSV OUT_CSV")
    n = extract(argv[0], argv[1], argv[2])
    print(f"rows: {n}")


if __name__ == "__main__":
    main(sys.argv[1:])
