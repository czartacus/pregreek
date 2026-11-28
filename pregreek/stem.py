"""Citation-form endings of Ancient Greek headwords, for comparing words by stem.

Written by the coordinator (decision D-015). A dictionary headword is a
citation form: nominative singular for nouns and adjectives, first person
singular present for verbs. The list below holds the inflectional endings of
those citation forms and nothing else. Suffixes that build new words (such as
the ones that make abstract nouns, agent nouns or adjectives of relation) are
deliberately NOT stripped: removing them would need a judgement about each
word.

Known limits: the nominative of many third-declension nouns hides part of the
stem, and a listed ending can be part of a stem by accident. Both affect a
minority of words and are measured in reports/permissiveness-001.md.
"""
from __future__ import annotations

_NOMINAL = ["o s", "o n", "ē", "a", "ā", "ē s", "a s", "ā s", "i s", "u s", "i", "u",
            "ō n", "ō r", "ē r", "eu s", "ou s", "ei s", "ō s", "oi", "ai"]
_VERBAL = ["ō", "e ō", "a ō", "o ō", "m i", "m ai", "o m ai", "e o m ai", "a o m ai", "o o m ai"]

GREEK_ENDINGS: tuple[tuple[str, ...], ...] = tuple(tuple(e.split()) for e in _NOMINAL + _VERBAL)
