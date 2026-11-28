"""Measure how the permutation tests behave on synthetic lexicons.

    python -m tools.calibrate --runs 200 --spec-runs 40 --shuffles 199 --jobs 4 \
        --out reports/calibration.json --md reports/calibration.md

Everything is reproducible: lexicon seeds are 0..runs-1 and every test's rng
seed is derived from (scenario, seed, test) by a hash.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from pregreek.contrast3 import cluster_contrast_test
from pregreek.stats import flag_contrast_test, shuffle_test, specificity_test
from pregreek.synth import CONSONANTS, DEFAULT_TRUE_RULES, VOWELS, SynthConfig, generate

SCENARIOS = (
    ("quiet", 0.0, 0.0),
    ("planted-2", 0.02, 0.0),
    ("planted-5", 0.05, 0.0),
    ("planted-10", 0.10, 0.0),
    ("planted-30", 0.30, 0.0),
    ("confound-only", 0.0, 0.08),
    ("equal", 0.08, 0.08),
    ("equal-random", 0.08, 0.08),
    ("planted-random-5", 0.05, 0.0),
)
RANDOM_COUNT_SCENARIOS = frozenset({"equal-random", "planted-random-5"})
ALPHA = 0.05
GROUPS = (frozenset(CONSONANTS), frozenset(VOWELS))
SPEC_RULESETS = 19
SPEC_SHUFFLES = 99


def derive_seed(scenario: str, seed: int, test: str) -> int:
    digest = hashlib.sha256(f"{scenario}|{seed}|{test}".encode()).digest()
    return int.from_bytes(digest[:8], "big")


def run_one(task: tuple) -> dict:
    scenario, planted, confound, seed, n_shuffles, do_spec, contrast = task
    contrast_fn = cluster_contrast_test if contrast == "clusters" else flag_contrast_test
    lex = generate(SynthConfig(seed=seed, n_inherited=1200, n_substrate=300, n_clusters=40,
                               cluster_size=4, family_rate=0.1,
                               planted_rate=planted, confound_rate=confound,
                               random_counts=scenario in RANDOM_COUNT_SCENARIOS))
    sh = shuffle_test(lex.entries, DEFAULT_TRUE_RULES, 1, lex.sim, n_shuffles,
                      random.Random(derive_seed(scenario, seed, "shuffle")))
    ct = contrast_fn(lex.entries, DEFAULT_TRUE_RULES, 1, lex.sim, "substrate", n_shuffles,
                     random.Random(derive_seed(scenario, seed, "contrast")))
    out = {
        "scenario": scenario, "seed": seed,
        "shuffle": {"p": sh.p_value, "n_form_pairs": sh.n_form_pairs,
                    "observed": sh.observed, "expected": sh.expected},
        "contrast": {"p": ct.p_value, "observed": ct.observed},
    }
    if do_spec:
        sp = specificity_test(lex.entries, DEFAULT_TRUE_RULES, 1, lex.sim, GROUPS,
                              SPEC_RULESETS, SPEC_SHUFFLES,
                              random.Random(derive_seed(scenario, seed, "specificity")))
        out["specificity"] = {"p": sp.p_value, "n_candidates": sp.n_candidates,
                              "target_z": sp.target.z}
    return out


def wilson(k: int, n: int, z: float = 1.959964) -> tuple[float, float]:
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / d
    return (max(0.0, centre - half), min(1.0, centre + half))


def mean(xs) -> float:
    xs = list(xs)
    return sum(xs) / len(xs) if xs else float("nan")


def summarize(results: list[dict]) -> dict:
    report = {}
    for name, _, _ in SCENARIOS:
        rows = sorted((r for r in results if r["scenario"] == name), key=lambda r: r["seed"])
        entry = {}
        for test in ("shuffle", "contrast", "specificity"):
            ps = [r[test]["p"] for r in rows if test in r]
            k = sum(p <= ALPHA for p in ps)
            lo, hi = wilson(k, len(ps))
            entry[test] = {"runs": len(ps), "rejections": k,
                           "rejection_rate": k / len(ps) if ps else None,
                           "wilson_low": lo, "wilson_high": hi, "p_values": ps}
        entry["shuffle"]["mean_form_pairs"] = mean(r["shuffle"]["n_form_pairs"] for r in rows)
        entry["shuffle"]["mean_observed"] = mean(r["shuffle"]["observed"] for r in rows)
        entry["shuffle"]["mean_expected"] = mean(r["shuffle"]["expected"] for r in rows)
        spec = [r["specificity"] for r in rows if "specificity" in r]
        entry["specificity"]["mean_candidates"] = mean(s["n_candidates"] for s in spec)
        report[name] = entry
    return report


def markdown(report: dict, args) -> str:
    lines = [
        "# Calibration report",
        "",
        f"contrast test: {args.contrast}; runs={args.runs}, spec-runs={args.spec_runs}, shuffles={args.shuffles}; "
        f"specificity: {SPEC_RULESETS} rule sets, {SPEC_SHUFFLES} shuffles. "
        f"Rejection = p <= {ALPHA}; interval is a 95% Wilson interval.",
        "",
        "| Scenario | Test | Runs | Rejection rate | 95% interval | Mean form pairs | Mean observed | Mean expected |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for name, _, _ in SCENARIOS:
        for test in ("shuffle", "contrast", "specificity"):
            t = report[name][test]
            if not t["runs"]:
                continue
            extra = ("| %.1f | %.1f | %.1f " % (t["mean_form_pairs"], t["mean_observed"], t["mean_expected"])
                     if test == "shuffle" else "| | | ")
            lines.append(f"| {name} | {test} | {t['runs']} | {t['rejection_rate']:.3f} "
                         f"| [{t['wilson_low']:.3f}, {t['wilson_high']:.3f}] {extra}|")
    return "\n".join(lines) + "\n"


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--runs", type=int, default=200)
    ap.add_argument("--spec-runs", type=int, default=40)
    ap.add_argument("--shuffles", type=int, default=199)
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--contrast", choices=("pairs", "clusters"), default="pairs",
                    help="what the contrast test counts: similar form pairs or clusters of them")
    ap.add_argument("--out", required=True)
    ap.add_argument("--md", required=True)
    args = ap.parse_args(argv)

    tasks = [(name, planted, confound, seed, args.shuffles, seed < args.spec_runs, args.contrast)
             for name, planted, confound in SCENARIOS for seed in range(args.runs)]
    if args.jobs > 1:
        with ProcessPoolExecutor(max_workers=args.jobs) as pool:
            results = list(pool.map(run_one, tasks, chunksize=1))
    else:
        results = [run_one(t) for t in tasks]

    report = summarize(results)
    meta = {"runs": args.runs, "spec_runs": args.spec_runs, "shuffles": args.shuffles,
            "contrast": args.contrast, "alpha": ALPHA, "specificity_rulesets": SPEC_RULESETS,
            "specificity_shuffles": SPEC_SHUFFLES}
    for path in (args.out, args.md):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps({"meta": meta, "scenarios": report, "results": results},
                                         indent=1, sort_keys=True) + "\n", encoding="utf-8")
    Path(args.md).write_text(markdown(report, args), encoding="utf-8")


if __name__ == "__main__":
    main()
