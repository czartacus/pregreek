"""Ancient Greek spelling conversion (task T-007).

Three spellings of one word are handled: beta code, polytonic Unicode, and a
tuple of sound segments.  Internally everything is worked on in decomposed
Unicode (NFD) so that accents, breathings, diaeresis, iota subscript, macron
and breve are handled uniformly; results are returned in NFC.

Choices made where the task card is silent (see also the build report):

* Marks are collected per letter as a set, so the order in which combining
  marks appear in the input does not matter.
* A diaeresis on the FIRST vowel of a pair does not block a diphthong; only a
  diaeresis on the second vowel does (as the card says).  The canonical
  spelling uses this to write ("a", "ui") as αϋι and ("a", "u", "i") as αϋϊ.
* A diphthong is read greedily from left to right, so a vowel that has been
  used as the second half of a diphthong cannot start another one.
* A macron on either vowel, or an iota subscript on the first, means the pair
  is not a diphthong.  A breve is ignored everywhere.
* to_greek raises ValueError for tuples that no word could produce and that
  would not survive a round trip: "h" not directly before a vowel segment,
  "ŋ" not before a velar segment, "g" before a velar segment.
"""
import unicodedata

__all__ = ["SEGMENTS", "beta_to_unicode", "normalise", "to_segments", "to_greek"]

SEGMENTS = (
    "a", "ā", "b", "g", "ŋ", "d", "e", "zd", "ē", "th", "i", "ī", "k", "l",
    "m", "n", "ks", "o", "p", "r", "s", "t", "u", "ū", "ph", "kh", "ps", "ō",
    "w", "h",
    "ai", "ei", "oi", "ui", "au", "eu", "ou", "ēu", "ōu",
    "āi", "ēi", "ōi",
)

# ---------------------------------------------------------------- marks

_MARK_OF = {
    "̀": "grave", "́": "acute", "͂": "circ",
    "̓": "smooth", "̓": "smooth", "̔": "rough",
    "̈": "dia", "ͅ": "sub", "̄": "macron", "̆": "breve",
}
_CHAR_OF = {
    "macron": "̄", "breve": "̆", "smooth": "̓",
    "rough": "̔", "dia": "̈", "grave": "̀",
    "acute": "́", "circ": "͂", "sub": "ͅ",
}
# Order in which marks are written.  It is chosen so that NFC composes
# breathing+accent (ἄ), diaeresis+accent (ΐ) and accent+subscript (ᾴ).
_ORDER = ("macron", "breve", "smooth", "rough", "dia", "grave", "acute",
          "circ", "sub")
_GROUP = {"smooth": "b", "rough": "b", "acute": "a", "grave": "a",
          "circ": "a", "macron": "l", "breve": "l", "dia": "d", "sub": "s"}
_ACCENTS = {"grave", "acute", "circ"}

_VOWELS = "αεηιουω"
_CONS = {
    "β": "b", "γ": "g", "δ": "d", "ζ": "zd", "θ": "th", "κ": "k", "λ": "l",
    "μ": "m", "ν": "n", "ξ": "ks", "π": "p", "ρ": "r", "σ": "s", "ς": "s",
    "ϲ": "s", "τ": "t", "φ": "ph", "χ": "kh", "ψ": "ps", "ϝ": "w",
}
_DIPH = {
    ("α", "ι"): "ai", ("ε", "ι"): "ei", ("ο", "ι"): "oi", ("υ", "ι"): "ui",
    ("α", "υ"): "au", ("ε", "υ"): "eu", ("ο", "υ"): "ou", ("η", "υ"): "ēu",
    ("ω", "υ"): "ōu",
}
_VELAR_LETTERS = "γκχξ"
_VELAR_SEGS = {"g", "ŋ", "k", "kh", "ks"}
_BREAK = {"smooth", "rough", "macron", "sub"} | _ACCENTS  # on the first vowel


def _add_mark(marks, mark):
    if mark in marks or any(_GROUP[m] == _GROUP[mark] for m in marks):
        raise ValueError("conflicting or repeated mark: %r" % mark)
    marks.add(mark)


def _write(base, marks):
    return base + "".join(_CHAR_OF[m] for m in _ORDER if m in marks)


# ---------------------------------------------------------------- beta code

