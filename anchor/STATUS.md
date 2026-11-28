# Status · 2026-11-28 (after the rule list and the contrast redesign)

Done criteria:
- [x] 1 lexicon: LSJ ingested twice independently with identical output; every converted spelling round-trips; coordinator audit done; licences recorded. Caveats: part of speech is rough; glosses are fragments; tables are rebuilt, not committed.
- [x] 2 rules, in a limited sense: the rule list of Beekes 2007 is encoded in rule format 2, traced to source sections, and signed off by the coordinator as an encoding of what the essay STATES (`reports/gate2-signoff-001.md`). It is not signed off as a model of how the author applies the rules; see "Main finding" below.
- [ ] 3 pre-registration: draft in `prereg/DRAFT.md`; the central open item is now how the rules are applied (item 1)
- [ ] 4 calibrated harness: shuffle test calibrated but only descriptive; contrast test redesigned and passing the red team's scenario; specificity test still has an open defect (F2)
- [ ] 5 results + replication + red team: first red-team report done; second round due on the redesigned contrast test
- [ ] 6 write-up

Phase 0 gate (`python -m tools.gates`): full_lexicon and inherited_control have an open source. rule_list is "restricted" in the table because the essay carries no licence, but the owner supplied it and the rules are encoded, so it no longer blocks. substrate_set is still not located; the Wiktionary labels can stand in.

Moved forward since last check:
- Owner supplied the rule source (Beekes 2007, from the author's website) and delegated the Gate 2 sign-off to the coordinator (D-012).
- Rule format 2 (D-013): two-way rewrites between short runs of segments. Format 1 converts into it exactly (12,000 random comparisons agree).
- A separate agent encoded the essay's stated alternations: 271 rules, 140 literal and 131 extended. The coordinator checked every section against the page images, found one error (corrected) and added one extended rule.
- Two agents transcribed the essay's example groups from the page images; a third settled the 88 rows on which they differed. Final transcription: 618 rows, kept outside the repository.
- Contrast test redesigned (D-014, T-012). The red team's reproduction of F1 now passes and stays as a regression test.

Main finding of this round (`reports/rule-fidelity-001.md`):
- 389 pairs of forms from the essay's own example groups were tested against the encoded rules.
- Compared as whole words, by literal rules: 32% are related by one rule, 44% within three.
- Compared as stems (up to three final segments ignored), literal rules: 56% by one rule, 75% within three. With the extended rules: 89%.
- So the author's practice is to compare roots, ignore endings and let several alternations act together. A test faithful to that practice needs a very permissive relation between forms; a strict test covers only a third of his own evidence. Choosing the point on that scale is the next decision, and its cost in chance matches must be measured on synthetic lexicons first.

Activity that did NOT move a criterion: two attempts to crop disputed letters by guessed coordinates (the adjudicator did it properly).

Decisions made without the owner: D-013 (rule format 2), D-014 (contrast test design), and one overruling of the adjudicator on a single printed mark (recorded in the sign-off report).

Assumptions made (correct me if wrong):
- Autonomy Level 2.
- The hypothesis under test is the rule list as stated in Beekes 2007, not the 2014 book.
- Example word pairs from the essay stay outside the repository; only counts are committed.

Cannot reach from the workspace: anything but GitHub. Files attached by the owner work.

Waiting for the owner:
1. Nothing blocks the next round.
2. Repository licence, when convenient. Options: CC BY-SA 4.0 for data plus MIT for code / owner chooses.
3. The transcription of the essay's examples exists only in this session's workspace. Options: the coordinator sends it to the owner as a file for safe keeping / it is regenerated when needed. Recommended: send it.
4. An in-app approval for one web fetch (Wiktionary's copyright page) keeps timing out. Only needed to record that licence with evidence.

Next most valuable step: measure, on synthetic lexicons, what each way of applying the rules costs in chance matches and what it buys in power (pre-registration item 1). That needs a fast pair search for rule format 2 and a stem option in the generator.

Queue:
1. Harness builder: fast pair search for rule format 2 (neighbour enumeration with a hash join), tested against the format 2 reference (criterion 4).
2. Coordinator: define "stem" for Greek headwords properly (endings by part of speech), replacing the blunt "drop up to three segments" (criterion 3, item 1).
3. Harness builder: generator option for variants that differ in ending as well as in the alternation; calibration of each comparison setting (criterion 4).
4. Red team: second round, on the redesigned contrast test and on the rule encoding (criteria 4, 5).
5. Harness builder: distinct comparison rule sets in the specificity test (F2), or retire the test if RQ2 is dropped (criterion 4).
6. Ingest pair: Wiktionary extract built twice, then joined to LSJ (criterion 1; group labels for RQ3).
7. Coordinator: meaning-similarity measure for LSJ glosses; scope rules for spellings (criterion 3, items 6 and 8).
