# Gate 2: sign-off of the rule encoding (2026-11-28)

Signed by: the AI coordinator, by the owner's delegation (D-012). Not checked by a specialist in Greek etymology.

## What was checked

- The rule file `rules/beekes2007.json` (271 rules: 140 literal, 131 extended), built by `rules/build_beekes2007.py`.
- Against: R.S.P. Beekes, "Pre-Greek: The Pre-Greek loans in Greek", third version, January 2007, pages 13 to 23 (sections B3, B4, 5.1 to 5.14, 6.1 to 6.5). Source record: `data/sources.csv`, id `beekes-2007-pre-greek`.

## How

1. A separate agent encoded the rules from the page images (T-013). It was not shown the example transcriptions.
2. The coordinator read the page images of pages 13 to 23 and compared every section's rules with the headings, formulas and tables printed there.
3. Two further agents transcribed the source's example groups independently (T-011). They agreed on 564 of 640 rows before adjudication; most differences were scope and layout, a handful were single letters. A fourth agent settled the 88 differing rows against high-resolution renders. The coordinator overruled one decision (a small hook under a vowel in 6.1 was read as an iota subscript, which is how that mark is printed). Final transcription: 618 rows, sha256 `95a3450580198d4a16066869fa3c32fcd5b0c109c813095fc1d0fde9f8b5268d`, kept outside the repository.
4. Every pair of forms in every example group was tested against the rule set (`tools/rule_fidelity.py`, report in `reports/rule-fidelity-001.md`).

## Findings on the encoding

- Sections 5.1 to 5.13 and 6.1 to 6.5: the literal rules match the printed headings, formulas and both tables (5.5 and 5.6) cell for cell.
- One error found and corrected: sub-heading 1j of 6.1 had been encoded with a plain short vowel in place of the long vowel with iota subscript.
- One rule added as extended: initial s against h. The essay states s against zero; Greek spelling writes the zero as a rough breathing before υ, so without the rule the format could not relate such pairs.
- B3 and B4: the literal rules follow the stated vowels and the stated environment of s mobile.
- Deliberately not encoded: aspiration shift and metathesis across more than one segment (5.12), section 5.14, the questioned item in 5.13, section 6.3 (repeats 6.1) and section 6.4 (sequences, not alternations).
- Not alternations at all, so transcribed but not encoded: the 24 characteristic sound groups (B2) and the 142 numbered suffixes (C2). They are markers for a single word and belong to the coherence question (RQ4).

## Findings from the source's own examples

389 pairs of forms from 360 example groups.

| Comparison | Rules | Within 1 step | Within 2 | Within 3 |
|---|---|---|---|---|
| Whole forms as printed | literal | 32% | 41% | 44% |
| Stems (up to three final segments ignored) | literal | 56% | 71% | 75% |
| Stems | literal plus extended | | | 89% |

- Of the pairs explained under the most generous setting, 71% use a rule from the section they illustrate.
- 44 pairs (11%) are not related under any setting tried.

## Verdict

SIGNED OFF, in a limited sense: `rules/beekes2007.json` is a fair encoding of the alternations the essay STATES, with the literal and extended rules kept apart.

NOT SIGNED OFF as a model of how the author APPLIES them. Compared as whole words by one stated rule, the encoding reproduces a third of his own example pairs. He compares roots and ignores endings, and he lets several alternations act at once. A test that is faithful to his practice has to do the same, and that makes the relation between forms very permissive. How permissive to make it is now the central open decision of the pre-registration (item 1).

## Limits of this check

- The source is the 2007 online version. The 2014 book may differ.
- The stem comparison is a blunt device (drop up to three final segments). A proper treatment of Greek endings would change the middle row of the table.
- The check was made by an AI system reading page images. A specialist should repeat it before anything is published.

## Addendum, 2026-11-28: sign-off amended after the second red-team round

The red team checked this sign-off against the source pages (`redteam/R-002.md`, findings 4 to 6). The outcome, after a second encoder re-read each page and I re-read pages 15 and 23:

| Item | Red-team claim | What the page shows | Result |
|---|---|---|---|
| 5.4 | An alternation of labial stops with zero or with the vowel u is missing | The section states three interchanges; the one with the lost sound F was encoded only as a labial against `w`. The text itself says F is usually not written, and the examples show it as zero or as the second half of a diphthong | My sign-off missed this. Added as extended rules: labial against zero, and vowel plus labial against the diphthong (15 rules). The stated formula stays literal |
| 6.5 | The reverse order of consonants is missing | The statement names a stop and a resonant without an order, and the examples show both | Added as literal rules (5) |
| 6.2 | No short against long `a`; the "short vowel plus two consonants" statement encoded only for equal consonants | Length is stated for i and u; the two-consonant statement is tentative and names no consonants | `a` against long `a` added as extended. The general schema is deliberately NOT spelled out (it would be over 1,000 rules); its printed examples are reachable in two steps with existing rules |
| 6.1 item 1i | The formula should have long e, not long a | Read at high resolution: the formula is printed with long a. The examples have the Attic-Ionic vowel | No change. Recorded as a limit: these examples are not reproduced |
| 5.9 / B3 | The rough breathing blocks initial-position rules | No alternation of aspiration is stated or exemplified | No rule added. Recorded as a limit |

The rule list now has 292 rules: 145 literal, 147 extended. The sign-off keeps its limited sense: this is an encoding of what the essay states, checked twice against the pages by agents and by an AI coordinator, not by a specialist.

## Second addendum, 2026-11-29: after the third red-team round

The red team reviewed the two places where I overruled the second encoder (`redteam/R-003.md`, finding F8). Result: the 15 rules for a short vowel with a double consonant against a long vowel with a single one are promoted from extended to literal, because the source prints an example of exactly that case. The list has 292 rules, 160 literal and 132 extended. One printed pair in section 5.4 (one form with a rough breathing) remains unreproduced by decision. The cost-versus-fidelity reports 001 and 002 were computed before this promotion, with 145 literal rules.
