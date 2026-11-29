# How similar in meaning are two dictionary entries?

Entries read from `/tmp/lsj_a/entries.csv`; cross-references from `/tmp/xref_b/xrefs.csv`. 97344 entries have a meaning when no cap is applied. 2000000 random pairs of different entries were drawn from them (seed 1). The same pairs are used for every cap, so the rows can be compared directly.

| Cap | Entries with own meaning | Meaning from an = link | Meaning from a Greek gloss link | No meaning | Random pairs similar | Same part of speech, similar | Same-word pairs recognised (=) | Related pairs recognised (see) |
|---|---|---|---|---|---|---|---|---|
| 10 | 35193 | 4404 | 631 | 76269 | 0.00% (0.00-0.00) | 0.01% (0.00-0.01) | 6.82% (6.15-7.56) of 4913 | 3.44% (2.42-4.87) of 872 |
| 25 | 54494 | 5285 | 784 | 55934 | 0.01% (0.01-0.01) | 0.02% (0.02-0.02) | 14.84% (13.87-15.86) of 4913 | 7.00% (5.48-8.88) of 872 |
| 50 | 68509 | 5581 | 851 | 41556 | 0.03% (0.03-0.03) | 0.05% (0.04-0.05) | 22.06% (20.93-23.25) of 4913 | 12.84% (10.79-15.23) of 872 |
| 100 | 80408 | 5698 | 877 | 29514 | 0.08% (0.07-0.08) | 0.11% (0.10-0.12) | 29.11% (27.85-30.39) of 4913 | 19.61% (17.11-22.38) of 872 |
| 200 | 87188 | 5724 | 883 | 22702 | 0.16% (0.15-0.16) | 0.22% (0.20-0.23) | 35.52% (34.19-36.87) of 4913 | 26.72% (23.89-29.75) of 872 |
| 400 | 89911 | 5739 | 884 | 19963 | 0.27% (0.26-0.28) | 0.37% (0.36-0.39) | 39.00% (37.64-40.37) of 4913 | 32.11% (29.10-35.28) of 872 |
| 800 | 90496 | 5732 | 884 | 19385 | 0.43% (0.42-0.44) | 0.62% (0.60-0.64) | 41.12% (39.75-42.50) of 4913 | 34.29% (31.21-37.50) of 872 |
| 1600 | 90648 | 5732 | 884 | 19233 | 0.70% (0.68-0.71) | 1.13% (1.10-1.16) | 42.19% (40.82-43.58) of 4913 | 36.47% (33.34-39.72) of 872 |
| none | 90729 | 5731 | 884 | 19153 | 2.97% (2.95-3.00) | 3.41% (3.37-3.46) | 44.84% (43.45-46.23) of 4913 | 40.14% (36.93-43.43) of 872 |

Column notes. **Cap**: a gloss word counts only if it occurs in at most this many entries (none = every word counts). **Entries with own meaning**: entries with at least one counting gloss word of their own. **Meaning from an = link**: entries with none of their own that borrow the words of the one entry a = reference points to. **Meaning from a Greek gloss link**: the same, for entries still without a meaning, borrowing through a Greek-language gloss link. **No meaning**: entries left with no counting word; they are similar to nothing. **Random pairs similar**: share of random pairs of entries that share a counting word, with a 95% Wilson interval in brackets; lower is stricter. **Same part of speech, similar**: the same share, counting only drawn pairs whose two entries have the same part of speech. **Same-word pairs recognised (=)**: share of pairs that the dictionary declares equal (single-target = references, both entries having gloss words of their own) whose own counting words overlap, with interval and the number of pairs; higher is better. **Related pairs recognised (see)**: the same for single-target see references.

## Most frequent gloss words removed by each cap

- cap 10: the (10343), with (6618), one (4301), for (3216), from (2199), mak (1868), out (1724), lik (1553), together (1450), not (1409), hav (1398), must (1396), and (1290), who (1201), off (1015)
- cap 25: the (10343), with (6618), one (4301), for (3216), from (2199), mak (1868), out (1724), lik (1553), together (1450), not (1409), hav (1398), must (1396), and (1290), who (1201), off (1015)
- cap 50: the (10343), with (6618), one (4301), for (3216), from (2199), mak (1868), out (1724), lik (1553), together (1450), not (1409), hav (1398), must (1396), and (1290), who (1201), off (1015)
- cap 100: the (10343), with (6618), one (4301), for (3216), from (2199), mak (1868), out (1724), lik (1553), together (1450), not (1409), hav (1398), must (1396), and (1290), who (1201), off (1015)
- cap 200: the (10343), with (6618), one (4301), for (3216), from (2199), mak (1868), out (1724), lik (1553), together (1450), not (1409), hav (1398), must (1396), and (1290), who (1201), off (1015)
- cap 400: the (10343), with (6618), one (4301), for (3216), from (2199), mak (1868), out (1724), lik (1553), together (1450), not (1409), hav (1398), must (1396), and (1290), who (1201), off (1015)
- cap 800: the (10343), with (6618), one (4301), for (3216), from (2199), mak (1868), out (1724), lik (1553), together (1450), not (1409), hav (1398), must (1396), and (1290), who (1201), off (1015)
- cap 1600: the (10343), with (6618), one (4301), for (3216), from (2199), mak (1868), out (1724)
- cap none: nothing is removed
