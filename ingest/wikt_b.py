"""Wiktionary (kaikki.org Ancient Greek extract) etymology labels, joined to LSJ (T-021, build B)."""
import csv
import json
import re
import sys
import unicodedata
from pathlib import Path

from pregreek.greek import normalise

YES_NO = ["inherited", "pie", "pregreek", "substrate_other"]
LISTS = ["loan_langs", "other_langs"]
FLAGS = ["internal", "unknown", "uncertain"]
LABELS = YES_NO + LISTS + FLAGS
LEMMA_COLUMNS = ["wikt_id", "word", "canonical", "capital", "pos", "etymology_number"] + LABELS + ["n_templates"]
LABEL_COLUMNS = ["entry_id", "n_wikt", "n_lsj_same_key"] + LABELS

CLAIM_NAMES = {"inh", "inh+", "der", "der+", "bor", "bor+", "lbor", "slbor", "ubor", "uder"}
ETY_NAMES = {"ety", "etymon"}
INTERNAL_NAMES = {"af", "affix", "compound", "com", "suffix", "suf", "prefix", "pre", "surf", "confix", "blend"}
LOAN_RELS = {"bor", "lbor", "slbor", "ubor"}
OTHER_RELS = {"der", "uder"}
LANG_RE = re.compile(r"^([a-z]{2,3}(-[a-z]{2,4})*):")


def _str(v):
    return v if isinstance(v, str) else ""


def labels_of(templates):
    claims = []
    internal = unknown = uncertain = False
    if not isinstance(templates, list):
        templates = []
    for t in templates:
        if not isinstance(t, dict):
            continue
        name = _str(t.get("name"))
        args = t.get("args")
        if not isinstance(args, dict):
            args = {}
        if name in CLAIM_NAMES:
            lang = args.get("2")
            if isinstance(lang, str):
                claims.append((name.rstrip("+"), lang))
        elif name in ETY_NAMES:
            rel = _str(args.get("2"))
            rel = rel[1:] if rel.startswith(":") else rel
            rel = rel.split("<", 1)[0]
            if rel == "af":
                internal = True
            elif rel == "unk":
                unknown = True
            elif rel == "unc":
                uncertain = True
            for k, v in args.items():
                if isinstance(k, str) and k.isascii() and k.isdigit() and int(k) >= 3 and isinstance(v, str):
                    m = LANG_RE.match(v)
                    if m and m.group(1) != "grc":
                        claims.append((rel, m.group(1)))
        if name in INTERNAL_NAMES:
            internal = True
        if name == "unk":
            unknown = True
        if name == "unc":
            uncertain = True
    skip_loan = {"qsb-grc", "qfa-sub"}
    skip_other = {"ine-pro", "grk-pro", "qsb-grc", "qfa-sub"}
    return {
        "inherited": int(any(r == "inh" and l in ("ine-pro", "grk-pro") for r, l in claims)),
        "pie": int(any(r in ("inh", "der") and l == "ine-pro" for r, l in claims)),
        "pregreek": int(any(l == "qsb-grc" for r, l in claims)),
        "substrate_other": int(any(l == "qfa-sub" for r, l in claims)),
        "loan_langs": {l for r, l in claims if r in LOAN_RELS and l not in skip_loan},
        "other_langs": {l for r, l in claims if r in OTHER_RELS and l not in skip_other},
        "internal": int(internal),
        "unknown": int(unknown),
        "uncertain": int(uncertain),
    }


def _form_only(senses):
    if not isinstance(senses, list) or not senses:
        return False
    return all(isinstance(s, dict) and ("form_of" in s or "alt_of" in s) for s in senses)


def _strip_length(s):
    d = unicodedata.normalize("NFD", s)
    d = d.replace("\u0304", "").replace("\u0306", "")
    return unicodedata.normalize("NFC", d)


def _canonical(word):
    try:
        return _strip_length(normalise(word))
    except Exception:
        return ""


def _capital(word):
    return "1" if word and word[0] != word[0].lower() else "0"


def ingest(jsonl_path, lsj_forms_csv, out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    records = 0
    lemmas = []  # (canonical, capital, label dict)
    with open(jsonl_path, encoding="utf-8") as src, \
            open(out / "wikt_lemmas.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(LEMMA_COLUMNS)
        for lineno, line in enumerate(src, 1):
            if not line.strip():
                continue
            rec = json.loads(line)
            records += 1
            if not isinstance(rec, dict):
                continue
            if _form_only(rec.get("senses")):
                continue
            word = _str(rec.get("word"))
            canon = _canonical(word)
            capital = _capital(word)
            templates = rec.get("etymology_templates")
            lab = labels_of(templates)
            n_t = len(templates) if isinstance(templates, list) else 0
            en = rec.get("etymology_number")
            w.writerow([
                "w%d" % lineno, word, canon, capital, _str(rec.get("pos")),
                "" if en is None else en,
                lab["inherited"], lab["pie"], lab["pregreek"], lab["substrate_other"],
                "|".join(sorted(lab["loan_langs"])), "|".join(sorted(lab["other_langs"])),
                lab["internal"], lab["unknown"], lab["uncertain"], n_t,
            ])
            lemmas.append((canon, capital, lab))

    by_key = {}
    for i, (canon, capital, _) in enumerate(lemmas):
        if not canon:
            continue
        by_key.setdefault((canon, capital), []).append(i)

    entry_order = []
    entry_keys = {}
    with open(lsj_forms_csv, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if row["status"] != "ok":
                continue
            if not row["canonical"]:
                continue
            key = (_strip_length(row["canonical"]), row["capital"])
            eid = row["entry_id"]
            if eid not in entry_keys:
                entry_keys[eid] = set()
                entry_order.append(eid)
            entry_keys[eid].add(key)
    key_entries = {}
    for eid in entry_order:
        for key in entry_keys[eid]:
            key_entries.setdefault(key, set()).add(eid)

    n_labelled = 0
    with open(out / "labels.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(LABEL_COLUMNS)
        for eid in entry_order:
            idx = set()
            for key in entry_keys[eid]:
                idx.update(by_key.get(key, ()))
            if not idx:
                continue
            n_labelled += 1
            same = set()
            for i in idx:
                same.update(key_entries.get((lemmas[i][0], lemmas[i][1]), ()))
            labs = [lemmas[i][2] for i in sorted(idx)]
            row = [eid, len(idx), len(same)]
            for k in YES_NO:
                row.append(int(any(l[k] for l in labs)))
            for k in LISTS:
                row.append("|".join(sorted(set().union(*(l[k] for l in labs)))))
            for k in FLAGS:
                row.append(int(any(l[k] for l in labs)))
            w.writerow(row)
    return {"records": records, "lemmas": len(lemmas), "labelled_entries": n_labelled}


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit("usage: python3 -I tools/run_isolated.py ingest.wikt_b JSONL FORMS_CSV OUT_DIR")
    print(ingest(sys.argv[1], sys.argv[2], sys.argv[3]))
