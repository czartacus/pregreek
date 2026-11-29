"""Calibration of the equated-pairs analysis on invented lexicons (task T-023).

    python3 -m tools.equated_study --seeds 20 --out reports/equated.json --md reports/equated.md [--jobs 2]
    python3 -m tools.equated_study --first-seed 0 --seeds 10 --raw-out part0.json        (one part)
    python3 -m tools.equated_study --merge part0.json part1.json [--expect-first-seed 0 --expect-seeds 20] --out J --md M

Each lexicon (scenario, seed) is generated once with the full rule file and then
classified under four settings. Only the planted links are classified; there is
no search over pairs of words. Reproducible: the lexicon seed is a hash of
(scenario, seed), so results do not depend on --jobs, PYTHONHASHSEED or the
split into parts. Merging refuses parts made from different inputs or settings,
parts that overlap, gaps in the seeds, and a range other than the expected one.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from pregreek.equated import KINDS, equated_test, link_kind
from pregreek.rewrite import Relation, RewriteSet, load
from pregreek.stem import GREEK_ENDINGS
from pregreek.synth3 import KINDS as TRUTHS
from pregreek.synth3 import Synth3Config, generate3

ROOT = Path(__file__).resolve().parent.parent
RULES_PATH = ROOT / "rules" / "beekes2007.json"
PROFILE_PATH = ROOT / "data" / "greek_profile.json"
ALPHA = 0.05
SETTING_NAMES = ("literal-ending-k1", "all-ending-k1", "literal-ending-k2", "all-ending-k2")
_N = dict(rule=(0.0, 0.0), other=(.10, .10), synonym=(.20, .20), relative=(.10, .10))
_E = {**_N, "rule": (.05, .05)}
SCENARIOS = {
    "null-nothing": dict(_N),
    "null-equal": dict(_E),
    "null-synonyms-uneven": {**_E, "synonym": (.40, .10)},
    "null-relatives-uneven": {**_E, "relative": (.30, .05)},
    "null-other-uneven": {**_E, "other": (.25, .05)},
    "null-clustered": {**_E, "more": (.6, 0.0)},
    "null-coverage-uneven": {**_E, "partner_labelled": (.6, .05)},
    "power-8-4": {**_E, "rule": (.08, .04)},
    "power-6-3": {**_E, "rule": (.06, .03)},
    "power-10-5-noisy": {**_E, "rule": (.10, .05), "other": (.25, .25), "synonym": (.40, .40), "more": (.3, .3)},
}
SCENARIO_NAMES = tuple(SCENARIOS)


def fingerprint() -> dict:
    """What a run depended on, so that parts made from different inputs cannot be merged."""
    import platform

    def sha(path: Path) -> str:
        return hashlib.sha256(path.read_bytes()).hexdigest()

    code = hashlib.sha256()
    for f in sorted((ROOT / "pregreek").glob("*.py")) + [Path(__file__).resolve()]:
        code.update(f.name.encode() + b"\0" + f.read_bytes() + b"\0")
    return {"rules_sha256": sha(RULES_PATH), "profile_sha256": sha(PROFILE_PATH), "code_sha256": code.hexdigest(),
            "python": ".".join(platform.python_version_tuple()[:2])}


def derive_seed(scenario: str, seed: int) -> int:
    return int.from_bytes(hashlib.sha256(f"{scenario}|{seed}".encode()).digest()[:8], "big")


def make_relations(full: RewriteSet) -> dict[str, Relation]:
    literal = RewriteSet("literal", tuple(r for r in full.rules if not r.name.startswith("x:")))
    sets = {"literal": literal, "all": full}
    out = {}
    for name in SETTING_NAMES:
        rules, _, k = name.split("-")
        out[name] = Relation(sets[rules], int(k[1:]), endings=GREEK_ENDINGS)
    return out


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
    seed, scenario, sizes = args
    full = load(RULES_PATH)
    config = Synth3Config(seed=derive_seed(scenario, seed), **dict(sizes), **SCENARIOS[scenario])
    lex = generate3(config, full)
    out: dict[str, dict] = {}
    for name, relation in make_relations(full).items():
        res = equated_test(lex.entries, lex.links, relation, "flagged", "control")
        classes = {t: dict.fromkeys(KINDS, 0) for t in TRUTHS}
        for (i, j), t in zip(lex.links, lex.truth):
            classes[t][link_kind(lex.entries[i].segments, lex.entries[j].segments, relation)] += 1
        out[name] = {"p_rate": res.p_rate, "p_share": res.p_share,
                     "units": [res.units_flag, res.units_control], "rule": [res.rule_flag, res.rule_control],
                     "near": [res.near_flag, res.near_control], "mixed": res.mixed, "classes": classes}
    return {"seed": seed, "scenario": scenario, "settings": out}


# ------------------------------------------------------------------ summary

def mean(xs):
    return sum(xs) / len(xs) if xs else None


def summarise(results: list[dict], seed_list: list[int]) -> dict:
    by = {(r["seed"], r["scenario"]): r for r in results}
    settings: dict = {}
    for name in SETTING_NAMES:
        scen: dict = {}
        pooled = {t: dict.fromkeys(KINDS, 0) for t in TRUTHS}
        for sc in SCENARIO_NAMES:
            rs = [by[(seed, sc)]["settings"][name] for seed in seed_list]
            n = len(rs)
            row: dict = {}
            ci: dict = {}
            for col, key in (("reject_rate", "p_rate"), ("reject_share", "p_share")):
                x = sum(r[key] <= ALPHA for r in rs)
                row[col] = x / n
                row[col + "_n"] = [x, n]
                ci[col] = wilson(x, n)
            for key in ("units", "rule", "near"):
                row[f"{key}_flagged"] = mean([r[key][0] for r in rs])
                row[f"{key}_control"] = mean([r[key][1] for r in rs])
            row["mixed"] = mean([r["mixed"] for r in rs])
            classes = {t: dict.fromkeys(KINDS, 0) for t in TRUTHS}
            for r in rs:
                for t in TRUTHS:
                    for k in KINDS:
                        classes[t][k] += r["classes"][t][k]
                        pooled[t][k] += r["classes"][t][k]
            row["classes"] = classes
            row["ci95"] = {k: (list(v) if v else None) for k, v in ci.items()}
            scen[sc] = row
        cls = {}
        for t in TRUTHS:
            total = sum(pooled[t].values())
            cls[t] = {"n": total, **{k: (pooled[t][k] / total if total else None) for k in KINDS},
                      "counts": pooled[t]}
        other_total = sum(pooled["other"].values())
        settings[name] = {
            "scenarios": scen, "classification": cls,
            "chance_rule": pooled["other"]["rule"] / other_total if other_total else None,
            "chance_rule_n": [pooled["other"]["rule"], other_total],
            "chance_rule_ci95": (list(wilson(pooled["other"]["rule"], other_total))
                                 if other_total else None),
        }
    return settings


def pct(v, ci=None) -> str:
    if v is None:
        return "n/a"
    s = f"{100 * v:.1f}%"
    return s + (f" ({100 * ci[0]:.0f}-{100 * ci[1]:.0f})" if ci else "")


def markdown(data: dict) -> str:
    cfg = data["config"]
    lines = ["# Calibration of the equated-pairs analysis", "",
             f"Invented lexicons, seeds {cfg['first_seed']}..{cfg['first_seed'] + cfg['seeds'] - 1} "
             f"({cfg['seeds']} lexicons per scenario). Each lexicon has {cfg['lexicon']['n_flagged']} flagged, "
             f"{cfg['lexicon']['n_control']} control and {cfg['lexicon']['n_unlabelled']} unlabelled base words, "
             f"plus the planted linked partners. The same lexicons are read under each of the four settings. "
             f"Computed in {cfg['shards']} part(s).", ""]
    for name in SETTING_NAMES:
        s = data["settings"][name]
        lines += [f"## Setting {name}", "",
                  "Scenarios. Percentages are shares of lexicons with a significant result (p at most 0.05), "
                  "with a 95% interval in brackets. Counts are means per lexicon, shown as flagged / control.", "",
                  "| scenario | rejects, rate test | rejects, share test | word groups | groups with a rule link | "
                  "groups with any variant | mixed groups set aside |",
                  "|---|---|---|---|---|---|---|"]
        for sc in SCENARIO_NAMES:
            r = s["scenarios"][sc]
            c = r["ci95"]
            lines.append(f"| {sc} | {pct(r['reject_rate'], c['reject_rate'])} | {pct(r['reject_share'], c['reject_share'])} | "
                         f"{r['units_flagged']:.1f} / {r['units_control']:.1f} | {r['rule_flagged']:.1f} / {r['rule_control']:.1f} | "
                         f"{r['near_flagged']:.1f} / {r['near_control']:.1f} | {r['mixed']:.1f} |")
        lines += ["", "How the planted links were classified (all scenarios pooled). Each row is what the link really is; "
                  "the columns are what the analysis called it.", "",
                  "| really is | links | called same stem | called far apart | called rule-related | called near but not rule |",
                  "|---|---|---|---|---|---|"]
        for t in TRUTHS:
            c = s["classification"][t]
            lines.append(f"| {t} | {c['n']} | " + " | ".join(pct(c[k]) for k in KINDS) + " |")
        ci = s["chance_rule_ci95"]
        lines += ["", f"chance_rule: {pct(s['chance_rule'], ci)}. This is the share of near-miss links, which were made by one "
                  "random edit and have nothing to do with the rules, that the rule list nevertheless calls rule-related.", ""]
    lines += ["## How to read these tables", "",
              "- Null scenarios (names starting null-) have the same true rate of rule variants in both groups, "
              "so a significant result is a false alarm. A good result is near 5% or below. Clearly more than 5% "
              "means the test is too eager in that situation.",
              "- Power scenarios (power-) have more rule variants among flagged words than control words. A good "
              "result is high, ideally 80% or more.",
              "- Rate test compares, per group, the share of word groups that contain a rule-related link. "
              "Share test compares the share among groups that have any near variant.",
              "- A word group is a word together with the words linked to it by a rule or near-miss link, counted once.",
              "- chance_rule is the background level. Near-miss links are made without the rule list, so the share "
              "called rule-related is the rate at which the rule list matches a near pair by accident. "
              "The higher it is, the more the rule list is just a loose description of any small difference, "
              "and the harder it is to see a real excess of rule variants.",
              "- The classification table also shows whether the analysis recovers what was planted: rule links "
              "should mostly be called rule-related, relatives same stem, and synonyms far apart.", ""]
    return "\n".join(lines)


# ------------------------------------------------------------------ main

def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=20)
    ap.add_argument("--first-seed", type=int, default=0)
    ap.add_argument("--out")
    ap.add_argument("--md")
    ap.add_argument("--raw-out")
    ap.add_argument("--merge", nargs="+")
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--expect-first-seed", type=int, default=None)
    ap.add_argument("--expect-seeds", type=int, default=None)
    ap.add_argument("--n-flagged", type=int, default=None, help="labelled base words per lexicon (default 300)")
    ap.add_argument("--n-control", type=int, default=None, help="comparison base words per lexicon (default 400)")
    ap.add_argument("--n-unlabelled", type=int, default=None, help="unlabelled base words per lexicon (default 800)")
    a = ap.parse_args(argv)
    if a.merge and a.raw_out:
        ap.error("--merge and --raw-out do not go together")
    if not a.raw_out and not (a.out and a.md):
        ap.error("give --out and --md, or --raw-out")

    if a.merge:
        parts = [json.loads(Path(f).read_text(encoding="utf-8")) for f in a.merge]
        base = parts[0]["config"]
        for f, part in zip(a.merge[1:], parts[1:]):
            if part["config"] != base:
                ap.error(f"{f} was made with different inputs or settings than {a.merge[0]}")
        if base["inputs"] != fingerprint():
            ap.error("the rule file, sound profile, code or Python version here differ from those the parts were computed with")
        results = [r for part in parts for r in part["results"]]
        keys = [(r["seed"], r["scenario"]) for r in results]
        if len(set(keys)) != len(keys):
            ap.error("the parts overlap: a seed and scenario appears twice")
        seed_list = sorted({r["seed"] for r in results})
        if not seed_list or seed_list != list(range(seed_list[0], seed_list[0] + len(seed_list))):
            ap.error(f"the parts leave a gap in the seeds: {seed_list}")
        if set(keys) != {(seed, sc) for seed in seed_list for sc in SCENARIO_NAMES}:
            ap.error("a scenario is missing for some seed")
        if a.expect_first_seed is not None and seed_list[0] != a.expect_first_seed:
            ap.error(f"the parts start at seed {seed_list[0]}, expected {a.expect_first_seed}")
        if a.expect_seeds is not None and len(seed_list) != a.expect_seeds:
            ap.error(f"the parts cover {len(seed_list)} seeds, expected {a.expect_seeds}")
        cfg = dict(base)
        shards = len(parts)
    else:
        seed_list = list(range(a.first_seed, a.first_seed + a.seeds))
        d = Synth3Config(seed=0)
        sizes = {"n_flagged": a.n_flagged or d.n_flagged, "n_control": a.n_control or d.n_control,
                 "n_unlabelled": a.n_unlabelled if a.n_unlabelled is not None else d.n_unlabelled}
        cfg = {"scenarios": SCENARIOS, "settings": list(SETTING_NAMES), "alpha": ALPHA,
               "lexicon": sizes, "inputs": fingerprint()}
        tasks = [(seed, sc, tuple(sorted(sizes.items()))) for seed in seed_list for sc in SCENARIO_NAMES]
        with ProcessPoolExecutor(max_workers=max(1, a.jobs)) as pool:
            results = list(pool.map(run_task, tasks))
        shards = 1
        if a.raw_out:
            Path(a.raw_out).write_text(json.dumps({"config": cfg, "results": results}, sort_keys=True) + "\n",
                                       encoding="utf-8")
        if not (a.out and a.md):
            return

    data = {"config": {**cfg, "seeds": len(seed_list), "first_seed": seed_list[0], "shards": shards},
            "settings": summarise(results, seed_list)}
    Path(a.out).write_text(json.dumps(data, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    Path(a.md).write_text(markdown(data), encoding="utf-8")


if __name__ == "__main__":
    main()
