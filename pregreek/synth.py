"""Synthetic lexicon generator (task T-006).

Builds artificial lexicons with a known truth so that statistical tests can be
checked: quiet when nothing is planted, sensitive when something is.

Everything here is invented test material. It encodes nothing from any
publication and is not the hypothesis under study.

Independence contract: a base word's form is drawn first, from its group's
segment weights; its meaning is then drawn uniformly and independently of the
form. The only things that tie form to meaning are the three planted
mechanisms: derived words, planted variants and confound variants (each takes
its base's cluster). All randomness comes from one random.Random(config.seed).
"""
from __future__ import annotations

from dataclasses import dataclass

import random

from pregreek.model import Entry, OptionalRule, RuleSet, Segments
from pregreek.reference import covered, ref_distance

INVENTORY: tuple[str, ...] = (
    "p", "b", "ph", "t", "d", "th", "k", "g", "kh", "m", "n", "l", "r", "s", "h",
    "a", "e", "i", "o", "u", "ē", "ō",
)
CONSONANTS: tuple[str, ...] = INVENTORY[:15]
VOWELS: tuple[str, ...] = INVENTORY[15:]
STOPS: frozenset[str] = frozenset(INVENTORY[:9])

DEFAULT_TRUE_RULES = RuleSet(
    name="synthetic-true",
    classes=(
        frozenset({"p", "b", "ph"}),
        frozenset({"t", "d", "th"}),
        frozenset({"k", "g", "kh"}),
        frozenset({"a", "e"}),
        frozenset({"o", "u"}),
    ),
    optional=(
        OptionalRule("nasal_before_stop", frozenset({"m", "n"}), "any", STOPS),
        OptionalRule("initial_a", frozenset({"a"}), "initial", None),
        OptionalRule("initial_s_before_stop", frozenset({"s"}), "initial", STOPS),
    ),
)


@dataclass(frozen=True)
class SynthConfig:
    seed: int
    n_inherited: int = 3000
    n_substrate: int = 600
    n_clusters: int = 600
    cluster_size: int = 4
    family_rate: float = 0.1
    planted_rate: float = 0.0
    confound_rate: float = 0.0
    max_steps: int = 1
    true_rules: RuleSet = DEFAULT_TRUE_RULES
    confound_rules: RuleSet | None = None   # None means: use true_rules
    random_counts: bool = False             # True: each base word gets a variant with probability rate


@dataclass(frozen=True)
class SynthLexicon:
    entries: tuple[Entry, ...]
    planted_pairs: tuple[tuple[int, int], ...]    # (index of base, index of variant)
    confound_pairs: tuple[tuple[int, int], ...]
    family_pairs: tuple[tuple[int, int], ...]     # (index of base, index of derived word)
    config: SynthConfig

    def sim(self, m1: int, m2: int) -> bool:
        cs = self.config.cluster_size
        return m1 // cs == m2 // cs


# ---------------------------------------------------------------------------
# Segment weights. Inherited words favour plain voiceless stops, sonorants and
# a, e, o; substrate words favour voiced and aspirated stops, l, h and the long
# vowels. Both groups use every class member, so chance neighbours exist across
# the whole lexicon.
# ---------------------------------------------------------------------------
_CONS_W = {
    "inherited": dict(zip(CONSONANTS, (10, 5, 1, 12, 6, 1, 10, 5, 1, 4, 8, 3, 3, 6, 1))),
    "substrate": dict(zip(CONSONANTS, (3, 8, 5, 3, 8, 5, 3, 8, 5, 3, 3, 5, 2, 1, 4))),
}
_VOWEL_W = {
    "inherited": dict(zip(VOWELS, (14, 10, 2, 8, 6, 0.3, 0.3))),
    "substrate": dict(zip(VOWELS, (6, 6, 3, 4, 10, 4, 3))),
}
# Codas: a restricted set of consonants, with the same group tilt.
_CODA = ("p", "t", "k", "m", "n", "l", "r", "s")
_P_ONSET = 0.7
_P_CODA = 0.2
_SYLLABLE_COUNTS = (2, 3, 4)
_SYLLABLE_W = (0.65, 0.28, 0.07)
_POS = ("N", "V", "A")
_POS_W = (0.6, 0.25, 0.15)

