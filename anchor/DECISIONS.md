# Decisions (append-only)

## D-001 · 2026-11-28 · Start with the Pre-Greek coherence test
Context: owner wants the smallest unsolved problem in IE contact and inheritance, focused on Europe and Anatolia, as a base to widen from.
Options considered: Hittite rival-phonology run-off (smaller, narrower interest); a-prefix stratum across Germanic, Celtic, Italic (thin samples); full description-length scorer first (too large).
Chosen because: one recipient language, hypothesis already stated as explicit rules, an open dataset of 2,976 alleged substrate lexemes exists, and no quantitative test appears in that project's report.
Revisit if: the dataset cannot be obtained under an open licence, or the rule list cannot lawfully be encoded.
Decided by: proposed by Claude; owner asked for an executable plan on this basis. Formal confirmation pending.

## D-002 · 2026-11-28 · Primary statistics on the whole lexicon (PROPOSED)
Context: alleged-substrate words were partly selected because they show variants, so variant rates inside that set are inflated by selection.
Options considered: test within the flagged set only (circular); whole lexicon with flags as strata.
Chosen because: avoids circularity; lets the inherited-word contrast be computed on the same footing.
Revisit if: no open full lexicon with glosses is usable.
Decided by: proposed by Claude, awaiting owner approval.

## D-003 · 2026-11-28 · State lives in github.com/czartacus/pregreek; GitHub Actions is the acceptance gate
Context: agent sessions do not persist; the owner supplied the repo and asked for tests to run in GitHub Actions.
Options considered: files passed back each session (fragile); local test runs only (not visible to the owner).
Chosen because: every task card's acceptance test runs on push and pull request, so a task is done when CI is green, not when an agent says so. Permutation nulls can later fan out as matrix jobs.
Revisit if: Actions minutes become a constraint, or runs need more than a hosted runner offers.
Decided by: owner.

## D-004 · 2026-11-28 · First commit goes straight to main
Context: the repo was empty, so there was no default branch to branch from or open a pull request against.
Options considered: push a feature branch first (it would become the default branch by accident).
Chosen because: simplest correct start. All later work goes on branches with pull requests.
Revisit if: never; one-off.
Decided by: Claude, reversible.

## D-005 · 2026-11-28 · "Do what we can without books or permission" read conservatively
Context: the owner replied to five open questions with one line. "Permission" could mean third parties' or the owner's own.
Options considered: treat it as a yes to downloading open data and merging; treat it as "proceed only where nothing needs anyone's say".
Chosen because: the second reading is safe under both meanings. So: no downloads, no merging, no contact with the dataset project, nothing taken from the copyrighted books. Work proceeds on the harness with invented data.
Revisit if: the owner answers the open questions.
Decided by: Claude under Level 1, stated to the owner at the time.

## D-006 · 2026-11-28 · The relation between forms is defined by pregreek/reference.py
Context: every statistic depends on what counts as "two forms related by the rules". It needs one definition that cheap agents cannot quietly change.
Options considered: transitive closure of alternations (any number of steps; very permissive); a step-limited alignment with class substitutions and gaps for optional segments.
Chosen because: the step-limited alignment makes permissiveness an explicit number (k), is symmetric, and is simple enough to serve as a slow reference that production code is tested against.
Revisit if: the real rule list needs rule types this format cannot express (for example metathesis, alternating suffixes, or left-hand contexts). That is expected and must be settled before the pre-registration freeze.
Decided by: Claude; to be confirmed by the owner at Gate 2.

## D-007 · 2026-11-28 · Harness rules and lexicons are invented
Context: the rule list is in copyright and not yet available.
Options considered: wait; build the harness on stand-in material.
Chosen because: calibration only needs a known truth. The stand-in rule set (stops by place, two vowel pairs, three optional segments) is generic and encodes nothing from any publication.
Revisit if: never for the harness. The real rule list enters only at Phase 2.
Decided by: Claude, reversible.

