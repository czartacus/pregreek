"""Builder's own tests for pregreek.greek (task T-007)."""
import unicodedata

import pytest

from pregreek.greek import (SEGMENTS, beta_to_unicode, normalise, to_greek,
                            to_segments)


def nfc(s):
    return unicodedata.normalize("NFC", s)


WORDS = """
λόγος ἄνθρωπος θάλασσα ψυχή ξένος ζεῦγος ὁδός ῥόδον ἄγγελος ἄγκυρα ἔγχος
σφίγξ αἴξ οἶκος εὑρίσκω υἱός ἅγιος ἀίδηλος παῖς πάϊς ἀϋτή ᾠδή ῥᾴδιος ἐκσῴζω
νύξ λαβύρινθος πύρρος Ἀχιλλεύς Ἑλλήν Ζεύς
αὐτός εὐθύς οὐρανός ναῦς βασιλεύς νοῦς παιδεία ποιέω ἀεί ἀΐδιος ὀΐω
Μωϋσῆς προϋπάρχω ἄυλος αἱρέω οἷος εἷς οὗτος αὑτός ηὔξησα ηὗρον ωὑτός
ὕδωρ ἡμέρα ἵππος ῥήτωρ ὥρα ᾅδης ᾄδω θεῷ ψυχῇ τιμῇ ζῷον ᾗ ᾧ ᾆσμα
φάλαγξ λάρυγξ σάλπιγξ ἀνάγκη συγγενής ἐγκώμιον λόγχη ἄγχω κήρυξ ψευδής
ξίφος πρᾶξις ὄνυξ Ἑλλάς ὄρνις φθόγγος πνεῦμα ὕμνος μοῦσα βίος κόσμος
φιλοσοφία ἀλήθεια δαίμων ῥίζα πῦρ ῥώμη ἁρμονία σῶμα τρόπος ἰχθύς οἰκία
εἰρήνη Ἀθῆναι Ὅμηρος δῖος ϝοῖκος ϝέργον χώρᾱ φῡλή λῑθος μοῦσᾰ ἔγγυς
ἄρκτος ἄξων κτείνω ὀφθαλμός χειρός ψῆφος μήτηρ πατρός ὄμμα ἔλαιον χαίρω
ἀγγελία ἐλπίς κύων ἐγώ σύ ἡμεῖς ὑμεῖς Ἀΐδης ὑϊός ἁϊ
""".split()

CANONICAL = {
    "λόγος": "λογος", "πάϊς": "παϊς", "πάις": "παϊς", "ἀίδηλος": "αϊδηλος",
    "ἄυλος": "αϋλος", "Μωϋσῆς": "μωϋσης", "ᾅδης": "ᾁδης", "ἀεί": "αει",
    "ἁϊ": "ἁι", "ῥᾴδιος": "ρᾳδιος", "Ἀΐδης": "αϊδης", "ὑϊός": "ὑιος",
}

SEGMENTS_OF = {
    "ἀεί": ("a", "ei"),
    "ἄυλος": ("a", "u", "l", "o", "s"),
    "αὐλός": ("au", "l", "o", "s"),
    "εὕρισκον": ("h", "eu", "r", "i", "s", "k", "o", "n"),
    "Μωϋσῆς": ("m", "ō", "u", "s", "ē", "s"),
    "ἁϊ": ("h", "a", "i"),
    "ηὗρον": ("h", "ēu", "r", "o", "n"),
    "ωὑτός": ("h", "ōu", "t", "o", "s"),
    "ἀγγελία": ("a", "ŋ", "g", "e", "l", "i", "a"),
}


def test_enough_words():
    assert len(set(WORDS)) >= 60


@pytest.mark.parametrize("word", WORDS)
def test_round_trip_invariant(word):
    segs = to_segments(word)
    assert all(s in SEGMENTS for s in segs)
    assert to_greek(segs) == normalise(word)
    assert to_greek(segs) == nfc(to_greek(segs))
    # the canonical spelling is stable and reads back to the same segments
    assert normalise(normalise(word)) == normalise(word)
    assert to_segments(normalise(word)) == segs
    # and the segment tuple survives a trip through the spelling
    assert to_segments(to_greek(segs)) == segs


