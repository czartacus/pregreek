"""Shared data model. Written by the coordinator; other modules build on it.

Definitions here are the project's working definitions and are frozen into the
pre-registration. Change them only through a logged decision.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

Segments = tuple[str, ...]


@dataclass(frozen=True)
class Entry:
    """One word in a lexicon.

    segments  the form, one string per sound segment
    meaning   an integer concept id; similarity of meanings is decided by a
              separate function, never by the statistics themselves
    stratum   the group within which meanings may be shuffled (for example
              part of speech plus a length band)
    flags     labels such as "substrate" or "inherited". Statistics must not
              read flags unless a flag is named explicitly as an argument.
    """

    id: str
    segments: Segments
    meaning: int
    stratum: str = ""
    flags: frozenset[str] = frozenset()


@dataclass(frozen=True)
class OptionalRule:
    """A segment that may be present in one variant and absent in another.

    segments  which segments this rule covers
    position  "initial": only the first segment of a form is covered
              "any": any position is covered
    before    if given, the segment is covered only when the segment that
              immediately follows it IN ITS OWN FORM is in this set
    """

    name: str
    segments: frozenset[str]
    position: Literal["initial", "any"] = "any"
    before: frozenset[str] | None = None

    def __post_init__(self) -> None:
        if not self.segments:
            raise ValueError(f"optional rule {self.name!r} has no segments")
        if self.position not in ("initial", "any"):
            raise ValueError(f"optional rule {self.name!r}: bad position {self.position!r}")
        if self.before is not None and not self.before:
            raise ValueError(f"optional rule {self.name!r}: 'before' is empty; use None")


@dataclass(frozen=True)
class RuleSet:
    """A hypothesis about which sound alternations relate variant forms.

    classes   substitution classes. Two different segments may alternate if
              they are in the same class. Classes must be pairwise disjoint
              and have at least two members.
    optional  segments that may be present or absent (see OptionalRule).

    The relation between two forms is defined in pregreek.rules.distance.
    """

    name: str
    classes: tuple[frozenset[str], ...] = ()
    optional: tuple[OptionalRule, ...] = ()

    def __post_init__(self) -> None:
        seen: set[str] = set()
        for cls in self.classes:
            if len(cls) < 2:
                raise ValueError(f"rule set {self.name!r}: class {sorted(cls)} has fewer than two members")
            overlap = seen & cls
            if overlap:
                raise ValueError(f"rule set {self.name!r}: segments in two classes: {sorted(overlap)}")
            seen |= cls
