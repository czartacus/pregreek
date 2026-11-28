# Plan: Pre-Greek coherence test

Principle: no agent's judgement is the authority. Every task ships with a machine-checkable acceptance test. Anything that needs judgement goes to the coordinator; anything touching INTENT, methods after freeze, licences or outside contact goes to the owner.

## Roles
| Role | Tier | Does | Never does |
|---|---|---|---|
| Coordinator | top | spec, pre-registration, task cards, gates, adjudication, final analysis | bulk extraction |
| Scout | cheapest | find sources, record licence, hosting, format | decide a licence is acceptable |
| Ingest pair (A, B) | cheapest | build the same table independently | see each other's output |
| Adjudicator | mid | resolve A/B diffs against the source | change the schema |
| Rule encoder | mid | turn each published rule into code plus tests | invent rules not in the source |
| Harness builder | mid | shuffles, random rule sets, synthetic lexicons | touch real-data statistics |
| Red team | mid, separate context | find leaks, circularity, ways to get a "result" from null data | fix what it finds |
| Blind replicator | mid, separate context | reimplement the analysis from the frozen spec alone | read the main implementation |
| Claims verifier | mid, separate context | check every write-up claim against outputs | edit the write-up |

## Phases and gates
0. Access and rights
   - Locate the PHILOGLOSSA v1.0 dataset, its licence and format. Locate an open full Greek lexicon (LSJ via Perseus), an open inherited-word control (IE-CoR), and the published rule list.
   - Test: sources table complete, every row has licence and retrieval proof.
   - GATE (owner): anything not clearly open.
1. Lexicon build
   - Tables: doculects (dialect, period, source), forms (as printed, segments, gloss, attestation, flags), links from substrate dataset to lexicon headwords.
   - Tests: spelling-to-segments round-trips; A/B agreement above threshold; coordinator audits 200 random rows.
2. Rule encoding
   - R = alternation relation plus markers (suffixes, clusters, prothetic vowel).
   - Tests: each rule reproduces the source's own example pairs; each rule cites a page; no rule without a citation.
   - GATE (owner or nominated specialist): is the encoding a fair reading?
3. Harness and pre-registration
   - Nulls: meaning shuffle within part-of-speech and length strata; matched random rule sets; inherited-word control.
   - Synthetic lexicons: planted substrate at several strengths; planted nothing.
   - Tests: false-positive rate at nominal level on planted-nothing; power curve on planted signal.
   - Then freeze: statistics, thresholds, exclusions, semantic-similarity measure. Commit the hash.
4. Unblinded run
   - Compute once. Blind replication in parallel. Red team attacks.
   - Tests: replication within tolerance; red-team findings each closed or reported.
5. One source or several
   - Marker co-occurrence and latent-class comparison, stratified by period, dialect, semantic field. Same nulls. Specified in the pre-registration.
6. Write-up
   - Every claim in CLAIMS.md; verifier pass.

## Safeguards
- Selection circularity: alleged-substrate words were partly chosen because they show variants. Primary statistics run on the whole lexicon; substrate flags are used only to stratify.
- Searcher in the null: every shuffle reruns the full pipeline, including pair-finding.
- No peeking: real-data statistics are not computed before the freeze. Harness development uses synthetic data only.
- Source discipline: dialect forms and lexicographers' glosses (Hesychius) stay tagged, and results are reported with and without them.

## Task card template
```
ID:
Phase / criterion served:
Role and tier:
Inputs (paths):
Output (path, schema):
Acceptance test (command that must pass):
Out of bounds:
If blocked: write the question and 2-3 options to STATUS "Waiting for the owner", then stop this card.
```
