"""How permissive is each way of applying the rewrite rules? (task T-015)

    python3 -m tools.permissiveness --seeds 20 --out reports/permissiveness-001.json \
        --md reports/permissiveness-001.md [--transcription PATH] [--n-flagged 500 --n-unflagged 2000] \
        [--jobs 2] [--skip NAME ...]

Twelve settings (rules x unit x k) are measured on invented Greek-like lexicons
(pregreek.synth2). Lexicons are always generated with the full rule file.
Reproducible: lexicon seeds are 0..seeds-1, every test's rng seed is a hash of
(setting, scenario, seed), and results do not depend on --jobs.
The transcription (optional) is read and counted; no word from it is stored or printed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import time
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from pathlib import Path

from pregreek.examples import parse_group, read_rows
from pregreek.pairs2 import related_pairs
from pregreek.rewrite import Relation, RewriteSet, load, relation_distance
from pregreek.contrast3 import cluster_contrast_test   # counts sets of variants, not pairs (T-018)
from pregreek.stem import GREEK_ENDINGS
from pregreek.synth2 import Synth2Config, generate2

ROOT = Path(__file__).resolve().parent.parent
RULES_PATH = ROOT / "rules" / "beekes2007.json"
PROFILE_PATH = ROOT / "data" / "greek_profile.json"
N_SHUFFLES = 99
N_BOOT = 499


def fingerprint() -> dict:
    """What a run depended on, so that parts made from different inputs cannot be merged (R-003 F9)."""
    import platform

    def sha(path: Path) -> str:
        return hashlib.sha256(path.read_bytes()).hexdigest()

    code = hashlib.sha256()
    for f in sorted((ROOT / "pregreek").glob("*.py")) + [Path(__file__).resolve()]:
        code.update(f.name.encode() + b"\0" + f.read_bytes() + b"\0")
    return {"rules_sha256": sha(RULES_PATH), "profile_sha256": sha(PROFILE_PATH), "code_sha256": code.hexdigest(),
            "python": ".".join(platform.python_version_tuple()[:2])}
ALPHA = 0.05
SCENARIOS = {
    "quiet": {},
    "planted": dict(variant_flagged=0.03, two_step_share=0.25, extended_share=0.2, ending_change=0.5),
    "equal": dict(variant_flagged=0.03, variant_unflagged=0.03, two_step_share=0.25,
                  extended_share=0.2, ending_change=0.5),
    "families": dict(family_flagged=0.15, family_unflagged=0.05),
}
RULE_SETS = ("literal", "all")
UNITS = ("whole", "trim3", "ending")
KS = (1, 2)
SETTING_NAMES = tuple(f"{r}-{u}-k{k}" for r in RULE_SETS for u in UNITS for k in KS)


def derive_seed(setting: str, scenario: str, seed: int) -> int:
    digest = hashlib.sha256(f"{setting}|{scenario}|{seed}".encode()).digest()
    return int.from_bytes(digest[:8], "big")


def rule_sets(full: RewriteSet) -> dict[str, RewriteSet]:
    literal = RewriteSet("literal", tuple(r for r in full.rules if not r.name.startswith("x:")))
    return {"literal": literal, "all": full}


def make_relation(name: str, sets: dict[str, RewriteSet]) -> Relation:
    rules, unit, k = name.split("-")
    k = int(k[1:])
    rs = sets[rules]
    if unit == "whole":
        return Relation(rs, k)
    if unit == "trim3":
        return Relation(rs, k, drop=3)
    return Relation(rs, k, endings=GREEK_ENDINGS)


def wilson(x: int, n: int, z: float = 1.959964) -> tuple[float, float] | None:
    if n == 0:
        return None
    p = x / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / den
    return max(0.0, centre - half), min(1.0, centre + half)


# ------------------------------------------------------------------ one lexicon

def run_task(args: tuple) -> dict:
    seed, scenario, n_flagged, n_unflagged, skip = args
    full = load(RULES_PATH)
    sets = rule_sets(full)
    config = Synth2Config(seed=seed, n_flagged=n_flagged, n_unflagged=n_unflagged, **SCENARIOS[scenario])
    lex = generate2(config, full)
    n = len(lex.entries)
    out: dict[str, dict] = {}
    for name in SETTING_NAMES:
        if name in skip:
            continue
        relation = make_relation(name, sets)
        rec: dict = {}
        if scenario != "equal":
            t0 = time.perf_counter()
            pairs = related_pairs([e.segments for e in lex.entries], relation)
            rec["seconds"] = time.perf_counter() - t0
            found = {(i, j) for i, j, _ in pairs}
            if scenario == "quiet":
                meanings = [e.meaning for e in lex.entries]
                rec["n_words"] = n
                rec["pairs"] = len(pairs)
                rec["similar"] = sum(1 for i, j, _ in pairs if lex.sim(meanings[i], meanings[j]))
            elif scenario == "planted":
                groups = {"all": [], "same": [], "changed": [], "one": [], "two": []}
                for i, j, steps in lex.variant_pairs:
                    hit = (i, j) in found
                    same = lex.entries[i].segments[len(lex.stems[i]):] == lex.entries[j].segments[len(lex.stems[j]):]
                    for key in ("all", "same" if same else "changed", "one" if steps == 1 else "two"):
                        groups[key].append(hit)
                for key, hits in groups.items():
                    rec[f"rec_{key}"] = [sum(hits), len(hits)]
            else:
                hits = [(i, j) in found for i, j in lex.family_pairs]
                rec["fam"] = [sum(hits), len(hits)]
        rng = random.Random(derive_seed(name, scenario, seed))
        res = cluster_contrast_test([e for e in lex.entries], relation, relation.k, lex.sim, "flagged",
                                 N_SHUFFLES, rng, n_boot=N_BOOT)
        rec["p"] = res.p_value
        out[name] = rec
    return {"seed": seed, "scenario": scenario, "n_words": n, "settings": out}


# ------------------------------------------------------------------ fidelity

def fidelity_groups(path: str) -> list[list[tuple[str, ...]]]:
    groups = []
    for row in read_rows(path):
        if row["kind"] != "example" or row["section"] in ("B2", "C2"):
            continue
        seen: list[tuple[str, ...]] = []
        for f in parse_group(row["text"]):
            if f.segments and not f.is_stem and f.segments not in seen:
                seen.append(f.segments)
        if len(seen) >= 2:
            groups.append(seen)
    return groups


def run_fidelity(args: tuple) -> dict:
    rules_name, unit, path = args
    full = load(RULES_PATH)
    sets = rule_sets(full)
    relation = make_relation(f"{rules_name}-{unit}-k1", sets)
    dists = []
    for forms in fidelity_groups(path):
        for a, b in combinations(forms, 2):
            dists.append(relation_distance(a, b, relation))
    return {"rules": rules_name, "unit": unit,
            "n": len(dists),
            "related": {k: sum(1 for d in dists if d is not None and 1 <= d <= k) for k in KS}}


# ------------------------------------------------------------------ summary

def mean(xs):
    return sum(xs) / len(xs) if xs else None


def summarise(results: list[dict], names: list[str], seed_list: list[int], fid: dict | None) -> dict:
    seeds = len(seed_list)
    by = {(r["seed"], r["scenario"]): r for r in results}
    settings: dict[str, dict] = {}
    for name in names:
        row: dict = {}
        ci: dict = {}
        per_seed: list[dict] = []
        secs, q_pairs, q_sim = [], [], []
        rec = {key: [0, 0] for key in ("all", "same", "changed", "one", "two")}
        fam = [0, 0]
        pw = {s: 0 for s in SCENARIOS}
        for seed in seed_list:
            ps: dict = {"seed": seed}
            for sc in SCENARIOS:
                r = by[(seed, sc)]["settings"][name]
                n_words = by[(seed, sc)]["n_words"]
                if "seconds" in r:
                    secs.append(r["seconds"])
                    ps[f"seconds_{sc}"] = r["seconds"]
                ps[f"p_{sc}"] = r["p"]
                pw[sc] += r["p"] <= ALPHA
                if sc == "quiet":
                    q_pairs.append(r["pairs"] / n_words * 1000)
                    q_sim.append(r["similar"] / n_words * 1000)
                    ps["pairs_per_1000"] = q_pairs[-1]
                    ps["chance_similar_per_1000"] = q_sim[-1]
                elif sc == "planted":
                    for key in rec:
                        x, d = r[f"rec_{key}"]
                        rec[key][0] += x
                        rec[key][1] += d
                    ps["recall"] = r["rec_all"][0] / r["rec_all"][1] if r["rec_all"][1] else None
                elif sc == "families":
                    fam[0] += r["fam"][0]
                    fam[1] += r["fam"][1]
                    ps["family_related"] = r["fam"][0] / r["fam"][1] if r["fam"][1] else None
            per_seed.append(ps)
        row["pairs_per_1000"] = mean(q_pairs)
        row["chance_similar_per_1000"] = mean(q_sim)
        for key, col in (("all", "recall"), ("same", "recall_same_ending"), ("changed", "recall_changed_ending"),
                         ("one", "recall_one_step"), ("two", "recall_two_step")):
            x, d = rec[key]
            row[col] = x / d if d else None
            row[col + "_n"] = [x, d]
            ci[col] = wilson(x, d)
        row["family_related"] = fam[0] / fam[1] if fam[1] else None
        row["family_related_n"] = fam[:]
        ci["family_related"] = wilson(*fam)
        for sc, col in (("planted", "power"), ("quiet", "false_alarm_quiet"), ("equal", "false_alarm_equal"),
                        ("families", "false_alarm_families")):
            row[col] = pw[sc] / seeds
            row[col + "_n"] = [pw[sc], seeds]
            ci[col] = wilson(pw[sc], seeds)
        row["seconds"] = mean(secs)
        if fid is not None:
            rules_name, unit, k = name.split("-")
            f = fid[(rules_name, unit)]
            x = f["related"][int(k[1:])]
            row["fidelity"] = x / f["n"] if f["n"] else None
            row["fidelity_pairs"] = f["n"]
            ci["fidelity"] = wilson(x, f["n"])
        row["ci95"] = {k: (list(v) if v else None) for k, v in ci.items()}
        row["per_seed"] = per_seed
        settings[name] = row
    return settings


def _pct(row: dict, key: str) -> str:
    v = row.get(key)
    if v is None:
        return "n/a"
    c = row["ci95"].get(key)
    return f"{100 * v:.1f}% ({100 * c[0]:.0f}-{100 * c[1]:.0f})" if c else f"{100 * v:.1f}%"


def markdown(data: dict) -> str:
    cfg = data["config"]
    has_fid = cfg["fidelity"]
    cols = [("pairs_per_1000", "pairs/1000", "num"), ("chance_similar_per_1000", "chance-similar/1000", "num"),
            ("recall", "recall", "pct"), ("recall_same_ending", "same ending", "pct"),
            ("recall_changed_ending", "changed ending", "pct"), ("recall_one_step", "one step", "pct"),
            ("recall_two_step", "two steps", "pct"), ("family_related", "family related", "pct"),
            ("power", "power", "pct"), ("false_alarm_quiet", "FA quiet", "pct"),
            ("false_alarm_equal", "FA equal", "pct"), ("false_alarm_families", "FA families", "pct")]
    if has_fid:
        cols.append(("fidelity", "fidelity", "pct"))
    lines = ["# Permissiveness of the ways of applying the rules", "",
             f"Seeds: {cfg['seeds']} ({cfg['first_seed']}..{cfg['first_seed'] + cfg['seeds'] - 1}). "
             f"Computed in {cfg.get('shards', 1)} part(s). "
             f"Lexicon size per lexicon: {cfg['n_flagged']} flagged + "
             f"{cfg['n_unflagged']} unflagged base words (variants and relatives are added to these).",
             f"Contrast test: sets of variants are counted, not pairs (pregreek.contrast3). "
             f"Settings skipped (--skip): {', '.join(cfg['skip']) if cfg['skip'] else 'none'}. "
             f"Settings measured: {len(data['settings'])} of {len(SETTING_NAMES)}.",
             f"Transcription used for fidelity: {'yes' if has_fid else 'no'}. Tests: 99 shuffles, 499 bootstrap draws, "
             f"alpha {ALPHA}.", "",
             "| setting | " + " | ".join(c[1] for c in cols) + " | seconds |" + (" fidelity pairs |" if has_fid else ""),
             "|" + "---|" * (len(cols) + 2 + (1 if has_fid else 0))]
    for name, row in data["settings"].items():
        cells = []
        for key, _, kind in cols:
            if kind == "num":
                cells.append("n/a" if row[key] is None else f"{row[key]:.2f}")
            else:
                cells.append(_pct(row, key))
        sec = "n/a" if row["seconds"] is None else f"{row['seconds']:.2f}"
        extra = f" {row['fidelity_pairs']} |" if has_fid else ""
        lines.append(f"| {name} | " + " | ".join(cells) + f" | {sec} |" + extra)
    lines += ["", "Rates are shares with 95% Wilson intervals in brackets (percent). n/a means there was nothing to measure it on.", "",
              "How to read the columns:",
              "- setting: rules (literal = rules not named x:, all = every rule), unit (whole = whole words, trim3 = up to 3 final "
              "segments ignored on each word, ending = the listed Greek citation ending removed), and k (most rewrites allowed).",
              "- pairs/1000: related word pairs per 1,000 words in a lexicon where nothing is planted (mean over seeds). Lower means a stricter setting.",
              "- chance-similar/1000: of those pairs, the ones whose meanings happen to be similar, per 1,000 words. With nothing planted this is pure chance.",
              "- recall: share of the planted variant pairs that the setting counts as related (pooled over seeds; interval over pairs, treating them as independent). "
              "The next four columns split it by whether the variant kept its ending, got a different one, and whether one or two rewrites were used.",
              "- family related: share of ordinary word families (same stem, different ending) the setting counts as related. It should be near zero.",
              "- power: share of seeds in which the flag contrast test gives p <= 0.05 when only flagged words get planted variants.",
              "- FA quiet / FA equal / FA families: the same share of seeds with p <= 0.05 when nothing is planted, when flagged and unflagged words get variants at equal rates, "
              "and when only word families are planted. Should be near 5%.",
              "- seconds: mean time to find all related pairs of one lexicon (quiet, planted and families lexicons).",
              ]
    if has_fid:
        lines.append("- fidelity: among pairs of different full-word forms in the source's own example groups, the share the setting counts as related "
                     "(fidelity pairs gives how many pairs there were). No source words are shown.")
    return "\n".join(lines) + "\n"


def main(argv=None) -> None:
    """Three ways to run.

    One go:      --seeds N --out J --md M [--transcription T]
    One part:    --first-seed K --seeds N --raw-out RAW      (for parallel runs, e.g. GitHub Actions)
    Put together: --merge RAW [RAW ...] --out J --md M [--transcription T]

    Every part records what it depended on: hashes of the rule file, the sound
    profile and the code, and the Python version. Parts that differ in any of
    these are refused.

    A merged run gives exactly the numbers of a one-go run over the same seeds
    (apart from timings), because every random number depends only on
    (setting, scenario, seed). Merging refuses parts that disagree in their
    settings, overlap, or leave a gap in the seeds.
    """
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=20)
    ap.add_argument("--first-seed", type=int, default=0)
    ap.add_argument("--out")
    ap.add_argument("--md")
    ap.add_argument("--raw-out")
    ap.add_argument("--merge", nargs="+")
    ap.add_argument("--transcription", default=None)
    ap.add_argument("--n-flagged", type=int, default=500)
    ap.add_argument("--n-unflagged", type=int, default=2000)
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--skip", nargs="*", default=[])
    ap.add_argument("--expect-first-seed", type=int, default=None, help="with --merge: the first seed the parts must cover")
    ap.add_argument("--expect-seeds", type=int, default=None, help="with --merge: how many seeds the parts must cover")
    a = ap.parse_args(argv)
    for s in a.skip:
        if s not in SETTING_NAMES:
            ap.error(f"unknown setting {s!r}")
    if a.merge and a.raw_out:
        ap.error("--merge and --raw-out do not go together")
    if not a.raw_out and not (a.out and a.md):
        ap.error("give --out and --md, or --raw-out")

    if a.merge:
        parts = [json.loads(Path(f).read_text(encoding="utf-8")) for f in a.merge]
        base = parts[0]["config"]
        for part in parts[1:]:
            if part["config"] != base:
                ap.error("the parts were run with different settings")
        results = [r for part in parts for r in part["results"]]
        keys = [(r["seed"], r["scenario"]) for r in results]
        if len(set(keys)) != len(keys):
            ap.error("the parts overlap: a seed and scenario appears twice")
        seed_list = sorted({r["seed"] for r in results})
        if seed_list != list(range(seed_list[0], seed_list[0] + len(seed_list))):
            ap.error(f"the parts leave a gap in the seeds: {seed_list}")
        if set(keys) != {(seed, sc) for seed in seed_list for sc in SCENARIOS}:
            ap.error("a scenario is missing for some seed")
        if a.expect_first_seed is not None and seed_list[0] != a.expect_first_seed:
            ap.error(f"the parts start at seed {seed_list[0]}, expected {a.expect_first_seed}")
        if a.expect_seeds is not None and len(seed_list) != a.expect_seeds:
            ap.error(f"the parts cover {len(seed_list)} seeds, expected {a.expect_seeds}")
        if a.transcription and base.get("inputs", {}).get("rules_sha256") != fingerprint()["rules_sha256"]:
            ap.error("the rule file here is not the one the parts were computed with; fidelity would not match")
        cfg = dict(base)
        skip = tuple(cfg["skip"])
        shards = len(parts)
    else:
        skip = tuple(a.skip)
        seed_list = list(range(a.first_seed, a.first_seed + a.seeds))
        cfg = {"contrast": "clusters", "n_flagged": a.n_flagged, "n_unflagged": a.n_unflagged,
               "skip": list(skip), "scenarios": SCENARIOS, "alpha": ALPHA, "n_shuffles": N_SHUFFLES,
               "n_boot": N_BOOT, "inputs": fingerprint()}
        tasks = [(seed, sc, a.n_flagged, a.n_unflagged, skip) for seed in seed_list for sc in SCENARIOS]
        with ProcessPoolExecutor(max_workers=max(1, a.jobs)) as pool:
            results = list(pool.map(run_task, tasks))
        shards = 1
        if a.raw_out:
            Path(a.raw_out).write_text(json.dumps({"config": cfg, "results": results}, sort_keys=True) + "\n",
                                       encoding="utf-8")
        if not (a.out and a.md):
            return

    names = [n for n in SETTING_NAMES if n not in skip]
    fid = None
    if a.transcription:
        fid_tasks = [(r, u, a.transcription) for r in RULE_SETS for u in UNITS]
        with ProcessPoolExecutor(max_workers=max(1, a.jobs)) as pool:
            fid = {(f["rules"], f["unit"]): f for f in pool.map(run_fidelity, fid_tasks)}
    data = {
        "config": {**cfg, "seeds": len(seed_list), "first_seed": seed_list[0], "shards": shards,
                   "fidelity": bool(a.transcription)},
        "settings": summarise(results, names, seed_list, fid),
    }
    Path(a.out).write_text(json.dumps(data, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    Path(a.md).write_text(markdown(data), encoding="utf-8")


if __name__ == "__main__":
    main()
