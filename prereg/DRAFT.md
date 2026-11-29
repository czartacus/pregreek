# Pre-registration (DRAFT, not frozen)

Status: skeleton. Nothing here is binding until the owner approves it and the file is frozen. Freezing means: commit the final text, record its SHA-256 in `anchor/DECISIONS.md`, and only then compute any statistic on real data.

The red-team report `redteam/R-001.md` changed this draft. Two of the three tests as first built would have given false alarms on real data. They are marked below and must be redesigned and recalibrated before freeze.

## 1. Questions and tests

| Question | Test | State after red team |
|---|---|---|
| RQ1 Excess: do rule-related word pairs share meaning more often than chance? | `shuffle_test` | Calibrated, but demoted to a descriptive check. It fires on any link between form and meaning that the rules can express: word families, compounds, inflected or dialect doublets (R-001 F4, F5). On a real lexicon it will reject for any plausible rule set. |
| RQ2 Specificity: does the published rule set do better than random rule sets of the same shape? | `specificity_test` | NOT VALID as built for narrow rule sets: comparison sets repeat (F2). Even when fixed, beating random rule sets does not show a substrate, because the published alternations are real Greek alternations (F4). |
| RQ3 Contrast: is the rate of variation per word larger among alleged-substrate words than among other words? | `cluster_contrast_test` (`pregreek/contrast3.py`) | Third design (D-017): inside each group, words that are related in form and similar in meaning are joined into sets; each set counts once. A group's rate is (sets observed minus sets expected by chance) per word; the difference is judged against Poisson counts simulated under a pooled rate. Holds its level when variants come in clusters (R-002 F1), with unequal groups, and in all generator scenarios (calibration-003). Conditions of use from the second red-team round: the labelled group must be the smaller one and both labels must have comparable coverage (R-002 F2); the graph of similar and related words must be sparse, under about one chance partner per word, to be checked before the test is run. |
| RQ4 Coherence: do the markers behave as one cluster or several? | not designed | Not built. |

What can support the hypothesis: only a contrast between word groups, with (a) a null that resamples words, not just meanings, and (b) group labels that were assigned without reference to the variants (F6).

## 2. Fixed by code

- The relation between two forms. For real rule lists: `pregreek/rewrite.py` (rule format 2: two-way rewrites between runs of up to three segments, never overlapping in one alignment; related within `k` when the cost is between 1 and `k`). For the synthetic harness: `pregreek/reference.py` (format 1), which converts into format 2 exactly. The red team found no disagreement between the fast format 1 engine and its reference. A fast pair search for format 2 on a full lexicon is not built yet.
- The rule list: `rules/beekes2007.json`, built by `rules/build_beekes2007.py`.
- Spelling to segments: `pregreek/greek.py`, with the limitations listed in R-001 F8.

The tests in `pregreek/stats.py` are NOT fixed yet. The commit hash of all of these is recorded at freeze.

## 3. Open before freeze

Each item needs a decision, logged in `anchor/DECISIONS.md`. "Owner" means the owner decides; "coordinator" means the coordinator proposes and the owner can overrule.

