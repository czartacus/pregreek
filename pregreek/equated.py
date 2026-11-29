"""The equated-pairs analysis (proposal D-023). Written by the coordinator.

Given: words, each with a form and possibly a group label; and LINKS, pairs of
words that a dictionary declares to be the same word ("A = B"). The links are
taken as given; nothing here decides what means the same.

1. Each link gets a kind, from the two forms alone:
     same   the two stems are identical (only the ending differs)
     far    the stems are not near in form: more than `max_edits` plain edits
            apart, or one of them shorter than `min_stem`. Plain synonyms.
     rule   near in form, and related by the rule list (the Relation)
     other  near in form, not related by the rule list
   "Near" is judged by plain edit distance, which owes nothing to the rule list.
2. Words joined by `rule` or `other` links form a variant set. A labelled word
   with no such link is a set of its own. Each set is one UNIT, so a word with
   five variants counts once.
3. A unit belongs to a group if a member carries that group's label; units with
   members of both groups are set aside and counted.
4. Primary comparison: the share of a group's units that contain a `rule`
   link. Secondary: the same share among units that have any variant at all.
   Each is a two-by-two table judged by Fisher's exact test, one-sided
   (labelled group higher than the comparison group).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from math import comb
from typing import Iterable, Sequence

from pregreek.model import Entry, Segments
from pregreek.rewrite import Relation, relation_distance, relation_stems

KINDS = ("same", "far", "rule", "other")


def edit_distance(a: Segments, b: Segments) -> int:
    """Plain edit distance on segments: insert, delete or replace one segment, cost 1 each."""
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]


def link_kind(a: Segments, b: Segments, relation: Relation, max_edits: int = 2, min_stem: int = 3) -> str:
    sa, sb = relation_stems(a, relation)[0], relation_stems(b, relation)[0]
    if sa == sb:
        return "same"
    if min(len(sa), len(sb)) < min_stem or edit_distance(sa, sb) > max_edits:
        return "far"
    d = relation_distance(a, b, relation)
    return "rule" if d is not None and 1 <= d <= relation.k else "other"


def fisher_greater(a: int, b: int, c: int, d: int) -> float:
    """One-sided Fisher exact test for the table [[a, b], [c, d]]: P(first cell >= a)."""
    row1, col1, n = a + b, a + c, a + b + c + d
    if n == 0 or row1 == 0 or col1 == 0:
        return 1.0
    total = comb(n, col1)
    tail = sum(comb(row1, x) * comb(n - row1, col1 - x) for x in range(a, min(row1, col1) + 1) if col1 - x <= n - row1)
    return tail / total


@dataclass(frozen=True)
class EquatedResult:
    units_flag: int            # units of the labelled group
    units_control: int
    rule_flag: int             # ... that contain a rule link
    rule_control: int
    near_flag: int             # ... that have any variant (rule or other link)
    near_control: int
    mixed: int                 # units with members of both groups, set aside
    p_rate: float              # primary: rule_flag / units_flag against rule_control / units_control
    p_share: float             # secondary: rule_flag / near_flag against rule_control / near_control
    kinds: dict = field(default_factory=dict, compare=False)   # number of links of each kind


def equated_test(entries: Sequence[Entry], links: Iterable[tuple[int, int]], relation: Relation,
                 flag: str, control: str, max_edits: int = 2, min_stem: int = 3) -> EquatedResult:
    parent = list(range(len(entries)))

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    kinds = dict.fromkeys(KINDS, 0)
    rule_links = []
    for i, j in sorted({(min(i, j), max(i, j)) for i, j in links if i != j}):
        kind = link_kind(entries[i].segments, entries[j].segments, relation, max_edits, min_stem)
        kinds[kind] += 1
        if kind in ("rule", "other"):
            parent[find(i)] = find(j)
            if kind == "rule":
                rule_links.append(i)
    has_rule = {find(i) for i in rule_links}
    size: dict[int, int] = {}
    groups: dict[int, set] = {}
    for idx, e in enumerate(entries):
        root = find(idx)
        size[root] = size.get(root, 0) + 1
        groups.setdefault(root, set()).update(e.flags & {flag, control})
    count = {flag: [0, 0, 0], control: [0, 0, 0]}      # units, with a rule link, with any variant
    mixed = 0
    for root, g in groups.items():
        if len(g) == 2:
            mixed += 1
        elif len(g) == 1:
            c = count[next(iter(g))]
            c[0] += 1
            c[1] += root in has_rule
            c[2] += size[root] > 1
    (uf, rf, nf), (uc, rc, nc) = count[flag], count[control]
    return EquatedResult(uf, uc, rf, rc, nf, nc, mixed,
                         p_rate=fisher_greater(rf, uf - rf, rc, uc - rc),
                         p_share=fisher_greater(rf, nf - rf, rc, nc - rc), kinds=kinds)
