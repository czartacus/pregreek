"""Builds rules/beekes2007.json and rules/beekes2007-notes.md (task T-013).

Source: Beekes, Pre-Greek (third version, 2007), sections B3, B4, 5.1-5.13, 6.1-6.5.
Formulas in segment names only. Extended rules carry the name prefix "x:".
"""
import sys
from collections import OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from pregreek.greek import SEGMENTS  # noqa: E402
from pregreek.rewrite import Rewrite, RewriteSet, dump  # noqa: E402

RULES: list[Rewrite] = []
NAMES: set[str] = set()


def S(text):
    return tuple(text.split())


def add(section, left, right, ext=False, name=None, **kw):
    left = S(left) if isinstance(left, str) else tuple(left)
    right = S(right) if isinstance(right, str) else tuple(right)
    if name is None:
        name = f"{section} {' '.join(left)}/{' '.join(right)}"
    else:
        name = f"{section} {name}"
    if ext:
        name = "x:" + name
    assert name not in NAMES, name
    NAMES.add(name)
    RULES.append(Rewrite(name, left, right, section=section, **kw))


LAB, DEN, VEL = ("p", "b", "ph"), ("t", "d", "th"), ("k", "g", "kh")
STOPS = LAB + DEN + VEL
VOICED = {"p": "b", "t": "d", "k": "g"}
ASP = {"p": "ph", "t": "th", "k": "kh"}
SHORT = ("a", "e", "i", "o", "u")
MONO = ("a", "ā", "e", "ē", "i", "ī", "o", "ō", "u", "ū")
DIPH = ("ai", "ei", "oi", "ui", "au", "eu", "ou", "ēu", "ōu", "āi", "ēi", "ōi")


def pairs(series):
    return [(series[0], series[1]), (series[0], series[2]), (series[1], series[2])]


# ---------------------------------------------------------------- B3 prothetic vowel (p.13)
for v in ("a", "e", "o", "i", "ē", "ai"):
    add("B3", (), (v,), name=f"+{v} initial", position="initial")
for x, y in (("a", "o"), ("a", "e"), ("a", "ē"), ("a", "ai"), ("o", "ai")):
    add("B3", (x,), (y,), position="initial")

# ---------------------------------------------------------------- B4 s mobile (pp.13-14)
add("B4", (), ("s",), name="+s initial before voiceless stop, aspirate or m", position="initial",
    before=frozenset({"p", "t", "k", "ph", "th", "kh", "m"}))
add("B4", (), ("s",), ext=True, name="+s initial before voiced stop", position="initial",
    before=frozenset({"b", "d", "g"}))
for v in ("a", "e", "o", "i", "ē", "ai"):
    add("B4", (v, "s"), (), ext=True, name=f"{v} s/0 initial (prothetic vowel before s mobile)",
        position="initial")

# ---------------------------------------------------------------- 5.1
for series in (LAB, DEN, VEL):
    for x, y in pairs(series):
        add("5.1", (x,), (y,))

# ---------------------------------------------------------------- 5.2 prenasalization
for nasal, series, place in (("m", LAB, "labial"), ("n", DEN, "dental"), ("ŋ", VEL, "velar")):
    add("5.2", (), (nasal,), name=f"+{nasal} before {place}", before=frozenset(series))
for st, nasal, v, a in (("p", "m", "b", "ph"), ("t", "n", "d", "th"), ("k", "ŋ", "g", "kh")):
    add("5.2", (st,), (nasal, v), ext=True)
    add("5.2", (st,), (nasal, a), ext=True)

# ---------------------------------------------------------------- 5.3 nasalization
for st in DEN:
    add("5.3", (st,), ("n",))
for st in VEL:
    add("5.3", (st,), ("ŋ",), ext=True)

# ---------------------------------------------------------------- 5.4 labials, m and w
for st in LAB:
    add("5.4", (st,), ("m",))
for st in LAB:
    add("5.4", (st,), ("w",))
add("5.4", ("m",), ("w",))
add("5.4", ("m",), (), ext=True, name="m/0")
# T-017 item 1: the section states labial stop / w and m / w; zero and u as the Greek reflex of w are
# the encoder's extension (the author says w is mostly not written, but only in the m / w paragraph).
for st in LAB:
    add("5.4", (st,), (), ext=True, name=f"{st}/0")
