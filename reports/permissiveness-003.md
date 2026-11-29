# Permissiveness of the ways of applying the rules

Seeds: 120 (0..119). Computed in 20 part(s). Lexicon size per lexicon: 300 flagged + 1200 unflagged base words (variants and relatives are added to these).
Contrast test: sets of variants are counted, not pairs (pregreek.contrast3). Settings skipped (--skip): none. Settings measured: 12 of 12.
Transcription used for fidelity: yes. Tests: 99 shuffles, 499 bootstrap draws, alpha 0.05.

| setting | pairs/1000 | chance-similar/1000 | recall | same ending | changed ending | one step | two steps | family related | power | FA quiet | FA equal | FA families | fidelity | seconds | fidelity pairs |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| literal-whole-k1 | 51.33 | 0.61 | 30.5% (28-33) | 64.6% (60-69) | 0.0% (0-1) | 39.4% (36-43) | 0.0% (0-2) | 11.8% (11-12) | 78.3% (70-85) | 0.8% (0-5) | 0.8% (0-5) | 46.7% (38-56) | 31.1% (27-36) | 0.21 | 402 |
| literal-whole-k2 | 280.29 | 2.95 | 43.1% (40-46) | 80.8% (77-84) | 9.4% (7-12) | 46.5% (43-50) | 31.5% (26-38) | 11.9% (11-13) | 80.0% (72-86) | 2.5% (1-7) | 2.5% (1-7) | 43.3% (35-52) | 40.5% (36-45) | 0.64 | 402 |
| literal-trim3-k1 | 3984.59 | 40.18 | 60.8% (58-64) | 61.5% (57-66) | 60.2% (56-64) | 71.7% (69-75) | 23.2% (18-29) | 2.1% (2-2) | 57.5% (49-66) | 2.5% (1-7) | 1.7% (0-6) | 1.7% (0-6) | 47.8% (43-53) | 9.32 | 402 |
| literal-trim3-k2 | 15349.29 | 154.13 | 74.9% (72-77) | 74.9% (71-78) | 74.9% (71-78) | 74.9% (72-78) | 74.7% (69-80) | 2.1% (2-2) | 31.7% (24-40) | 0.0% (0-3) | 0.8% (0-5) | 0.0% (0-3) | 61.9% (57-67) | 49.96 | 402 |
| literal-ending-k1 | 371.68 | 3.77 | 62.5% (60-65) | 64.2% (60-68) | 60.9% (57-65) | 80.6% (78-83) | 0.0% (0-2) | 0.0% (0-0) | 94.2% (88-97) | 2.5% (1-7) | 3.3% (1-8) | 1.7% (0-6) | 37.3% (33-42) | 0.20 | 402 |
| literal-ending-k2 | 1678.92 | 17.05 | 78.5% (76-81) | 80.4% (77-84) | 76.8% (73-80) | 82.2% (79-85) | 66.0% (60-72) | 0.0% (0-0) | 85.0% (78-90) | 1.7% (0-6) | 1.7% (0-6) | 1.7% (0-6) | 50.2% (45-55) | 0.76 | 402 |
| all-whole-k1 | 61.68 | 0.66 | 36.3% (33-39) | 76.9% (73-80) | 0.0% (0-1) | 46.9% (43-50) | 0.0% (0-2) | 16.3% (16-17) | 83.3% (76-89) | 0.8% (0-5) | 3.3% (1-8) | 60.8% (52-69) | 36.3% (32-41) | 0.32 | 402 |
| all-whole-k2 | 481.61 | 5.02 | 54.8% (52-58) | 100.0% (99-100) | 14.3% (12-17) | 56.6% (53-60) | 48.5% (42-55) | 43.1% (42-44) | 86.7% (79-92) | 0.8% (0-5) | 5.0% (2-10) | 95.8% (91-98) | 49.3% (44-54) | 1.08 | 402 |
| all-trim3-k1 | 4853.14 | 49.21 | 72.2% (69-75) | 71.7% (68-75) | 72.6% (69-76) | 85.1% (82-87) | 27.8% (23-34) | 2.6% (2-3) | 62.5% (54-71) | 1.7% (0-6) | 2.5% (1-7) | 1.7% (0-6) | 55.7% (51-61) | 14.51 | 402 |
| all-trim3-k2 | 25865.99 | 259.61 | 90.2% (88-92) | 89.5% (87-92) | 90.8% (88-93) | 87.7% (85-90) | 98.8% (96-100) | 2.6% (2-3) | 29.2% (22-38) | 0.0% (0-3) | 3.3% (1-8) | 0.0% (0-3) | 74.1% (70-78) | 86.79 | 402 |
| all-ending-k1 | 451.15 | 4.54 | 76.8% (74-79) | 76.5% (73-80) | 77.2% (74-80) | 99.0% (98-100) | 0.4% (0-2) | 1.2% (1-1) | 96.7% (92-99) | 1.7% (0-6) | 2.5% (1-7) | 3.3% (1-8) | 43.8% (39-49) | 0.29 | 402 |
| all-ending-k2 | 2865.38 | 29.02 | 99.3% (99-100) | 99.4% (98-100) | 99.1% (98-100) | 99.2% (98-100) | 99.6% (98-100) | 1.4% (1-2) | 87.5% (80-92) | 1.7% (0-6) | 1.7% (0-6) | 0.8% (0-5) | 62.4% (58-67) | 1.25 | 402 |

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