## D-008 · 2026-11-28 · Red-team findings accepted; two tests withdrawn pending redesign
Context: red-team report R-001 found no wrong results in the engine but six false-alarm risks in the statistical design. The coordinator re-ran the two most serious (F1, F2) and confirmed them: the flag contrast rejects about a third of the time when both groups vary at the same rate, and the specificity test rejects about a fifth of the time for a single-class rule set.
Options considered: patch the two tests now; record the findings as failing-by-design tests and redesign with care.
Chosen because: these are methods changes. They need a design, a calibration and a second red-team round, not a quick patch. Until then `flag_contrast_test` and `specificity_test` are not valid instruments, and `shuffle_test` is descriptive only. No real data has been touched, so nothing is contaminated.
Revisit if: never; this is a record. The fixes get their own entries.
Decided by: Claude. Tracked by `tests/acceptance/test_known_defects.py`, which must start passing when the fixes land.

## D-009 · 2026-11-28 · Owner's standing instructions: no contact, downloads allowed, coordinator handles pull requests
Context: the owner answered the open questions on contact, downloads and merging.
Options considered: n/a.
Chosen because: owner's words. (1) It is far too early to contact anyone; do not approach academics after an hour of work. (2) Download what is available; tell the owner about anything the workspace cannot reach. (3) The coordinator can handle pull requests.
Revisit if: the owner says so. Supersedes the download and merge parts of D-005.
Decided by: owner.

## D-010 · 2026-11-28 · The ingest keeps everything; scope is decided later; derived tables stay out of the repository
Context: LSJ has 136,273 spellings in 116,497 entries, including variants, sub-entries, lexicographers' glosses, affixes and proper names. Which of these are in scope changes the answer to the research question.
Options considered: filter during ingest; keep every spelling with a status and decide scope in the pre-registration.
Chosen because: scoping is a methods decision that belongs in the pre-registration (item 8), not in a parser. Tables are rebuilt from a pinned source commit and checked by checksum, so they need not be committed, which also keeps the repository's own licence question open for the owner.
Revisit if: rebuilding becomes a burden, or the owner settles the repository licence and wants the tables in.
Decided by: Claude, reversible.

## D-011 · 2026-11-28 · A circumflex on α, ι or υ is read as a long vowel
Context: red-team finding F8. The converter read πᾶς as short a.
Options considered: leave length unknown unless a macron is written; use the circumflex as evidence of length.
Chosen because: a circumflex stands only on long vowels, so the information is in the spelling. A circumflex on a vowel explicitly marked short is rejected as contradictory.
Revisit if: the real rule list distinguishes vowel length in a way this interacts with.
Decided by: Claude; acceptance test added.

## D-012 · 2026-11-28 · The coordinator signs off the rule encoding at Gate 2
Context: the plan gave Gate 2 (is the encoded rule list a fair reading of the source?) to the owner or a nominated specialist. The owner has delegated it to the coordinator.
Options considered: owner signs; a specialist signs; coordinator signs.
Chosen because: owner's instruction. To keep the check meaningful the coordinator sets three conditions on itself: (1) the encoding is checked against the pages of the source and its own example pairs, never against memory; (2) a different agent does the encoding, so the coordinator is not approving its own work; (3) the write-up states plainly that the check was made by an AI coordinator and not by a specialist in Greek etymology.
Revisit if: a specialist becomes available, or the source pages cannot be obtained. Without the source there is nothing to sign off against, and a list drafted from open summaries stays marked "unverified".
Decided by: owner.

## D-013 · 2026-11-28 · Rule format 2: rewrite rules between short runs of segments
Context: the owner supplied Beekes 2007. Its rule list has alternations the first format cannot state: one segment against two (a stop against stop plus t or s), two against one or two, single against double consonant, liquid metathesis, and substitutions that overlap instead of forming classes. D-006 foresaw this.
Options considered: stretch the class format; a general format of two-way rewrites between runs of up to three segments, with position and neighbour conditions.
Chosen because: the rewrite format states each published alternation directly, one rule per formula, with the source section attached. Format 1 converts into it exactly: 12,000 random comparisons agree with the format 1 reference. Rewrites in one alignment never overlap, so permissiveness is still an explicit number of steps.
Revisit if: a rule needs more than three segments or a non-adjacent condition. Aspiration shift and distant metathesis are left out for that reason and listed as not encoded.
Decided by: Claude. Supersedes the "expected revision" note in D-006. The fast pair search for format 2 on a full lexicon is not built yet.

