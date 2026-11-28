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
