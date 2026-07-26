"""
archana.utils
==============

Small, dependency-free helper functions shared across the tokenizer,
parser, and encoding layers.

Functions in this module must remain free of dependencies on
:mod:`archana.models`, :mod:`archana.representation`, or any linguistic
subpackage, so that lower-level modules (which import ``utils``) never
form circular import chains.
"""

from __future__ import annotations

import unicodedata

from archana.constants import ScriptSystem


#: Unicode code point range covering the Devanagari block.
_DEVANAGARI_RANGE = range(0x0900, 0x097F + 1)

#: Characters considered valid within an IAST (romanized) Sanskrit token,
#: including base Latin letters and common IAST diacritics.
_IAST_CHARS = set(
    "aāiīuūeēoōṛṝḷḹṃṅñṇṭḍṇtdnpbmyrlvśṣshkgcjṭḷAĀIĪUŪEĒOŌṚṜḶḹṃṅñṇṭḍtdnpbmyrlvśṣshkgcjḤḥ"
    "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
)


def detect_script(text: str) -> ScriptSystem:
    """Heuristically detect the script system used by a snippet of text.

    This is a lightweight, dependency-free heuristic intended for tagging
    tokens with provenance information -- it is not a substitute for a
    proper script-detection library and makes no claim of completeness
    for edge cases such as mixed-script text or exotic transliteration
    schemes (ITRANS, HK, SLP1 are not distinguished from IAST by this
    heuristic and will be reported as :attr:`ScriptSystem.IAST` if the
    characters are ASCII-representable).

    Args:
        text: The text snippet to classify.

    Returns:
        The best-guess :class:`~archana.constants.ScriptSystem` for the
        given text, or :attr:`ScriptSystem.UNKNOWN` if it cannot be
        determined (e.g. for purely numeric or symbolic input).

    Examples:
        >>> detect_script("धर्म")
        <ScriptSystem.DEVANAGARI: 'devanagari'>
        >>> detect_script("dharma")
        <ScriptSystem.IAST: 'iast'>
    """
    if not text:
        return ScriptSystem.UNKNOWN

    devanagari_count = sum(1 for ch in text if ord(ch) in _DEVANAGARI_RANGE)
    if devanagari_count > 0:
        return ScriptSystem.DEVANAGARI

    if all(ch in _IAST_CHARS or ch.isspace() for ch in text):
        return ScriptSystem.IAST

    return ScriptSystem.UNKNOWN


def strip_combining_marks(text: str) -> str:
    """Remove Unicode combining marks (e.g. diacritics) from text.

    Useful for producing a normalized, diacritic-insensitive form of a
    romanized token for indexing or fuzzy matching purposes.

    Args:
        text: The input text, assumed to already be a valid Unicode
            string.

    Returns:
        The input text with all Unicode combining marks (category "Mn")
        removed. The rest of the text is left untouched.
    """
    decomposed = unicodedata.normalize("NFD", text)
    return "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")


def is_devanagari_char(ch: str) -> bool:
    """Check whether a single character falls in the Devanagari Unicode block.

    Args:
        ch: A single-character string.

    Returns:
        ``True`` if ``ch``'s code point lies within U+0900-U+097F.
    """
    if not ch:
        return False
    return ord(ch[0]) in _DEVANAGARI_RANGE


def normalize_whitespace(text: str) -> str:
    """Collapse runs of whitespace into single spaces and strip the ends.

    Args:
        text: The input text.

    Returns:
        The text with internal whitespace runs collapsed to a single
        ASCII space, and leading/trailing whitespace removed.
    """
    return " ".join(text.split())