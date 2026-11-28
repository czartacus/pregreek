# Status · 2026-11-28 (after the harness build and the first red-team round)

Done criteria:
- [ ] 1 lexicon: spelling converter built and tested; no data yet (download not approved)
- [ ] 2 rules: engine built and verified against the reference; the real rule list is blocked
- [ ] 3 pre-registration: draft with 16 open items in `prereg/DRAFT.md`
- [ ] 4 calibrated harness: built; one of three tests survives the red team, two need redesign
- [ ] 5 results + replication + red team: first red-team report done (`redteam/R-001.md`)
- [ ] 6 write-up

Phase 0 gate: unchanged, 1 of 4 roles ready.

Moved forward since last check:
- Coordinator wrote the data model, the reference definition of "two forms related by the rules", acceptance tests for every module, and task cards T-005 to T-009.
- Four mid-tier agents built the rule engine, the synthetic lexicon generator, the Greek spelling converter, and the permutation tests with a calibration script. All passed their acceptance tests. CI runs fast tests and a separate calibration job; both are green.
- Calibration on 300 synthetic lexicons per scenario: with nothing planted the tests reject 3 to 4% of the time at a nominal 5%; 15 planted variant pairs are found essentially every time.
- A red-team agent in a separate context attacked the result. No wrong answers from the engine (4,800 comparisons, 0 mismatches), no leaks through flags or ids, generator-null calibration held under every setting tried.

What the red team broke (coordinator re-ran F1 and F2 and confirmed both):
- F1: the contrast test rejects about a third of the time when both word groups vary at the SAME rate. Its null shuffles meanings only, so it has no sampling variation in which words have variants. This is the test RQ3 depends on.
- F2: the specificity test compares against random rule sets that are not distinct. For a single-class rule set, about 4 of 19 are distinct and it rejects about a fifth of the time.
- F4: ordinary vowel doublets with no substrate at all make the shuffle test reject always and the specificity test more than half the time.
- F5: the shuffle test fires whenever meaning fields follow a form feature (shared first element, word length, ending class). A real lexicon is full of that.
- F3, F6: part of speech must be in the shuffle strata; group labels must not have been assigned because of the variants.
- F8: the Greek converter rejects elision marks, hyphens and rare letters, and reads circumflexed α ι υ as short.

Consequence: on real data the first design would probably have returned a false "yes". Nothing real has been touched, so nothing is contaminated. See D-008 and `prereg/DRAFT.md`.

Activity that did NOT move a criterion: none this round, but note that criterion 4 moved backwards in one sense: two tests thought calibrated are now known not to be.

Decisions made without the owner: D-005 (conservative reading of "without books or permission"), D-006 (definition of the relation), D-007 (invented harness material), D-008 (two tests withdrawn pending redesign).

Assumptions made (correct me if wrong):
- The goal and done-criteria in INTENT.md stand.
- "Without books or permission" means: no downloads, no merging, no contact with third parties, nothing from the copyrighted books.
- No deadline. Output is a short methods paper or preprint.

Waiting for the owner:
1. Pull requests 1 and 2 are open and stacked (2 is based on 1). Options: owner merges 1 then 2 / owner lets the coordinator merge when CI is green. Recommended: the second, as part of item 6.
2. Rule list access. Options: (a) owner supplies Beekes 2014 or confirms lawful access; (b) coordinator drafts the list from general scholarly knowledge and open literature, owner checks it against the book at Gate 2; (c) both. Recommended: (b), then (a) for the check.
3. Substrate dataset. Options: (a) owner writes to the project asking for location, licence and citation; (b) proceed with an open proxy; (c) both. Recommended: (c). Note F6: whichever label is used for RQ3 must not have been assigned because a word shows variants, which argues for "no accepted Indo-European etymology" over any Pre-Greek list.
4. Permission to download LSJ from the PerseusDL/lexica repository on GitHub. Options: yes / no.
5. Repo licence. Options: CC BY-SA 4.0 for data plus MIT for code / owner chooses. Recommended: the first.
6. Autonomy level. Options: Level 1 ask before acting / Level 2 work the queue, merge own pull requests when CI is green, bring gates only. Recommended: 2.
7. Who signs off the rule encoding at Gate 2. Options: owner / a specialist the owner nominates.

Next most valuable step: redesign the contrast test (queue item 1). It is the only instrument that can support the hypothesis, and it needs no data, books or permission.

Queue:
1. Coordinator: design a word-level contrast test whose null resamples words; write its acceptance tests, including the red team's equal-rate scenario (criterion 4).
2. Harness builder: distinct comparison rule sets in the specificity test, with exhaustive enumeration when the space is small (criterion 4).
3. Harness builder: add the red team's scenarios to the generator and the calibration report: random variant counts, vowel doublets, meaning fields that follow form (criterion 4).
4. Ingest builder: Greek converter fixes from R-001 F8 (criterion 1).
5. Red team: second round on the redesigned tests (criteria 4, 5).
6. Coordinator: recheck the IE-CoR licence page and Greek rows; needs a web fetch (criterion 1).