# T-017 round 2: a diphthong is one segment, so labial / u cannot match; vowel + labial against diphthong.
for v, dip in (("a", "au"), ("e", "eu"), ("o", "ou")):
    for lab in ("p", "b", "ph", "m"):
        add("5.4", (v, lab), (dip,), ext=True)

# ---------------------------------------------------------------- 5.5 table
T55 = [("1a", "p", "p t"), ("1b", "k", "k t"), ("2a", "p", "ps"), ("3b", "k", "s k"),
       ("4a", "p t", "ps"), ("4b", "k t", "ks"), ("5b", "k t", "s k"), ("7b", "ks", "s s"),
       ("8b", "s k", "s s"), ("8c", "k", "s s"), ("9", "t", "s s"), ("10", "t", "s t"),
       ("11", "s s", "s t")]
T55_PAREN = [("3a", "p", "s p"), ("6a", "ps", "s p"), ("6b", "ks", "s k"), ("11", "t t", "s t")]


def conv(seq, table):
    return tuple(table.get(s, s) for s in seq)


for label, l, r in T55:
    add(f"5.5.{label}", l, r)
for label, l, r in T55_PAREN:
    add(f"5.5.{label}", l, r, ext=True)
for label, l, r in T55 + T55_PAREN:
    for table in (VOICED, ASP):
        L, R = conv(S(l), table), conv(S(r), table)
        if (L, R) != (S(l), S(r)):
            add(f"5.5.{label}", L, R, ext=True)
add("5.5.9", "t t", "s s", ext=True)
add("5.5.9", "t", "s", ext=True)

# ---------------------------------------------------------------- 5.6 table
for x, y in (("k", "p"), ("k", "b"), ("k", "t"), ("k", "d"), ("p", "t"), ("g", "b"), ("g", "d"),
             ("b", "d"), ("kh", "ph"), ("ph", "th"), ("kh", "th")):
    add("5.6", (x,), (y,))

# ---------------------------------------------------------------- 5.7
for x in ("d", "t", "th", "n"):
    add("5.7.1", (x,), ("l",))
for x in ("d", "n"):
    add("5.7.2", (x,), ("r",))
add("5.7.3", ("l",), ("r",))
for x in ("t", "th"):
    add("5.7.2", (x,), ("r",), ext=True)

# ---------------------------------------------------------------- 5.8
add("5.8", ("n",), ("n", "n"))
add("5.8", ("l",), ("l", "l"))
add("5.8", ("s",), ("s", "s"), ext=True)
add("5.8", ("t",), ("t", "t"), ext=True)

# ---------------------------------------------------------------- 5.9
add("5.9", (), ("s",), name="+s initial", position="initial")
add("5.9", (), ("s",), ext=True, name="+s any position")
add("5.9", ("s",), ("h",), ext=True, position="initial")

# ---------------------------------------------------------------- 5.10
for x in ("k", "g", "t", "d"):
    add("5.10", (), (x,), name=f"+{x} initial", position="initial")
for x in ("kh", "th"):
    add("5.10", (), (x,), ext=True, name=f"+{x} initial", position="initial")
INLAUT = frozenset(SEGMENTS)
for x in DEN:
    add("5.10", (), (x,), name=f"+{x} inlaut", before=INLAUT, after=INLAUT)

# ---------------------------------------------------------------- 5.11
for x in ("n", "l"):
    add("5.11", (), (x,), name=f"+{x} initial", position="initial")

# ---------------------------------------------------------------- 5.12 metathesis (adjacent only)
for liq in ("r", "l"):
    for v in MONO:
        add("5.12", (v, liq), (liq, v))
    for v in DIPH:
        add("5.12", (v, liq), (liq, v), ext=True)
    for c in STOPS + ("m", "n", "s"):
        add("5.12", (c, liq), (liq, c), ext=True)

# ---------------------------------------------------------------- 5.13
add("5.13.1", "b d", "b r")
add("5.13.1", "b d", "b l")
add("5.13.1", "g d", "d", position="initial")
add("5.13.1", "d n", "g n")
add("5.13.1", "k m", "m", position="initial")
add("5.13.1", "ps", "s", position="initial")
add("5.13.2", ("a",), ("o",), before=frozenset({"u"}))

