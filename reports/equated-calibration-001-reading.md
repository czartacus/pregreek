# Reading of the equated-pairs calibration (coordinator)

Source: `reports/equated-calibration-001.md` and `.json` (task T-023): 400 invented lexicons per scenario, each with 1,500 labelled and 1,900 comparison words (the sizes of the real groups), computed in 20 parallel parts on GitHub Actions. No real word is involved.

The analysis takes a dictionary's "A = B" links as given, keeps the pairs that are near in form, and asks which of them differ in a way the rule list describes. Two tests: the PER-WORD test (share of a group's words with such a variant) and the SHARE test (share of a group's near variants that are of that kind). The last column requires both.

## Proposed primary setting (stem by ending, literal rules, one rule at a time)

| Scenario | What is true in it | Per-word test rejects | Share test rejects | Both reject |
|---|---|---|---|---|
| `null-nothing` | no rule variants at all | 2.5% | 2.2% | 1.8% |
| `null-equal` | equal rates of everything | 4.5% | 2.2% | 1.5% |
| `null-synonyms-uneven` | labelled group has four times the synonyms | 1.5% | 2.2% | 0.8% |
| `null-relatives-uneven` | labelled group has six times the same-stem relatives | 2.5% | 2.8% | 1.8% |
| `null-coverage-uneven` | labelled group's partners are labelled far more often | 0.2% | 3.2% | 0.2% |
| `null-other-uneven` | labelled group has five times the near variants of OTHER kinds | 98.8% | 0.0% | 0.0% |
| `null-clustered` | same share of words vary, but the labelled group's have 2.5 variants each | 28.7% | 34.5% | 23.2% |
| `power-6-3` | 6% against 3% of words have a rule variant | 77.0% | 43.8% | 43.5% |
| `power-8-4` | 8% against 4% | 90.8% | 52.5% | 52.2% |
| `power-10-5-noisy` | 10% against 5%, with much more of everything else | 94.5% | 78.0% | 78.0% |

## The four settings side by side (both tests must reject)

| Setting | Arbitrary one-sound differences the rule list "describes" | Clustered null | 6% against 3% | 8% against 4% | 10% against 5%, noisy |
|---|---|---|---|---|---|
| literal-ending-k1 | 15% | 23% | 44% | 52% | 78% |
| all-ending-k1 | 33% | 10% | 30% | 36% | 57% |
| literal-ending-k2 | 18% | 10% | 60% | 70% | 87% |
| all-ending-k2 | 42% | 2% | 48% | 65% | 68% |

## What it means
1. **Five of the seven situations with no real difference are handled by either test** (0% to 5% rejections): more synonyms, more same-stem relatives, more labelled partners, nothing planted, everything equal.
2. **The per-word test is fooled when one group simply has more near variants of any kind** (99% rejections). The reason is a number worth knowing in itself: the literal rule list "describes" 15% of arbitrary one-sound differences between near words, and the full list 33%. More variants of any kind therefore means more rule-like variants by accident. The share test is immune in this direction. Requiring both tests removes the failure (0 of 400).
3. **Neither test is neutral to how many variants a varying word has** (23% to 35% rejections under the primary setting). The setting recognises only 60% of true rule variants, so a word with more variants has more chances to show one. With the loosest setting (97% recognised) the effect disappears. This can be repaired by judging each unit on ONE of its near links drawn at random; that variant is not yet built.
4. **Power at the real group sizes, both tests required**: about 45% to 50% for a doubling at low rates under the primary setting, 60% to 70% with two rules at a time, and about 80% to 90% for 10% against 5%. The per-word test alone has 77% to 95%, but cannot be trusted alone (point 2).

## Limits
- The reverse of point 2 (the comparison group has more near variants of other kinds) was not run; the share test is expected to fail there and the per-word test to hold. It is queued.
- "Other" variants are single random edits. Real non-rule variants (dialect forms, spelling habits) are not random, and the rule list may describe them more or less often than 15%.
- The planted rates are assumptions. Real rates are not known and must not be looked at before freeze.
