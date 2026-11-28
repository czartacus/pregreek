"""Describe an ingested lexicon: coverage, statuses, parts of speech, problems.

    python3 -I tools/lexicon_report.py TABLE_DIR OUT.md [--sample 200 --seed 1 --sample-out SAMPLE.csv]

This is description only. It computes nothing about rule-related word pairs,
so it is safe to run before the pre-registration is frozen.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import random
import sys
from collections import Counter
from pathlib import Path

LEXICOGRAPHERS = {"Hsch.", "Phot.", "Suid.", "EM", "Zonar.", "AB", "Eust.", "Poll.", "Harp.", "Et.Gud."}


def read(path: Path) -> list[dict[str, str]]:
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def table(counter: Counter, total: int, head: tuple[str, str]) -> list[str]:
    lines = [f"| {head[0]} | {head[1]} | Share |", "|---|---|---|"]
    for key, n in counter.most_common():
        lines.append(f"| {key or '(empty)'} | {n:,} | {100 * n / total:.1f}% |")
    return lines


def error_kind(message: str) -> str:
    """Group converter messages by dropping the quoted character or letter."""
    for sep in (":", " '", ' "'):
        if sep in message:
            message = message.split(sep)[0]
    return message.strip()


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("table_dir")
    ap.add_argument("out_md")
    ap.add_argument("--sample", type=int, default=0)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--sample-out")
    args = ap.parse_args(argv)

    d = Path(args.table_dir)
    entries, forms = read(d / "entries.csv"), read(d / "forms.csv")
    ok = [f for f in forms if f["status"] == "ok"]
    n_e, n_f = len(entries), len(forms)

    out: list[str] = ["# Lexicon ingest report", ""]
    out += [f"- entries: {n_e:,}", f"- spellings (one per `<orth>`): {n_f:,}",
            f"- converted to segments: {len(ok):,} ({100 * len(ok) / n_f:.2f}%)",
            f"- entries.csv sha256: `{sha256(d / 'entries.csv')}`",
            f"- forms.csv sha256: `{sha256(d / 'forms.csv')}`", ""]

    out += ["## Spelling status", ""] + table(Counter(f["status"] for f in forms), n_f, ("Status", "Spellings")) + [""]
    out += ["## Entry type", ""] + table(Counter(e["entry_type"] for e in entries), n_e, ("Type", "Entries")) + [""]
    out += ["## Part of speech (rule-based, see tasks/T-010.md)", ""] + table(
        Counter(e["pos"] for e in entries), n_e, ("Class", "Entries")) + [""]

    head = [f for f in forms if f["orth_index"] == "0"]
    extra_direct = sum(1 for f in forms if f["orth_index"] != "0" and f["nested"] == "0")
    nested = sum(1 for f in forms if f["nested"] == "1")
    out += ["## Spellings per entry", "",
            f"- headword spellings: {len(head):,}",
            f"- further spellings at entry level (variants or further glossed words): {extra_direct:,}",
            f"- spellings inside senses (sub-entries, derived forms): {nested:,}", ""]

    with_gloss = sum(1 for e in entries if e["gloss"])
    with_dialect = sum(1 for e in entries if e["dialects"])
    with_etym = sum(1 for e in entries if e["etym"])
    lex_only = sum(1 for e in entries if e["authors"] and set(e["authors"].split("|")) <= LEXICOGRAPHERS)
    no_author = sum(1 for e in entries if not e["authors"])
    out += ["## Entry content", "",
            f"- with an English gloss (`<tr>`): {with_gloss:,} ({100 * with_gloss / n_e:.1f}%)",
            f"- with a dialect label: {with_dialect:,} ({100 * with_dialect / n_e:.1f}%)",
            f"- with an etymology note: {with_etym:,} ({100 * with_etym / n_e:.1f}%)",
            f"- cited only from ancient lexicographers: {lex_only:,} ({100 * lex_only / n_e:.1f}%)",
            f"- with no author cited: {no_author:,} ({100 * no_author / n_e:.1f}%)", ""]

    dial = Counter(x for e in entries for x in e["dialects"].split("|") if x)
    out += ["## Dialect labels (entries carrying each)", ""] + table(dial, n_e, ("Label", "Entries")) + [""]

    lengths = Counter(len(f["segments"].split()) for f in ok)
    canon = Counter(f["canonical"] for f in ok)
    repeated = sum(1 for n in canon.values() if n > 1)
    out += ["## Converted spellings", "",
            f"- distinct canonical spellings: {len(canon):,}",
            f"- canonical spellings that occur more than once (homographs, repeats across entries): {repeated:,}",
            f"- capitalised: {sum(1 for f in ok if f['capital'] == '1'):,}",
            f"- with editorial brackets removed: {sum(1 for f in ok if f['bracketed'] == '1'):,}",
            f"- with a hyphen in the source (morpheme boundary): {sum(1 for f in ok if '-' in f['hyphenated']):,}",
            f"- with a long-vowel segment ā, ī or ū: {sum(1 for f in ok if set(f['segments'].split()) & {'ā', 'ī', 'ū'}):,}",
            "", "| Segments | Spellings |", "|---|---|"]
    for n in sorted(lengths):
        out.append(f"| {n} | {lengths[n]:,} |")
    out.append("")

    seg = Counter(s for f in ok for s in f["segments"].split())
    total_seg = sum(seg.values())
    out += ["## Segment frequencies", ""] + table(seg, total_seg, ("Segment", "Count")) + [""]

    bad = [f for f in forms if f["status"] == "unsupported"]
    kinds = Counter(error_kind(f["error"]) for f in bad)
    out += ["## Unsupported spellings", "", f"{len(bad):,} spellings could not be converted. They are kept in the table with the reason.", ""]
    out += ["| Reason | Count | Examples (form id: source spelling) |", "|---|---|---|"]
    for kind, n in kinds.most_common():
        ex = [f"{f['form_id']}: `{f['orth_raw']}`" for f in bad if error_kind(f["error"]) == kind][:4]
        out.append(f"| {kind} | {n} | {'; '.join(ex)} |")
    out.append("")

    Path(args.out_md).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out_md).write_text("\n".join(out) + "\n", encoding="utf-8")

    if args.sample and args.sample_out:
        rng = random.Random(args.seed)
        by_entry = {e["entry_id"]: e for e in entries}
        picks = rng.sample(forms, min(args.sample, n_f))
        cols = ["form_id", "orth_raw", "status", "canonical", "segments", "pos", "gen", "itype", "gloss", "local_tr",
                "local_foreign", "dialects", "authors", "error"]
        with open(args.sample_out, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, cols, lineterminator="\n", extrasaction="ignore")
            w.writeheader()
            for f in picks:
                w.writerow({**by_entry[f["entry_id"]], **f})
    print(f"wrote {args.out_md}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
