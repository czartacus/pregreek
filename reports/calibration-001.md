# Calibration report

runs=300, spec-runs=60, shuffles=199; specificity: 19 rule sets, 99 shuffles. Rejection = p <= 0.05; interval is a 95% Wilson interval.

| Scenario | Test | Runs | Rejection rate | 95% interval | Mean form pairs | Mean observed | Mean expected |
|---|---|---|---|---|---|---|---|
| quiet | shuffle | 300 | 0.030 | [0.016, 0.056] | 241.0 | 6.0 | 6.0 |
| quiet | contrast | 300 | 0.037 | [0.021, 0.064] | | | |
| quiet | specificity | 60 | 0.033 | [0.009, 0.114] | | | |
| planted-2 | shuffle | 300 | 0.627 | [0.571, 0.679] | 247.4 | 12.0 | 6.2 |
| planted-2 | contrast | 300 | 1.000 | [0.987, 1.000] | | | |
| planted-2 | specificity | 60 | 0.483 | [0.362, 0.607] | | | |
| planted-5 | shuffle | 300 | 1.000 | [0.987, 1.000] | 256.9 | 21.1 | 6.4 |
| planted-5 | contrast | 300 | 1.000 | [0.987, 1.000] | | | |
| planted-5 | specificity | 60 | 0.950 | [0.863, 0.983] | | | |
| planted-10 | shuffle | 300 | 1.000 | [0.987, 1.000] | 272.7 | 36.1 | 6.8 |
| planted-10 | contrast | 300 | 1.000 | [0.987, 1.000] | | | |
| planted-10 | specificity | 60 | 1.000 | [0.940, 1.000] | | | |
| planted-30 | shuffle | 300 | 1.000 | [0.987, 1.000] | 336.1 | 96.2 | 8.5 |
| planted-30 | contrast | 300 | 1.000 | [0.987, 1.000] | | | |
| planted-30 | specificity | 60 | 1.000 | [0.940, 1.000] | | | |
| confound-only | shuffle | 300 | 1.000 | [0.987, 1.000] | 346.5 | 102.2 | 8.8 |
| confound-only | contrast | 300 | 0.000 | [0.000, 0.013] | | | |
| confound-only | specificity | 60 | 1.000 | [0.940, 1.000] | | | |
| equal | shuffle | 300 | 1.000 | [0.987, 1.000] | 371.8 | 126.3 | 9.4 |
| equal | contrast | 300 | 0.013 | [0.005, 0.034] | | | |
| equal | specificity | 60 | 1.000 | [0.940, 1.000] | | | |