## D-014 · 2026-11-28 · Contrast test, second design: compare variant rates with a count-based null
Context: red-team finding F1. The first contrast test shuffled meanings only, so its null had no sampling variation in how many true variant pairs each group has.
Options considered: permute the group labels among words (breaks the difference in form-pair density between groups, and splits variant pairs across groups); resample connected clusters of variants (needs cluster labels that the data do not give cleanly); estimate each group's rate of true variant pairs per word as observed minus chance, and simulate both groups' counts as Poisson under a common pooled rate.
Chosen because: the third keeps the per-group chance level from the meaning shuffle, so differences in how densely each group's forms sit together are still handled, and it adds exactly the missing variation in counts. It is simple enough to state in two lines of a pre-registration.
Revisit if: the red team shows the Poisson assumption fails in a way that matters, for example when one word has many variants so that pairs come in clusters.
Decided by: Claude. Methods change made before any real data was touched. To be confirmed by calibration and a second red-team round.

## D-015 · 2026-11-28 · A third unit of comparison: stem by citation ending
Context: the rule list fits its author's own examples only when endings are ignored (rule-fidelity-001). The first way of ignoring endings (drop up to three final segments from each word, take the best match, and call a pair "same stem" if any trimming makes them identical) has a hole I found while writing the task card: for a short word it trims away most of the word, so a pair that differs only near the end of the stem counts as "same stem" and is lost, even when the whole words differ by exactly one rule.
Options considered: (a) keep trimming and add "whole words first" as an exception; (b) give each headword ONE stem by removing its citation ending from a fixed list (nominative singular endings of nouns and adjectives, first person singular present endings of verbs), and compare stems; (c) hand-segment words.
Chosen because: (b) is a single transparent rule, needs no judgement per word, treats words of the same stem with different endings as distance 0 (ordinary word families are then not counted as variants), and keeps alternations at the end of the stem visible. The list is `pregreek/stem.py`, 31 endings; 96.4% of LSJ headwords end in one of them. Word-building suffixes are deliberately not removed. All three units (whole word, trimming, stem by ending) go into the permissiveness study (T-015) so the choice for the pre-registration rests on measurements, not on this argument.
Revisit if: fidelity against the source's own examples is clearly worse for (b) than for trimming, or the red team shows a class of headwords where the list misleads.
Decided by: Claude under Level 2. The list is my reading of standard grammar, not checked by a specialist; the write-up must say so.

## D-016 · 2026-11-28 · Second red-team round accepted (R-002)
Context: a separate agent attacked the redesigned contrast test, the rule encoding and my sign-off of it, and the rule format with its example parser (T-016).
What it found, and what was done:
- F1 (false alarm risk): the contrast test counted pairs, so one word with several variants counted many times; with equal rates and four variants per word it rejected 19% of the time. Repaired by D-017. The old behaviour is kept as a marked known defect in the tests.
- F2 (false alarm risk, conditional): pairs are counted inside a group only. If the label is spread at random over words and covers most of them, the labelled group looks richer in variants (92% rejections when the label covers 80% of words; 1% when it covers 2%). Not repaired; recorded as a condition of use: the labelled group must be the small one, and both groups' labels must come from the same source with comparable coverage. Goes into the pre-registration (item 9).
- F3 and F7 (wrong result): my fidelity report counted pairs with identical stems as reproduced, and my parser dropped forms printed in parentheses. Both corrected; the report carries a dated correction; fidelity is measured again in permissiveness-001.
- F4 to F6 (wrong result / limitation): gaps in the rule encoding. See D-018.
- F8: trimming endings hides alternations near the end of a word. Agrees with D-015.
- F9: rewrites cannot chain on one segment. By design (D-013); stated as a property in the pre-registration.
- F10: power falls with low rates per word, not with small groups as such.
Could not break: equal rates with a 2% labelled group; a lower rate in the labelled group; graded similarity; few shuffles; denser forms in the labelled group; tables 5.5 and 5.6 of the encoding; agreement of `explain` and `distance`.
Decided by: Claude under Level 2.

