"""Parse transcribed example groups from a rule source into word forms.

A transcription row holds one example group exactly as printed, for example

    βύστακ- / βύσταγ
    ἀσκάλαβος : σκαλαβώτης : καλαβάς
    βλέν(ν)α / πλέννα
    φάραγξ -γγος / (ἀ)σφάραγος

Written by the coordinator. The parsing rules are deliberately simple and
are part of what the rule-encoding fidelity report depends on.
"""
from __future__ import annotations

import csv
import itertools
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path

from pregreek.greek import to_segments

COLUMNS = ["section", "page", "item", "kind", "text", "doubt"]
KINDS = {"example", "formula"}
_SECTION = re.compile(r"^(B[1-4]|5\.(1[0-4]|[1-9])|6\.[1-5]|C[12])$")

_GREEK = re.compile(r"[Ͱ-Ͽἀ-῿]")


@dataclass(frozen=True)
class Form:
    raw: str                       # as printed, trimmed
    spelling: str                  # after expansion and cleaning ("" if nothing Greek is left)
    segments: tuple[str, ...]      # () if the spelling cannot be converted
    is_stem: bool                  # printed with a hyphen at either end
    error: str = ""


def read_rows(path: str | Path) -> list[dict[str, str]]:
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def validate_rows(path: str | Path) -> list[str]:
    errors: list[str] = []
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames != COLUMNS:
            return [f"{path}: header must be exactly: {','.join(COLUMNS)}"]
        last: dict[str, int] = {}
        for line, row in enumerate(reader, start=2):
            where = f"{path}:{line}"
            if None in row or any(v is None for v in row.values()):
                errors.append(f"{where}: wrong number of fields")
                continue
            if not _SECTION.match(row["section"]):
                errors.append(f"{where}: bad section {row['section']!r}")
            if not row["page"].isdigit() or not 1 <= int(row["page"]) <= 44:
                errors.append(f"{where}: page must be a number from 1 to 44")
            if not row["item"].isdigit():
                errors.append(f"{where}: item must be a number")
            else:
                expected = last.get(row["section"], 0) + 1
                if int(row["item"]) != expected:
                    errors.append(f"{where}: item should be {expected} (running number within the section)")
                last[row["section"]] = int(row["item"])
            if row["kind"] not in KINDS:
                errors.append(f"{where}: kind must be one of {sorted(KINDS)}")
            if row["doubt"] not in {"0", "1"}:
                errors.append(f"{where}: doubt must be 0 or 1")
            text = row["text"]
            if not text.strip():
                errors.append(f"{where}: empty text")
            if text != unicodedata.normalize("NFC", text):
                errors.append(f"{where}: text is not in NFC")
            if row["kind"] == "example" and not _GREEK.search(text):
                errors.append(f"{where}: an example must contain Greek")
    return errors


def _expand_parentheses(text: str) -> list[str]:
    """βλέν(ν)α gives βλένα and βλέννα. At most three optional parts are expanded."""
    parts = re.split(r"(\([^()]*\))", text)
    optional = [i for i, p in enumerate(parts) if p.startswith("(") and p.endswith(")")]
    if not optional:
        return [text]
    if len(optional) > 3:
        optional = optional[:3]
    out = []
    for choice in itertools.product([False, True], repeat=len(optional)):
        keep = dict(zip(optional, choice))
        built = "".join(
            (p[1:-1] if keep.get(i, True) else "") if i in keep else p
            for i, p in enumerate(parts)
        )
        out.append(built)
    return out


def _clean(token: str) -> tuple[str, bool]:
    token = token.strip()
    is_stem = token.startswith("-") or token.endswith("-")
    token = token.strip("-")
    token = token.replace("*", "").replace("?", "").replace("-", "")
    # keep only Greek letters and combining marks
    kept = "".join(ch for ch in unicodedata.normalize("NFD", token)
                   if _GREEK.match(ch) or unicodedata.combining(ch))
    return unicodedata.normalize("NFC", kept), is_stem


def _letters(word: str) -> int:
    return sum(1 for ch in unicodedata.normalize("NFD", word) if ch.isalpha())


def parse_group(text: str) -> list[Form]:
    """Split one printed example group into forms.

    Members are separated by "/" or ":". Inside a member, text after the first
    space that starts with a hyphen (a genitive ending such as "-γγος") is
    dropped. Optional letters in parentheses give one form with and one without.
    A whole form in parentheses after a space, as in "X (Y)", is a further
    member of the group (red-team finding R-002 F9: these used to be dropped).
    """
    forms: list[Form] = []
    members: list[str] = []
    for member in re.split(r"[/:]", text):
        asides = re.findall(r"(?<=\s)\(([^()]*)\)", member)
        members.append(re.sub(r"(?<=\s)\([^()]*\)", " ", member))
        for aside in asides:
            # a single letter in parentheses is a note on a sound, not a form
            members.extend(w for w in re.split(r"[\s,;]+", aside)
                           if not w.startswith("-") and _letters(w) >= 2)
    for member in members:
        member = member.strip()
        if not member:
            continue
        member = re.sub(r"\s+-\S+", "", member)          # drop "-γγος" style endings
        words = member.split()
        if not words:
            continue
        head = words[0]
        if not _GREEK.search(head.replace("(", "").replace(")", "")):
            greek_words = [w for w in words if _GREEK.search(w)]
            if not greek_words:
                continue
            head = greek_words[0]
        for variant in _expand_parentheses(head):
            spelling, is_stem = _clean(variant)
            if not spelling:
                continue
            try:
                segs, err = to_segments(spelling), ""
            except ValueError as exc:
                segs, err = (), str(exc)
            form = Form(raw=member, spelling=spelling, segments=segs, is_stem=is_stem, error=err)
            if form not in forms:
                forms.append(form)
    return forms