_MAX_TRIES = 500


def _tables(group: str):
    cons = list(CONSONANTS)
    cw = [_CONS_W[group][s] for s in cons]
    vw = [_VOWEL_W[group][s] for s in VOWELS]
    coda = list(_CODA)
    kw = [_CONS_W[group][s] for s in coda]
    return cons, cw, list(VOWELS), vw, coda, kw


def _draw_form(rng: random.Random, tab) -> Segments:
    cons, cw, vow, vw, coda, kw = tab
    n_syl = rng.choices(_SYLLABLE_COUNTS, weights=_SYLLABLE_W)[0]
    out: list[str] = []
    for _ in range(n_syl):
        if rng.random() < _P_ONSET:
            out.append(rng.choices(cons, weights=cw)[0])
        out.append(rng.choices(vow, weights=vw)[0])
        if rng.random() < _P_CODA:
            out.append(rng.choices(coda, weights=kw)[0])
    return tuple(out)


def _stratum(pos: str, form: Segments) -> str:
    n = len(form)
    return pos + ("S" if n <= 4 else "M" if n <= 6 else "L")


def _single_edits(form: Segments, rules: RuleSet) -> list[Segments]:
    """Every form one allowed change away from `form`, in a fixed order."""
    out: list[Segments] = []
    cls_of: dict[str, int] = {}
    for n, members in enumerate(rules.classes):
        for seg in members:
            cls_of[seg] = n
    # substitutions
    for i, seg in enumerate(form):
        if seg in cls_of:
            for other in sorted(rules.classes[cls_of[seg]]):
                if other != seg:
                    out.append(form[:i] + (other,) + form[i + 1:])
    # removals of covered segments
    cov = covered(form, rules)
    for i in range(len(form)):
        if cov[i]:
            out.append(form[:i] + form[i + 1:])
    # insertions of segments that are covered in the new form
    inserts = sorted(set().union(*(r.segments for r in rules.optional))) if rules.optional else []
    for i in range(len(form) + 1):
        for seg in inserts:
            new = form[:i] + (seg,) + form[i:]
            if covered(new, rules)[i]:
                out.append(new)
    return out


def _make_variant(rng: random.Random, base: Segments, rules: RuleSet, max_steps: int,
                  taken: set[Segments]) -> Segments | None:
    for _ in range(_MAX_TRIES):
        steps = rng.randint(1, max_steps)
        form = base
        ok = True
        for _s in range(steps):
            opts = _single_edits(form, rules)
            if not opts:
                ok = False
                break
            form = opts[rng.randrange(len(opts))]
        if not ok or form in taken or not (2 <= len(form) <= 16):
            continue
        d = ref_distance(base, form, rules)
        if d is not None and 1 <= d <= max_steps:
            return form
    return None


