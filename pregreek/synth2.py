"""Greek-like synthetic lexicons with planted variants and ordinary word families (task T-015).

Everything here is invented test material. Every word is a stem followed by an
ending. Base words are drawn from the bigram profile of Greek (data/greek_profile.json);
meanings are independent of form. Only three things tie form to meaning: planted
variants (the base's stem rewritten with the rules, one or two steps), and
relatives (the same stem with another ending). Each takes a concept from its
base's cluster. All randomness comes from one random.Random(config.seed).
"""
from __future__ import annotations

import json
import random
from dataclasses import dataclass
from itertools import accumulate
from pathlib import Path

from pregreek.model import Entry, Segments
from pregreek.rewrite import (Rewrite, RewriteSet, _oriented, _side_ok, distance,
                              strip_ending)
from pregreek.stem import GREEK_ENDINGS

PROFILE_PATH = Path(__file__).resolve().parent.parent / "data" / "greek_profile.json"
MAX_WALK = 24
MAX_TRIES = 200


@dataclass(frozen=True)
class Synth2Config:
    seed: int
    n_flagged: int = 500
    n_unflagged: int = 2000
    n_clusters: int = 100
    cluster_size: int = 4
    variant_flagged: float = 0.0    # chance that a flagged base word gets one variant
    variant_unflagged: float = 0.0
    family_flagged: float = 0.0     # chance that a flagged base word gets one relative
    family_unflagged: float = 0.0
    two_step_share: float = 0.0     # share of variants made with two rewrites, not one
    extended_share: float = 0.0     # share of rewrites taken from rules named "x:..."
    ending_change: float = 0.0      # chance that a variant also gets a different ending
    min_stem: int = 3
    max_stem: int = 8


@dataclass(frozen=True)
class Synth2Lexicon:
    entries: tuple[Entry, ...]
    stems: tuple[Segments, ...]                       # the true stem of each entry
    variant_pairs: tuple[tuple[int, int, int], ...]   # (base index, variant index, rewrites used)
    family_pairs: tuple[tuple[int, int], ...]         # (base index, relative index)
    config: Synth2Config

    def sim(self, m1: int, m2: int) -> bool:
        cs = self.config.cluster_size
        return m1 // cs == m2 // cs


def load_profile(path=None) -> dict:
    p = Path(path) if path is not None else PROFILE_PATH
    return json.loads(p.read_text(encoding="utf-8"))


class _Table:
    """Weighted choice over sorted keys, so the result depends only on the rng."""

    def __init__(self, counts: dict[str, int]):
        self.keys = sorted(counts)
        self.cum = list(accumulate(counts[k] for k in self.keys))

    def draw(self, rng: random.Random) -> str:
        return rng.choices(self.keys, cum_weights=self.cum)[0]


class _Places:
    """Usable (rule, direction, place) triples of a stem, cached per stem."""

    def __init__(self, rules: RewriteSet):
        self.rules = rules
        self.single = [RewriteSet("one", (r,)) for r in rules.rules]
        self.index = [_oriented(s) for s in self.single]
        self.cache: dict[Segments, tuple[list, list]] = {}

    def of(self, stem: Segments) -> tuple[list, list]:
        """(literal places, extended places); a place is (start, end, replacement)."""
        if stem in self.cache:
            return self.cache[stem]
        lit: list = []
        ext: list = []
        n = len(stem)
        for ri, rule in enumerate(self.rules.rules):
            out = ext if rule.name.startswith("x:") else lit
            for x, y in ((rule.left, rule.right), (rule.right, rule.left)):
                places = range(n + 1) if not x else [p for p in range(n - len(x) + 1) if stem[p:p + len(x)] == x]
                for p in places:
                    e = p + len(x)
                    if x and not _side_ok(rule, stem, p, e):
                        continue
                    new = stem[:p] + y + stem[e:]
                    if y and not _side_ok(rule, new, p, p + len(y)):
                        continue
                    if distance(stem, new, self.single[ri], self.index[ri]) == 1:
                        out.append((p, e, y))
        self.cache[stem] = (lit, ext)
        return lit, ext


def _apply(stem: Segments, chosen: list[tuple[int, int, Segments]]) -> Segments:
    out: list[str] = []
    pos = 0
    for p, e, y in sorted(chosen, key=lambda t: (t[0], t[1])):
        out.extend(stem[pos:p])
        out.extend(y)
        pos = e
    out.extend(stem[pos:])
    return tuple(out)


def _overlap(a, b) -> bool:
    if a[0] == b[0] and (a[0] == a[1] or b[0] == b[1]):
        return True
    return a[0] < b[1] and b[0] < a[1]


