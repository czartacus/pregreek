# Reading of the permissiveness study (coordinator)

Source: `reports/permissiveness-001.md` (30 invented Greek-like lexicons per scenario, ten settings) and `reports/permissiveness-002.md` (120 lexicons, all twelve settings), task T-015, 1,500 base words each, 300 of them in the labelled group. Rule list as amended by T-017 (292 rules). Contrast test: third design (D-017). No real word was compared with another.

## What was asked
The published rule list can be applied strictly or loosely. Loose application reproduces more of the author's own example pairs, but also ties unrelated words together. Which way of applying it gives a test that (a) keeps its false-alarm rate, (b) is not fooled by ordinary word families, (c) still finds planted variants, and (d) reproduces a fair share of the author's examples?

Three units of comparison were tried: whole words; words with up to three final sounds trimmed from each ("trim3"); and one stem per word, made by removing its citation ending ("ending", D-015). Each with the literal rules or all rules, and with one or two rules at a time (k).

## What came out

Numbers from the third run, `reports/permissiveness-003.md`: 120 lexicons per scenario, all twelve settings, computed in 20 parallel parts on GitHub Actions with the rule list as amended on 2026-11-29 (160 literal rules, 132 extended). The second run (`-002`, 145 literal rules) gave the same picture.

| Way of applying the rules | Unrelated pairs tied together, per 1,000 words | Planted variants recognised | Word-family pairs counted as variants | False alarms when the labelled group only has more word families | False alarms: nothing planted / equal rates | Power, 3% of labelled words have a variant (95% interval) | Author's own example pairs reproduced |
|---|---|---|---|---|---|---|---|
| whole words, literal, k=1 | 51 | 31% | 12% | 47% | 1% / 1% | 78% (70–85) | 31% |
| whole words, literal, k=2 | 280 | 43% | 12% | 43% | 2% / 2% | 80% (72–86) | 41% |
| whole words, all, k=1 | 62 | 36% | 16% | 61% | 1% / 3% | 83% (76–89) | 36% |
| whole words, all, k=2 | 482 | 55% | 43% | 96% | 1% / 5% | 87% (79–92) | 49% |
| trim3, literal, k=1 | 3,985 | 61% | 2% | 2% | 2% / 2% | 57% (49–66) | 48% |
| trim3, literal, k=2 | 15,349 | 75% | 2% | 0% | 0% / 1% | 32% (24–40) | 62% |
| trim3, all, k=1 | 4,853 | 72% | 3% | 2% | 2% / 2% | 62% (54–71) | 56% |
| trim3, all, k=2 | 25,866 | 90% | 3% | 0% | 0% / 3% | 29% (22–38) | 74% |
| ending, literal, k=1 | 372 | 62% | 0% | 2% | 2% / 3% | 94% (88–97) | 37% |
| ending, literal, k=2 | 1,679 | 79% | 0% | 2% | 2% / 2% | 85% (78–90) | 50% |
| ending, all, k=1 | 451 | 77% | 1% | 3% | 2% / 2% | 97% (92–99) | 44% |
| ending, all, k=2 | 2,865 | 99% | 1% | 1% | 2% / 2% | 88% (80–92) | 62% |

Read with the third red-team round in mind (`redteam/R-003.md`): the families in this study differ only in their ENDING. Families that differ by a one-vowel prefix or a one-sound suffix do pass as variants under the stem-by-ending unit, and the study did not contain them.

## What it means
1. **Whole-word comparison is unsafe.** The rule list contains alternations that also connect ordinary Greek endings. A group that merely has more word families (same stem, different ending) is then reported as richer in variants in 43% to 96% of lexicons. It also cannot see a variant whose ending differs.
2. **Trimming endings blindly is too noisy.** It gives each word about eight unrelated partners even in a lexicon of 1,500, ten times more than the stem-by-ending unit, and has the lowest power: about 60% with one rule at a time and about 30% with two.
3. **One stem per word, by citation ending, is the only unit that passed everything**: word families are not mistaken for variants (0% to 2% of family pairs counted), false alarms stay at the nominal level, power is 85% to 98%.
4. **One rule at a time or two is a real trade-off.** Two rules recognise more of what was planted and more of the author's examples (62% against 44%), at six times the chance pairs. It already costs power in these small lexicons (94% to 98% with one rule, 85% to 88% with two); in larger groups the extra noise will cost more.
5. **Fidelity has a ceiling.** Even the loosest safe setting reproduces 62% of the author's own example pairs. The stated rules, applied mechanically, are not the whole of the method that produced the published examples. Any result is about the stated rules.

## Limits of this study
- The lexicons are invented from sound-pair frequencies of LSJ headwords. They have Greek-like sounds and endings, but no real morphology beyond stem plus ending, and no compounds.
- The stem-by-ending unit is tested on lexicons built from the same list of endings. How well the list finds real stems is measured only through the fidelity column.
- Planting assumed 3% of labelled words with a variant, a quarter of them two rules apart, a fifth made with extended rules, half with a changed ending. These shares are assumptions loosely based on the fidelity counts.
- Chance pairs grow with the size of the group compared. The numbers here are for groups of 300 and 1,200 words.
