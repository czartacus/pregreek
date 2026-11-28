# Coordinator audit of the LSJ ingest (2026-11-28)

Source: PerseusDL/lexica at commit `1c34cdf756c63cf37db61bd366d733431dbd7aa0`. Tables: see checksums in `lexicon-001.md`.

## Pair agreement

Two agents built the ingest independently from `tasks/T-010.md`, one on the cheapest model tier and one on the mid tier. On the full lexicon the two outputs are byte-identical: 116,497 entries and 136,273 spellings.

Both builders reported the same defect in the task card (it listed the `error` column in a different position from the acceptance test). The card has been corrected. The acceptance test was right.

## Sample audit

The coordinator read a random sample of 200 spellings (seed 20261128) with their segments, part of speech and gloss.

Spelling to segments: no conversion error found in the sample. Checked in particular: diphthong against two vowels (ἀείλλω, δηϊοτής, Εὐβοΐς, ἰατρολογέω), gamma before a velar (κόγχη, ἐπιστρόγγυλος, ἑπταφεγγής), rough breathing on vowels and diphthongs (ὑπίημι, οἱοσδηποτοῦν), ξ ψ ζ, vowel length from macrons and from the circumflex (ἱεροκᾶρυξ gives ā), hyphens removed, breves dropped.

Part of speech: the rules are rough.
- 13.9% of entries are `unknown`.
- Nouns given without an article but with a genitive ending are labelled `adj` (for example ἱππημολγοί).
- Sub-entry spellings inherit the entry's class, which is sometimes wrong for them.
- Good enough to stratify a shuffle; not good enough to report as fact. Improvement is parked.

Glosses: the first translation tag is often a fragment ("of the", "as", "cause") and occasionally markup residue. 22% of entries have no English gloss at all, mostly cross-references and words explained only in Greek. A usable meaning-similarity measure will need more than the first tag. This is pre-registration item 6.

Source quirks kept as they are: 64 spellings the converter rejects (apostrophes, full stops inside the spelling, rare letters, contradictory length marks), 228 multi-word headwords, 1,018 prefixes and suffixes, 3 empty spellings, and at least one apparent typo in the digitisation (`molobr-tti/s`).

## What this table must not be used for yet

No count of rule-related word pairs has been made on it, and none may be made until the pre-registration is frozen.
