# pregreek

A pre-registered, reproducible test of the Pre-Greek substrate hypothesis.

The question: do the phonological markers used to identify "Pre-Greek" loanwords
occur in Ancient Greek vocabulary beyond chance and beyond their rate in inherited
words, and do the marked words behave as one source or several?

## Where things are

| Path | What |
|---|---|
| `anchor/INTENT.md` | Goal, done-criteria, scope, research questions |
| `anchor/PLAN.md` | Roles, phases, gates, safeguards |
| `anchor/STATUS.md` | Progress, open questions for the owner, queue |
| `anchor/DECISIONS.md` | Append-only decision log |
| `anchor/PARKING.md` | Ideas that are out of scope for now |
| `tasks/` | Task cards, one per agent task, each with an acceptance test |
| `scout/` | Raw scouting outputs, unverified |
| `data/sources.csv` | Verified sources and licences |
| `tools/` | Validators and the gate report |
| `tests/` | Tests run by GitHub Actions on every push and pull request |

## Running the checks

```
pip install -r requirements-dev.txt
pytest -q
python -m tools.gates
```

## Working rules

- Every task has an acceptance test that a machine can run.
- No real-data test statistic is computed before the pre-registration is frozen.
- Only openly licensed or owner-supplied data enters the repository.
