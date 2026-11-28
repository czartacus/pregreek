# Wiktionary extract: first profile (2026-11-28)

Source: the Ancient Greek extract from kaikki.org, supplied by the owner as `ancient_greek.zip` (sha256 `a316e42486022d7935fad306dd05dde41df7537251e37d4465017b05acfb752e`), containing one JSONL file of 409,139,720 bytes. Per the kaikki page it was extracted on 2026-10-30 from the English Wiktionary dump of 2026-10-01.

This is a coordinator's rough profile to decide whether the file is worth a proper ingest. It has NOT been built twice or audited. Numbers will shift when it is.

## Shape

- 69,171 records, all Ancient Greek. One record per word, part of speech and etymology.
- 47,646 records are inflected or alternative forms only. 21,525 are lemma records (20,837 distinct words).
- 19,281 records have an etymology text; 17,804 have structured etymology templates.
- Part of speech is given for every record (23,013 noun, 20,872 verb, 15,601 adjective, 6,368 name, and smaller classes).

## Etymology labels

Source language named in inherited, derived or borrowed templates (top of the list):

| Template and source | Records |
|---|---|
| derived from Proto-Indo-European | 2,018 |
| derived from Pre-Greek | 1,459 |
| inherited from Proto-Indo-European | 1,032 |
| inherited from Proto-Hellenic | 892 |
| borrowed from Latin | 463 |
| borrowed from Old Persian | 205 |
| borrowed from Pre-Greek | 150 |
| derived from an unspecified substrate | 128 |
| borrowed from Biblical Hebrew | 102 |

A newer combined template (`ety`) appears alongside these and may duplicate them. The proper ingest must not count a word twice.

## Rough classes and match to LSJ

Each lemma record was put in the first class that applied, then matched to LSJ by canonical spelling (ignoring vowel-length marks).

| Class (rough) | Lemma records | Found in LSJ | Share found |
|---|---|---|---|
| formed inside Greek (compound, affix) | 10,006 | 8,811 | 88.2% |
| no etymology given | 2,852 | 862 | 30.8% |
| Proto-Indo-European or Proto-Hellenic | 2,284 | 2,211 | 97.0% |
| etymology text without a usable template | 2,135 | 1,711 | 81.8% |
| Pre-Greek | 1,596 | 1,545 | 96.8% |
| borrowed from a named language | 1,304 | 353 | 27.2% |
| derived from another named source | 444 | 262 | 59.1% |
| unknown or uncertain | 392 | 372 | 94.9% |
| other substrate | 86 | 81 | 94.2% |

121 lemma spellings could not be converted. 16,208 of 20,978 converted lemma records match an LSJ spelling.

## What this is good for, and what it is not

- It gives roughly 2,200 LSJ words with an accepted Indo-European etymology and roughly 1,500 labelled Pre-Greek. That is enough to form word groups for a contrast test.
- It gives an independent part of speech for about 16,000 LSJ words, which can check and repair the rule-based one.
- The Pre-Greek label is not independent of the hypothesis. Wiktionary editors largely follow Beekes, who assigns the label partly because a word shows variants. Used as the group label, it would make the contrast circular (red-team finding F6).
- The "borrowed from a named language" class is a useful second control: words known to be loans from Latin, Persian, Semitic and Egyptian. If they show as much variation as the Pre-Greek class, variation marks loanwords in general, not one substrate. Only 353 of them match LSJ in this rough pass.
- Licence: Wiktionary text is published under a Creative Commons share-alike licence, but the coordinator has not been able to fetch the page that states it (the request needs an approval that timed out three times), so `data/sources.csv` still lists the licence as not evidenced. The file is not committed.
