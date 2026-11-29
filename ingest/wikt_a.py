"""Wiktionary etymology labels joined to LSJ, builder A (task card T-021).

Reads the kaikki.org Ancient Greek Wiktionary extract (one JSON record per
line), writes wikt_lemmas.csv (one row per lemma record) and labels.csv (one
row per LSJ entry matched by a lemma record), joining on the forms.csv of the
LSJ ingest.  Standard library plus pregreek.greek only.

    python3 -I tools/run_isolated.py ingest.wikt_a JSONL FORMS_CSV OUT_DIR
"""
import csv
import json
import re
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

from pregreek.greek import normalise

LEMMA_COLUMNS = [
    "wikt_id", "word", "canonical", "capital", "pos", "etymology_number", "inherited", "pie", "pregreek",
    "substrate_other", "loan_langs", "other_langs", "internal", "unknown", "uncertain", "n_templates",
]
LABEL_COLUMNS = [
    "entry_id", "n_wikt", "n_lsj_same_key", "inherited", "pie", "pregreek", "substrate_other",
    "loan_langs", "other_langs", "internal", "unknown", "uncertain",
]

INH_TEMPLATES = {"inh", "inh+", "der", "der+", "bor", "bor+", "lbor", "slbor", "ubor", "uder"}
ETY_TEMPLATES = {"ety", "etymon"}
LOAN_RELS = {"bor", "lbor", "slbor", "ubor"}
OTHER_RELS = {"der", "uder"}
LOAN_EXCLUDED = {"qsb-grc", "qfa-sub"}
OTHER_EXCLUDED = {"ine-pro", "grk-pro", "qsb-grc", "qfa-sub"}
INTERNAL_TEMPLATES = {"af", "affix", "compound", "com", "suffix", "suf", "prefix", "pre", "surf", "confix", "blend"}
LANG_RE = re.compile(r"^([a-z]{2,3}(-[a-z]{2,4})*):")
NUMBER_RE = re.compile(r"[0-9]+")


# ---------------------------------------------------------------- LSJ spellings

