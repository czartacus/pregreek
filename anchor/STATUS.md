# Status · 2026-11-28 (fourth round)

## Done criteria
- [x] 1 Lexicon table: LSJ ingested twice independently, byte-identical (116,497 entries; 99% of spellings convert).
- [x] 2 Rule set encoded and signed off, in the limited sense of D-012. Amended this round after the red team checked the sign-off: 292 rules, 145 literal and 147 extended (D-018).
- [ ] 3 Pre-registration frozen. Item 1 (how the rules are applied) now has measurements and a proposal (D-019). Still open: meaning similarity on real glosses, group labels, scope, RQ4.
- [ ] 4 Calibrated harness. The contrast test is in its third design and holds its level under the second red-team round's attacks. The pair search works for the real rule format. Not yet attacked: the third design itself and the stem-by-ending unit.
- [ ] 5 Results, blind replication, red team on results. Not started; no statistic has been computed on the real lexicon.
- [ ] 6 Write-up. Not started.

## Moved forward since last check
- **Pair search for the real rule format** (T-014): exact against the slow reference; 3,000 words in under a second for whole words or stems by ending.
- **Second red-team round** (T-016, `redteam/R-002.md`): ten findings, two of them errors of mine. All dispositions in D-016.
- **Contrast test, third design** (T-018, D-017): counts each set of variants once. With four variants per varying word and equal rates it now rejects 2 of 100 (the second design: 38 of 200). `reports/calibration-003.md`.
- **Rule list amended** (T-017, D-018): the red team was right that my sign-off missed how the lost sound F shows up in Greek; 21 rules added. I removed about 1,100 rules the second encoder added for a tentative schema.
- **A third unit of comparison** (D-015): one stem per headword, by removing its citation ending (31 endings; 96.4% of LSJ headwords end in one).
- **Cost-versus-fidelity study** (T-015, `reports/permissiveness-001.md`, reading in `reports/permissiveness-001-reading.md`). Main results on synthetic Greek-like lexicons:
  - whole-word comparison reports a group that merely has more ordinary word families as richer in variants in 43% to 96% of lexicons: unsafe;
  - blind trimming of endings gives ten times the chance pairs and the lowest power;
  - stem by ending: word families are not mistaken for variants, false alarms nominal, power 85% to 98%;
  - even the loosest safe setting reproduces 62% of the author's own example pairs; the proposed primary setting 37%.

- **Heavy runs moved to GitHub Actions** (D-020): the study now runs in 20 parallel parts and is merged and pushed to a results branch. The 120-lexicon run of all twelve settings took 30 minutes there (about 20 hours of computing); its first 30 lexicons match the local run value for value. `reports/permissiveness-002.md`.

## Activity that did NOT move a criterion
- The first version of the study card (written before I found the hole in the trimming definition) was discarded.
- The first run of the study was done on the coordinator's two-core workspace and had to leave out the two slowest settings.

## Decisions made without the owner
D-015 (stem by ending), D-016 (red-team findings accepted), D-017 (contrast test, third design), D-018 (rule list and sign-off amended). D-019 is a proposal, not a decision.

## Assumptions made (correct me if wrong)
- The list of citation endings in `pregreek/stem.py` is my reading of standard grammar. Word-building suffixes are deliberately not removed.
- The study planted variants in 3% of labelled words, a quarter of them two rules apart, a fifth with extended rules, half with a changed ending. These shares are guesses anchored on the fidelity counts.
- I dropped the general "short vowel plus two consonants" schema from the rule list as too unconstrained to encode (D-018).

## Waiting for the owner: nothing here blocks the queue
1. **Pre-registration item 1 (D-019).** Proposed primary: stem by ending, literal rules, one rule at a time; the three looser stem-by-ending settings reported beside it. Options: (a) accept; (b) make "all rules, one step" primary (reproduces 44% of the author's examples instead of 37%, a fifth more chance pairs); (c) make a two-step setting primary (50% to 62%, four to six times the chance pairs). Recommended: (a).
2. **Repository licence.** Recommended: CC BY-SA 4.0 for data and reports, MIT for code.
3. **Wiktionary copyright page**: the fetch still needs an in-app approval; the licence of the extract stays "not evidenced" until then.

## Next most valuable step
Decide what "similar in meaning" is for real LSJ glosses, and build the group labels, because every remaining test design depends on those two.

## Queue:
1. Meaning-similarity measure for LSJ glosses, fixed without looking at related pairs; measure how often two random words count as similar (criterion 3).
2. Wiktionary extract ingested twice and joined to LSJ; group labels: inherited etymology, named-language loans, labelled Pre-Greek; coverage of each label (criteria 1, 3; R-002 F2).
3. Third red-team round: the cluster-counting contrast test, the stem-by-ending unit and its ending list, the amended rules (criterion 4).
4. Scope rules for spellings, dialect forms, names; strata with part of speech (criterion 3).
5. Specificity test: fix the repeated comparison sets (R-001 F2) or retire the test (criterion 4).
6. RQ4 (one source or several): design and calibrate on synthetic lexicons (criteria 3, 4).
