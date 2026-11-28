# Permissiveness of the ways of applying the rules

Seeds: 2 (0..1). Computed in 2 part(s). Lexicon size per lexicon: 40 flagged + 160 unflagged base words (variants and relatives are added to these).
Contrast test: sets of variants are counted, not pairs (pregreek.contrast3). Settings skipped (--skip): none. Settings measured: 12 of 12.
Transcription used for fidelity: no. Tests: 99 shuffles, 499 bootstrap draws, alpha 0.05.

| setting | pairs/1000 | chance-similar/1000 | recall | same ending | changed ending | one step | two steps | family related | power | FA quiet | FA equal | FA families | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| literal-whole-k1 | 32.50 | 0.00 | 0.0% (0-66) | n/a | 0.0% (0-66) | 0.0% (0-66) | n/a | 7.4% (2-23) | 0.0% (0-66) | 0.0% (0-66) | 0.0% (0-66) | 0.0% (0-66) | 0.03 |
| literal-whole-k2 | 137.50 | 0.00 | 0.0% (0-66) | n/a | 0.0% (0-66) | 0.0% (0-66) | n/a | 7.4% (2-23) | 0.0% (0-66) | 0.0% (0-66) | 0.0% (0-66) | 0.0% (0-66) | 0.07 |
| literal-trim3-k1 | 945.00 | 10.00 | 50.0% (9-91) | n/a | 50.0% (9-91) | 50.0% (9-91) | n/a | 7.4% (2-23) | 0.0% (0-66) | 0.0% (0-66) | 0.0% (0-66) | 0.0% (0-66) | 0.39 |
| literal-trim3-k2 | 3062.50 | 30.00 | 50.0% (9-91) | n/a | 50.0% (9-91) | 50.0% (9-91) | n/a | 7.4% (2-23) | 0.0% (0-66) | 0.0% (0-66) | 0.0% (0-66) | 0.0% (0-66) | 1.46 |
| literal-ending-k1 | 147.50 | 5.00 | 0.0% (0-66) | n/a | 0.0% (0-66) | 0.0% (0-66) | n/a | 0.0% (0-12) | 0.0% (0-66) | 0.0% (0-66) | 0.0% (0-66) | 0.0% (0-66) | 0.02 |
| literal-ending-k2 | 425.00 | 5.00 | 0.0% (0-66) | n/a | 0.0% (0-66) | 0.0% (0-66) | n/a | 0.0% (0-12) | 0.0% (0-66) | 0.0% (0-66) | 0.0% (0-66) | 0.0% (0-66) | 0.05 |
| all-whole-k1 | 32.50 | 0.00 | 0.0% (0-66) | n/a | 0.0% (0-66) | 0.0% (0-66) | n/a | 11.1% (4-28) | 0.0% (0-66) | 0.0% (0-66) | 0.0% (0-66) | 50.0% (9-91) | 0.04 |
| all-whole-k2 | 172.50 | 0.00 | 0.0% (0-66) | n/a | 0.0% (0-66) | 0.0% (0-66) | n/a | 44.4% (28-63) | 0.0% (0-66) | 0.0% (0-66) | 0.0% (0-66) | 50.0% (9-91) | 0.10 |
| all-trim3-k1 | 1105.00 | 12.50 | 100.0% (34-100) | n/a | 100.0% (34-100) | 100.0% (34-100) | n/a | 11.1% (4-28) | 0.0% (0-66) | 0.0% (0-66) | 0.0% (0-66) | 0.0% (0-66) | 0.54 |
| all-trim3-k2 | 4620.00 | 47.50 | 100.0% (34-100) | n/a | 100.0% (34-100) | 100.0% (34-100) | n/a | 11.1% (4-28) | 0.0% (0-66) | 0.0% (0-66) | 0.0% (0-66) | 0.0% (0-66) | 2.01 |
| all-ending-k1 | 165.00 | 5.00 | 50.0% (9-91) | n/a | 50.0% (9-91) | 50.0% (9-91) | n/a | 3.7% (1-18) | 0.0% (0-66) | 0.0% (0-66) | 0.0% (0-66) | 0.0% (0-66) | 0.02 |
| all-ending-k2 | 727.50 | 10.00 | 100.0% (34-100) | n/a | 100.0% (34-100) | 100.0% (34-100) | n/a | 3.7% (1-18) | 0.0% (0-66) | 0.0% (0-66) | 0.0% (0-66) | 0.0% (0-66) | 0.05 |

Rates are shares with 95% Wilson intervals in brackets (percent). n/a means there was nothing to measure it on.

How to read the columns:
- setting: rules (literal = rules not named x:, all = every rule), unit (whole = whole words, trim3 = up to 3 final segments ignored on each word, ending = the listed Greek citation ending removed), and k (most rewrites allowed).
- pairs/1000: related word pairs per 1,000 words in a lexicon where nothing is planted (mean over seeds). Lower means a stricter setting.
- chance-similar/1000: of those pairs, the ones whose meanings happen to be similar, per 1,000 words. With nothing planted this is pure chance.
- recall: share of the planted variant pairs that the setting counts as related (pooled over seeds; interval over pairs, treating them as independent). The next four columns split it by whether the variant kept its ending, got a different one, and whether one or two rewrites were used.
- family related: share of ordinary word families (same stem, different ending) the setting counts as related. It should be near zero.
- power: share of seeds in which the flag contrast test gives p <= 0.05 when only flagged words get planted variants.
- FA quiet / FA equal / FA families: the same share of seeds with p <= 0.05 when nothing is planted, when flagged and unflagged words get variants at equal rates, and when only word families are planted. Should be near 5%.
- seconds: mean time to find all related pairs of one lexicon (quiet, planted and families lexicons).
