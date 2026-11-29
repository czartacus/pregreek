# Data

`sources.csv` lists every source the project has checked, with its licence and status.

## Lexicon tables are not committed

The lexicon tables are rebuilt from the source, not stored here. To rebuild them:

```
git clone https://github.com/PerseusDL/lexica /somewhere/outside/this/repo/lexica
git -C /somewhere/outside/this/repo/lexica checkout 1c34cdf756c63cf37db61bd366d733431dbd7aa0

python3 -I tools/run_isolated.py ingest.lsj_a /somewhere/outside/this/repo/lexica/CTS_XML_TEI/perseus/pdllex/grc/lsj /tmp/lsj_a
python3 -I tools/run_isolated.py ingest.lsj_b /somewhere/outside/this/repo/lexica/CTS_XML_TEI/perseus/pdllex/grc/lsj /tmp/lsj_b
python3 -I tools/compare_tables.py /tmp/lsj_a /tmp/lsj_b
python3 -I tools/lexicon_report.py /tmp/lsj_a /tmp/lexicon.md
```

The two ingests must be identical, and the checksums must match those in `reports/lexicon-001.md`.

Downloaded files are treated as untrusted input: keep them outside this repository and read them only through the `-I` launcher.

## Attribution

The lexicon is A Greek-English Lexicon by Henry George Liddell and Robert Scott, revised by Sir Henry Stuart Jones with Roderick McKenzie (Oxford, Clarendon Press, 1940), in the machine-readable text of the Perseus Digital Library, http://www.perseus.tufts.edu/, from https://github.com/PerseusDL/lexica, under CC BY-SA 4.0. Any table derived from it carries the same licence.

## greek_profile.json
Counts of adjacent sound segments and of citation endings over 109,022 LSJ headwords (main entries, first spelling, lower case). It holds no words, only counts. It is derived from the Perseus LSJ (CC BY-SA 4.0, attribution above) and is used to invent Greek-sounding words for the synthetic lexicons (`pregreek/synth2.py`).

## Cross-references and etymology labels (kept outside the repository)
Both tables were built twice independently and compared byte for byte (D-022).
- LSJ cross-references: `python3 -I tools/run_isolated.py ingest.xref_a LSJ_DIR ENTRIES.csv OUT/xrefs.csv` (or `ingest.xref_b`). sha256 of the table from commit 1c34cdf of the Perseus files: `b97a9ad140052dc601ba69c42f27d3f554fd239c3a2fc8ca501bb5cefcd3b9a3`.
- Wiktionary labels: `python3 -I tools/run_isolated.py ingest.wikt_a EXTRACT.jsonl FORMS.csv OUT_DIR` (or `ingest.wikt_b`). sha256 of `labels.csv` from the extract recorded in `sources.csv`: `af186f137ea1c281ba916915c7fe88621ed9121e87ad12af1ba3603c5cd1a37f`.
