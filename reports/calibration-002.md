# Calibration report

runs=200, spec-runs=40, shuffles=199; specificity: 19 rule sets, 99 shuffles. Rejection = p <= 0.05; interval is a 95% Wilson interval.

| Scenario | Test | Runs | Rejection rate | 95% interval | Mean form pairs | Mean observed | Mean expected |
|---|---|---|---|---|---|---|---|
| quiet | shuffle | 200 | 0.020 | [0.008, 0.050] | 241.9 | 5.9 | 6.1 |
| quiet | contrast | 200 | 0.045 | [0.024, 0.083] | | | |
| quiet | specificity | 40 | 0.050 | [0.014, 0.165] | | | |
| planted-2 | shuffle | 200 | 0.630 | [0.561, 0.694] | 248.2 | 11.9 | 6.2 |
| planted-2 | contrast | 200 | 1.000 | [0.981, 1.000] | | | |
| planted-2 | specificity | 40 | 0.500 | [0.352, 0.648] | | | |
| planted-5 | shuffle | 200 | 1.000 | [0.981, 1.000] | 257.7 | 21.0 | 6.5 |
| planted-5 | contrast | 200 | 1.000 | [0.981, 1.000] | | | |
| planted-5 | specificity | 40 | 0.975 | [0.871, 0.996] | | | |
| planted-10 | shuffle | 200 | 1.000 | [0.981, 1.000] | 273.5 | 36.0 | 6.9 |
| planted-10 | contrast | 200 | 1.000 | [0.981, 1.000] | | | |
| planted-10 | specificity | 40 | 1.000 | [0.912, 1.000] | | | |
| planted-30 | shuffle | 200 | 1.000 | [0.981, 1.000] | 337.0 | 96.1 | 8.5 |
| planted-30 | contrast | 200 | 1.000 | [0.981, 1.000] | | | |
| planted-30 | specificity | 40 | 1.000 | [0.912, 1.000] | | | |
| confound-only | shuffle | 200 | 1.000 | [0.981, 1.000] | 347.4 | 102.1 | 8.8 |
| confound-only | contrast | 200 | 0.000 | [0.000, 0.019] | | | |
| confound-only | specificity | 40 | 1.000 | [0.912, 1.000] | | | |
| equal | shuffle | 200 | 1.000 | [0.981, 1.000] | 372.9 | 126.2 | 9.5 |
| equal | contrast | 200 | 0.000 | [0.000, 0.019] | | | |
| equal | specificity | 40 | 1.000 | [0.912, 1.000] | | | |
| equal-random | shuffle | 200 | 1.000 | [0.981, 1.000] | 372.3 | 125.6 | 9.4 |
| equal-random | contrast | 200 | 0.020 | [0.008, 0.050] | | | |
| equal-random | specificity | 40 | 1.000 | [0.912, 1.000] | | | |
| planted-random-5 | shuffle | 200 | 0.995 | [0.972, 0.999] | 257.7 | 20.9 | 6.5 |
| planted-random-5 | contrast | 200 | 1.000 | [0.981, 1.000] | | | |
| planted-random-5 | specificity | 40 | 1.000 | [0.912, 1.000] | | | |