@pytest.mark.parametrize("word, canon", sorted(CANONICAL.items()))
def test_canonical_spelling(word, canon):
    assert nfc(normalise(word)) == nfc(canon)


@pytest.mark.parametrize("word, segs", sorted(SEGMENTS_OF.items()))
def test_known_segments(word, segs):
    assert to_segments(word) == segs


def test_every_letter_diphthong_and_subscript_is_covered():
    segs = {s for w in WORDS for s in to_segments(w)}
    for needed in ["a", "ā", "b", "g", "ŋ", "d", "e", "zd", "ē", "th", "i",
                   "ī", "k", "l", "m", "n", "ks", "o", "p", "r", "s", "t",
                   "u", "ū", "ph", "kh", "ps", "ō", "w", "h", "ai", "ei",
                   "oi", "ui", "au", "eu", "ou", "ēu", "ōu", "āi", "ēi",
                   "ōi"]:
        assert needed in segs, needed
    for velar in "γκχξ":
        assert any("γ" + velar in normalise(w) for w in WORDS), velar


def test_every_segment_round_trips_alone_or_in_context():
    for seg in SEGMENTS:
        if seg in ("h", "ŋ"):
            continue
        for ctx in [("t", seg, "t"), (seg,), ("t", seg)]:
            if seg == "g":
                continue
            assert to_segments(to_greek(ctx)) == ctx, ctx
    assert to_segments(to_greek(("g", "a"))) == ("g", "a")
    assert to_segments(to_greek(("a", "ŋ", "g", "e"))) == ("a", "ŋ", "g", "e")


def test_vowel_sequences_round_trip():
    singles = ["a", "e", "o", "u", "i", "ē", "ō", "ā", "ī", "ū"]
    pieces = singles + ["ai", "ei", "oi", "ui", "au", "eu", "ou", "ēu", "ōu",
                        "āi", "ēi", "ōi"]
    for h1 in ([], ["h"]):
        for x in pieces:
            for h2 in ([], ["h"]):
                for y in pieces:
                    segs = tuple(["t"] + h1 + [x] + h2 + [y] + ["t"])
                    assert to_segments(to_greek(segs)) == segs, segs
    for x in singles:
        for y in singles:
            for z in singles:
                segs = (x, y, z)
                assert to_segments(to_greek(segs)) == segs, segs


def test_diaeresis_only_where_needed():
    assert nfc(to_greek(("a", "i"))) == nfc("αϊ")
    assert nfc(to_greek(("ai",))) == "αι"
    assert nfc(to_greek(("h", "a", "i"))) == nfc("ἁι")
    assert nfc(to_greek(("a", "h", "i"))) == nfc("α\u03b9\u0314\u0308")
    assert nfc(to_greek(("o", "u", "i"))) == nfc("οϋϊ")
    assert nfc(to_greek(("ou", "i"))) == nfc("ουι")
    assert nfc(to_greek(("ō", "i"))) == nfc("ωι")
    assert nfc(to_greek(("ā", "i"))) == nfc("ᾱι")


def test_mark_order_and_case_do_not_matter():
    assert to_segments("ἄ") == to_segments("ά̓") == ("a",)
    assert to_segments("ΛΌΓΟΣ") == ("l", "o", "g", "o", "s")
    assert to_segments("ὝΙΟΣ") == ("h", "u", "i", "o", "s")
    assert to_segments("Ἅιδης") == ("h", "a", "i", "d", "ē", "s")
    assert to_segments("\u1f01\u03b9\u0308") == ("h", "a", "i")


