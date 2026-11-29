"""Measure the meaning-similarity definition (task T-020).

For each candidate cap this reports two numbers: how often two random entries
count as similar in meaning, and how often the definition recognises pairs that
the dictionary itself declares to be the same word ("=" cross-references) or
to be related ("see" cross-references).  Only the English gloss text of the
entries and the cross-reference table are read; nothing about the shape of
Greek words is looked at.  All definitions come from pregreek.meaning.

    python3 -m tools.meaning_report --entries ENTRIES.csv --xrefs XREFS.csv \
        --out report.json --md report.md [--caps 10 25 ... none] [--pairs N] [--seed S]
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import random
from collections import Counter, defaultdict
from pathlib import Path

from pregreek.meaning import content_words, document_frequency, entry_meanings, gloss_stems, similar

DEFAULT_CAPS = ["10", "25", "50", "100", "200", "400", "800", "1600", "none"]
Z95 = 1.959963984540054
CLASSES = ("with_own", "inherited_eq", "inherited_gloss", "without")


def wilson(k: int, n: int, z: float = Z95) -> list:
    """95% Wilson score interval for k successes out of n."""
    if n == 0:
        return [None, None]
    p = k / n
    d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [max(0.0, centre - half), min(1.0, centre + half)]


def parse_cap(text: str):
    return None if text.lower() == "none" else int(text)


def cap_key(cap) -> str:
    return "none" if cap is None else str(cap)


def read_entries(path):
    """Returns ids, entry types, parts of speech and gloss-word sets (as small integers)."""
    ids, types, poses, own = [], [], [], []
    vocab: dict[str, int] = {}
    with open(path, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            ids.append(row["entry_id"])
            types.append(row["entry_type"])
            poses.append(row["pos"])
            words = gloss_stems(row["glosses"] or "")
            own.append(frozenset(vocab.setdefault(w, len(vocab)) for w in sorted(words)))
    names = [None] * len(vocab)
    for w, i in vocab.items():
        names[i] = w
    return ids, types, poses, own, names


def read_links(path, index):
    """Single-target cross-references: per kind, a list of (entry index, target index)."""
    found = {"eq": [], "gloss": [], "see": []}
    with open(path, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            kind = row["kind"]
            if kind not in found or row["n_targets"] != "1":
                continue
            a, b = index.get(row["entry_id"]), index.get(row["target_ids"])
            if a is not None and b is not None and a != b:
                found[kind].append((a, b))
    return found


def link_table(pairs):
    table: dict[int, list] = defaultdict(list)
    for a, b in pairs:
        if b not in table[a]:
            table[a].append(b)
    return table


def meanings_at(own_full, df, cap, eq_links, gloss_links):
    """Own content words, final meaning and class of every entry at one cap."""
    own = {i: content_words(s, df, cap) for i, s in enumerate(own_full)}
    via_eq = entry_meanings(own, eq_links)
    via_gloss = entry_meanings(own, gloss_links)
    meaning, klass = [], []
    for i in range(len(own_full)):
        if own[i]:
            meaning.append(own[i]); klass.append("with_own")
        elif via_eq[i]:
            meaning.append(via_eq[i]); klass.append("inherited_eq")
        elif via_gloss[i]:
            meaning.append(via_gloss[i]); klass.append("inherited_gloss")
        else:
            meaning.append(frozenset()); klass.append("without")
    return own, meaning, klass


def tally(labels, klass):
    out: dict[str, Counter] = defaultdict(Counter)
    for lab, k in zip(labels, klass):
        out[lab][k] += 1
    return {lab: {c: cnt[c] for c in CLASSES} for lab, cnt in sorted(out.items())}


def rate_fields(prefix, k, n):
    lo, hi = wilson(k, n)
    return {prefix + "pairs": n, prefix + "similar": k,
            prefix.rstrip("_") if prefix else "rate": (k / n if n else None),
            (prefix.rstrip("_") if prefix else "rate") + "_ci": [lo, hi]}


def draw_pairs(sample, n_pairs, seed):
    rng = random.Random(seed)
    m = len(sample)
    if m < 2:
        return [], []
    first, second = [], []
    for _ in range(n_pairs):
        i = rng.randrange(m)
        j = rng.randrange(m - 1)
        if j >= i:
            j += 1
        first.append(sample[i])
        second.append(sample[j])
    return first, second


def build_report(entries, xrefs, caps, n_pairs, seed):
    ids, types, poses, own_full, names = read_entries(entries)
    index = {e: i for i, e in enumerate(ids)}
    links = read_links(xrefs, index)
    eq_links, gloss_links = link_table(links["eq"]), link_table(links["gloss"])
    df = document_frequency(own_full)

    # Entries that have a meaning when there is no cap; the random pairs come from them, drawn once.
    _, meaning_all, _ = meanings_at(own_full, df, None, eq_links, gloss_links)
    sample = [i for i, m in enumerate(meaning_all) if m]
    first, second = draw_pairs(sample, n_pairs, seed)
    same_pos = [poses[a] == poses[b] for a, b in zip(first, second)]
    n_same = sum(same_pos)

    recall_sets = {}
    for kind in ("eq", "see"):
        seen, kept = set(), []
        for a, b in links[kind]:
            if own_full[a] and own_full[b] and (a, b) not in seen:
                seen.add((a, b)); kept.append((a, b))
        recall_sets[kind] = sorted(kept)

    by_freq = sorted(df.items(), key=lambda kv: (-kv[1], names[kv[0]]))
    result = {}
    for cap in caps:
        own, meaning, klass = meanings_at(own_full, df, cap, eq_links, gloss_links)
        counts = Counter(klass)
        row = {"entries": len(ids)}
        row.update({c: counts[c] for c in CLASSES})
        row["by_entry_type"] = tally(types, klass)
        row["by_pos"] = tally(poses, klass)
        k_all = k_same = 0
        for a, b, sp in zip(first, second, same_pos):
            if similar(meaning[a], meaning[b]):
                k_all += 1
                if sp:
                    k_same += 1
        row.update(rate_fields("random_", k_all, len(first)))
        row["random_rate"] = row.pop("random")
        row["random_rate_ci"] = row.pop("random_ci")
        row.update({"random_pairs_same_pos": n_same, "random_similar_same_pos": k_same,
                    "random_rate_same_pos": (k_same / n_same if n_same else None),
                    "random_rate_same_pos_ci": wilson(k_same, n_same)})
        for kind, prefix in (("eq", "recall"), ("see", "recall_see")):
            pairs = recall_sets[kind]
            k = sum(1 for a, b in pairs if similar(own[a], own[b]))
            row[prefix + "_pairs"] = len(pairs)
            row[prefix + "_similar"] = k
            row[prefix] = k / len(pairs) if pairs else None
            row[prefix + "_ci"] = wilson(k, len(pairs))
        dropped = [(names[w], c) for w, c in by_freq if cap is not None and c > cap][:15]
        row["dropped_examples"] = [{"word": w, "entries": c} for w, c in dropped]
        result[cap_key(cap)] = row

    return {"settings": {"entries_file": str(entries), "xrefs_file": str(xrefs),
                         "caps": [cap_key(c) for c in caps], "pairs": n_pairs, "seed": seed,
                         "entries_with_a_meaning_without_cap": len(sample),
                         "same_random_pairs_for_every_cap": True, "interval": "95% Wilson"},
            "caps": result}


def pct(rate, ci=None):
    if rate is None:
        return "n/a"
    text = f"{100 * rate:.2f}%"
    if ci and ci[0] is not None:
        text += f" ({100 * ci[0]:.2f}-{100 * ci[1]:.2f})"
    return text


def build_markdown(report):
    s = report["settings"]
    lines = ["# How similar in meaning are two dictionary entries?", "",
             f"Entries read from `{s['entries_file']}`; cross-references from `{s['xrefs_file']}`. "
             f"{s['entries_with_a_meaning_without_cap']} entries have a meaning when no cap is applied. "
             f"{s['pairs']} random pairs of different entries were drawn from them (seed {s['seed']}). "
             "The same pairs are used for every cap, so the rows can be compared directly.", "",
             "| Cap | Entries with own meaning | Meaning from an = link | Meaning from a Greek gloss link | "
             "No meaning | Random pairs similar | Same part of speech, similar | "
             "Same-word pairs recognised (=) | Related pairs recognised (see) |",
             "|---|---|---|---|---|---|---|---|---|"]
    for key in s["caps"]:
        r = report["caps"][key]
        lines.append(f"| {key} | {r['with_own']} | {r['inherited_eq']} | {r['inherited_gloss']} | {r['without']} | "
                     f"{pct(r['random_rate'], r['random_rate_ci'])} | "
                     f"{pct(r['random_rate_same_pos'], r['random_rate_same_pos_ci'])} | "
                     f"{pct(r['recall'], r['recall_ci'])} of {r['recall_pairs']} | "
                     f"{pct(r['recall_see'], r['recall_see_ci'])} of {r['recall_see_pairs']} |")
    lines += ["",
              "Column notes. **Cap**: a gloss word counts only if it occurs in at most this many entries (none = every word counts). "
              "**Entries with own meaning**: entries with at least one counting gloss word of their own. "
              "**Meaning from an = link**: entries with none of their own that borrow the words of the one entry a = reference points to. "
              "**Meaning from a Greek gloss link**: the same, for entries still without a meaning, borrowing through a Greek-language gloss link. "
              "**No meaning**: entries left with no counting word; they are similar to nothing. "
              "**Random pairs similar**: share of random pairs of entries that share a counting word, with a 95% Wilson interval in brackets; lower is stricter. "
              "**Same part of speech, similar**: the same share, counting only drawn pairs whose two entries have the same part of speech. "
              "**Same-word pairs recognised (=)**: share of pairs that the dictionary declares equal (single-target = references, both entries having gloss words of their own) whose own counting words overlap, with interval and the number of pairs; higher is better. "
              "**Related pairs recognised (see)**: the same for single-target see references.", "",
              "## Most frequent gloss words removed by each cap", ""]
    for key in s["caps"]:
        d = report["caps"][key]["dropped_examples"]
        lines.append(f"- cap {key}: " + (", ".join(f"{x['word']} ({x['entries']})" for x in d) if d else "nothing is removed"))
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Measure the meaning-similarity definition for several caps.")
    ap.add_argument("--entries", required=True)
    ap.add_argument("--xrefs", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--md", required=True)
    ap.add_argument("--caps", nargs="+", default=DEFAULT_CAPS)
    ap.add_argument("--pairs", type=int, default=2000000)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args(argv)
    caps = [parse_cap(c) for c in a.caps]
    report = build_report(a.entries, a.xrefs, caps, a.pairs, a.seed)
    Path(a.out).write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    Path(a.md).write_text(build_markdown(report), encoding="utf-8")


if __name__ == "__main__":
    main()
