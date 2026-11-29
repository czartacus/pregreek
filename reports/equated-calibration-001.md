# Calibration of the equated-pairs analysis

Invented lexicons, seeds 0..399 (400 lexicons per scenario). Each lexicon has 1500 flagged, 1900 control and 500 unlabelled base words, plus the planted linked partners. The same lexicons are read under each of the four settings. Computed in 20 part(s).

## Setting literal-ending-k1

Scenarios. Percentages are shares of lexicons with a significant result (p at most 0.05), with a 95% interval in brackets. Counts are means per lexicon, shown as flagged / control.

| scenario | rejects, rate test | rejects, share test | word groups | groups with a rule link | groups with any variant | mixed groups set aside |
|---|---|---|---|---|---|---|
| null-nothing | 2.5% (1-5) | 2.2% (1-4) | 1544.8 / 1957.1 | 22.1 / 28.8 | 154.0 / 193.5 | 0.0 |
| null-equal | 4.5% (3-7) | 2.2% (1-4) | 1544.3 / 1956.4 | 67.3 / 86.4 | 218.5 / 277.4 | 0.0 |
| null-synonyms-uneven | 1.5% (1-3) | 2.2% (1-4) | 1575.0 / 1937.8 | 67.1 / 86.6 | 222.1 / 276.8 | 0.0 |
| null-relatives-uneven | 2.5% (1-5) | 2.8% (2-5) | 1573.9 / 1948.1 | 66.6 / 85.7 | 223.0 / 275.5 | 0.0 |
| null-other-uneven | 98.8% (97-99) | 0.0% (0-1) | 1545.2 / 1956.4 | 99.2 / 70.9 | 429.2 / 188.1 | 0.0 |
| null-clustered | 28.7% (25-33) | 34.5% (30-39) | 1545.3 / 1956.1 | 80.5 / 85.4 | 220.6 / 277.2 | 0.0 |
| null-coverage-uneven | 0.2% (0-1) | 3.2% (2-5) | 1768.3 / 1928.3 | 67.2 / 86.0 | 220.2 / 277.7 | 0.0 |
| power-8-4 | 90.8% (88-93) | 52.5% (48-57) | 1544.8 / 1956.3 | 93.1 / 75.0 | 258.4 / 261.9 | 0.0 |
| power-6-3 | 77.0% (73-81) | 43.8% (39-49) | 1545.0 / 1957.1 | 75.7 / 63.0 | 232.6 / 243.6 | 0.0 |
| power-10-5-noisy | 94.5% (92-96) | 78.0% (74-82) | 1574.9 / 1994.1 | 154.3 / 134.8 | 488.4 / 547.8 | 0.0 |

How the planted links were classified (all scenarios pooled). Each row is what the link really is; the columns are what the analysis called it.

| really is | links | called same stem | called far apart | called rule-related | called near but not rule |
|---|---|---|---|---|---|
| rule | 731975 | 0.1% | 3.0% | 60.1% | 36.8% |
| other | 1615323 | 0.2% | 0.6% | 15.1% | 84.1% |
| synonym | 3037663 | 0.0% | 99.0% | 0.0% | 0.9% |
| relative | 1444328 | 98.0% | 0.4% | 0.0% | 1.6% |

chance_rule: 15.1% (15-15). This is the share of near-miss links, which were made by one random edit and have nothing to do with the rules, that the rule list nevertheless calls rule-related.

## Setting all-ending-k1

Scenarios. Percentages are shares of lexicons with a significant result (p at most 0.05), with a 95% interval in brackets. Counts are means per lexicon, shown as flagged / control.

