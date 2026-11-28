"""Rule format 2: rewrite rules between short runs of segments.

Written by the coordinator. This is a definition, like pregreek/reference.py,
and it supersedes the class-and-optional format for real rule lists (D-013).

Why a second format. The published rule list contains alternations the first
format cannot state: one segment against two (π / πτ, κ / σκ), two against one
or two (κτ / ξ, ψ / σπ, σκ / σσ), single against double consonant, and
substitutions that do not form tidy classes (δ / λ beside τ / δ / θ).

Definition
----------
A Rewrite says that the run `left` in one form may correspond to the run
`right` in the other. It works in both directions. Either run may be empty
(a segment present in one form and absent in the other), but not both.

Conditions are tested on each NON-EMPTY side, in the form that side belongs to:
  position "initial"  the run starts the form
  position "final"    the run ends the form
  before              the segment right after the run exists and is in the set
  after               the segment right before the run exists and is in the set

Two forms are compared by aligning them. Each alignment step is either
  a match    the same segment in both forms             cost 0
  a rewrite  one rule applied, in either direction      cost 1
Rewrites in one alignment never overlap. distance(a, b) is the lowest total
cost, or None if no alignment exists. It is symmetric, and distance(a, a) == 0.
Two forms are "related within k" when 1 <= distance <= k.
"""
from __future__ import annotations

import json
from collections import defaultdict
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path
from typing import Literal

from pregreek.model import RuleSet, Segments

_INF = float("inf")
MAX_RUN = 3


@dataclass(frozen=True)
class Rewrite:
    name: str
    left: Segments
    right: Segments
    position: Literal["any", "initial", "final"] = "any"
    before: frozenset[str] | None = None
    after: frozenset[str] | None = None
    section: str = ""          # where in the source the rule is stated, e.g. "5.1"

    def __post_init__(self) -> None:
        if not isinstance(self.left, tuple) or not isinstance(self.right, tuple):
            raise ValueError(f"rewrite {self.name!r}: left and right must be tuples")
        if not self.left and not self.right:
            raise ValueError(f"rewrite {self.name!r}: both sides are empty")
        if self.left == self.right:
            raise ValueError(f"rewrite {self.name!r}: both sides are the same")
        if len(self.left) > MAX_RUN or len(self.right) > MAX_RUN:
            raise ValueError(f"rewrite {self.name!r}: a side is longer than {MAX_RUN} segments")
        if self.position not in ("any", "initial", "final"):
            raise ValueError(f"rewrite {self.name!r}: bad position {self.position!r}")
        for label, value in (("before", self.before), ("after", self.after)):
            if value is not None and not value:
                raise ValueError(f"rewrite {self.name!r}: {label!r} is empty; use None")


@dataclass(frozen=True)
class RewriteSet:
    name: str
    rules: tuple[Rewrite, ...] = ()


def _side_ok(rule: Rewrite, form: Segments, start: int, end: int) -> bool:
    """Conditions for the run form[start:end], which is not empty."""
    if rule.position == "initial" and start != 0:
        return False
    if rule.position == "final" and end != len(form):
        return False
    if rule.before is not None and not (end < len(form) and form[end] in rule.before):
        return False
    if rule.after is not None and not (start > 0 and form[start - 1] in rule.after):
        return False
    return True


def _oriented(rules: RewriteSet) -> dict[tuple[str | None, str | None], list[tuple[Segments, Segments, Rewrite]]]:
    """Every rule in both directions, indexed by the last segment of each side."""
    index: dict[tuple[str | None, str | None], list[tuple[Segments, Segments, Rewrite]]] = defaultdict(list)
    for rule in rules.rules:
        for x, y in ((rule.left, rule.right), (rule.right, rule.left)):
            index[(x[-1] if x else None, y[-1] if y else None)].append((x, y, rule))
    return index


