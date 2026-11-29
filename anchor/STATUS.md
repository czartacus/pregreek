# Status · 2026-11-29 (fifth round)

## Done criteria
- [x] 1 Lexicon table: LSJ ingested twice independently, byte-identical. Now with two companion tables, each also built twice: LSJ's own cross-references (32,703 rows) and etymology labels from Wiktionary joined to LSJ (15,289 entries).
- [x] 2 Rule set encoded and signed off, in the limited sense of D-012. Amended again after the third red-team round (D-024).
- [ ] 3 Pre-registration frozen. Two definitions measured this round (meaning similarity, group labels). The primary design is now an open question for the owner (D-023).
- [ ] 4 Calibrated harness. Third red-team round done: the contrast test held its level at every density tried, but the stem unit lets word-building prefixes and some suffixes pass as variants.
- [ ] 5 Results, blind replication, red team on results. Not started; no statistic on rule-related pairs of real words has been computed.
- [ ] 6 Write-up. Not started.

## Moved forward since last check
- **Meaning similarity defined and measured** (D-021, T-020, `reports/meaning-001.md`): two entries are similar when their glosses share a word found in at most `cap` entries. At cap 400: 0.27% of random pairs count as similar; 39% of the pairs LSJ itself equates are recognised (45% with no cap); 84% of entries have a meaning (78% from their own gloss, 6% through an LSJ link).
- **LSJ's cross-references extracted** (T-019, built twice, identical): 14,719 "equals" references, 11,543 of them pointing to exactly one entry.
- **Etymology labels joined to LSJ** (T-021, built twice, identical; `reports/labels-001.md`): labelled Pre-Greek 1,619 entries; inherited or derived from Proto-Indo-European 2,010; unknown or uncertain 1,018; named-language loans 411. 13% of LSJ has any label.
- **The finding that matters**: Wiktionary labels the main form of a word, almost never its variants. Of the "equals" links that touch a Pre-Greek-labelled word, 99 have both ends labelled and 1,110 have one. A test that counts variant pairs inside a labelled group would see under a tenth of them.
- **Third red-team round** (T-022, `redteam/R-003.md`), dispositions in D-024. Main result: under the proposed primary setting a word and its relative with a one-vowel prefix count as variants; if such families are unevenly spread the test fires in 72% to 100% of synthetic lexicons.
- **Merge machinery hardened** after the red team showed a merged study could mix parts made from different inputs: each part now records hashes of the rule file, sound profile and code.

## Activity that did NOT move a criterion
- My first card for the label join described LSJ's comparison spelling wrongly; both builds had to be re-run. The double build caught it.

## Decisions made without the owner
D-021 (definition of meaning similarity), D-022 (two tables accepted), D-024 (red-team dispositions, rule promotion). D-023 is a proposal.

## Assumptions made (correct me if wrong)
- A label attaches to an LSJ entry when spelling (without accents and length marks) and capitalisation match; homographs share labels.
- Labels are not passed along LSJ's "equals" links, because those also join plain synonyms.

## Waiting for the owner: nothing here blocks the queue
1. **Primary design (D-023).** (a) Recommended: take the pairs LSJ itself equates as the list of variant pairs, and ask, per group, what share differs in a way the rule list describes and by which rules; the within-group contrast test becomes secondary. (b) Keep the within-group contrast test as primary and accept that it sees under a tenth of the pairs. (c) Both as co-primary, with a correction for two tests.
2. **Which word group stands for "alleged substrate" (pre-registration item 9).** (a) Wiktionary's Pre-Greek label (1,619 entries; follows the author whose rules are being tested, so partly circular). (b) Unknown or uncertain etymology (1,018; less circular, noisier). (c) Recommended: (a) as primary with (b) reported beside it, and the circularity stated with every result.
3. **How the rules are applied (D-019, from the fourth round).** Recommended: stem by ending, literal rules, one rule at a time.
4. **Repository licence.** Recommended: CC BY-SA 4.0 for data and reports, MIT for code.
5. **Wiktionary copyright page**: the fetch still needs an in-app approval.

## Next most valuable step
If the owner accepts D-023: define the neutral test of nearness in form and the scope rules, plant "equals" links in the synthetic lexicons, and calibrate the new primary analysis there before anything real is counted.

## Queue:
1. Design and calibrate the D-023 analysis on synthetic lexicons with planted links (criteria 3, 4). Heavy runs on Actions.
2. Scope rules: prefixes and one-sound suffixes (R-003 F1, F3), dialect-marked forms, names, spellings; part of speech in the strata (criterion 3).
3. Harder synthetic lexicons: prefixed and suffixed families, contracted verbs, hidden stems (R-003 F5, F7) (criterion 4).
4. Pass Wiktionary labels to its own alternative-form records (1,858), built twice (criterion 1).
5. Red-team round on the D-023 analysis (criterion 4).
6. One source or several (RQ4): per-rule comparison across groups, designed and calibrated (criteria 3, 4).
7. Freeze the pre-registration; then the real run on Actions; blind replication; write-up (criteria 3, 5, 6).
