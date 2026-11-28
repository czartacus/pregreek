# Reading of the permissiveness study (coordinator)

Source: `reports/permissiveness-001.md` and `.json` (task T-015), 30 invented Greek-like lexicons per scenario, 1,500 base words each, 300 of them in the labelled group. Rule list as amended by T-017 (292 rules). Contrast test: third design (D-017). No real word was compared with another.

## What was asked
The published rule list can be applied strictly or loosely. Loose application reproduces more of the author's own example pairs, but also ties unrelated words together. Which way of applying it gives a test that (a) keeps its false-alarm rate, (b) is not fooled by ordinary word families, (c) still finds planted variants, and (d) reproduces a fair share of the author's examples?

Three units of comparison were tried: whole words; words with up to three final sounds trimmed from each ("trim3"); and one stem per word, made by removing its citation ending ("ending", D-015). Each with the literal rules or all rules, and with one or two rules at a time (k).

## What came out

| Way of applying the rules | Unrelated pairs tied together, per 1,000 words | Planted variants recognised | False alarms when the labelled group only has more word families | Power (3% of labelled words have a variant) | Author's own example pairs reproduced |
|---|---|---|---|---|---|
| whole words, literal, k=1 | 52 | 29% | 53% | 77% | 30% |
| whole words, all, k=2 | 478 | 53% | 93% | 77% | 49% |
| trim3, literal, k=1 | 3,941 | 62% | 3% | 60% | 48% |
| trim3, all, k=1 | 4,799 | 73% | 7% | 70% | 56% |
| ending, literal, k=1 | 367 | 64% | 3% | 97% | 37% |
| ending, all, k=1 | 444 | 78% | 7% | 97% | 44% |
| ending, literal, k=2 | 1,643 | 78% | 0% | 90% | 50% |
| ending, all, k=2 | 2,806 | 99% | 0% | 90% | 62% |

False alarms with nothing planted, or with equal rates in both groups, were between 0% and 7% for every setting (30 lexicons each, so the 95% interval of each reaches up to about 20%; the larger calibration runs put the test at 4.5%).

Trimming with two rules at a time was measured only in a two-lexicon pilot, because it is 50 to 100 times slower. There it tied 14,000 to 24,000 unrelated pairs per 1,000 words, and the test detected the planted difference in neither lexicon. (The pilot ran before the rule list was amended and with the earlier, pair-counting test, so its numbers are indicative only.)

## What it means
1. **Whole-word comparison is unsafe.** The rule list contains alternations that also connect ordinary Greek endings. A group that merely has more word families (same stem, different ending) is then reported as richer in variants in 53% to 93% of lexicons. It also cannot see a variant whose ending differs.
2. **Trimming endings blindly is too noisy.** It gives each word about eight unrelated partners even in a lexicon of 1,500, ten times more than the stem-by-ending unit, and has the lowest power.
3. **One stem per word, by citation ending, is the only unit that passed everything**: word families are not mistaken for variants (0% to 2% of family pairs counted), false alarms stay at the nominal level, power is 90% to 97%.
4. **One rule at a time or two is a real trade-off.** Two rules recognise more of what was planted and more of the author's examples (62% against 44%), at six times the chance pairs. In these small lexicons power barely moves; in larger groups the extra noise will cost more.
5. **Fidelity has a ceiling.** Even the loosest safe setting reproduces 62% of the author's own example pairs. The stated rules, applied mechanically, are not the whole of the method that produced the published examples. Any result is about the stated rules.

## Limits of this study
- The lexicons are invented from sound-pair frequencies of LSJ headwords. They have Greek-like sounds and endings, but no real morphology beyond stem plus ending, and no compounds.
- The stem-by-ending unit is tested on lexicons built from the same list of endings. How well the list finds real stems is measured only through the fidelity column.
- Planting assumed 3% of labelled words with a variant, a quarter of them two rules apart, a fifth made with extended rules, half with a changed ending. These shares are assumptions loosely based on the fidelity counts.
- Chance pairs grow with the size of the group compared. The numbers here are for groups of 300 and 1,200 words.