def read_forms(path):
    """Entry -> set of (canonical, capital) over ok rows; key -> set of entries;
    and the entries in order of first appearance in the file."""
    keys_of_entry = defaultdict(set)
    entries_of_key = defaultdict(set)
    entry_order = {}
    with open(path, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            entry = row["entry_id"]
            entry_order.setdefault(entry, None)
            if row["status"] == "ok" and row["canonical"]:
                key = (without_length_marks(row["canonical"]), row["capital"])
                keys_of_entry[entry].add(key)
                entries_of_key[key].add(entry)
    return keys_of_entry, entries_of_key, list(entry_order)


# ---------------------------------------------------------------- lemma records

def is_form_only(senses):
    return bool(senses) and all(isinstance(s, dict) and ("form_of" in s or "alt_of" in s) for s in senses)


def text_arg(args, key):
    value = args.get(key)
    return value.strip() if isinstance(value, str) else ""


def etymology_claims(templates):
    """Claims (relation, language) and the template-level flags of one record."""
    claims = []
    flags = {"internal": False, "unknown": False, "uncertain": False}
    for template in templates:
        if not isinstance(template, dict) or not isinstance(template.get("name"), str):
            continue
        name = template["name"]
        args = template.get("args")
        if not isinstance(args, dict):
            args = {}
        if name in INH_TEMPLATES:
            lang = text_arg(args, "2")
            if lang:
                claims.append((name.rstrip("+"), lang))
        elif name in ETY_TEMPLATES:
            rel = text_arg(args, "2")
            if rel.startswith(":"):
                rel = rel[1:]
            rel = rel.split("<", 1)[0]
            for key, value in args.items():
                if not (isinstance(key, str) and NUMBER_RE.fullmatch(key) and int(key) >= 3):
                    continue
                m = LANG_RE.match(value) if isinstance(value, str) else None
                if m and m.group(1) != "grc":
                    claims.append((rel, m.group(1)))
            if rel == "af":
                flags["internal"] = True
            elif rel == "unk":
                flags["unknown"] = True
            elif rel == "unc":
                flags["uncertain"] = True
        if name in INTERNAL_TEMPLATES:
            flags["internal"] = True
        elif name == "unk":
            flags["unknown"] = True
        elif name == "unc":
            flags["uncertain"] = True
    return claims, flags


def capital_of(word):
    """1 when the first letter differs from its own lower case (also covers
    title-case letters)."""
    for ch in unicodedata.normalize("NFD", word):
        if ch.isalpha():
            return "1" if ch != ch.lower() else "0"
    return "0"


LENGTH_MARKS = {"̄", "̆"}  # combining macron, combining breve


def without_length_marks(text):
    decomposed = unicodedata.normalize("NFD", text)
    return unicodedata.normalize("NFC", "".join(ch for ch in decomposed if ch not in LENGTH_MARKS))


def canonical_of(word):
    """normalise() of the word, with length marks removed (the join key side
    that the LSJ spellings are also reduced to in read_forms)."""
    try:
        canon = normalise(word)
    except ValueError:
        return ""
    return without_length_marks(canon)


def lemma_record(line_no, rec):
    """(CSV row, match info) for one lemma record."""
    word = rec.get("word")
    word = word if isinstance(word, str) else ""
    pos = rec.get("pos")
    pos = pos if isinstance(pos, str) else ""
    number = rec.get("etymology_number")
    number = "" if number is None else str(number)
    templates = rec.get("etymology_templates")
    if not isinstance(templates, list):
        templates = []

    claims, flags = etymology_claims(templates)
    inherited = any(r == "inh" and lang in ("ine-pro", "grk-pro") for r, lang in claims)
    pie = any(r in ("inh", "der") and lang == "ine-pro" for r, lang in claims)
    pregreek = any(lang == "qsb-grc" for _, lang in claims)
    substrate = any(lang == "qfa-sub" for _, lang in claims)
    loans = sorted({lang for r, lang in claims if r in LOAN_RELS and lang not in LOAN_EXCLUDED})
    others = sorted({lang for r, lang in claims if r in OTHER_RELS and lang not in OTHER_EXCLUDED})

    canonical = canonical_of(word)
    capital = capital_of(word)
    yes = [inherited, pie, pregreek, substrate]
    row = [
        f"w{line_no}", word, canonical, capital, pos, number,
        *("1" if v else "0" for v in yes),
        "|".join(loans), "|".join(others),
        *("1" if flags[k] else "0" for k in ("internal", "unknown", "uncertain")),
        str(len(templates)),
    ]
    info = {
        "key": (canonical, capital),
        "yes": yes + [flags["internal"], flags["unknown"], flags["uncertain"]],
        "loans": loans,
        "others": others,
    }
    return row, info


# ---------------------------------------------------------------- driver

def ingest(jsonl_path, lsj_forms_csv, out_dir):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    keys_of_entry, entries_of_key, entry_order = read_forms(lsj_forms_csv)

    n_records = 0
    infos = []
    with open(jsonl_path, encoding="utf-8") as src, \
            open(out_dir / "wikt_lemmas.csv", "w", newline="", encoding="utf-8") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(LEMMA_COLUMNS)
        for line_no, line in enumerate(src, start=1):
            if not line.strip():
                continue
            try:
                rec = json.loads(line)
            except ValueError:
                raise ValueError(f"line {line_no}: not valid JSON") from None
            if not isinstance(rec, dict):
                raise ValueError(f"line {line_no}: not a JSON object")
            n_records += 1
            senses = rec.get("senses")
            if is_form_only(senses if isinstance(senses, list) else []):
                continue
            row, info = lemma_record(line_no, rec)
            writer.writerow(row)
            infos.append(info)

    records_of_key = defaultdict(list)
    for idx, info in enumerate(infos):
        if info["key"][0]:
            records_of_key[info["key"]].append(idx)

    n_labelled = 0
    with open(out_dir / "labels.csv", "w", newline="", encoding="utf-8") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(LABEL_COLUMNS)
        for entry_id in entry_order:
            matched = set()
            for key in keys_of_entry.get(entry_id, ()):
                matched.update(records_of_key.get(key, ()))
            if not matched:
                continue
            same_key = set()
            for idx in matched:
                same_key.update(entries_of_key.get(infos[idx]["key"], ()))
            yes = [any(infos[idx]["yes"][j] for idx in matched) for j in range(7)]
            loans = sorted({lang for idx in matched for lang in infos[idx]["loans"]})
            others = sorted({lang for idx in matched for lang in infos[idx]["others"]})
            writer.writerow([
                entry_id, str(len(matched)), str(len(same_key)),
                *("1" if v else "0" for v in yes[:4]),
                "|".join(loans), "|".join(others),
                *("1" if v else "0" for v in yes[4:]),
            ])
            n_labelled += 1

    return {"records": n_records, "lemmas": len(infos), "labelled_entries": n_labelled}


def main(argv):
    if len(argv) != 3:
        raise SystemExit("usage: python3 -I tools/run_isolated.py ingest.wikt_a JSONL FORMS_CSV OUT_DIR")
    counts = ingest(argv[0], argv[1], argv[2])
    print(f"records: {counts['records']} lemmas: {counts['lemmas']} "
          f"labelled_entries: {counts['labelled_entries']}")


if __name__ == "__main__":
    main(sys.argv[1:])
