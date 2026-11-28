# Intent (DRAFT: goal and done-criteria await owner confirmation)

Goal (one sentence): Establish, with a pre-registered and reproducible test, whether the phonological markers used to identify "Pre-Greek" loanwords occur in Ancient Greek vocabulary beyond chance and beyond their rate in inherited words, and whether the marked words behave as one source or several.

Who it's for: the owner (interests: Indo-European, contact and inheritance, Europe and Anatolia); secondarily specialists in Greek substrate studies.

Done looks like:
1. Lexicon table built from open or owner-supplied sources, validated (round-trip, double-key agreement, coordinator audit), licences recorded.
2. Rule set R (alternations + markers) encoded as code; each rule cites its source page and reproduces the source's own example pairs; owner sign-off recorded.
3. Pre-registration frozen and hashed before any real-data test statistic is computed.
4. Null harness calibrated on synthetic lexicons: false-positive rate and power curves reported.
5. Real-data results with intervals, overall and per rule; one-vs-several comparison; blind replication agrees within tolerance; red-team report attached.
6. Short write-up with every claim traced in anchor/CLAIMS.md.

Out of scope (explicit): identifying the substrate language; Anatolian-donor matching; other IE branches; the Hittite run-off; a full PIE-to-Greek cascade beyond what the inherited control needs; the full description-length scorer.

Constraints: open or owner-supplied data only; agents run in sessions, so all state lives in the repo; no deadline (ASSUMED).

Owner who can change this file: the user.

## Autonomy
Level: 2 (the coordinator's reading of the owner's messages of 2026-11-28: "do what we can", "you can handle pull requests"; correct me if wrong)
May do without asking (extra): open and merge the project's own pull requests when CI is green (owner, 2026-11-28); download openly licensed data that the workspace can reach (owner, 2026-11-28).
Must always ask first (extra): any change to the pre-registration after freeze; any data source without a clear open licence; publishing or sharing results.
Never, until the owner says otherwise: contacting dataset authors or any other third party (owner, 2026-11-28: far too early).
Defaults for small choices: Python 3, CLDF-style CSV tables, pytest, one task card per agent task, IPA segments space-separated.

## Research
Research questions:
- RQ1 Excess: do marker-variant pairs (form related by R, meaning similar) exceed a meaning-shuffled null?
- RQ2 Specificity: does R find more than matched random rule sets of equal permissiveness?
- RQ3 Contrast: is the rate higher in alleged-substrate words than in securely inherited words, computed on the whole lexicon?
- RQ4 Coherence: do markers co-occur as one cluster, or split by period, dialect, semantic field or marker type?

Hypotheses:
- H-single: markers exceed chance, are specific, and form one cluster.
- H-many: markers exceed chance but split into several clusters.
- H-artefact: no excess beyond what permissive matching produces.

Method and why: permutation nulls that rerun the whole pipeline; synthetic calibration; blind replication. Chosen because the dispute is about whether the method over-generates, which only a null can measure.

Target venue / audience: short methods paper or preprint (ASSUMED).

Ethics or data restrictions: Beekes's dictionary and monograph are in copyright. Encode the rules, never copy the text. Owner to confirm lawful access.