def distance(a: Segments, b: Segments, rules: RewriteSet, _index=None) -> int | None:
    a, b = tuple(a), tuple(b)
    index = _index if _index is not None else _oriented(rules)
    la, lb = len(a), len(b)
    d = [[_INF] * (lb + 1) for _ in range(la + 1)]
    d[0][0] = 0
    for i in range(la + 1):
        for j in range(lb + 1):
            best = d[i][j]
            if i and j and a[i - 1] == b[j - 1]:
                best = min(best, d[i - 1][j - 1])
            keys = []
            if i and j:
                keys.append((a[i - 1], b[j - 1]))
            if i:
                keys.append((a[i - 1], None))
            if j:
                keys.append((None, b[j - 1]))
            for key in keys:
                for x, y, rule in index.get(key, ()):
                    lx, ly = len(x), len(y)
                    if lx > i or ly > j:
                        continue
                    if a[i - lx:i] != x or b[j - ly:j] != y:
                        continue
                    if lx and not _side_ok(rule, a, i - lx, i):
                        continue
                    if ly and not _side_ok(rule, b, j - ly, j):
                        continue
                    best = min(best, d[i - lx][j - ly] + 1)
            d[i][j] = best
    return None if d[la][lb] == _INF else int(d[la][lb])


def explain(a: Segments, b: Segments, rules: RewriteSet) -> list[str] | None:
    """Names of the rules used by one cheapest alignment, or None if unrelated."""
    a, b = tuple(a), tuple(b)
    index = _oriented(rules)
    la, lb = len(a), len(b)
    d: list[list[float]] = [[_INF] * (lb + 1) for _ in range(la + 1)]
    back: dict[tuple[int, int], tuple[int, int, str | None]] = {}
    d[0][0] = 0
    for i in range(la + 1):
        for j in range(lb + 1):
            if i and j and a[i - 1] == b[j - 1] and d[i - 1][j - 1] < d[i][j]:
                d[i][j] = d[i - 1][j - 1]
                back[(i, j)] = (i - 1, j - 1, None)
            keys = []
            if i and j:
                keys.append((a[i - 1], b[j - 1]))
            if i:
                keys.append((a[i - 1], None))
            if j:
                keys.append((None, b[j - 1]))
            for key in keys:
                for x, y, rule in index.get(key, ()):
                    lx, ly = len(x), len(y)
                    if lx > i or ly > j or a[i - lx:i] != x or b[j - ly:j] != y:
                        continue
                    if (lx and not _side_ok(rule, a, i - lx, i)) or (ly and not _side_ok(rule, b, j - ly, j)):
                        continue
                    if d[i - lx][j - ly] + 1 < d[i][j]:
                        d[i][j] = d[i - lx][j - ly] + 1
                        back[(i, j)] = (i - lx, j - ly, rule.name)
    if d[la][lb] == _INF:
        return None
    used: list[str] = []
    pos = (la, lb)
    while pos != (0, 0):
        pi, pj, name = back[pos]
        if name is not None:
            used.append(name)
        pos = (pi, pj)
    return list(reversed(used))


def from_ruleset(rules: RuleSet) -> RewriteSet:
    """The same hypothesis in format 2. Distances agree with pregreek.reference."""
    out: list[Rewrite] = []
    for n, members in enumerate(rules.classes):
        for x, y in combinations(sorted(members), 2):
            out.append(Rewrite(f"class{n}:{x}/{y}", (x,), (y,)))
    for rule in rules.optional:
        for seg in sorted(rule.segments):
            out.append(Rewrite(f"{rule.name}:{seg}", (), (seg,), rule.position, rule.before))
    return RewriteSet(rules.name, tuple(out))


# ------------------------------------------------------------------ file format

_KEYS = {"name", "left", "right", "position", "before", "after", "section"}


def to_dict(rules: RewriteSet) -> dict:
    return {
        "name": rules.name,
        "rules": [
            {
                "name": r.name, "left": list(r.left), "right": list(r.right), "position": r.position,
                "before": None if r.before is None else sorted(r.before),
                "after": None if r.after is None else sorted(r.after),
                "section": r.section,
            }
            for r in rules.rules
        ],
    }


