# Pre-registration (DRAFT, not frozen)

Status: skeleton. Nothing here is binding until the owner approves it and the file is frozen. Freezing means: commit the final text, record its SHA-256 in `anchor/DECISIONS.md`, and only then compute any statistic on real data.

The red-team report `redteam/R-001.md` changed this draft. Two of the three tests as first built would have given false alarms on real data. They are marked below and must be redesigned and recalibrated before freeze.

## 1. Questions and tests

| Question | Test | State after red team |
|---|---|---|
| RQ1 Excess: do rule-related word pairs share meaning more often than chance? | `shuffle_test` | Calibrated, but demoted to a descriptive check. It fires on any link between form and meaning that the rules can express: word families, compounds, inflected or dialect doublets (R-001 F4, F5). On a real lexicon it will reject for any plausible rule set. |
| RQ2 Specificity: does the published rule set do better than random rule sets of the same shape? | `specificity_test` | NOT VALID as built for narrow rule sets: comparison sets repeat (F2). Even when fixed, beating random rule sets does not show a substrate, because the published alternations are real Greek alternations (F4). |
| RQ3 Contrast: is the excess per word larger among alleged-substrate words than among other words? | `flag_contrast_test` | NOT VALID as built: rejects about a third of the time when both groups vary at the same rate (F1). Needs a null with sampling variation in which words have variants. |
| RQ4 Coherence: do the markers behave as one cluster or several? | not designed | Not built. |

What can support the hypothesis: only a contrast between word groups, with (a) a null that resamples words, not just meanings, and (b) group labels that were assigned without reference to the variants (F6).

## 2. Fixed by code

- The relation between two forms: `pregreek/reference.py` (alignment with within-class substitutions and gaps for covered optional segments; related within `k` when the cost is between 1 and `k`). The red team found no disagreement between the fast engine and this reference.
- Spelling to segments: `pregreek/greek.py`, with the limitations listed in R-001 F8.

The tests in `pregreek/stats.py` are NOT fixed yet. The commit hash of all of these is recorded at freeze.

## 3. Open before freeze

Each item needs a decision, logged in `anchor/DECISIONS.md`. "Owner" means the owner decides; "coordinator" means the coordinator proposes and the owner can overrule.

| # | Item | Who | Notes |
|---|---|---|---|
| 1 | The rule list R | owner (Gate 2) | Blocked: source is in copyright. May need rule types the current format lacks. |
| 2 | Redesign of the contrast test (RQ3) | coordinator, then red team | Candidate: per-word excess (similar rule-related pairs minus the meaning-shuffle expectation for that word), compared between groups by resampling words. Must pass the red team's equal-rate scenario. |
| 3 | Distinct comparison rule sets (RQ2) | coordinator | Sample without repeats; if too few distinct sets of that shape exist, enumerate them all or report that the test cannot be run. |
| 4 | What RQ2 is allowed to show | owner | Proposal: at most "these alternations are real in Greek", never "they are substrate". |
| 5 | Step limit `k` | coordinator | Probably 1 and 2, both reported, one named primary. |
| 6 | Meaning similarity on real glosses | coordinator | Must be fixed without looking at rule-related pairs. Candidates: shared gloss head-word; a fixed embedding with a fixed threshold. |
| 7 | Strata for the meaning shuffle | coordinator | Part of speech must be in the strata, with an explicit stratum for "unknown" (F3). Plus a length band. |
| 8 | Which entries are in scope | owner | Dialect forms, lexicographers' glosses, proper names, words attested once. Report with and without. |
| 9 | Source of the group label for RQ3 | owner | Must not have been assigned because a word shows variants (F6). "No accepted Indo-European etymology" is safer than "listed as Pre-Greek". |
| 10 | Sound groups and the form-pair band for random rule sets | coordinator | Consonants and vowels at minimum. Band is currently a factor of two either way. |
| 11 | Number of shuffles and of comparison sets | coordinator | Sets the smallest reportable p-value. With 19 comparison sets the smallest is 0.05. |
| 12 | Significance level and correction across questions and per-rule runs | coordinator | Proposal: 0.05 with Holm correction. Per-rule runs multiply the number of tests. |
| 13 | Plain or mid p-values | coordinator | The plain permutation p-value is conservative with small counts (about 3% false alarms at a nominal 5% on synthetic data). |
| 14 | Entry order | coordinator | Sort entries by id before every run, so a seed gives one answer (F7). |
| 15 | RQ4 design | coordinator, then red team | Must be calibrated on synthetic lexicons with one planted source and with two. |
| 16 | What each outcome will be taken to mean | owner | To be rewritten once items 2 to 4 are settled. |

## 4. Conduct

- No statistic is computed on real data before freeze. Harness work uses synthetic lexicons only.
- Every test must pass the red team's scenarios as well as the generator's, and a new red-team round follows every redesign.
- After freeze, any change to methods is logged with its reason and reported in the write-up as a deviation.
- The analysis is re-implemented from the frozen text by an agent that has not read `pregreek/stats.py`; both results are reported.
