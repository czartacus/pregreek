"""Reference definitions. Slow and simple on purpose.

Written by the coordinator. These functions ARE the definition of the relation
between forms. Production code in pregreek.rules must return the same answers,
and the acceptance tests check that it does.

Definition
----------
Two forms a and b are compared by aligning them. Each alignment column is one of:

  match         the same segment in both forms                    cost 0
  substitution  two different segments in the same class          cost 1
  gap           a segment present in one form and absent in the   cost 1
                other, allowed only if that segment is COVERED
                by an optional rule in the form that contains it

A segment at index i of a form is covered by an optional rule when
  - the segment is in rule.segments, and
  - if rule.position == "initial", then i == 0, and
  - if rule.before is not None, then the form has a segment at i + 1 and
    that segment is in rule.before.

Coverage is decided on each form as written. It does not depend on the
alignment or on the other form.

distance(a, b) is the lowest total cost of any alignment, or None if no
alignment is allowed. distance is symmetric, and distance(a, a) == 0.

Two forms are "related within k" when 1 <= distance <= k.
"""
from __future__ import annotations

from collections.abc import Sequence

from pregreek.model import RuleSet, Segments

_INF = float("inf")


def covered(form: Segments, rules: RuleSet) -> list[bool]:
    """For each index of form, whether an optional rule covers that segment."""
    out = []
    for i, seg in enumerate(form):
        ok = False
        for rule in rules.optional:
            if seg not in rule.segments:
                continue
            if rule.position == "initial" and i != 0:
                continue
            if rule.before is not None and not (i + 1 < len(form) and form[i + 1] in rule.before):
                continue
            ok = True
            break
        out.append(ok)
    return out


def ref_distance(a: Segments, b: Segments, rules: RuleSet) -> int | None:
    cls: dict[str, int] = {}
    for n, members in enumerate(rules.classes):
        for seg in members:
            cls[seg] = n
    cov_a, cov_b = covered(a, rules), covered(b, rules)
    la, lb = len(a), len(b)
    d = [[_INF] * (lb + 1) for _ in range(la + 1)]
    d[0][0] = 0
    for i in range(la + 1):
        for j in range(lb + 1):
            best = d[i][j]
            if i and cov_a[i - 1]:
                best = min(best, d[i - 1][j] + 1)
            if j and cov_b[j - 1]:
                best = min(best, d[i][j - 1] + 1)
            if i and j:
                x, y = a[i - 1], b[j - 1]
                if x == y:
                    best = min(best, d[i - 1][j - 1])
                elif x in cls and cls.get(y) == cls[x]:
                    best = min(best, d[i - 1][j - 1] + 1)
            d[i][j] = best
    return None if d[la][lb] == _INF else int(d[la][lb])


def ref_form_pairs(forms: Sequence[Segments], rules: RuleSet, k: int) -> list[tuple[int, int, int]]:
    """All index pairs (i, j, distance) with i < j and 1 <= distance <= k, sorted."""
    out = []
    for i in range(len(forms)):
        for j in range(i + 1, len(forms)):
            dist = ref_distance(forms[i], forms[j], rules)
            if dist is not None and 1 <= dist <= k:
                out.append((i, j, dist))
    return out