_BETA_LETTERS = {
    "a": "α", "b": "β", "g": "γ", "d": "δ", "e": "ε", "z": "ζ", "h": "η",
    "q": "θ", "i": "ι", "k": "κ", "l": "λ", "m": "μ", "n": "ν", "c": "ξ",
    "o": "ο", "p": "π", "r": "ρ", "s": "σ", "t": "τ", "u": "υ", "f": "φ",
    "x": "χ", "y": "ψ", "w": "ω", "v": "ϝ",
}
_BETA_MARKS = {
    ")": "smooth", "(": "rough", "/": "acute", "\\": "grave", "=": "circ",
    "+": "dia", "|": "sub", "_": "macron", "^": "breve",
}


def beta_to_unicode(beta):
    """Beta code to polytonic Unicode (NFC).

    Marks may stand before the letter (after "*") or after it.  A lower-case
    "s" at the end of the word becomes ς.  The empty string gives "".
    """
    if not isinstance(beta, str):
        raise ValueError("beta code must be a string")
    toks = []  # [greek letter, marks, capital, is_plain_s]
    i, n = 0, len(beta)
    while i < n:
        c = beta[i]
        marks = set()
        if c == "*":
            i += 1
            while i < n and beta[i] in _BETA_MARKS:
                _add_mark(marks, _BETA_MARKS[beta[i]])
                i += 1
            if i >= n or beta[i] not in _BETA_LETTERS:
                raise ValueError("'*' must be followed by a letter")
            tok = [_BETA_LETTERS[beta[i]], marks, True, False]
        elif c in _BETA_LETTERS:
            tok = [_BETA_LETTERS[c], marks, False, c == "s"]
        elif c == "ς":
            tok = ["ς", marks, False, False]
        else:
            raise ValueError("invalid beta code character %r" % c)
        i += 1
        while i < n and beta[i] in _BETA_MARKS:
            _add_mark(marks, _BETA_MARKS[beta[i]])
            i += 1
        toks.append(tok)
    out = []
    for k, (letter, marks, cap, plain_s) in enumerate(toks):
        if plain_s and k == len(toks) - 1:
            letter = "ς"
        if cap:
            letter = letter.upper()
        out.append(_write(letter, marks))
    return unicodedata.normalize("NFC", "".join(out))


# ---------------------------------------------------------------- Greek reading

def _letters(greek):
    """Split a word into [(lower-case base letter, frozenset(marks)), ...]."""
    if not isinstance(greek, str) or not greek:
        raise ValueError("empty word")
    out = []
    for ch in unicodedata.normalize("NFD", greek):
        mark = _MARK_OF.get(ch)
        if mark is not None:
            if not out:
                raise ValueError("mark without a letter")
            _add_mark(out[-1][1], mark)
            continue
        low = ch.lower()
        if len(low) != 1 or (low not in _CONS and low not in _VOWELS):
            raise ValueError("not a Greek letter: %r" % ch)
        out.append((low, set()))
    return [(b, frozenset(m)) for b, m in out]


def _validate(base, marks):
    if base in _VOWELS:
        if "macron" in marks and base not in "αιυ":
            raise ValueError("macron on %s" % base)
        if "breve" in marks and base not in "αιυεο":
            raise ValueError("breve on %s" % base)
        if "dia" in marks and base not in "ιυ":
            raise ValueError("diaeresis on %s" % base)
        if "sub" in marks and base not in "αηω":
            raise ValueError("iota subscript on %s" % base)
        if "sub" in marks and ("macron" in marks or "breve" in marks):
            raise ValueError("iota subscript with a length mark")
    elif base == "ρ":
        if marks - {"smooth", "rough"}:
            raise ValueError("only a breathing may stand on rho")
    elif marks:
        raise ValueError("marks on consonant %s" % base)


_MONO = {"α": "a", "ε": "e", "η": "ē", "ι": "i", "ο": "o", "υ": "u", "ω": "ō"}
_LONG = {"α": "ā", "ι": "ī", "υ": "ū"}
_SUB = {"α": "āi", "η": "ēi", "ω": "ōi"}


def _mono_segment(base, marks):
    if "sub" in marks:
        return _SUB[base]
    if "macron" in marks:
        return _LONG[base]
    # A circumflex can only stand on a long vowel, so on α ι υ it tells us the
    # length even where no macron is written (red-team report R-001, F8).
    if "circ" in marks and base in _LONG:
        if "breve" in marks:
            raise ValueError("circumflex on a vowel marked short: %s" % base)
        return _LONG[base]
    return _MONO[base]


