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
