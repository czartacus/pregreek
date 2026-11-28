# pregreek

A pre-registered, reproducible test of the Pre-Greek substrate hypothesis.

The question: do the phonological markers used to identify "Pre-Greek" loanwords
occur in Ancient Greek vocabulary beyond chance and beyond their rate in inherited
words, and do the marked words behave as one source or several?

Current state: see `anchor/STATUS.md`. The statistical harness runs on invented data.
The real lexicon (LSJ) has been ingested and described, but no test statistic has
been computed on it, and none will be before the pre-registration is frozen.

## Where things are

| Path | What |
|---|---|
| `anchor/INTENT.md` | Goal, done-criteria, scope, research questions |
| `anchor/PLAN.md` | Roles, phases, gates, safeguards |
| `anchor/STATUS.md` | Progress, open questions for the owner, queue |
| `anchor/DECISIONS.md` | Append-only decision log |
| `anchor/PARKING.md` | Ideas that are out of scope for now |
| `prereg/DRAFT.md` | Pre-registration draft and its open items |
| `tasks/` | Task cards, one per agent task, each with an acceptance test |
| `pregreek/model.py`, `pregreek/reference.py` | Data model and the reference definition of the relation between forms |
| `pregreek/rules.py` | Fast rule engine, tested against the reference |
| `pregreek/synth.py` | Synthetic lexicons with a planted truth |
| `pregreek/stats.py` | Permutation tests (two are under redesign, see `redteam/R-001.md`) |
| `pregreek/greek.py` | Beta code, polytonic Unicode and sound segments |
| `ingest/lsj_a.py`, `ingest/lsj_b.py` | Two independent ingests of the LSJ lexicon; their outputs must be identical |
| `tools/calibrate.py` | Measures false-alarm and detection rates on synthetic lexicons |
| `tools/run_isolated.py`, `tools/compare_tables.py`, `tools/lexicon_report.py` | Run an ingest on downloaded files, compare two ingests, describe the result |
| `reports/` | Calibration, lexicon and audit reports |
| `data/README.md` | How to rebuild the lexicon tables, and attribution |
| `redteam/` | Red-team reports and their reproduction scripts |
| `scout/` | Raw scouting outputs, unverified |
| `data/sources.csv` | Verified sources and licences |
| `tests/acceptance/` | Acceptance tests written by the coordinator |
| `tests/` | Builders' own tests |

## Running the checks

```
pip install -r requirements-dev.txt
pytest -q -m "not slow"        # seconds
pytest -q -m slow              # calibration, a few minutes
python -m tools.gates
python redteam/r001_repro.py   # red-team findings, about nine minutes
```

## Working rules

- Every task has an acceptance test that a machine can run.
- No real-data test statistic is computed before the pre-registration is frozen.
- Only openly licensed or owner-supplied data enters the repository.
- Open red-team findings stay in the test suite as expected failures until fixed.