## D-017 · 2026-11-28 · Contrast test, third design: count sets of variants, not pairs
Context: R-002 F1, foreseen in D-014's "revisit if".
Options considered: count words that have at least one partner (a set of five still counts five times); model the extra spread with a second parameter (one more thing to estimate from little data); count each connected set of variants once.
Chosen because: a set of variants of one word is one event, which is what the null's Poisson counts assume. `pregreek/contrast3.py` differs from the second design in that one respect only. Measured (T-018, calibration-003, 200 lexicons per scenario): equal rates with four variants per word, 2 of 100 rejected (was 38 of 200); quiet 4.5%; equal rates with random counts 0.5%; six planted variants in 300 words detected 200 times of 200.
Revisit if: the similar-and-related graph is dense enough for chance sets to merge with each other (roughly: more than one chance partner per word). That limits the test to groups of a few thousand words under a loose relation; the pre-registration must check this number before the test is run.
Decided by: Claude. Methods change made before any real data was touched. Supersedes the pair count of D-014.

## D-018 · 2026-11-28 · Rule list amended after R-002; sign-off amended
Context: the red team checked my Gate 2 sign-off against the pages and found that the labial against F statement of section 5.4 was encoded only as a labial against `w`, although the lost sound shows in Greek as nothing or as the second half of a diphthong. My sign-off missed it.
What changed (T-017, a second encoder; I re-read pages 15 and 23): 15 extended rules for 5.4; 5 literal rules for the reverse order in 6.5; one extended rule for short against long `a`. I overruled the encoder twice: about 1,100 rules spelling out the tentative "short vowel plus two consonants" schema of 6.2 were removed (unconstrained in the source, and its examples are reachable in two steps already), and an aspiration rule that neither the text nor the examples support was removed. The list now has 292 rules, 145 literal and 147 extended.
Decided by: Claude, as holder of the sign-off (D-012), with its three conditions kept. `reports/gate2-signoff-001.md` has the addendum.

## D-019 · 2026-11-28 · PROPOSAL for pre-registration item 1: stem by ending, literal rules, one step as primary
Context: the cost-versus-fidelity study (T-015, `reports/permissiveness-001.md`), 30 synthetic Greek-like lexicons per scenario, ten ways of applying the rule list.
Options considered: whole words (fooled by ordinary word families in 53% to 93% of lexicons; blind to variants with a changed ending); trimming up to three final sounds (ten times the chance pairs, power 60% to 70%); one stem per word by citation ending (families excluded, false alarms nominal, power 90% to 97%). Within the last: literal or all rules, one or two steps.
Proposed because: literal rules with one step is the setting closest to what the essay states, has the fewest chance pairs (367 per 1,000 words in these lexicons) and the joint-highest power. The looser three settings are reported beside it as sensitivity checks. Its known cost: it reproduces only 37% of the author's own example pairs, so a null result would not speak to the looser practice.
Revisit if: a third red-team round breaks the stem-by-ending unit, or the owner prefers a looser primary.
Decided by: proposed by Claude; the pre-registration assigns this choice to the owner. Not final until the owner agrees or the pre-registration is frozen with it.

