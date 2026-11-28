# Permissiveness of the ways of applying the rules

Seeds: 120 (0..119). Computed in 20 part(s). Lexicon size per lexicon: 300 flagged + 1200 unflagged base words (variants and relatives are added to these).
Contrast test: sets of variants are counted, not pairs (pregreek.contrast3). Settings skipped (--skip): none. Settings measured: 12 of 12.
Transcription used for fidelity: yes. Tests: 99 shuffles, 499 bootstrap draws, alpha 0.05.

| setting | pairs/1000 | chance-similar/1000 | recall | same ending | changed ending | one step | two steps | family related | power | FA quiet | FA equal | FA families | fidelity | seconds | fidelity pairs |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| literal-whole-k1 | 51.32 | 0.61 | 30.4% (28-33) | 64.4% (60-68) | 0.0% (0-1) | 39.3% (36-43) | 0.0% (0-2) | 11.8% (11-12) | 78.3% (70-85) | 0.8% (0-5) | 0.8% (0-5) | 46.7% (38-56) | 30.3% (26-35) | 0.19 | 402 |
| literal-whole-k2 | 280.24 | 2.95 | 43.2% (40-46) | 80.9% (77-84) | 9.3% (7-12) | 46.3% (43-50) | 32.2% (27-38) | 11.9% (11-13) | 80.8% (73-87) | 2.5% (1-7) | 2.5% (1-7) | 43.3% (35-52) | 40.0% (35-45) | 0.59 | 402 |
| literal-trim3-k1 | 3984.55 | 40.18 | 60.8% (58-64) | 61.4% (57-66) | 60.3% (56-64) | 71.7% (69-75) | 23.6% (19-29) | 2.1% (2-2) | 57.5% (49-66) | 2.5% (1-7) | 0.8% (0-5) | 1.7% (0-6) | 47.8% (43-53) | 8.68 | 402 |
| literal-trim3-k2 | 15348.93 | 154.12 | 75.1% (72-78) | 75.2% (71-79) | 75.0% (71-78) | 75.0% (72-78) | 75.2% (69-80) | 2.1% (2-2) | 31.7% (24-40) | 0.0% (0-3) | 0.8% (0-5) | 0.0% (0-3) | 61.9% (57-67) | 46.50 | 402 |
| literal-ending-k1 | 371.62 | 3.77 | 62.4% (59-65) | 64.0% (60-68) | 61.0% (57-65) | 80.6% (78-83) | 0.0% (0-2) | 0.0% (0-0) | 94.2% (88-97) | 2.5% (1-7) | 3.3% (1-8) | 1.7% (0-6) | 36.6% (32-41) | 0.18 | 402 |
| literal-ending-k2 | 1678.51 | 17.04 | 78.6% (76-81) | 80.5% (77-84) | 76.9% (73-80) | 82.2% (79-85) | 66.1% (60-72) | 0.0% (0-0) | 85.0% (78-90) | 1.7% (0-6) | 1.7% (0-6) | 1.7% (0-6) | 49.8% (45-55) | 0.71 | 402 |
| all-whole-k1 | 61.68 | 0.66 | 36.2% (33-39) | 76.6% (73-80) | 0.0% (0-1) | 46.7% (43-50) | 0.0% (0-2) | 16.3% (16-17) | 82.5% (75-88) | 0.8% (0-5) | 3.3% (1-8) | 60.8% (52-69) | 36.3% (32-41) | 0.30 | 402 |
| all-whole-k2 | 481.61 | 5.02 | 54.9% (52-58) | 100.0% (99-100) | 14.5% (12-18) | 56.5% (53-60) | 49.2% (43-55) | 43.1% (42-44) | 86.7% (79-92) | 0.8% (0-5) | 5.0% (2-10) | 95.8% (91-98) | 49.3% (44-54) | 1.00 | 402 |
| all-trim3-k1 | 4853.14 | 49.21 | 72.4% (70-75) | 71.7% (68-75) | 73.0% (69-77) | 85.2% (83-87) | 28.1% (23-34) | 2.6% (2-3) | 62.5% (54-71) | 1.7% (0-6) | 3.3% (1-8) | 1.7% (0-6) | 55.7% (51-61) | 13.53 | 402 |
| all-trim3-k2 | 25865.99 | 259.61 | 90.3% (88-92) | 89.6% (87-92) | 91.0% (88-93) | 87.9% (85-90) | 98.8% (96-100) | 2.6% (2-3) | 30.0% (23-39) | 0.0% (0-3) | 2.5% (1-7) | 0.0% (0-3) | 74.1% (70-78) | 80.86 | 402 |
| all-ending-k1 | 451.15 | 4.54 | 76.8% (74-79) | 76.2% (72-80) | 77.4% (74-81) | 99.0% (98-100) | 0.4% (0-2) | 1.2% (1-1) | 97.5% (93-99) | 1.7% (0-6) | 2.5% (1-7) | 3.3% (1-8) | 43.8% (39-49) | 0.28 | 402 |
| all-ending-k2 | 2865.38 | 29.02 | 99.3% (99-100) | 99.4% (98-100) | 99.1% (98-100) | 99.2% (98-100) | 99.6% (98-100) | 1.4% (1-2) | 87.5% (80-92) | 1.7% (0-6) | 1.7% (0-6) | 0.8% (0-5) | 62.4% (58-67) | 1.16 | 402 |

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
