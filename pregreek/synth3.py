"""Synthetic lexicons with dictionary "A = B" links (task T-023).

Everything here is invented test material. Base words are made as in
pregreek.synth2 (stem from the Greek sound profile plus an ending). Labelled base
words (flagged, control) may then get linked partners of four kinds, whose
true kind is recorded: a rule variant, a one-edit "other" form, an unrelated
"synonym", or a "relative" (same stem, other ending). All randomness comes from
one random.Random(config.seed).
"""
from __future__ import annotations

import random
from dataclasses import dataclass

from pregreek.model import Entry, Segments
from pregreek.rewrite import RewriteSet, _oriented, distance, strip_ending
from pregreek.stem import GREEK_ENDINGS
from pregreek.synth2 import (MAX_TRIES, MAX_WALK, _apply, _overlap, _Places, _Table,
                             load_profile)

KINDS = ("rule", "other", "synonym", "relative")
MIN_STEM = 3
MAX_STEM = 8


@dataclass(frozen=True)
class Synth3Config:
    seed: int
    n_flagged: int = 300
    n_control: int = 400
    n_unlabelled: int = 800
    rule: tuple[float, float] = (0.0, 0.0)        # (flagged, control)
    other: tuple[float, float] = (0.0, 0.0)
    synonym: tuple[float, float] = (0.0, 0.0)
    relative: tuple[float, float] = (0.0, 0.0)
    more: tuple[float, float] = (0.0, 0.0)
    partner_labelled: tuple[float, float] = (0.1, 0.1)
    two_step_share: float = 0.25
    extended_share: float = 0.2
    ending_change: float = 0.5
    n_clusters: int = 100
    cluster_size: int = 4


@dataclass(frozen=True)
class Synth3Lexicon:
    entries: tuple[Entry, ...]
    stems: tuple[Segments, ...]
    links: tuple[tuple[int, int], ...]     # (base index, partner index)
    truth: tuple[str, ...]                 # per link: "rule", "other", "synonym" or "relative"
    config: Synth3Config


def generate3(config: Synth3Config, rules: RewriteSet, profile=None) -> Synth3Lexicon:
    profile = profile if profile is not None else load_profile()
    rng = random.Random(config.seed)
    bigrams = {state: _Table(nxt) for state, nxt in profile["bigrams"].items()}
    endings = _Table(profile["endings"])
    ending_of_key = {k: tuple(k.split()) for k in profile["endings"]}
    segment_pool = sorted(set(profile["bigrams"]) - {"^", "$"})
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
        base_ending.append(ending)
        return n

    def fresh_word() -> tuple[Segments, Segments]:
        """A new stem and an ending, made like a base word (same walk as synth2.generate2)."""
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
            if not MIN_STEM <= len(stem) <= MAX_STEM or stem in stem_set:
                continue
            for _ in range(20):
                cand = draw_ending()
                if stem + cand not in word_set:
                    return stem, cand

    n_labelled = config.n_flagged + config.n_control
    for n in range(n_labelled + config.n_unlabelled):
        if n < config.n_flagged:
            flags = frozenset({"flagged"})
        elif n < n_labelled:
            flags = frozenset({"control"})
        else:
            flags = frozenset()
        stem, ending = fresh_word()
        add(stem, ending, rng.randrange(n_concepts), flags)
    n_base = len(entries)

    def pick_places(stem: Segments, n_rewrites: int):
        chosen: list = []
        for _ in range(n_rewrites):
            lit, ext = places.of(stem)
            use_ext = rng.random() < config.extended_share
            pools = (ext, lit) if use_ext else (lit, ext)
            other_possible = config.extended_share > 0 if not use_ext else config.extended_share < 1
            options = [pl for pl in pools[0] if all(not _overlap(pl, c) for c in chosen)]
            if not options and other_possible:
                options = [pl for pl in pools[1] if all(not _overlap(pl, c) for c in chosen)]
            if not options:
                return None
            chosen.append(options[rng.randrange(len(options))])
        return chosen

    def pick_ending(b: int) -> Segments | None:
        if rng.random() < config.ending_change:
            for _ in range(50):
                cand = draw_ending()
                if cand != base_ending[b]:
                    return cand
            return None
        return base_ending[b]

    def label(base: Entry, g: int) -> frozenset:
        return base.flags if rng.random() < config.partner_labelled[g] else frozenset()

    def near_meaning(base: Entry) -> int:
        return base.meaning // cs * cs + rng.randrange(cs)

    def make_rule(b: int, g: int) -> int | None:
        base = entries[b]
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
            ending = pick_ending(b)
            if ending is None or new_stem + ending in word_set:
                continue
            return add(new_stem, ending, near_meaning(base), label(base, g))
        return None

    def make_other(b: int, g: int) -> int | None:
        base = entries[b]
        stem = stems[b]
        for _ in range(MAX_TRIES):
            ops = ["replace", "insert"] + (["delete"] if len(stem) - 1 >= 3 else [])
            op = ops[rng.randrange(len(ops))]
            if op == "insert":
                p = rng.randrange(len(stem) + 1)
                new_stem = stem[:p] + (segment_pool[rng.randrange(len(segment_pool))],) + stem[p:]
            elif op == "replace":
                p = rng.randrange(len(stem))
                new_stem = stem[:p] + (segment_pool[rng.randrange(len(segment_pool))],) + stem[p + 1:]
            else:
                p = rng.randrange(len(stem))
                new_stem = stem[:p] + stem[p + 1:]
            if new_stem == stem or new_stem in stem_set:
                continue
            ending = pick_ending(b)
            if ending is None or new_stem + ending in word_set:
                continue
            return add(new_stem, ending, near_meaning(base), label(base, g))
        return None

    def make_synonym(b: int, g: int) -> int | None:
        base = entries[b]
        stem, ending = fresh_word()
        return add(stem, ending, near_meaning(base), label(base, g))

    def make_relative(b: int, g: int) -> int | None:
        base = entries[b]
        for _ in range(MAX_TRIES):
            ending = draw_ending()
            if ending == base_ending[b] or stems[b] + ending in word_set:
                continue
            return add(stems[b], ending, near_meaning(base), label(base, g))
        return None

    links: list[tuple[int, int]] = []
    truth: list[str] = []
    makers = {"rule": make_rule, "other": make_other, "synonym": make_synonym, "relative": make_relative}
    for b in range(n_labelled):
        g = 0 if b < config.n_flagged else 1
        for kind in KINDS:
            if rng.random() >= getattr(config, kind)[g]:
                continue
            while True:
                j = makers[kind](b, g)
                if j is None:
                    break
                links.append((b, j))
                truth.append(kind)
                if kind != "rule" or rng.random() >= config.more[g]:
                    break
    return Synth3Lexicon(tuple(entries), tuple(stems), tuple(links), tuple(truth), config)
