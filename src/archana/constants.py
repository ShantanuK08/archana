"""
archana.constants
==================

Central location for library-wide constants, version metadata, and
enumerations that are shared across multiple subpackages.

Keeping these values in a single module avoids circular imports between
``models``, ``parser``, ``encoder``, and the linguistic subpackages
(``grammar``, ``morphology``, ``phonetics``, ``semantics``), all of which
need to reference the same small set of shared vocabularies.
"""

from __future__ import annotations

from enum import Enum, unique


#: Semantic version of the Archana package. Kept in sync with pyproject.toml.
__version__ = "0.1.0"

#: Current version of the ASR (Archana Structured Representation) schema.
#: This is independent of the library version -- the schema may evolve
#: at a different pace than the code that implements it.
ASR_SCHEMA_VERSION = "0.1.0"

#: Current version of the ACE (Archana Canonical Encoding) wire format.
ACE_FORMAT_VERSION = "0.1.0"

#: Default text encoding used for all I/O operations unless overridden.
DEFAULT_TEXT_ENCODING = "utf-8"


@unique
class ScriptSystem(str, Enum):
    """Supported source script systems for Sanskrit input text.

    Archana is script-agnostic at the representation layer: the ASR does
    not care which script a :class:`~archana.models.Token` originated from,
    but the originating script is preserved as metadata so that surface
    forms can be round-tripped or re-rendered faithfully.
    """

    DEVANAGARI = "devanagari"
    IAST = "iast"
    HK = "harvard_kyoto"
    SLP1 = "slp1"
    ITRANS = "itrans"
    UNKNOWN = "unknown"


@unique
class GrammaticalCategory(str, Enum):
    """Coarse grammatical category of a :class:`~archana.models.Word`.

    This is intentionally coarse-grained. Fine-grained morphological
    detail (case, number, tense, etc.) belongs on
    :class:`~archana.models.MorphologyFeature`, not here. This enum only
    answers "what part of speech / grammatical role is this word playing",
    which is useful for indexing and coarse filtering before deeper
    grammar analysis is implemented.
    """

    NOUN = "noun"
    PRONOUN = "pronoun"
    VERB = "verb"
    ADJECTIVE = "adjective"
    ADVERB = "adverb"
    INDECLINABLE = "indeclinable"
    PARTICLE = "particle"
    COMPOUND = "compound"
    UNKNOWN = "unknown"


@unique
class TokenKind(str, Enum):
    """Classifies the surface-level nature of a :class:`~archana.models.Token`.

    Tokens are the smallest unit produced by the tokenizer, prior to any
    linguistic analysis. This classification is purely lexical/surface
    level (word vs. punctuation vs. whitespace-adjacent marker), not
    grammatical.
    """

    WORD = "word"
    PUNCTUATION = "punctuation"
    DIGIT = "digit"
    SYMBOL = "symbol"
    UNKNOWN = "unknown"


@unique
class ACEFormat(str, Enum):
    """Enumerates the wire formats supported by the ACE encoding layer.

    See :mod:`archana.encoder` and :mod:`archana.decoder`.
    """

    JSON = "json"
    BINARY = "binary"


#: Sentence-ending punctuation marks recognized in Sanskrit texts.
#: The single danda (।) marks a minor pause / sentence boundary; the
#: double danda (॥) typically marks the end of a verse or major section.
DANDA = "\u0964"
DOUBLE_DANDA = "\u0965"

SENTENCE_TERMINATORS: frozenset[str] = frozenset({DANDA, DOUBLE_DANDA, ".", "!", "?"})

#: Characters treated as word-separating whitespace during tokenization,
#: in addition to standard Unicode whitespace.
WORD_SEPARATORS: frozenset[str] = frozenset({" ", "\t", "\n", "\r", "\u200b"})