def test_breve_is_dropped_and_macron_kept():
    assert nfc(normalise("μοῦσᾰ")) == "μουσα"
    assert nfc(normalise("φῡλή")) == nfc("φῡλη")
    assert to_segments("λῑθος") == ("l", "ī", "th", "o", "s")
    # a macron means long, so no diphthong
    assert to_segments("αῑ") == ("a", "ī")


def test_rho_breathing():
    assert to_segments("ῥόδον") == ("r", "o", "d", "o", "n")
    assert to_segments("ἄρρητος") == ("a", "r", "r", "ē", "t", "o", "s")
    assert to_segments("ἄῤῥητος") == ("a", "r", "r", "ē", "t", "o", "s")
    assert nfc(normalise("ἄῤῥητος")) == "αρρητος"


def test_beta_code():
    cases = {
        "lo/gos": "λόγος", "*)axilleu/s": "Ἀχιλλεύς", "*(ellh/n": "Ἑλλήν",
        "a(/gios": "ἅγιος", "a)/|dw": "ᾄδω", "pa/i+s": "πάϊς",
        "*s": "Σ", "": "", "a)i/dhlos": "ἀίδηλος", "mou=sa^": "μοῦσᾰ",
        "xw/ra_": "χώρᾱ", "vo/ikos": "ϝόικος", "*)=a": "Ἆ",
        "*)a|": "ᾼ".replace("ᾼ", "Ἀ\u0345"),
    }
    for beta, uni in cases.items():
        assert beta_to_unicode(beta) == nfc(uni), beta
    # marks before the letter after '*', in any order
    assert beta_to_unicode("*)/a") == nfc("Ἄ")
    assert beta_to_unicode("*/)a") == nfc("Ἄ")
    assert beta_to_unicode("*a)/") == nfc("Ἄ")
    assert beta_to_unicode("*(/a") == nfc("Ἅ")
    # a medial sigma stays medial, a final one becomes final
    assert beta_to_unicode("sos") == "σος"
    assert beta_to_unicode("sςs") == "σςς"


def test_beta_to_unicode_then_segments():
    assert to_segments(beta_to_unicode("o(do/s")) == ("h", "o", "d", "o", "s")
    assert to_segments(beta_to_unicode("*(ellh/n")) == (
        "h", "e", "l", "l", "ē", "n")


@pytest.mark.parametrize("bad", ["lo/go$", "lo go", "Lo/gos", "1", "*", "*1",
                                 "a))", "a)(", "a/=", "a_^", "/a", "a-",
                                 "lo/gos\n"])
def test_beta_errors(bad):
    with pytest.raises(ValueError):
        beta_to_unicode(bad)


@pytest.mark.parametrize("bad", [
    "", "λόγος1", "lo/gos", "λό γος", "λόγος!", "λόγος\n", "·", "ʼ",
    "́", "ξ́", "β̔", "ε̈", "εͅ", "ο̄", "η̄",
    "ᾱ̆", "ᾱͅ", "ά̀", "ἀ̔",
    "ά́", "ῥ́",
])
def test_to_segments_errors(bad):
    with pytest.raises(ValueError):
        to_segments(bad)


@pytest.mark.parametrize("bad", [
    ("l", "x", "s"), ("a", ""), ("A",), (), ("h",), ("h", "t"), ("h", "h", "a"),
    ("a", "h"), ("h", "r", "o"), ("ŋ", "a"), ("g", "k"), ("g", "ks"),
    ("a", "ŋ"), (1,),
])
def test_to_greek_errors(bad):
    with pytest.raises(ValueError):
        to_greek(bad)


def test_non_string_input():
    with pytest.raises(ValueError):
        to_segments(None)
    with pytest.raises(ValueError):
        beta_to_unicode(None)


def test_sigma_variants():
    assert to_segments("ϲοϲ") == ("s", "o", "s")
    assert to_segments("ΣΟΣ") == ("s", "o", "s")
    assert nfc(normalise("ϲοϲ")) == "σος"
    assert to_greek(("s",)) == "ς"
    assert to_greek(("s", "s")) == "σς"