| scenario | rejects, rate test | rejects, share test | word groups | groups with a rule link | groups with any variant | mixed groups set aside |
|---|---|---|---|---|---|---|
| null-nothing | 1.8% (1-4) | 1.5% (1-3) | 1544.8 / 1957.1 | 50.1 / 65.5 | 154.0 / 193.5 | 0.0 |
| null-equal | 2.5% (1-5) | 2.0% (1-4) | 1544.3 / 1956.4 | 103.8 / 134.1 | 218.5 / 277.4 | 0.0 |
| null-synonyms-uneven | 1.8% (1-4) | 0.2% (0-1) | 1575.0 / 1937.8 | 103.8 / 134.7 | 222.1 / 276.8 | 0.0 |
| null-relatives-uneven | 4.2% (3-7) | 3.8% (2-6) | 1573.9 / 1948.1 | 106.6 / 132.6 | 223.0 / 275.5 | 0.0 |
| null-other-uneven | 100.0% (99-100) | 0.0% (0-1) | 1545.2 / 1956.4 | 173.7 / 102.3 | 429.2 / 188.1 | 0.0 |
| null-clustered | 13.2% (10-17) | 20.2% (17-24) | 1545.3 / 1956.1 | 113.9 / 133.6 | 220.6 / 277.2 | 0.0 |
| null-coverage-uneven | 0.0% (0-1) | 3.5% (2-6) | 1768.3 / 1928.3 | 104.2 / 133.6 | 220.2 / 277.7 | 0.0 |
| power-8-4 | 87.5% (84-90) | 36.8% (32-42) | 1544.8 / 1956.3 | 135.5 / 121.3 | 258.4 / 261.9 | 0.0 |
| power-6-3 | 74.0% (69-78) | 30.2% (26-35) | 1545.0 / 1957.1 | 114.3 / 106.3 | 232.6 / 243.6 | 0.0 |
| power-10-5-noisy | 89.0% (86-92) | 57.2% (52-62) | 1574.9 / 1994.1 | 232.9 / 229.9 | 488.4 / 547.8 | 0.0 |

How the planted links were classified (all scenarios pooled). Each row is what the link really is; the columns are what the analysis called it.

| really is | links | called same stem | called far apart | called rule-related | called near but not rule |
|---|---|---|---|---|---|
| rule | 731975 | 0.1% | 3.0% | 73.3% | 23.6% |
| other | 1615323 | 0.2% | 0.6% | 33.0% | 66.2% |
| synonym | 3037663 | 0.0% | 99.0% | 0.0% | 0.9% |
| relative | 1444328 | 98.0% | 0.4% | 1.2% | 0.4% |

chance_rule: 33.0% (33-33). This is the share of near-miss links, which were made by one random edit and have nothing to do with the rules, that the rule list nevertheless calls rule-related.

## Setting literal-ending-k2

Scenarios. Percentages are shares of lexicons with a significant result (p at most 0.05), with a 95% interval in brackets. Counts are means per lexicon, shown as flagged / control.

| scenario | rejects, rate test | rejects, share test | word groups | groups with a rule link | groups with any variant | mixed groups set aside |
|---|---|---|---|---|---|---|
| null-nothing | 3.8% (2-6) | 3.0% (2-5) | 1544.8 / 1957.1 | 26.8 / 34.6 | 154.0 / 193.5 | 0.0 |
| null-equal | 3.0% (2-5) | 3.2% (2-5) | 1544.3 / 1956.4 | 84.5 / 108.1 | 218.5 / 277.4 | 0.0 |
| null-synonyms-uneven | 1.5% (1-3) | 2.8% (2-5) | 1575.0 / 1937.8 | 84.6 / 108.3 | 222.1 / 276.8 | 0.0 |
| null-relatives-uneven | 4.0% (2-6) | 2.8% (2-5) | 1573.9 / 1948.1 | 83.9 / 107.1 | 223.0 / 275.5 | 0.0 |
| null-other-uneven | 99.2% (98-100) | 0.0% (0-1) | 1545.2 / 1956.4 | 122.4 / 90.3 | 429.2 / 188.1 | 0.0 |
| null-clustered | 13.5% (10-17) | 17.0% (14-21) | 1545.3 / 1956.1 | 92.6 / 107.3 | 220.6 / 277.2 | 0.0 |
| null-coverage-uneven | 0.2% (0-1) | 2.8% (2-5) | 1768.3 / 1928.3 | 84.7 / 107.8 | 220.2 / 277.7 | 0.0 |
| power-8-4 | 96.0% (94-98) | 71.0% (66-75) | 1544.8 / 1956.3 | 117.6 / 93.7 | 258.4 / 261.9 | 0.0 |
| power-6-3 | 90.8% (88-93) | 61.3% (56-66) | 1545.0 / 1957.1 | 95.6 / 78.5 | 232.6 / 243.6 | 0.0 |
| power-10-5-noisy | 98.0% (96-99) | 87.2% (84-90) | 1574.9 / 1994.1 | 185.8 / 161.8 | 488.4 / 547.8 | 0.0 |

How the planted links were classified (all scenarios pooled). Each row is what the link really is; the columns are what the analysis called it.