# ---------------------------------------------------------------- 6.1 single vowels
V61 = [("1a", "a", "e"), ("1b", "a", "o"), ("1c", "a", "ai"), ("1d", "a", "au"), ("1e", "a", "ō"),
       ("1f", "ai", "ei"), ("1g", "au", "eu"), ("1h", "au", "ō"), ("1h", "au", "o"),
       ("1i", "ā", "ai"), ("1j", "āi", "ā"),
       ("2b", "e", "i"), ("2c", "e", "u"), ("2c", "i", "u"), ("2d", "e", "eu"), ("2f", "ei", "ē"),
       ("2i", "e", "ē"), ("2j", "ē", "i"),
       ("3b", "o", "i"), ("3c", "o", "u"), ("3d", "o", "ou"), ("3e", "o", "ō"), ("3f", "oi", "u"),
       ("3g", "oi", "ou"), ("3h", "ou", "u"), ("3i", "ou", "ō"), ("3j", "ō", "ē"), ("3k", "ō", "u"),
       ("3l", "o", "e")]
for label, x, y in V61:
    add(f"6.1.{label}", (x,), (y,))

# ---------------------------------------------------------------- 6.2
add("6.2", ("i",), ("ī",))
add("6.2", ("u",), ("ū",))
# T-017 item 4: a/ā is not stated (the text names i/u and refers to e/ē, o/ō, already in 6.1): extended.
add("6.2", ("a",), ("ā",), ext=True)
CONS62 = ("b", "d", "g", "p", "t", "k", "ph", "th", "kh", "s", "m", "n", "l", "r")
for v, lv in (("a", "ā"), ("i", "ī"), ("u", "ū")):
    for c in ("s", "l", "m", "n", "r"):
        add("6.2", (v, c, c), (lv, c))
# T-017 round 2: the general schema short + CC / long + C is NOT spelled out (see notes).

# ---------------------------------------------------------------- 6.5
STOPSET, RESSET = frozenset(STOPS), frozenset({"l", "m", "n", "r"})
for v in SHORT:
    add("6.5", (), (v,), name=f"+{v} between stop and resonant", after=STOPSET, before=RESSET)
    # T-017 item 5: "between a stop and a resonant" does not fix the order: both orders are literal.
    add("6.5", (), (v,), name=f"+{v} between resonant and stop", after=RESSET, before=STOPSET)
    add("6.5", (), (v,), ext=True, name=f"+{v} any position")


# ================================================================ write
def top(section):
    parts = section.split(".")
    return section if section[0] == "B" else ".".join(parts[:2])


