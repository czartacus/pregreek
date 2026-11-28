# Rule-encoding fidelity report

> **Correction, 2026-11-28 (red-team round 2, findings 3 and 7).** Two faults in this report, both mine.
> 1. A pair whose stems became IDENTICAL after trimming was counted as "reproduced by the rules". It is not: no rule is involved, the two words simply share a stem. 30 of the 389 pairs were of this kind. Without them the headline figures fall from 56 / 71 / 75% (literal rules, stems, within 1 / 2 / 3 steps) to 49 / 63 / 68%, and from 89% to 81% with the extended rules.
> 2. The example parser dropped a whole form printed in parentheses after another form. With the parser corrected there are 431 pairs, not 389.
>
> The figures below are left as first published. They are superseded by `reports/permissiveness-001.md`, which measures fidelity again for each way of applying the rules, with both faults corrected. The conclusion drawn from this report stands: whole-word, one-rule comparison reproduces a minority of the author's own examples.

Rule set: `beekes2007` with 140 literal and 131 extended rules.

Each example group in the source was parsed into forms, and every pair of forms in a group was tested.
'Whole' compares the forms as printed. 'Stem' first allows up to three final segments to be dropped from either form.
Percentages are of the pairs in that section. Counts only; no example words appear here.

| Section | Groups | Pairs | Whole, literal, ≤1 | ≤2 | ≤3 | Stem, literal, ≤1 | ≤2 | ≤3 | Stem, with extended, ≤3 | Of those, using a rule of the same section | Unexplained |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B3 | 9 | 11 | 18% | 27% | 27% | 36% | 55% | 64% | 64% | 57% | 4 |
| B4 | 15 | 19 | 26% | 32% | 47% | 32% | 58% | 74% | 79% | 87% | 4 |
| 5.1 | 26 | 28 | 39% | 50% | 50% | 68% | 86% | 93% | 100% | 71% | 0 |
| 5.2 | 13 | 15 | 33% | 53% | 53% | 67% | 87% | 93% | 100% | 53% | 0 |
| 5.3 | 5 | 5 | 20% | 20% | 20% | 80% | 100% | 100% | 100% | 80% | 0 |
| 5.4 | 28 | 30 | 30% | 33% | 33% | 50% | 53% | 53% | 90% | 70% | 3 |
| 5.5 | 52 | 61 | 7% | 16% | 18% | 38% | 51% | 52% | 87% | 45% | 8 |
| 5.6 | 10 | 12 | 50% | 50% | 58% | 67% | 67% | 75% | 75% | 89% | 3 |
| 5.7 | 10 | 10 | 70% | 80% | 80% | 80% | 90% | 90% | 90% | 78% | 1 |
| 5.8 | 9 | 11 | 27% | 27% | 27% | 82% | 91% | 100% | 100% | 9% | 0 |
| 5.9 | 5 | 7 | 0% | 0% | 0% | 29% | 29% | 29% | 100% | 86% | 0 |
| 5.10 | 12 | 12 | 67% | 75% | 75% | 67% | 75% | 83% | 92% | 100% | 1 |
| 5.11 | 5 | 5 | 40% | 60% | 60% | 40% | 80% | 80% | 80% | 100% | 1 |
| 5.12 | 10 | 12 | 17% | 50% | 50% | 67% | 83% | 92% | 100% | 58% | 0 |
| 5.13 | 13 | 15 | 40% | 53% | 53% | 60% | 80% | 87% | 93% | 14% | 1 |
| 5.14 | 1 | 6 | 0% | 0% | 17% | 0% | 17% | 17% | 17% | 0% | 5 |
| 6.1 | 96 | 101 | 46% | 51% | 53% | 69% | 82% | 86% | 91% | 96% | 9 |
| 6.2 | 13 | 13 | 31% | 54% | 54% | 54% | 77% | 77% | 77% | 70% | 3 |
| 6.4 | 19 | 1 | 0% | 0% | 0% | 100% | 100% | 100% | 100% | 0% | 0 |
| 6.5 | 9 | 15 | 27% | 47% | 53% | 40% | 73% | 73% | 93% | 79% | 1 |
| ALL | 360 | 389 | 32% | 41% | 44% | 56% | 71% | 75% | 89% | 71% | 44 |

Groups with a form that could not be converted to segments: 0.
Groups that gave no pair (a single form): 21.

