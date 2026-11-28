"""Production implementation of the relation between word forms.

The relation is defined by pregreek.reference; this module must agree with it.
"""
from __future__ import annotations

import json
from collections import defaultdict
from collections.abc import Sequence
from pathlib import Path

from pregreek.model import OptionalRule, RuleSet, Segments

_INF = 10**9


def _class_map(rules: RuleSet) -> dict[str, int]:
    cls: dict[str, int] = {}
    for n, members in enumerate(rules.classes):
        for seg in members:
            cls[seg] = n
    return cls


def _covered(form: Segments, rules: RuleSet) -> list[bool]:
    n = len(form)
    out = [False] * n
    for i, seg in enumerate(form):
        for rule in rules.optional:
            if seg not in rule.segments:
                continue
            if rule.position == "initial" and i != 0:
                continue
            if rule.before is not None and not (i + 1 < n and form[i + 1] in rule.before):
                continue
            out[i] = True
            break
    return out


def _distance(a: Segments, b: Segments, cls: dict[str, int], rules: RuleSet) -> int | None:
    cov_a, cov_b = _covered(a, rules), _covered(b, rules)
    la, lb = len(a), len(b)
    prev = [_INF] * (lb + 1)
    prev[0] = 0
    for j in range(1, lb + 1):
        prev[j] = prev[j - 1] + 1 if cov_b[j - 1] and prev[j - 1] < _INF else _INF
    for i in range(1, la + 1):
        x = a[i - 1]
        cx = cls.get(x)
        cur = [_INF] * (lb + 1)
        if cov_a[i - 1] and prev[0] < _INF:
            cur[0] = prev[0] + 1
        for j in range(1, lb + 1):
            best = _INF
            if cov_a[i - 1] and prev[j] + 1 < best:
                best = prev[j] + 1
            if cov_b[j - 1] and cur[j - 1] + 1 < best:
                best = cur[j - 1] + 1
            y = b[j - 1]
            if x == y:
                if prev[j - 1] < best:
                    best = prev[j - 1]
            elif cx is not None and cls.get(y) == cx:
                if prev[j - 1] + 1 < best:
                    best = prev[j - 1] + 1
            cur[j] = best if best < _INF else _INF
        prev = cur
    return None if prev[lb] >= _INF else prev[lb]


def distance(a: Segments, b: Segments, rules: RuleSet) -> int | None:
    """Lowest alignment cost between a and b, or None if no alignment is allowed."""
    return _distance(tuple(a), tuple(b), _class_map(rules), rules)


def form_pairs(forms: Sequence[Segments], rules: RuleSet, k: int) -> list[tuple[int, int, int]]:
    """All (i, j, d) with i < j and 1 <= d <= k, sorted ascending."""
    cls = _class_map(rules)

    # Grouping key. A segment is "deletable" if it appears in any optional rule's
    # segment set (a gap can only remove such a segment). A class is deletable if
    # any member is deletable. The key of a form is: drop every segment that is
    # deletable or belongs to a deletable class, and replace each remaining
    # segment by its class id (or itself if it has no class).
    # Why related forms share a key: take any allowed alignment of a and b.
    #  - gap column: the gapped segment is covered, hence in some rule.segments,
    #    hence deletable, hence dropped from its form's key.
    #  - match column: same segment in both, so both keep or both drop it, and
    #    map it identically.
    #  - substitution column: x, y are in the same class. Deletability of the
    #    class is shared, so both are dropped or both kept, and both map to the
    #    same class id.
    # So the kept, mapped columns are identical in order for both forms: equal
    # keys. (Over-dropping only merges groups, never splits them.)
    deletable_segs: set[str] = set()
    for rule in rules.optional:
        deletable_segs |= rule.segments
    deletable_classes = {n for seg, n in cls.items() if seg in deletable_segs}

    def key(form: Segments) -> tuple:
        out = []
        for seg in form:
            n = cls.get(seg)
            if n is None:
                if seg in deletable_segs:
                    continue
                out.append(("s", seg))
            else:
                if n in deletable_classes:
                    continue
                out.append(("c", n))
        return tuple(out)

    groups: dict[tuple, list[int]] = defaultdict(list)
    tforms = [tuple(f) for f in forms]
    for idx, form in enumerate(tforms):
        groups[key(form)].append(idx)

    out: list[tuple[int, int, int]] = []
    for members in groups.values():
        m = len(members)
        for p in range(m):
            i = members[p]
            for q in range(p + 1, m):
                j = members[q]
                if tforms[i] == tforms[j]:
                    continue
                d = _distance(tforms[i], tforms[j], cls, rules)
                if d is not None and 1 <= d <= k:
                    out.append((i, j, d))
    out.sort()
    return out


# ------------------------------------------------------------------ serialization

_TOP_KEYS = {"name", "classes", "optional"}
_OPT_KEYS = {"name", "segments", "position", "before"}


def ruleset_to_dict(rules: RuleSet) -> dict:
    """Plain-JSON form. Members inside each class/segment list are sorted; the
    order of classes and of optional rules is kept as given, so a round trip
    gives an equal RuleSet."""
    return {
        "name": rules.name,
        "classes": [sorted(c) for c in rules.classes],
        "optional": [
            {
                "name": r.name,
                "segments": sorted(r.segments),
                "position": r.position,
                "before": None if r.before is None else sorted(r.before),
            }
            for r in rules.optional
        ],
    }


def _str_list(value, what: str) -> list[str]:
    if not isinstance(value, list) or not all(isinstance(s, str) for s in value):
        raise ValueError(f"{what} must be a list of strings")
    return value


def ruleset_from_dict(data: dict) -> RuleSet:
    if not isinstance(data, dict):
        raise ValueError("rule set must be an object")
    keys = set(data)
    if keys != _TOP_KEYS:
        raise ValueError(f"bad rule set keys: missing {sorted(_TOP_KEYS - keys)}, unknown {sorted(keys - _TOP_KEYS)}")
    if not isinstance(data["name"], str):
        raise ValueError("name must be a string")
    if not isinstance(data["classes"], list):
        raise ValueError("classes must be a list")
    if not isinstance(data["optional"], list):
        raise ValueError("optional must be a list")
    classes = tuple(frozenset(_str_list(c, "class")) for c in data["classes"])
    optional = []
    for o in data["optional"]:
        if not isinstance(o, dict):
            raise ValueError("optional entry must be an object")
        okeys = set(o)
        if okeys != _OPT_KEYS:
            raise ValueError(f"bad optional keys: missing {sorted(_OPT_KEYS - okeys)}, unknown {sorted(okeys - _OPT_KEYS)}")
        if not isinstance(o["name"], str) or not isinstance(o["position"], str):
            raise ValueError("optional name and position must be strings")
        before = o["before"]
        before = None if before is None else frozenset(_str_list(before, "before"))
        optional.append(OptionalRule(o["name"], frozenset(_str_list(o["segments"], "segments")), o["position"], before))
    return RuleSet(data["name"], classes, tuple(optional))


def dump_ruleset(rules: RuleSet, path) -> None:
    text = json.dumps(ruleset_to_dict(rules), ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    Path(path).write_text(text, encoding="utf-8")


def load_ruleset(path) -> RuleSet:
    return ruleset_from_dict(json.loads(Path(path).read_text(encoding="utf-8")))