| really is | links | called same stem | called far apart | called rule-related | called near but not rule |
|---|---|---|---|---|---|
| rule | 731975 | 0.1% | 3.0% | 77.4% | 19.5% |
| other | 1615323 | 0.2% | 0.6% | 18.0% | 81.2% |
| synonym | 3037663 | 0.0% | 99.0% | 0.1% | 0.9% |
| relative | 1444328 | 98.0% | 0.4% | 0.0% | 1.6% |

chance_rule: 18.0% (18-18). This is the share of near-miss links, which were made by one random edit and have nothing to do with the rules, that the rule list nevertheless calls rule-related.

## Setting all-ending-k2

Scenarios. Percentages are shares of lexicons with a significant result (p at most 0.05), with a 95% interval in brackets. Counts are means per lexicon, shown as flagged / control.

| scenario | rejects, rate test | rejects, share test | word groups | groups with a rule link | groups with any variant | mixed groups set aside |
|---|---|---|---|---|---|---|
| null-nothing | 2.0% (1-4) | 2.0% (1-4) | 1544.8 / 1957.1 | 65.4 / 83.7 | 154.0 / 193.5 | 0.0 |
| null-equal | 3.8% (2-6) | 2.2% (1-4) | 1544.3 / 1956.4 | 134.7 / 173.2 | 218.5 / 277.4 | 0.0 |
| null-synonyms-uneven | 1.5% (1-3) | 2.2% (1-4) | 1575.0 / 1937.8 | 135.6 / 173.3 | 222.1 / 276.8 | 0.0 |
| null-relatives-uneven | 5.5% (4-8) | 4.0% (2-6) | 1573.9 / 1948.1 | 138.2 / 170.8 | 223.0 / 275.5 | 0.0 |
| null-other-uneven | 100.0% (99-100) | 0.0% (0-1) | 1545.2 / 1956.4 | 224.9 / 133.8 | 429.2 / 188.1 | 0.0 |
| null-clustered | 4.0% (2-6) | 3.0% (2-5) | 1545.3 / 1956.1 | 136.3 / 172.7 | 220.6 / 277.2 | 0.0 |
| null-coverage-uneven | 0.0% (0-1) | 2.8% (2-5) | 1768.3 / 1928.3 | 135.4 / 172.8 | 220.2 / 277.7 | 0.0 |
| power-8-4 | 95.0% (92-97) | 66.0% (61-70) | 1544.8 / 1956.3 | 176.2 / 156.2 | 258.4 / 261.9 | 0.0 |
| power-6-3 | 87.8% (84-91) | 48.5% (44-53) | 1545.0 / 1957.1 | 148.9 / 137.2 | 232.6 / 243.6 | 0.0 |
| power-10-5-noisy | 93.8% (91-96) | 68.5% (64-73) | 1574.9 / 1994.1 | 290.5 / 288.4 | 488.4 / 547.8 | 0.0 |

How the planted links were classified (all scenarios pooled). Each row is what the link really is; the columns are what the analysis called it.

| really is | links | called same stem | called far apart | called rule-related | called near but not rule |
|---|---|---|---|---|---|
| rule | 731975 | 0.1% | 3.0% | 96.8% | 0.1% |
| other | 1615323 | 0.2% | 0.6% | 42.4% | 56.8% |
| synonym | 3037663 | 0.0% | 99.0% | 0.2% | 0.8% |
| relative | 1444328 | 98.0% | 0.4% | 1.3% | 0.3% |

chance_rule: 42.4% (42-42). This is the share of near-miss links, which were made by one random edit and have nothing to do with the rules, that the rule list nevertheless calls rule-related.

## How to read these tables

- Null scenarios (names starting null-) have the same true rate of rule variants in both groups, so a significant result is a false alarm. A good result is near 5% or below. Clearly more than 5% means the test is too eager in that situation.
- Power scenarios (power-) have more rule variants among flagged words than control words. A good result is high, ideally 80% or more.
- Rate test compares, per group, the share of word groups that contain a rule-related link. Share test compares the share among groups that have any near variant.
- A word group is a word together with the words linked to it by a rule or near-miss link, counted once.
- chance_rule is the background level. Near-miss links are made without the rule list, so the share called rule-related is the rate at which the rule list matches a near pair by accident. The higher it is, the more the rule list is just a loose description of any small difference, and the harder it is to see a real excess of rule variants.
- The classification table also shows whether the analysis recovers what was planted: rule links should mostly be called rule-related, relatives same stem, and synonyms far apart.