def from_dict(data: dict) -> RewriteSet:
    if not isinstance(data, dict) or set(data) != {"name", "rules"} or not isinstance(data["rules"], list):
        raise ValueError("a rewrite set needs exactly the keys 'name' and 'rules'")
    out = []
    names: set[str] = set()
    for item in data["rules"]:
        if not isinstance(item, dict) or set(item) != _KEYS:
            raise ValueError(f"a rule needs exactly the keys {sorted(_KEYS)}: {item!r}")
        if item["name"] in names:
            raise ValueError(f"duplicate rule name {item['name']!r}")
        names.add(item["name"])
        out.append(Rewrite(
            name=item["name"], left=tuple(item["left"]), right=tuple(item["right"]),
            position=item["position"],
            before=None if item["before"] is None else frozenset(item["before"]),
            after=None if item["after"] is None else frozenset(item["after"]),
            section=item["section"],
        ))
    return RewriteSet(data["name"], tuple(out))


def dump(rules: RewriteSet, path: str | Path) -> None:
    text = json.dumps(to_dict(rules), ensure_ascii=False, indent=1, sort_keys=True) + "\n"
    Path(path).write_text(text, encoding="utf-8")


def load(path: str | Path) -> RewriteSet:
    return from_dict(json.loads(Path(path).read_text(encoding="utf-8")))


# ------------------------------------------------------------------ relations

MIN_STEM = 2


@dataclass(frozen=True)
class Relation:
    """One way of applying a rule set: how many steps, and how much of the ending to ignore.

    rules  the rewrite rules
    k      two forms are related when their distance is between 1 and k
    drop   up to this many final segments may be ignored on EACH form before
           comparing (0 compares whole forms). What is left of a form must
           keep at least MIN_STEM segments.

    endings  alternative to drop: a list of word endings. Each form is compared
           by ONE stem: the form without its longest listed ending (see
           strip_ending). A form with no listed ending is its own stem.

    With drop > 0 the distance of a pair is the LOWEST distance over all the
    allowed ways of trimming the two forms. If any trimming makes the two
    stems identical the distance is 0 and the pair is NOT related: the words
    share a stem, which is ordinary derivation, not an alternation.
    """

    rules: RewriteSet
    k: int = 1
    drop: int = 0
    endings: tuple[Segments, ...] = ()

    def __post_init__(self) -> None:
        if self.k < 1:
            raise ValueError("k must be at least 1")
        if not 0 <= self.drop <= 4:
            raise ValueError("drop must be between 0 and 4")
        if self.endings and self.drop:
            raise ValueError("give either drop or endings, not both")
        object.__setattr__(self, "endings", tuple(tuple(e) for e in self.endings))
        if any(len(e) == 0 for e in self.endings):
            raise ValueError("an ending cannot be empty")


def stems(form: Segments, drop: int) -> list[Segments]:
    """The form itself and its allowed shortenings, longest first."""
    form = tuple(form)
    out = [form]
    for d in range(1, drop + 1):
        if len(form) - d >= MIN_STEM:
            out.append(form[: len(form) - d])
    return out


def strip_ending(form: Segments, endings) -> Segments:
    """The form without its longest listed ending, keeping at least MIN_STEM segments."""
    form = tuple(form)
    best = 0
    for e in endings:
        n = len(e)
        if n > best and len(form) - n >= MIN_STEM and form[len(form) - n:] == tuple(e):
            best = n
    return form[: len(form) - best]


def relation_stems(form: Segments, relation: Relation) -> list[Segments]:
    """The stems by which a form is compared under this relation."""
    if relation.endings:
        return [strip_ending(form, relation.endings)]
    return stems(form, relation.drop)


def relation_distance(a: Segments, b: Segments, relation: Relation, _index=None) -> int | None:
    """Lowest distance between any allowed stem of a and any allowed stem of b."""
    index = _index if _index is not None else _oriented(relation.rules)
    best: int | None = None
    for sa in relation_stems(a, relation):
        for sb in relation_stems(b, relation):
            d = distance(sa, sb, relation.rules, index)
            if d is not None and (best is None or d < best):
                best = d
                if best == 0:
                    return 0
    return best


def ref_related_pairs(forms, relation: Relation) -> list[tuple[int, int, int]]:
    """Reference: all (i, j, distance) with i < j and 1 <= distance <= k. Slow."""
    index = _oriented(relation.rules)
    forms = [tuple(f) for f in forms]
    out = []
    for i in range(len(forms)):
        for j in range(i + 1, len(forms)):
            d = relation_distance(forms[i], forms[j], relation, index)
            if d is not None and 1 <= d <= relation.k:
                out.append((i, j, d))
    return out
