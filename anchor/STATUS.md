# Status · 2026-11-28 (after phase 0 scouting)

Done criteria: [ ] 1 lexicon  [ ] 2 rules  [ ] 3 pre-registration  [ ] 4 calibrated harness  [ ] 5 results + replication + red team  [ ] 6 write-up

Phase 0 gate: 1 of 4 roles ready (full_lexicon). See `python -m tools.gates`.

Moved forward since last check:
- Repo and CI set up. Tests run on every push to main and every pull request.
- Four scouts (cheapest tier) ran task cards T-001 to T-004. All four outputs pass the validator. Raw rows are in `scout/`.
- Coordinator rechecked the two lexicon licence statements against their pages and recorded five sources in `data/sources.csv`.

Phase 0 findings:
- full_lexicon: READY. Perseus LSJ (TEI XML, CC BY-SA 4.0 at repository level) is the first choice; the Internet Archive public-domain LSJ text is the fallback.
- substrate_set: BLOCKED. The PHILOGLOSSA dataset could not be located. Its report says version 1.0 was released but gives no repository, DOI or licence.
- rule_list: BLOCKED. Beekes 2014 and Furnée 1972 are in copyright with licensed access only. No open restatement of the full rule list was found.
- inherited_control: PENDING ONE CHECK. Scout T-003 saw a CC BY 4.0 licence for IE-CoR in three places. The coordinator has not yet rechecked it, and Greek coverage is unverified (the language table has about 160 rows but they did not render). IE-CoR covers 170 basic meanings only, so it is a small and basic-vocabulary control.

What the blocks do and do not stop:
- RQ1 (excess over a meaning-shuffled null) and RQ2 (specificity against random rule sets) run on the whole lexicon. They do not need the substrate dataset. They do need the rule list.
- RQ3 and RQ4 need substrate flags. If the dataset stays out of reach, an open proxy is Wiktionary's Pre-Greek category, which is smaller and largely follows Beekes's own labels.
- Phase 1 (lexicon build) and phase 3 (harness on synthetic data) can proceed now.

Activity that did NOT move a criterion: a coordinator search for the dataset that found nothing new; one fetch of the IE-CoR language table that returned only the header.

Decisions made without the owner: D-004 (first commit straight to main, because the repo was empty).

Assumptions made (correct me if wrong):
- The goal and done-criteria in INTENT.md stand. The owner supplied the repo after seeing them and did not object.
- No deadline. Output is a short methods paper or preprint.
- Autonomy Level 1 until the owner says otherwise.

Waiting for the owner:
1. Rule list access. Options: (a) owner supplies Beekes 2014 or confirms lawful access; (b) coordinator drafts the rule list from general scholarly knowledge and open secondary literature, and the owner checks it against the book at Gate 2; (c) both. Recommended: (b), then (a) for the check. Note the publisher reserves text and data mining rights, so agents should not ingest the book itself without the owner's say.
2. Substrate dataset. Options: (a) owner writes to the project (rootsofeurope@hum.ku.dk) asking for location, licence and citation; (b) proceed with the Wiktionary proxy for now; (c) both. Recommended: (c).
3. Permission to download LSJ from the PerseusDL/lexica repository on GitHub into the workspace (TEI XML, size not yet known; the Internet Archive alternative is a 12.1 MB archive). Options: yes / no.
4. Repo licence. Tables derived from Perseus LSJ must be CC BY-SA 4.0. Options: CC BY-SA 4.0 for data plus MIT for code / owner chooses. Recommended: the first.
5. Autonomy level and merging. Options: Level 1 ask before acting / Level 2 work the queue, merge own pull requests when CI is green, bring gates only. Recommended: Level 2.
6. Who signs off the rule encoding at Gate 2. Options: owner / a specialist the owner nominates.
7. A web fetch of Wiktionary's copyright page needed approval and was not answered. Only matters if the Wiktionary proxy or Wiktionary inherited-word categories are used.

Next most valuable step: phase 1 lexicon build, once item 3 is answered. Harness work on synthetic data (phase 3) needs no answers and can start in parallel.

Queue:
1. Coordinator: recheck the IE-CoR licence page and Greek rows, then promote or reject it (criterion 1).
2. Coordinator: write the forms-table schema, the beta-code-to-segments round-trip test and task cards for the ingest pair (criterion 1).
3. Harness builder: synthetic lexicon generator with planted and unplanted alternations (criterion 4).
4. Harness builder: meaning-shuffle null and matched random rule-set generator, tested on synthetic data only (criterion 4).
5. Coordinator: pre-registration skeleton, statistics left open until the harness is calibrated (criterion 3).
