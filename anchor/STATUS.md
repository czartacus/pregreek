# Status · 2026-11-28 (after the lexicon ingest)

Done criteria:
- [x] 1 lexicon: LSJ ingested twice independently with identical output; every converted spelling round-trips; coordinator audit done; licences recorded. Caveats below.
- [ ] 2 rules: engine built and verified against the reference; the real rule list is blocked
- [ ] 3 pre-registration: draft with 16 open items in `prereg/DRAFT.md`
- [ ] 4 calibrated harness: built; one of three tests survives the red team, two need redesign
- [ ] 5 results + replication + red team: first red-team report done (`redteam/R-001.md`)
- [ ] 6 write-up

Phase 0 gate: full_lexicon and inherited_control have an open source; substrate_set and rule_list are blocked. Note that the open inherited-word source (IE-CoR) has only 172 Ancient Greek words, so "ready" there means licensed, not sufficient.

Moved forward since last check:
- Owner's instructions recorded (D-009): no contact with anyone; download what is reachable; the coordinator handles pull requests. Pull requests 1 and 2 merged.
- LSJ downloaded from Perseus (pinned commit in `data/sources.csv`). Each file's header states CC BY-SA 4.0.
- Coordinator wrote the ingest specification, a hand-written fixture and acceptance tests (T-010). Two agents built the ingest independently, one on the cheapest tier and one on the mid tier. On the full lexicon the two outputs are byte-identical: 116,497 entries, 136,273 spellings.
- 99.04% of spellings convert to sound segments. All 134,960 of them round-trip. The rest are kept with a status: 1,018 affixes, 228 multi-word headwords, 64 unsupported, 3 empty.
- Coordinator audited 200 random rows: no spelling-conversion error found. See `reports/lexicon-001-audit.md`.
- Converter fix from the red team: a circumflex on α ι υ now gives a long vowel (D-011).
- IE-CoR downloaded and its licence checked locally.

Caveats on criterion 1:
- Part of speech is rule-based and rough: 13.9% unknown, and some nouns are labelled adjectives.
- 22% of entries have no English gloss, and the first translation tag is often a fragment. A meaning-similarity measure is not designed yet.
- Derived tables are not in the repository; they are rebuilt from the pinned source and checked by checksum (D-010).
- No count of rule-related word pairs has been made on real data, and none will be before the pre-registration is frozen.

Activity that did NOT move a criterion: a third search for the PHILOGLOSSA dataset; two attempts to fetch Wiktionary's licence page that needed an approval and timed out.

Decisions made without the owner: D-010 (ingest keeps everything; tables not committed), D-011 (circumflex means long).

Assumptions made (correct me if wrong):
- Autonomy Level 2: work the queue, merge own pull requests when CI is green, bring gates and blocked items only.
- No deadline. Output is a short methods paper or preprint.

Cannot reach from the workspace (only GitHub is reachable):
- kaikki.org, archive.org, zenodo.org, wiktionary.org, dumps.wikimedia.org.

Received from the owner (2026-11-28): the Wiktionary Ancient Greek extract, as an attachment. First profile in `reports/wiktionary-001.md`: about 2,200 LSJ words with an Indo-European etymology, about 1,500 labelled Pre-Greek, about 350 borrowed from a named language. Not yet properly ingested.

Received from the owner (2026-11-28): a PDF found on Beekes's own website (sha256 `b8048259bd2d05759b579b0547e98f428d35754ede3e71fd9e4f0b321b471ee4`, 44 pages, created February 2007). It is R.S.P. Beekes, "Pre-Greek: The Pre-Greek loans in Greek", third version, January 2007: the author's own online essay that later became the 2014 book. It states the whole rule list with example word pairs and page references to Furnée: characteristic sound groups (pp. 9-13), prothetic vowel and s-mobile (pp. 13-14), consonant variations 5.1 to 5.14 (pp. 14-20), vowel variations 6.1 to 6.5 (pp. 21-23), reduplication and about 130 suffixes (pp. 24-42). This unblocks criterion 2. Kept outside the repository. Not yet in `data/sources.csv` because the web address it came from is not recorded.
- The Greek has no text layer in the PDF, so rules and examples must be transcribed from the page images. Plan: two agents transcribe independently and the outputs are compared.
- Several rule types do not fit the current rule format (cluster alternations such as π/πτ and κτ/ξ, simple against geminate, metathesis, aspiration shift). The format must be extended first (D-006 foresaw this).
- The hypothesis under test becomes "the rule list as stated in Beekes 2007". Differences from the 2014 book are unknown.

Waiting for the owner:
0. The web address where the Beekes PDF was found, for the source record.
1. An in-app approval for one web fetch: Wiktionary's copyright page (en.wiktionary.org/wiki/Wiktionary:Copyrights). The request has timed out three times, so the prompt may not be reaching the owner. Only needed to record the licence with evidence.
2. Rule list access. Options: (a) owner supplies Beekes 2014 or confirms lawful access; (b) coordinator drafts the list from general scholarly knowledge and open literature, owner checks it against the book at Gate 2; (c) both. Recommended: (b), then (a) for the check.
3. Repository licence. Options: CC BY-SA 4.0 for data plus MIT for code / owner chooses. Recommended: the first. Not urgent while derived tables stay out.

Settled by the owner (2026-11-28): the coordinator signs off the rule encoding at Gate 2, under the conditions in D-012. The owner is looking for the source. Wanted: the Phonology chapter and the suffix section of the Morphology chapter of Beekes, Pre-Greek (Brill, 2014), or the Pre-Greek section of the introduction to his Etymological Dictionary of Greek (2010). Open stand-in found for a first, unverified draft: a 2019 Leiden BA thesis (van der Poel) with summary tables of nine alternation types and eight suffixes, and the phonology section of Wikipedia's "Pre-Greek substrate" article.

Next most valuable step: redesign the contrast test (queue item 1). It is the only instrument that can support the hypothesis.

Queue:
1. Coordinator: design a word-level contrast test whose null resamples words; write its acceptance tests, including the red team's equal-rate scenario (criterion 4).
2. Harness builder: distinct comparison rule sets in the specificity test, with exhaustive enumeration when the space is small (criterion 4).
3. Harness builder: add the red team's scenarios to the generator and the calibration report (criterion 4).
4. Coordinator: design the meaning-similarity measure for LSJ glosses, fixed without looking at rule-related pairs (criterion 3, item 6).
5. Coordinator: propose scope rules for spellings: variants, sub-entries, lexicographers' glosses, names (criterion 3, item 8).
6. Ingest pair: Wiktionary extract built twice (etymology class, source language, part of speech per lemma), then joined to LSJ (criterion 1, and the group labels for RQ3).
7. Coordinator: decide the word groups for the contrast. Candidate: three groups (Indo-European etymology, borrowed from a named language, labelled Pre-Greek), with the Pre-Greek label treated as circular (pre-registration item 9).
8. Red team: second round on the redesigned tests, and a first round on the ingests (criteria 4, 5).
