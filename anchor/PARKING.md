# Parking (out of scope for now)

- [2026-11-28] Hittite run-off: encode Melchert's and Kloekhorst's rival historical phonologies and run both against the same lexicon. Serves the inheritance half of the method. Cost guess: similar to this project. Proposed as the paired second project.
- [2026-11-28] Anatolian-donor matching for the Greek residue (Hittite, Luwian sources with adaptation rules). Needs a PIE-to-Anatolian cascade. Natural step after RQ4.
- [2026-11-28] a-prefix stratum across Germanic, Celtic, Italic: same test, branch by branch, then shared-donor question. Thin samples; low power expected.
- [2026-11-28] Armenian prehistoric loans as a further branch for the same test.
- [2026-11-28] Full executable PIE-to-Greek cascade over the whole lexicon (computed residue instead of flagged residue).
- [2026-11-28] Full description-length scorer (hypothesis ships as a decompressor).
- [2026-11-28] Loan-chronology lattice across contacting families.
- [2026-11-28] Dictionary-ingest pipeline for non-corpus languages.
- [2026-11-28] Contacting the PHILOGLOSSA author about collaboration or dataset access. Owner's call. Owner decided the same day: not now, far too early. Revisit only when there is a result worth showing.
- [2026-11-28] A CI job that clones the Perseus lexicon at the pinned commit, reruns both ingests and checks the recorded checksums. Cost guess: half a day; the clone is about 480 MB per run.
- [2026-11-28] Better part-of-speech rules for LSJ entries (genitive-ending `itype` without an article marks a noun, not an adjective; adverbs in -ws, -ei, -ti). Serves the shuffle strata. Any change must go through both ingest implementations.
- [2026-11-28] A meaning-similarity measure for LSJ glosses. First `<tr>` is often a fragment ("of the", "as"). Needed before any real-data test; pre-registration item 6.
- [2026-11-28] Treat an initial rough breathing as transparent for "word-initial" rules — would let the initial-vowel alternations apply to aspirated words (R-002 F5: 3 of 7 such source pairs are unexplained). Changes the rule format's definition; the source states nothing about aspiration. Cost guess: half a day with re-checks. Raised by the red team.
- [2026-11-28] An extended rule for the Attic-Ionic vowel in section 6.1 item 1i (the formula is printed with the older vowel, the examples with the later one; 3 pairs unexplained). Cost guess: one hour. Raised by the red team and the second encoder.
- [2026-11-28] Spell out the tentative "short vowel plus two consonants" schema of section 6.2 (about 1,100 rules). Removed in D-018 as unconstrained; could be run as a separate sensitivity setting. Cost guess: small to encode, large in chance pairs.
- [2026-11-28] Faster exact check in the pair search (the time goes on the pure-Python distance, not on candidate generation). Needed only if trimming or lexicons above about 20,000 words per group come back into scope. Raised by the T-014 builder.