def generate(config: SynthConfig) -> SynthLexicon:
    rng = random.Random(config.seed)
    cs = config.cluster_size
    n_concepts = config.n_clusters * cs
    confound_rules = config.confound_rules if config.confound_rules is not None else config.true_rules

    forms: list[Segments] = []
    meanings: list[int] = []
    strata: list[str] = []
    flags: list[frozenset[str]] = []
    pos_letters: list[str] = []
    taken: set[Segments] = set()   # membership tests only; never iterated

    def add(form: Segments, meaning: int, pos: str, flag: frozenset[str]) -> int:
        taken.add(form)
        forms.append(form)
        meanings.append(meaning)
        pos_letters.append(pos)
        strata.append(_stratum(pos, form))
        flags.append(flag)
        return len(forms) - 1

    # 1. Base words: inherited first, then substrate.
    inherited_idx: list[int] = []
    substrate_idx: list[int] = []
    for group, count, bucket in (
        ("inherited", config.n_inherited, inherited_idx),
        ("substrate", config.n_substrate, substrate_idx),
    ):
        tab = _tables(group)
        for _ in range(count):
            for _try in range(_MAX_TRIES):
                form = _draw_form(rng, tab)
                if form not in taken:
                    break
            else:
                raise RuntimeError("could not draw a unique base form")
            pos = rng.choices(_POS, weights=_POS_W)[0]
            meaning = rng.randrange(n_concepts)   # independent of form
            bucket.append(add(form, meaning, pos, frozenset({group})))
    n_base = len(forms)
    all_base = inherited_idx + substrate_idx

    def same_cluster(base_meaning: int) -> int:
        return (base_meaning // cs) * cs + rng.randrange(cs)

    # 2. Derived words.
    family_pairs: list[tuple[int, int]] = []
    n_family = round(config.family_rate * n_base)
    for b in rng.sample(all_base, n_family):
        base = forms[b]
        group = "inherited" if "inherited" in flags[b] else "substrate"
        for _try in range(_MAX_TRIES):
            extra = tuple(rng.choice(INVENTORY) for _ in range(rng.randint(1, 2)))
            form = base + extra
            if form in taken or len(form) > 16:
                continue
            if ref_distance(base, form, config.true_rules) is not None:
                continue
            if ref_distance(base, form, confound_rules) is not None:
                continue
            break
        else:
            raise RuntimeError("could not draw a derived form")
        j = add(form, same_cluster(meanings[b]), pos_letters[b], frozenset({group, "derived"}))
        family_pairs.append((b, j))

    # 3 and 4. Planted and confound variants.
    def random_variants(pool: list[int], rate: float, rules: RuleSet, tag: str, group: str):
        pairs: list[tuple[int, int]] = []
        order = list(pool)
        rng.shuffle(order)
        for b in order:
            if rng.random() >= rate:
                continue
            form = _make_variant(rng, forms[b], rules, config.max_steps, taken)
            if form is None:
                continue
            j = add(form, same_cluster(meanings[b]), pos_letters[b], frozenset({group, tag}))
            pairs.append((b, j))
        return pairs

    def variants(pool: list[int], n: int, rules: RuleSet, tag: str, group: str):
        pairs: list[tuple[int, int]] = []
        if n > len(pool):
            raise ValueError(f"cannot make {n} {tag} variants from {len(pool)} base words")
        order = list(pool)
        rng.shuffle(order)
        for b in order:
            if len(pairs) == n:
                break
            form = _make_variant(rng, forms[b], rules, config.max_steps, taken)
            if form is None:
                continue
            j = add(form, same_cluster(meanings[b]), pos_letters[b], frozenset({group, tag}))
            pairs.append((b, j))
        if len(pairs) < n:
            raise RuntimeError(f"could only make {len(pairs)} of {n} {tag} variants")
        return pairs

    if config.random_counts:
        planted_pairs = random_variants(substrate_idx, config.planted_rate,
                                        config.true_rules, "planted", "substrate")
        confound_pairs = random_variants(inherited_idx, config.confound_rate,
                                         confound_rules, "confound", "inherited")
    else:
        planted_pairs = variants(substrate_idx, round(config.planted_rate * config.n_substrate),
                                 config.true_rules, "planted", "substrate")
        confound_pairs = variants(inherited_idx, round(config.confound_rate * config.n_inherited),
                                  confound_rules, "confound", "inherited")

    entries = tuple(
        Entry(id=f"w{i:06d}", segments=forms[i], meaning=meanings[i],
              stratum=strata[i], flags=flags[i])
        for i in range(len(forms))
    )
    return SynthLexicon(entries, tuple(planted_pairs), tuple(confound_pairs),
                        tuple(family_pairs), config)
