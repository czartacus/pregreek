"""When do two dictionary entries count as similar in meaning?

Written by the coordinator (decision D-021). The rule is deliberately plain:

1. An entry's gloss words are the words of its English translations, lower
   case, three letters or more, reduced by a small suffix stripper (`stem`).
2. A gloss word is a CONTENT word if it occurs in at most `cap` entries. The
   cap removes "the", "kind", "small" and the like without a hand-made list.
3. An entry with no gloss words of its own takes the gloss words of the
   entries it is linked to (one step): the target of an "=" cross-reference,
   or the dictionary word that a Greek-language gloss defines it by.
4. Two entries are similar when they share a content word.

Nothing here looks at the form of a word or at the rule list.
"""
from __future__ import annotations

import re
from collections import Counter
from typing import Iterable, Mapping

_WORD = re.compile(r"[a-z]+")


def stem(word: str) -> str:
    """Crude English suffix stripper. Deterministic; not meant to be linguistically right."""
    w = word
    if w.endswith("ies") and len(w) > 4:
        w = w[:-3] + "y"
    elif w.endswith("es") and w[:-2].endswith(("s", "x", "z", "ch", "sh")):
        w = w[:-2]
    elif w.endswith("s") and not w.endswith(("ss", "us", "is")) and len(w) > 3:
        w = w[:-1]
    cut = None
    if w.endswith("ing") and len(w) - 3 >= 3:
        cut = w[:-3]
    elif w.endswith("ed") and len(w) - 2 >= 3:
        cut = w[:-2]
    if cut is not None:
        w = cut
        if len(w) > 3 and w[-1] == w[-2] and w[-1] not in "aeioulsz":
            w = w[:-1]
    if w.endswith("e") and len(w) > 3:
        w = w[:-1]
    return w


def gloss_stems(text: str) -> frozenset[str]:
    """The stemmed gloss words of one entry's English translations."""
    return frozenset(stem(w) for w in _WORD.findall(text.lower()) if len(w) >= 3)


def document_frequency(stem_sets: Iterable[frozenset[str]]) -> Counter:
    """In how many entries each gloss word occurs (own gloss words only)."""
    df: Counter = Counter()
    for s in stem_sets:
        df.update(s)
    return df


def content_words(stems: frozenset[str], df: Mapping[str, int], cap: int | None) -> frozenset[str]:
    """The gloss words that occur in at most `cap` entries (all of them if cap is None)."""
    if cap is None:
        return stems
    return frozenset(s for s in stems if df[s] <= cap)


def entry_meanings(own: Mapping[str, frozenset[str]], links: Mapping[str, Iterable[str]]) -> dict[str, frozenset[str]]:
    """Content words per entry: its own, or if it has none, those of its link targets (one step)."""
    out = {}
    for entry_id, words in own.items():
        if not words:
            borrowed: set[str] = set()
            for target in links.get(entry_id, ()):
                borrowed |= own.get(target, frozenset())
            words = frozenset(borrowed)
        out[entry_id] = words
    return out


def similar(a: frozenset[str], b: frozenset[str]) -> bool:
    return not a.isdisjoint(b)