def _forms_diphthong(l1, l2):
    (b1, m1), (b2, m2) = l1, l2
    if (b1, b2) not in _DIPH:
        return False
    if m1 & _BREAK:
        return False
    if m2 & {"dia", "macron"}:
        return False
    return True


def to_segments(greek):
    """Polytonic or canonical Greek spelling of one word to a segment tuple."""
    letters = _letters(greek)
    for b, m in letters:
        _validate(b, m)
    out = []
    i, n = 0, len(letters)
    while i < n:
        b, m = letters[i]
        if b in _VOWELS:
            if i + 1 < n and _forms_diphthong(letters[i], letters[i + 1]):
                b2, m2 = letters[i + 1]
                if "rough" in m2:
                    out.append("h")
                out.append(_DIPH[(b, b2)])
                i += 2
                continue
            if "rough" in m:
                out.append("h")
            out.append(_mono_segment(b, m))
        elif b == "γ":
            if i + 1 < n and letters[i + 1][0] in _VELAR_LETTERS:
                out.append("ŋ")
            else:
                out.append("g")
        else:
            out.append(_CONS[b])  # rough breathing on rho gives nothing
        i += 1
    return tuple(out)


# ---------------------------------------------------------------- Greek writing

_SEG_VOWEL = {
    "a": (("α", ()),), "ā": (("α", ("macron",)),), "āi": (("α", ("sub",)),),
    "e": (("ε", ()),), "ē": (("η", ()),), "ēi": (("η", ("sub",)),),
    "i": (("ι", ()),), "ī": (("ι", ("macron",)),),
    "o": (("ο", ()),), "ō": (("ω", ()),), "ōi": (("ω", ("sub",)),),
    "u": (("υ", ()),), "ū": (("υ", ("macron",)),),
}
for _pair, _seg in _DIPH.items():
    _SEG_VOWEL[_seg] = ((_pair[0], ()), (_pair[1], ()))
_SEG_CONS = {
    "b": "β", "g": "γ", "ŋ": "γ", "d": "δ", "zd": "ζ", "th": "θ", "k": "κ",
    "l": "λ", "m": "μ", "n": "ν", "ks": "ξ", "p": "π", "r": "ρ", "t": "τ",
    "ph": "φ", "kh": "χ", "ps": "ψ", "w": "ϝ",
}
# Single plain vowel segments that can start a diphthong with the next vowel.
_FREE = {"a", "e", "o", "u", "ē", "ō"}


def to_greek(segments):
    """Segment tuple to the canonical spelling (NFC)."""
    segs = list(segments)
    if not segs:
        raise ValueError("empty segment sequence")
    for s in segs:
        if s not in SEGMENTS:
            raise ValueError("unknown segment %r" % (s,))
    out = []
    pending_h = False
    prev_free = None  # base letter of a directly preceding free vowel
    last = len(segs) - 1
    for idx, seg in enumerate(segs):
        if seg == "h":
            if pending_h:
                raise ValueError("two 'h' in a row")
            pending_h = True
            continue
        if seg in _SEG_VOWEL:
            ls = [[b, set(m)] for b, m in _SEG_VOWEL[seg]]
            if pending_h:
                ls[-1][1].add("rough")
            first = ls[0]
            if (prev_free is not None and (prev_free, first[0]) in _DIPH
                    and "macron" not in first[1]):
                first[1].add("dia")
            prev_free = first[0] if (seg in _FREE and not pending_h) else None
            pending_h = False
            out.extend(_write(b, m) for b, m in ls)
            continue
        if pending_h:
            raise ValueError("'h' must stand before a vowel segment")
        prev_free = None
        nxt = segs[idx + 1] if idx < last else None
        if seg == "ŋ" and nxt not in _VELAR_SEGS:
            raise ValueError("'ŋ' must stand before a velar")
        if seg == "g" and nxt in _VELAR_SEGS:
            raise ValueError("'g' before a velar must be written 'ŋ'")
        if seg == "s":
            out.append("ς" if idx == last else "σ")
        else:
            out.append(_SEG_CONS[seg])
    if pending_h:
        raise ValueError("'h' must stand before a vowel segment")
    return unicodedata.normalize("NFC", "".join(out))


def normalise(greek):
    """Canonical spelling of a word (NFC)."""
    return to_greek(to_segments(greek))