## D-020 · 2026-11-28 · Compute-heavy runs go to GitHub Actions in parallel parts
Context: the owner asked that intensive code be parallelised on GitHub Actions. Until now Actions only ran the tests; the cost-versus-fidelity study ran on the coordinator's two-core workspace for 35 minutes, and its two slowest settings were left out for that reason.
Chosen: a `study` workflow runs up to 20 parts at once, each on its own four-core machine, each with its own range of seeds, and a last job merges them and refuses if a part is missing. Every random number depends only on (setting, scenario, seed), so the merged numbers are identical to a single run; a test checks this, including under different hash seeds. The test suite itself now runs on all cores of its machine.
Limits: anything that needs material kept out of the repository (the transcription of the source's examples) cannot run there; the fidelity column is added afterwards from the downloaded parts. The runners have open internet, which the coordinator's workspace does not; downloading sources there is possible but each case needs its licence checked first.
Decided by: owner (instruction); design by Claude.

## D-021 · 2026-11-29 · What "similar in meaning" is, for real dictionary entries (definition; the cap is still open)
Context: the tests count word pairs that are related in form AND similar in meaning. On invented lexicons similarity is given. For LSJ it has to be defined, and defined without looking at word forms or the rule list.
Options considered: a hand-made list of meaning classes (needs a judgement per word); a language model's similarity score (opaque, a further dependency, hard to replicate); shared gloss words.
Chosen: two entries are similar when their English glosses share a word that occurs in at most `cap` entries (`pregreek/meaning.py`). The cap does the work of a stop-word list without one. An entry with no English gloss takes the gloss words of what it is linked to, one step: the target of an "=" cross-reference, or the word a Greek-language gloss defines it by (22% of entries have no English gloss; many are exactly such pointers).
How the cap will be chosen: from two numbers per candidate cap, both blind to word forms: how often two random entries count as similar, and how often pairs that LSJ itself equates (both having glosses of their own) are recognised. Measured by T-020; the choice is recorded separately.
Revisit if: recall on LSJ's own equated pairs is poor at every cap with an acceptable random rate; then a second, stricter definition ("LSJ says so") may be needed beside it.
Decided by: Claude under Level 2. Goes into the pre-registration, where the owner can change it before freeze.

## D-022 · 2026-11-29 · Two more tables built twice: LSJ cross-references and Wiktionary labels
Context: T-019 and T-021, each built by two agents that did not see each other's code.
Outcome: after one round of adjudication both pairs are byte-identical (cross-references: 32,703 rows; labels: 15,289 LSJ entries). The comparison caught an error in MY card: I had described LSJ's comparison spelling as free of length marks; it keeps them, so about a thousand entries failed to join in both builds. Corrected in the card and the fixture; both builds re-run. It also caught one misreading of row order (build A) and one of capital letters (build B).
Kept outside the repository: both tables. The cross-reference table is derived from LSJ (CC BY-SA) and could be committed later; the label table waits for the Wiktionary licence evidence.
Decided by: Claude under Level 2.

## D-023 · 2026-11-29 · PROPOSAL: use LSJ's own "equals" links as the list of variant pairs
Context: two measurements of this round (`reports/meaning-001.md`, `reports/labels-001.md`).
1. The shared-gloss-word rule (D-021) recognises 39% of the pairs LSJ itself equates (cap 400, both entries having glosses of their own; 45% with no cap at all), while 0.27% of random pairs count as similar. It works, but it misses more than half.
2. Counting variant pairs inside a labelled group sees under a tenth of them, because the partner is almost never labelled.
Proposed: turn the test round. Take as given the pairs that LSJ equates (11,543 resolved links; a judgement made by lexicographers decades before the rule list, and independent of it). For each labelled group take the links with at least one end in the group (1,209 for Pre-Greek, 1,340 for inherited). Ask: among those pairs, what share differs in a way the rule list describes, and by which rules? Compare the groups. The shared-gloss-word rule stays as a second, looser definition for a sensitivity check.
What this gains: no chance-similarity noise to subtract, ten times the pairs, no dependence on the partner being labelled, and a per-rule comparison that leads directly to the "one source or several" question.
What it costs or leaves open: "equals" also links plain synonyms, so pairs must first pass a neutral test of nearness in form that owes nothing to the rule list; dialect variants of inherited words will be in the comparison group and are the right contrast, but scope rules must say so; the Pre-Greek label's circularity is untouched. The contrast test built so far (D-017) would become the secondary analysis.
Decided by: proposed by Claude. This changes the planned primary analysis before any real-data statistic exists; it is the owner's call.

## D-024 · 2026-11-29 · Third red-team round accepted (R-003)
Context: a separate agent attacked the set-counting contrast test, the stem-by-ending unit, the fairness of the cost-versus-fidelity study, the rule amendments and the parallel-run machinery (T-022).
What it found, and what was done:
- F1 (false alarm risk): the stem unit removes endings, not prefixes. The initial-vowel rules relate a word to the same word with a one-vowel prefix, so prefixed relatives count as variants. With such families at 15% against 5% the primary setting rejected in 60 of 60 synthetic lexicons; at 6% against 3% in 43 of 60. The study never tested this. Not repaired; it becomes a scope rule to design, and a reason to prefer D-023, where a word and its negated relative are never equated.
- F2 (false alarm risk): the test compares numbers of SETS of variants, not shares of words that vary. One group with many doublets against another with few large sets, same share of varying words: 59 of 100 rejected. By design (D-017); now a stated condition, with set sizes per group to be reported.
- F3, F4 (false alarm risk / limitation): a one-sound stem extension, and any family whose members differ by an alternation the rules express, cannot be told from variants. Inherent in the rule list; stated in the pre-registration.
- F5, F7 (limitation): the citation ending hides stem changes (contracted verbs are 35% of LSJ verbs) and the study's lexicons rarely contain such cases; the study flattered the stem unit. Harder synthetic lexicons are queued.
- F6 (limitation): power falls steeply with chance partners per word (0.76 at 0.19 partners, 0.18 at 0.77). The "under one chance partner" condition of D-017 is tightened to "under about 0.2".
- F8 (limitation): of my two overrulings in D-018, removing the 1,100-rule schema was defensible but left the literal list without the equal-consonant alternation the source prints an example of; the 15 equal-consonant rules are promoted from extended to literal (third encoder pass). The aspiration rule stays out; one printed pair remains unreproduced, moderate confidence in the reading.
- F9 (limitation): a merge could accept parts made from a different rule file, or a run missing its first part. Repaired: parts record hashes of their inputs and the merge checks the expected seed range; tested.
Could not break: the contrast test's level at any density tried (0 of 100 at 1.5 chance partners per word); a sparse group against a dense one; the coverage figure of D-015.
Decided by: Claude under Level 2.

## D-025 · 2026-11-29 · The equated-pairs analysis is defined as a candidate; one real-data count disclosed
Context: the owner answered "continue" without choosing among the options of D-023. Building and calibrating the candidate analysis on synthetic lexicons commits nothing and informs that choice, so it went ahead; the choice stays open.
Definition (`pregreek/equated.py`): each "equals" link is classed from the two forms alone as same stem, far (plain synonym), or near; near links are split into those the rule list relates and the rest. Words joined by near links form one unit, so a word with five variants counts once. Primary comparison: the share of a group's units that contain a rule-related link; secondary: the same share among units that have any near variant. Fisher's exact test, one-sided. Nearness is plain edit distance (at most two edits, stems of at least three sounds), fixed before any count.
Disclosure: to check that the real tables give enough material I ran `tools/equated_plumbing.py` once. It uses an EMPTY rule set, so no pair was tested against the rule list. It shows 243 of 1,515 Pre-Greek units and 299 of 1,939 inherited units with a near variant (16% and 15%). That is enough material. It also means I have seen, before freeze, that the two groups do not differ in how OFTEN LSJ gives them a near variant; what kind of differences those variants show remains unseen. Recorded in `reports/equated-plumbing-001.md`; to be listed in the pre-registration under "seen before freeze". No further real-data counts will be made before freeze.
Also noted: the "unknown or uncertain etymology" group has only 42 units with a near variant once Pre-Greek-labelled words are removed; it is too small to carry a comparison on its own.
Decided by: Claude under Level 2 (preparatory work); the design choice remains the owner's.

## D-026 · 2026-11-29 · Reading of the equated-pairs calibration; refinement of the proposal D-023
Context: T-023, 400 synthetic lexicons per scenario at the real group sizes, run on GitHub Actions (`reports/equated-calibration-001-reading.md`).
Findings: (1) either test holds its level when the groups differ in synonyms, same-stem relatives or label coverage. (2) The per-word test rejects 99% of the time when one group merely has more near variants of any kind, because the literal rule list relates 15% of arbitrary one-sound differences (33% with all rules). (3) Both tests reject 23% to 35% of the time when the labelled group's varying words have more variants each, because the primary setting recognises only 60% of true rule variants. (4) Requiring both tests removes (2) entirely and leaves (3).
Refinement proposed: under D-023, support is claimed only if BOTH tests reject (no correction for two tests is then needed); each unit is to be judged on one near link drawn at random, to remove (3); the reverse of (2) must be run before anything is fixed.
Known cost: power about 50% for a doubling at low rates under the primary setting with both tests required; 60% to 70% with two rules at a time.
Decided by: reading by Claude; the design choice remains the owner's (pre-registration item 18).
