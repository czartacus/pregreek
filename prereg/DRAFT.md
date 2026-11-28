# Pre-registration (DRAFT, not frozen)

Status: skeleton. Nothing here is binding until the owner approves it and the file is frozen. Freezing means: commit the final text, record its SHA-256 in `anchor/DECISIONS.md`, and only then compute any statistic on real data.

## 1. Questions and tests

| Question | Test | Built | Calibrated on synthetic data |
|---|---|---|---|
| RQ1 Excess: do rule-related word pairs share meaning more often than chance? | `pregreek.stats.shuffle_test` | yes | yes, see `reports/calibration-001.md` |
| RQ2 Specificity: does the published rule set do better than random rule sets of the same shape? | `pregreek.stats.specificity_test` | yes | coarsely |
| RQ3 Contrast: is the excess per word larger among alleged-substrate words than among other words? | `pregreek.stats.flag_contrast_test` | yes | yes |
| RQ4 Coherence: do the markers behave as one cluster or several? | not designed yet | no | no |

RQ1 alone cannot support the hypothesis. On synthetic lexicons the shuffle test fires just as strongly when the variants sit among inherited words as when they sit among substrate words. It shows that the rules pick up real variation, not whose variation it is. RQ2 and RQ3 carry the weight.

## 2. Fixed by code

- The relation between two forms: `pregreek/reference.py` (alignment with within-class substitutions and gaps for covered optional segments; related within `k` when the cost is between 1 and `k`).
- The three tests: `pregreek/stats.py`.
- Spelling to segments: `pregreek/greek.py`.

The commit hash of these files is recorded at freeze.

## 3. Open before freeze

Each item needs a decision, logged in `anchor/DECISIONS.md`. "Owner" means the owner decides; "coordinator" means the coordinator proposes and the owner can overrule.

| # | Item | Who | Notes |
|---|---|---|---|
| 1 | The rule list R | owner (Gate 2) | Blocked: source is in copyright. May need rule types the current format lacks. |
| 2 | Step limit `k` | coordinator | Probably 1 and 2, both reported, one named primary. |
| 3 | Meaning similarity on real glosses | coordinator | Must be fixed without looking at rule-related pairs. Candidates: shared gloss head-word; a fixed embedding with a fixed threshold. |
| 4 | Strata for the meaning shuffle | coordinator | Part of speech and a length band, as in the harness, unless the lexicon suggests otherwise. |
| 5 | Which entries are in scope | owner | Dialect forms, lexicographers' glosses, proper names, words attested once. Report with and without. |
| 6 | Source of the substrate flag for RQ3 | owner | The flag must not have been assigned because a word shows variants, or RQ3 is circular. "No accepted Indo-European etymology" is safer than "listed as Pre-Greek". |
| 7 | Sound groups for random rule sets | coordinator | Consonants and vowels at minimum; possibly stops, sonorants, vowels. |
| 8 | Form-pair band for matching random rule sets | coordinator | Currently a factor of two either way. |
| 9 | Number of shuffles and of random rule sets | coordinator | Sets the smallest reportable p-value. |
| 10 | Significance level and correction across RQ1 to RQ4 | coordinator | Proposal: 0.05 with Holm correction. |
| 11 | Plain or mid p-values | coordinator | The plain permutation p-value is conservative with small counts (about 2% false alarms at a nominal 5% on synthetic data). |
| 12 | RQ4 design | coordinator, then red team | Must be calibrated on synthetic lexicons with one planted source and with two. |
| 13 | What each outcome will be taken to mean | owner | See the proposal in section 4. |

## 4. Proposed reading of outcomes (to be confirmed)

- RQ2 not significant: the rule set finds no more meaning-related pairs than comparable random rule sets. Read as support for H-artefact.
- RQ2 significant, RQ3 not: the rules capture real variation, but it is not concentrated in the alleged substrate. Read as against a substrate-specific signature.
- RQ2 and RQ3 significant: a substrate-specific signature exists. RQ4 then decides between H-single and H-many.
- Whatever the outcome, per-rule results are reported, with the same correction.

## 5. Conduct

- No statistic is computed on real data before freeze. Harness work uses synthetic lexicons only.
- After freeze, any change to methods is logged with its reason and reported in the write-up as a deviation.
- The analysis is re-implemented from the frozen text by an agent that has not read `pregreek/stats.py`; both results are reported.
