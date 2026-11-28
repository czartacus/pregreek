"""Fast search for related pairs of forms under a rule-format-2 Relation (task T-014).

related_pairs(forms, relation) returns exactly what
pregreek.rewrite.ref_related_pairs returns, without comparing every pair.

Method: candidate generation on stems, then the exact check
pregreek.rewrite.relation_distance on every candidate pair of forms.
Candidate generation only narrows the search; it never decides relatedness.

Supported: k = 1 and k = 2 (any drop 0..4, or stems by ending). For k >= 3 this module falls back
to the slow reference ref_related_pairs (all pairs compared).

Why candidate generation cannot miss a related pair
---------------------------------------------------
Let N(s) be the set of strings obtained from s by applying ONE rewrite once, in
either direction, at any place, ignoring position/before/after conditions
(an empty side is applied at every one of the len(s)+1 gaps, including the very
start and end). Let K(s) = N(s) | {s}.

Suppose distance(sa, sb) = d with 1 <= d <= k for some allowed stems sa, sb
(relation_distance is the minimum over stems, so the minimising stems exist).
The alignment is a list of d non-overlapping rewrites, each turning a run of
sa into a run of sb (or the reverse, same thing since rules work both ways),
with all other segments matching.
 * d = 1: sb is sa with one run replaced, which is an element of N(sa) because
   N ignores the conditions (the conditions only ever remove alignments).
   Hence sb is in K(sa), and sb is in K(sb), so the two stems share the key sb.
 * d = 2: rewrites r1 and r2 touch disjoint stretches. Apply only r1 to sa:
   the result m is in N(sa). Because the stretches are disjoint, r2 still
   applies to m at the same place, and gives sb, so m is in N(sb) as well.
   The two stems share the key m.
Therefore two stems at distance 1 or 2 always share a key of K. Every key is
generated from the stem itself, with no conditions, so no related pair is lost.
Both stems of a pair are looked up through their forms (every allowed stem of
every form is indexed), so a pair whose best trimming is any combination of
trimmings is found. A pair with distance 0 for any trimming is found as a
candidate too, but the exact check returns 0 for it and it is dropped, as in
the reference. Two different forms with a shared stem are different forms; they
are checked like any other pair. Identical forms are never paired.
"""
from __future__ import annotations

from collections import defaultdict

from pregreek.rewrite import Relation, _oriented, ref_related_pairs, relation_distance, relation_stems

_MAX_FAST_K = 2


def _directions(relation: Relation):
    """Distinct (x, y) replacements, conditions dropped, split by empty/non-empty x."""
    seen = set()
    for rule in relation.rules.rules:
        for x, y in ((rule.left, rule.right), (rule.right, rule.left)):
            seen.add((x, y))
    by_first: dict[str, list[tuple[tuple, tuple]]] = defaultdict(list)
    inserts: list[tuple] = []
    for x, y in sorted(seen):
        if x:
            by_first[x[0]].append((x, y))
        else:
            inserts.append(y)
    return by_first, sorted(set(inserts))


def _neighbours(s: tuple, by_first, inserts) -> set[tuple]:
    out: set[tuple] = set()
    n = len(s)
    for p in range(n + 1):                      # insertions, at every gap incl. both ends
        for y in inserts:
            out.add(s[:p] + y + s[p:])
    for p in range(n):
        for x, y in by_first.get(s[p], ()):
            e = p + len(x)
            if e <= n and s[p:e] == x:
                out.add(s[:p] + y + s[e:])
    out.discard(s)
    return out


def related_pairs(forms, relation: Relation) -> list[tuple[int, int, int]]:
    """All (i, j, d), i < j, 1 <= d <= relation.k, d = relation_distance(forms[i], forms[j]); sorted."""
    forms = [tuple(f) for f in forms]
    if relation.k > _MAX_FAST_K:
        return ref_related_pairs(forms, relation)
    if not forms or not relation.rules.rules:
        return []

    # distinct forms; identical forms are never paired with each other
    owners: dict[tuple, list[int]] = {}
    for i, f in enumerate(forms):
        owners.setdefault(f, []).append(i)
    uforms = list(owners)

    stem_owners: dict[tuple, list[int]] = defaultdict(list)    # stem -> distinct-form ids
    for u, f in enumerate(uforms):
        for s in relation_stems(f, relation):     # trimmed stems, or the one stem by ending
            stem_owners[s].append(u)

    by_first, inserts = _directions(relation)
    cand: set[tuple[int, int]] = set()

    def link(us, vs):
        for u in us:
            for v in vs:
                if u != v:
                    cand.add((u, v) if u < v else (v, u))

    if relation.k == 1:
        for s, us in stem_owners.items():
            for t in _neighbours(s, by_first, inserts):
                vs = stem_owners.get(t)
                if vs:
                    link(us, vs)
    else:
        buckets: dict[tuple, list[int]] = defaultdict(list)     # key in K(stem) -> stem ids
        stem_list = list(stem_owners)
        for sid, s in enumerate(stem_list):
            buckets[s].append(sid)
            for t in _neighbours(s, by_first, inserts):
                buckets[t].append(sid)
        for sids in buckets.values():
            if len(sids) < 2:
                continue
            for a in range(len(sids)):
                ua = stem_owners[stem_list[sids[a]]]
                for b in range(a + 1, len(sids)):
                    link(ua, stem_owners[stem_list[sids[b]]])

    index = _oriented(relation.rules)
    out = []
    for u, v in cand:
        d = relation_distance(uforms[u], uforms[v], relation, index)
        if d is None or not 1 <= d <= relation.k:
            continue
        for i in owners[uforms[u]]:
            for j in owners[uforms[v]]:
                out.append((i, j, d) if i < j else (j, i, d))
    out.sort()
    return out
