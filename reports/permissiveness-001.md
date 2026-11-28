# Permissiveness of the ways of applying the rules

Seeds: 30 (0..29). Lexicon size per lexicon: 300 flagged + 1200 unflagged base words (variants and relatives are added to these).
Contrast test: sets of variants are counted, not pairs (pregreek.contrast3). Settings skipped (--skip): literal-trim3-k2, all-trim3-k2. Settings measured: 10 of 12.
Transcription used for fidelity: yes. Tests: 99 shuffles, 499 bootstrap draws, alpha 0.05.

| setting | pairs/1000 | chance-similar/1000 | recall | same ending | changed ending | one step | two steps | family related | power | FA quiet | FA equal | FA families | fidelity | seconds | fidelity pairs |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| literal-whole-k1 | 52.16 | 0.60 | 28.6% (24-34) | 63.4% (55-71) | 0.0% (0-2) | 36.1% (30-43) | 0.0% (0-6) | 12.8% (12-14) | 76.7% (59-88) | 3.3% (1-17) | 0.0% (0-11) | 53.3% (36-70) | 30.3% (26-35) | 0.11 | 402 |
| literal-whole-k2 | 280.73 | 3.04 | 41.8% (36-48) | 77.2% (69-84) | 12.7% (8-19) | 45.8% (39-52) | 26.3% (17-39) | 12.9% (12-14) | 73.3% (56-86) | 3.3% (1-17) | 6.7% (2-21) | 56.7% (39-73) | 40.0% (35-45) | 0.30 | 402 |
| literal-trim3-k1 | 3940.91 | 38.29 | 62.3% (56-68) | 59.3% (51-68) | 64.7% (57-72) | 69.9% (63-76) | 33.3% (22-46) | 1.8% (1-2) | 60.0% (42-75) | 6.7% (2-21) | 3.3% (1-17) | 3.3% (1-17) | 47.8% (43-53) | 4.54 | 402 |
| literal-ending-k1 | 366.49 | 3.82 | 64.5% (59-70) | 63.4% (55-71) | 65.3% (57-72) | 81.5% (76-86) | 0.0% (0-6) | 0.0% (0-0) | 96.7% (83-99) | 6.7% (2-21) | 6.7% (2-21) | 3.3% (1-17) | 36.6% (32-41) | 0.11 | 402 |
| literal-ending-k2 | 1642.98 | 16.62 | 77.7% (72-82) | 77.2% (69-84) | 78.0% (71-84) | 83.3% (78-88) | 56.1% (43-68) | 0.0% (0-0) | 90.0% (74-97) | 0.0% (0-11) | 3.3% (1-17) | 0.0% (0-11) | 49.8% (45-55) | 0.38 | 402 |
| all-whole-k1 | 63.56 | 0.64 | 34.4% (29-40) | 76.4% (68-83) | 0.0% (0-2) | 43.5% (37-50) | 0.0% (0-6) | 17.7% (16-19) | 76.7% (59-88) | 3.3% (1-17) | 6.7% (2-21) | 66.7% (49-81) | 36.3% (32-41) | 0.18 | 402 |
| all-whole-k2 | 477.82 | 5.51 | 53.5% (48-59) | 100.0% (97-100) | 15.3% (10-22) | 54.2% (48-61) | 50.9% (38-63) | 43.9% (42-46) | 76.7% (59-88) | 0.0% (0-11) | 6.7% (2-21) | 93.3% (79-98) | 49.3% (44-54) | 0.55 | 402 |
| all-trim3-k1 | 4798.73 | 47.53 | 72.5% (67-77) | 69.1% (60-77) | 75.3% (68-82) | 81.9% (76-87) | 36.8% (26-50) | 2.5% (2-3) | 70.0% (52-83) | 3.3% (1-17) | 6.7% (2-21) | 6.7% (2-21) | 55.7% (51-61) | 7.16 | 402 |
| all-ending-k1 | 444.31 | 4.58 | 78.4% (73-83) | 75.6% (67-82) | 80.7% (74-86) | 99.1% (97-100) | 0.0% (0-6) | 1.4% (1-2) | 96.7% (83-99) | 3.3% (1-17) | 6.7% (2-21) | 6.7% (2-21) | 43.8% (39-49) | 0.17 | 402 |
| all-ending-k2 | 2805.84 | 28.84 | 99.3% (97-100) | 99.2% (96-100) | 99.3% (96-100) | 99.1% (97-100) | 100.0% (94-100) | 1.6% (1-2) | 90.0% (74-97) | 0.0% (0-11) | 3.3% (1-17) | 0.0% (0-11) | 62.4% (58-67) | 0.63 | 402 |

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
- fidelity: among pairs of different full-word forms in the source's own example groups, the share the setting counts as related (fidelity pairs gives how many pairs there were). No source words are shown.