if __name__ == "__main__":
    dump(RewriteSet("beekes2007", tuple(RULES)), ROOT / "rules" / "beekes2007.json")

    counts = OrderedDict()
    for r in RULES:
        c = counts.setdefault(top(r.section), [0, 0])
        c[1 if r.name.startswith("x:") else 0] += 1
    for k, (a, b) in counts.items():
        print(k, "literal", a, "extended", b)
    print("total", len(RULES))

    # notes
    PAGE = {"B3": "13", "B4": "13-14", "5.1": "14", "5.2": "14", "5.3": "14-15", "5.4": "15",
            "5.5": "15-18", "5.6": "18", "5.7": "18", "5.8": "19", "5.9": "19", "5.10": "19",
            "5.11": "19", "5.12": "19-20", "5.13": "20", "6.1": "21-22", "6.2": "23", "6.3": "23",
            "6.4": "23", "6.5": "23"}
    LEFT = {
        "B3": "no rule for u (author gives zero cases); no combined prothetic-vowel plus other change",
        "B4": "s before liquids and n not encoded (author excludes them); voiced stops only as extended",
        "5.1": "none",
        "5.2": "none; stop-plus-voiced/aspirate readings are extended (author says nasal is often followed by voiced stop, aspirate also found)",
        "5.3": "labials not repeated here (author defers them to 5.4); velar rules extended since the author says velar nasal spelling is ambiguous",
        "5.4": "development of w to b (author's speculation) and reconstruction remarks not encoded; m/0 is an extended reading; labial/0 and vowel+labial against diphthong are extended readings (T-017); m/0 is extended",
        "5.5": "metathesis explanation (t k to k t) not a stated alternation; no rule where the table is blank (2b, 5a, 7a, 8a, 9-11 labials/velars); 6a, 6b, 3a and tt/st (parenthesised) extended",
        "5.6": "voice-mismatched pairs not stated; labio-velar remark not encoded",
        "5.7": "t/r, th/r extended (heading says dentals, formulas name d and n only); bracketed remark on dental fricative not encoded",
        "5.8": "s/ss and t/tt are only cross-referenced to 5.5 (not duplicated as literal); encoded as extended",
        "5.9": "s before consonant is B4 (not repeated); extended s/h initial added by coordinator: a form that lost initial s before u is written with h, so the format needs it to relate such a pair (essay states s against zero, not s against h); remarks on a particular p-word and a name not encoded; no aspiration alternation is stated or exemplified on pages 13-23, so initial-position vowel rules do not apply to a vowel that follows an initial h (known limit, T-017)",
        "5.10": "uvular explanation not encoded; kh and th initial extended",
        "5.11": "one alternation of a different type (g n against k) is only an example, left out; palatal n, l remark not encoded",
        "5.12": "aspiration shift left out as per card; metathesis not between adjacent segments left out; diphthong and consonant-swap versions are extended; s p / ps and s k / ks are in 5.5, not repeated",
        "5.13": "ps to s p marked with a question mark, left out; sound-change statements encoded as bidirectional alternations",
        "6.1": "1j: the mark under the first vowel is small in the print and was read as an iota subscript (ai-bar against a-bar) by the coordinator after two transcribers disagreed; see-under headings (2a, 2e, 2g, 2h, 3a) not repeated; 6.1.4 (i/u) and 6.1.5 (u/e) duplicate pairs stated at 2c, left out; diphthong summary list duplicates 1f, 1g, 1h, 3f, 3g, 3h, 3i, left out",
        "6.2": "o/ō and e/ē already stated in 6.1 (3e, 2i), not repeated; a/ā is extended (T-017: not stated); short plus double consonant against long plus single is literal for equal consonants only (s l m n r; promoted after R-003); the general schema, which the source gives tentatively and without limit on the consonants, is deliberately NOT spelled out (T-017 decision: it would swamp the rule list, and the two printed examples are reachable in two steps by a length rule plus the s-plus-stop row of 5.5 or the single/double rule of 5.8)",
        "6.3": "all pairs repeat 6.1 headings; no new rule",
        "6.4": "heading has a question mark and states sequences, not an alternation; left out",
        "6.5": "vowel not specified by the author: short vowels taken as literal, both orders of stop and resonant literal (T-017), unrestricted position extended",
    }
    DESC = {}
    rows = []
    bytop = OrderedDict((k, {"L": [], "X": []}) for k in PAGE)
    for r in RULES:
        t = top(r.section)
        body = r.name[2:] if r.name.startswith("x:") else r.name
        bytop[t]["X" if r.name.startswith("x:") else "L"].append(body)
    lines = ["# Notes on beekes2007.json (T-013)", "",
             "Rule format 2. Extended rules have the name prefix x:. Formulas are in segment names; "
             "the left-out column gives reasons in my own words.", "",
             "| Section | Page | Encoded (literal; then extended after EXT:) | Literal | Extended | Left out and why |",
             "|---|---|---|---|---|---|"]
    for k, d in bytop.items():
        lit = "; ".join(d["L"]) or "-"
        ext = "; ".join(d["X"])
        cell = lit + (" EXT: " + ext if ext else "")
        lines.append(f"| {k} | {PAGE[k]} | {cell} | {len(d['L'])} | {len(d['X'])} | {LEFT[k]} |")
    lines += ["", "Not covered: section 5.14 (excluded by the card)."]
    AMEND = [
        "", "## Amendments after R-002 (T-017)", "",
        "| Item | Section, page | What the source states | What was changed | Rule names |",
        "|---|---|---|---|---|",
        "| 1 | 5.4, p. 15 | Three interchanges are stated: labial stop / m, labial stop / w, m / w. The remark that Greek mostly does not write w, so that zero is found, stands in the m / w paragraph only; no labial stop against zero or against u is stated. | Kept the literal rules; added labial/zero as extended. Labial/u cannot match because a diphthong is one segment, so vowel + labial against diphthong (a, e, o with au, eu, ou; labials p, b, ph, m) is extended instead. m/0 already exists as extended (x:5.4 m/0), not literal. | unchanged: 5.4 p/w, b/w, ph/w, m/w, x:5.4 m/0. added: x:5.4 p/0, b/0, ph/0; x:5.4 a p/au, a b/au, a ph/au, a m/au, e p/eu, e b/eu, e ph/eu, e m/eu, o p/ou, o b/ou, o ph/ou, o m/ou |",
        "| 2 | 5.9 p. 19; also 5.4 p. 15, B3 p. 13 | Only s / zero is stated. No alternation of aspiration is stated or exemplified on pages 13-23: the examples show a rough breathing where the other form has s (5.9) or m (5.4), never two forms differing in breathing alone. | No h/0 rule added. Known limit: initial-position vowel rules do not apply to a vowel after an initial h. | unchanged: x:5.9 s/h |",
        "| 3 | 6.1 item 1i, p. 21 | The formula is printed with long a against ai (macron on the first letter); checked at 400 dpi. The three examples under it show the Attic-Ionic long e, which is the author's own presentation of long a (6.3 also states ai against long a). 1j is printed as a with a mark below against long a, read as before. | No change: the encoding matches the printed formula and the red team's reading of the formula is not borne out. The examples are not a stated alternation, so no e-bar/ai rule was added. | unchanged: 6.1.1i ā/ai |",
        "| 4 | 6.2, p. 23 | Stated: long against short i and u is frequent; e/ē and o/ō only mentioned as rare (already 6.1 2i, 3e). a/ā is not stated in the text. Short + CC against long + C is given tentatively, with no restriction to equal consonants and no statement of which consonant remains. | Added x:6.2 a/ā. The general schema is NOT spelled out (decision: for any consonants it would swamp the rule list, and its two printed examples are reachable in two steps by a length rule plus the s-plus-stop row of 5.5 or the single/double rule). The 15 equal-consonant extended rules and literal i/ī, u/ū stay. | added: x:6.2 a/ā. unchanged: 6.2 i/ī, u/ū, x:6.2 V C C/LV C (15) |",
        "| 5 | 6.5, p. 23 | The place is given as a vowel between a stop and a resonant, in that wording, with no order stated (the examples show both orders, but they are not the basis). | Added the reverse order as literal, since the wording does not fix the order. | added: 6.5 +a, +e, +i, +o, +u between resonant and stop. unchanged: 6.5 +V between stop and resonant, x:6.5 +V any position |",
        "| 6 | 5.13 item 2, p. 20 | States a to o before a following u. 6.1 1b states a/o with no condition, so 5.13.2 is covered by 6.1.1b (the red team's dead-code remark is right). Both are stated, so the rule is kept. The word 'following' does not say the u is adjacent; the encoded rule needs the u immediately after (the encoder's reading, narrower than the source). | No change; duplication noted. | unchanged: 5.13.2 a/o, 6.1.1b a/o |",
        "| 7 | B3, p. 13 | B3 defines the prothetic vowel as an initial vowel present or absent, and then says that a varies with o, e, ai (and that o, e, ē, ai interchange with a). The interchange sentences themselves do not say 'word-initial'. The restriction to initial position follows from the definition of the prothetic vowel but is the encoder's reading for the vowel/vowel rules. | No change; noted. | unchanged: B3 a/o, a/e, a/ē, a/ai, o/ai (position initial) |",
        "",
        "## Amendments after R-003", "",
        "| Section | Change |", "|---|---|",
        "| 6.2 | The 15 equal-consonant rules (short vowel a, i, u plus double s, l, m, n, r against long vowel plus single) were promoted from extended to literal: the stated schema is exemplified by an equal-consonant pair. Sides and conditions unchanged. The general unequal-consonant schema remains not spelled out. |",
        "| 5.4 | The aspiration pair (one form with a rough breathing) remains unreproduced, by decision. |",
        "",
        "Noticed, not changed: the 6.1 summary list and 6.3 are consistent with 6.1; 5.13.1 contains one entry (ps to s p) left out as in T-013. No plain error found beyond the above.",
    ]
    lines += AMEND
    (ROOT / "rules" / "beekes2007-notes.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