| # | Item | Who | Notes |
|---|---|---|---|
| 1 | How the rule list is applied: unit of comparison and number of steps | owner, on the coordinator's proposal | Measured in `reports/permissiveness-001.md` and `-002.md` (120 lexicons, all settings), read in `reports/permissiveness-001-reading.md`. Whole-word comparison is unsafe (it reports a group with more ordinary word families as richer in variants in 43% to 96% of synthetic lexicons). Blind trimming of endings is too noisy. PROPOSAL (D-019): compare one stem per word, made by removing its citation ending (`pregreek/stem.py`). Primary: literal rules, one rule at a time. Reported beside it, with no claim resting on them alone: all rules with one rule; literal and all rules with two. To be stated with any result: the primary setting reproduces 37% of the author's own example pairs, the loosest 62%. |
| 2 | Second red-team round on the redesigned contrast test (RQ3) | done | `redteam/R-002.md`, D-016. Clustering broke the second design; the third design repairs it. A third round should attack the third design and the stem-by-ending unit before freeze. |
| 3 | Distinct comparison rule sets (RQ2) | coordinator | Sample without repeats; if too few distinct sets of that shape exist, enumerate them all or report that the test cannot be run. |
| 4 | What RQ2 is allowed to show | owner | Proposal: at most "these alternations are real in Greek", never "they are substrate". |
| 5 | Step limit `k` | coordinator | Folded into item 1: one step primary, two steps reported. A property to state: rules never chain on one segment, so two steps means two different places in the stem (R-002 F9). |
| 6 | Meaning similarity on real glosses | coordinator | Must be fixed without looking at rule-related pairs. Candidates: shared gloss head-word; a fixed embedding with a fixed threshold. |
| 7 | Strata for the meaning shuffle | coordinator | Part of speech must be in the strata, with an explicit stratum for "unknown" (F3). Plus a length band. |
| 8 | Which entries are in scope | owner | Dialect forms, lexicographers' glosses, proper names, words attested once. Report with and without. |
| 9 | Source of the group label for RQ3 | owner | Must not have been assigned because a word shows variants (F6). Sizes now measured (`reports/labels-001.md`): labelled Pre-Greek 1,619 LSJ entries; inherited or derived from Proto-Indo-European (not Pre-Greek, not formed inside Greek) 2,010; unknown or uncertain 1,018; named-language loans 411. Wiktionary labels the main form of a word and rarely its variants, so pairs counted inside a group miss over nine tenths of the pairs LSJ itself equates (R-002 F2, measured). See item 18. |
| 10 | Sound groups and the form-pair band for random rule sets | coordinator | Consonants and vowels at minimum. Band is currently a factor of two either way. |
| 11 | Number of shuffles and of comparison sets | coordinator | Sets the smallest reportable p-value. With 19 comparison sets the smallest is 0.05. |
| 12 | Significance level and correction across questions and per-rule runs | coordinator | Proposal: 0.05 with Holm correction. Per-rule runs multiply the number of tests. |
| 13 | Plain or mid p-values | coordinator | The plain permutation p-value is conservative with small counts (about 3% false alarms at a nominal 5% on synthetic data). |
| 14 | Entry order | coordinator | Sort entries by id before every run, so a seed gives one answer (F7). |
| 15 | RQ4 design | coordinator, then red team | Must be calibrated on synthetic lexicons with one planted source and with two. |
| 16 | What each outcome will be taken to mean | owner | To be rewritten once items 2 to 4 are settled. |
| 17 | What "similar in meaning" is | owner, on the coordinator's proposal | Defined in `pregreek/meaning.py` (D-021): a shared gloss word that occurs in at most `cap` entries; entries without an English gloss take the meaning of what LSJ links them to. Measured blind to word forms (`reports/meaning-001.md`): at cap 400, 0.27% of random pairs are similar and 39% of LSJ's own equated pairs are recognised; 84% of entries have a meaning. Proposed: cap 400 where this rule is used, as the looser of two definitions; the stricter one is "LSJ equates the two entries". |
| 18 | Primary design | owner, on the coordinator's proposal | PROPOSAL (D-023, refined in D-026): take LSJ's own "equals" links as the list of variant pairs (`pregreek/equated.py`). Two tests, per-word and share; support is claimed only if BOTH reject. Calibrated on synthetic lexicons at the real group sizes (`reports/equated-calibration-001-reading.md`): holds its level except when the labelled group's varying words have more variants each (repair queued: judge each unit on one near link drawn at random). The within-group contrast test (D-017) becomes the secondary analysis. Seen before freeze, to be listed: the two real groups have near variants equally often, 16% and 15% of units (`reports/equated-plumbing-001.md`). Needs before freeze: the repair, the reverse scenario, scope rules for dialect variants, a red-team round. |

## 4. Conduct

- No statistic is computed on real data before freeze. Harness work uses synthetic lexicons only.
- Every test must pass the red team's scenarios as well as the generator's, and a new red-team round follows every redesign.
- After freeze, any change to methods is logged with its reason and reported in the write-up as a deviation.
- The analysis is re-implemented from the frozen text by an agent that has not read `pregreek/stats.py`; both results are reported.