def generate2(config: Synth2Config, rules: RewriteSet, profile=None) -> Synth2Lexicon:
    profile = profile if profile is not None else load_profile()
    rng = random.Random(config.seed)
    bigrams = {state: _Table(nxt) for state, nxt in profile["bigrams"].items()}
    endings = _Table(profile["endings"])
    ending_of_key = {k: tuple(k.split()) for k in profile["endings"]}
    full_index = _oriented(rules)
    places = _Places(rules)
    n_concepts = config.n_clusters * config.cluster_size
    cs = config.cluster_size

    entries: list[Entry] = []
    stems: list[Segments] = []
    stem_set: set[Segments] = set()
    word_set: set[Segments] = set()
    base_ending: list[Segments] = []

    def draw_ending() -> Segments:
        return ending_of_key[endings.draw(rng)]

    def add(stem: Segments, ending: Segments, meaning: int, flags: frozenset) -> int:
        word = stem + ending
        n = len(entries)
        entries.append(Entry(f"w{n}", word, meaning, f"L{len(word) // 2}", flags))
        stems.append(stem)
        stem_set.add(stem)
        word_set.add(word)
        return n

    # base words
    for n in range(config.n_flagged + config.n_unflagged):
        flags = frozenset({"flagged"}) if n < config.n_flagged else frozenset()
        while True:
            walk: list[str] = []
            state = "^"
            while len(walk) < MAX_WALK:
                nxt = bigrams[state].draw(rng)
                if nxt == "$":
                    break
                walk.append(nxt)
                state = nxt
            else:
                continue
            stem = strip_ending(tuple(walk), GREEK_ENDINGS)
            if not config.min_stem <= len(stem) <= config.max_stem or stem in stem_set:
                continue
            ending = None
            for _ in range(20):
                cand = draw_ending()
                if stem + cand not in word_set:
                    ending = cand
                    break
            if ending is None:
                continue
            break
        add(stem, ending, rng.randrange(n_concepts), flags)
        base_ending.append(ending)
    n_base = len(entries)

    def pick_places(stem: Segments, n_rewrites: int):
        chosen: list = []
        for _ in range(n_rewrites):
            lit, ext = places.of(stem)
            use_ext = rng.random() < config.extended_share
            pools = (ext, lit) if use_ext else (lit, ext)
            # the other pool is a fallback only when it could have been chosen at all
            other_possible = config.extended_share > 0 if not use_ext else config.extended_share < 1
            options = [pl for pl in pools[0] if all(not _overlap(pl, c) for c in chosen)]
            if not options and other_possible:
                options = [pl for pl in pools[1] if all(not _overlap(pl, c) for c in chosen)]
            if not options:
                return None
            chosen.append(options[rng.randrange(len(options))])
        return chosen

    variant_pairs: list[tuple[int, int, int]] = []
    family_pairs: list[tuple[int, int]] = []
    for b in range(n_base):
        base = entries[b]
        flagged = "flagged" in base.flags
        p_var = config.variant_flagged if flagged else config.variant_unflagged
        p_fam = config.family_flagged if flagged else config.family_unflagged
        if rng.random() < p_var:
            for _ in range(MAX_TRIES):
                n_rw = 2 if rng.random() < config.two_step_share else 1
                chosen = pick_places(stems[b], n_rw)
                if chosen is None:
                    continue
                new_stem = _apply(stems[b], chosen)
                if len(new_stem) < 2 or new_stem in stem_set:
                    continue
                d = distance(stems[b], new_stem, rules, full_index)
                if d is None or not 1 <= d <= n_rw:
                    continue
                ending = base_ending[b]
                if rng.random() < config.ending_change:
                    for _ in range(50):
                        cand = draw_ending()
                        if cand != base_ending[b]:
                            ending = cand
                            break
                    else:
                        continue
                if new_stem + ending in word_set:
                    continue
                meaning = base.meaning // cs * cs + rng.randrange(cs)
                j = add(new_stem, ending, meaning, base.flags | {"variant"})
                base_ending.append(ending)
                variant_pairs.append((b, j, n_rw))
                break
        if rng.random() < p_fam:
            for _ in range(MAX_TRIES):
                ending = draw_ending()
                if ending == base_ending[b] or stems[b] + ending in word_set:
                    continue
                meaning = base.meaning // cs * cs + rng.randrange(cs)
                j = add(stems[b], ending, meaning, base.flags | {"relative"})
                base_ending.append(ending)
                family_pairs.append((b, j))
                break

    return Synth2Lexicon(tuple(entries), tuple(stems), tuple(variant_pairs), tuple(family_pairs), config)
