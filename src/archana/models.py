"""
archana.models
===============

Defines the structural building blocks of the Archana Structured
Representation (ASR): :class:`Document`, :class:`Sentence`, :class:`Word`,
:class:`Token`, :class:`Root`, and the feature objects that attach
grammatical, morphological, and semantic information to a word.

These classes intentionally hold *data*, not *behavior*. Linguistic
analysis (how to derive a :class:`Root` from a :class:`Word`, how to
compute :class:`MorphologyFeature` sets, etc.) belongs in the
``grammar``, ``morphology``, ``semantics``, and ``phonetics``
subpackages. This separation is what allows those subpackages to evolve
-- or be entirely replaced by more sophisticated implementations -- without
requiring changes to the object model that the rest of the library
depends on.

All classes are implemented as :func:`dataclasses.dataclass` for
structural clarity, automatic ``__eq__``/``__repr__`` generation, and
straightforward (de)serialization by :mod:`archana.encoder` and
:mod:`archana.decoder`.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from typing import Any, Optional

from archana.constants import GrammaticalCategory, ScriptSystem, TokenKind
from archana.exceptions import ValidationError


def _new_id() -> str:
    """Generate a new unique identifier for a model instance.

    Returns:
        A random UUID4 hex string. Centralized here so the ID generation
        strategy (currently UUID4) can be changed in one place later
        (e.g. to a content hash or a sequential ID scheme) without
        touching every model class.
    """
    return uuid.uuid4().hex


@dataclass
class Metadata:
    """Free-form, extensible metadata attached to almost every ASR node.

    Metadata is intentionally permissive: it is a bag of key-value pairs
    that can carry source-provenance information (e.g. which manuscript
    or corpus a :class:`Document` came from), tooling information (which
    parser version produced a node), or arbitrary annotations added by
    downstream consumers.

    Attributes:
        source: Optional human-readable description of where this data
            originated (e.g. a filename, URL, or corpus identifier).
        attributes: Arbitrary key-value annotations. Values should be
            JSON-serializable if the object graph will be passed through
            :mod:`archana.encoder`'s JSON backend.
    """

    source: Optional[str] = None
    attributes: dict[str, Any] = field(default_factory=dict)

    def with_attribute(self, key: str, value: Any) -> "Metadata":
        """Return a new :class:`Metadata` with an additional attribute set.

        Metadata is treated as immutable by convention (even though the
        dataclass is technically mutable) so that this method can be used
        to derive updated metadata without accidentally mutating shared
        state elsewhere in the object graph.

        Args:
            key: Attribute name.
            value: Attribute value.

        Returns:
            A new ``Metadata`` instance with ``attributes`` containing the
            merged key-value pair.
        """
        merged = dict(self.attributes)
        merged[key] = value
        return Metadata(source=self.source, attributes=merged)


@dataclass
class GrammarFeature:
    """A single grammatical annotation attached to a :class:`Word`.

    ``GrammarFeature`` is deliberately generic (a ``category``/``value``
    pair) rather than a large fixed set of typed fields, because
    Sanskrit grammatical categories (karaka roles, sandhi conditions,
    samasa types, etc.) are numerous and the full taxonomy is not yet
    implemented (see :mod:`archana.grammar`). This shape lets later
    grammar-analysis code attach precise annotations without requiring
    changes to :mod:`archana.models`.

    Attributes:
        category: The kind of grammatical feature, e.g. ``"karaka"`` or
            ``"samasa_type"``.
        value: The value of that feature, e.g. ``"karta"`` or
            ``"tatpurusha"``.
        confidence: Optional confidence score in ``[0.0, 1.0]`` for
            analyses produced by probabilistic or heuristic components.
            ``None`` indicates the feature was asserted directly (e.g. by
            a human annotator or a deterministic rule) rather than scored.
    """

    category: str
    value: str
    confidence: Optional[float] = None

    def __post_init__(self) -> None:
        if self.confidence is not None and not (0.0 <= self.confidence <= 1.0):
            raise ValidationError(
                f"GrammarFeature confidence must be within [0.0, 1.0], "
                f"got {self.confidence!r}."
            )


@dataclass
class MorphologyFeature:
    """A single morphological annotation attached to a :class:`Word`.

    Represents one dimension of inflectional morphology, such as case,
    number, gender, person, tense, or mood. Kept generic for the same
    reason as :class:`GrammarFeature`: the full Sanskrit morphological
    paradigm is out of scope for the initial architecture (see
    :mod:`archana.morphology`), but the representation layer must be able
    to hold whatever a future implementation produces.

    Attributes:
        category: The morphological dimension, e.g. ``"case"``,
            ``"number"``, ``"tense"``.
        value: The value along that dimension, e.g. ``"accusative"``,
            ``"singular"``, ``"present"``.
        confidence: Optional confidence score in ``[0.0, 1.0]``.
    """

    category: str
    value: str
    confidence: Optional[float] = None

    def __post_init__(self) -> None:
        if self.confidence is not None and not (0.0 <= self.confidence <= 1.0):
            raise ValidationError(
                f"MorphologyFeature confidence must be within [0.0, 1.0], "
                f"got {self.confidence!r}."
            )


@dataclass
class SemanticFeature:
    """A single semantic annotation attached to a :class:`Word`.

    Intended to eventually carry sense identifiers, semantic role labels,
    ontology links (e.g. to a future Sanskrit WordNet), or embedding
    references. See :mod:`archana.semantics`.

    Attributes:
        category: The kind of semantic annotation, e.g. ``"sense_id"`` or
            ``"semantic_role"``.
        value: The value of that annotation.
        confidence: Optional confidence score in ``[0.0, 1.0]``.
    """

    category: str
    value: str
    confidence: Optional[float] = None

    def __post_init__(self) -> None:
        if self.confidence is not None and not (0.0 <= self.confidence <= 1.0):
            raise ValidationError(
                f"SemanticFeature confidence must be within [0.0, 1.0], "
                f"got {self.confidence!r}."
            )


@dataclass
class Root:
    """Represents the lexical root (dhatu or pratipadika) underlying a word.

    A :class:`Root` is deliberately decoupled from any particular
    :class:`Word`: the same root may be shared by many words across a
    :class:`Document`, and future graph-based analyses
    (see :mod:`archana.graph`) may want to link many words to a single
    canonical root node.

    Attributes:
        id: Unique identifier for this root instance.
        surface: The canonical surface form of the root, typically in
            IAST or Devanagari, e.g. ``"gam"`` (to go).
        gloss: Optional short gloss / meaning, e.g. ``"to go"``.
        script: The script system the ``surface`` form is written in.
        metadata: Arbitrary additional metadata.
    """

    surface: str
    gloss: Optional[str] = None
    script: ScriptSystem = ScriptSystem.UNKNOWN
    id: str = field(default_factory=_new_id)
    metadata: Metadata = field(default_factory=Metadata)

    def __post_init__(self) -> None:
        if not self.surface:
            raise ValidationError("Root.surface must be a non-empty string.")


@dataclass
class Token:
    """The smallest unit produced directly by the tokenizer.

    A ``Token`` is a purely surface-level construct: a contiguous span of
    text along with its classification (word, punctuation, digit, etc.)
    and its position within the original input. Tokens do not carry
    grammatical information -- that is added when tokens are grouped into
    a :class:`Word`.

    Attributes:
        id: Unique identifier for this token.
        text: The raw surface text of the token, exactly as it appeared
            in the input.
        kind: The lexical classification of the token.
        script: The detected (or asserted) script system of ``text``.
        start: Optional character offset of the token's start within the
            original input string, for round-tripping / provenance.
        end: Optional character offset of the token's end (exclusive)
            within the original input string.
        metadata: Arbitrary additional metadata.
    """

    text: str
    kind: TokenKind = TokenKind.UNKNOWN
    script: ScriptSystem = ScriptSystem.UNKNOWN
    start: Optional[int] = None
    end: Optional[int] = None
    id: str = field(default_factory=_new_id)
    metadata: Metadata = field(default_factory=Metadata)

    def __post_init__(self) -> None:
        if self.text == "":
            raise ValidationError("Token.text must not be empty.")
        if self.start is not None and self.end is not None and self.start > self.end:
            raise ValidationError(
                f"Token.start ({self.start}) must not exceed Token.end "
                f"({self.end})."
            )


@dataclass
class Word:
    """A linguistically-analyzed word, composed of one or more tokens.

    A ``Word`` is the primary carrier of grammatical, morphological, and
    semantic annotation in the ASR. Most words will be backed by a single
    :class:`Token`, but the model allows multiple tokens per word to
    accommodate future handling of phenomena such as sandhi resolution
    (where token boundaries in the surface text do not align with word
    boundaries) or multi-token compounds.

    Attributes:
        id: Unique identifier for this word.
        tokens: The ordered list of tokens that make up this word's
            surface form. Must contain at least one token.
        lemma: Optional dictionary/citation form of the word.
        category: Coarse grammatical category (part of speech).
        root: Optional :class:`Root` this word derives from.
        grammar_features: Grammatical annotations (see
            :class:`GrammarFeature`).
        morphology_features: Morphological annotations (see
            :class:`MorphologyFeature`).
        semantic_features: Semantic annotations (see
            :class:`SemanticFeature`).
        metadata: Arbitrary additional metadata.
    """

    tokens: list[Token]
    lemma: Optional[str] = None
    category: GrammaticalCategory = GrammaticalCategory.UNKNOWN
    root: Optional[Root] = None
    grammar_features: list[GrammarFeature] = field(default_factory=list)
    morphology_features: list[MorphologyFeature] = field(default_factory=list)
    semantic_features: list[SemanticFeature] = field(default_factory=list)
    id: str = field(default_factory=_new_id)
    metadata: Metadata = field(default_factory=Metadata)

    def __post_init__(self) -> None:
        if not self.tokens:
            raise ValidationError("Word.tokens must contain at least one Token.")

    @property
    def surface(self) -> str:
        """Return the reconstructed surface form of the word.

        Joins the ``text`` of each constituent token with no separator,
        since token boundaries within a single word are not
        whitespace-delimited.

        Returns:
            The concatenated surface text of all tokens in this word.
        """
        return "".join(token.text for token in self.tokens)

    def add_grammar_feature(self, category: str, value: str,
                             confidence: Optional[float] = None) -> GrammarFeature:
        """Construct, attach, and return a new :class:`GrammarFeature`.

        Args:
            category: The grammatical feature category.
            value: The grammatical feature value.
            confidence: Optional confidence score.

        Returns:
            The newly created and attached ``GrammarFeature``.
        """
        feature = GrammarFeature(category=category, value=value, confidence=confidence)
        self.grammar_features.append(feature)
        return feature

    def add_morphology_feature(self, category: str, value: str,
                                confidence: Optional[float] = None) -> MorphologyFeature:
        """Construct, attach, and return a new :class:`MorphologyFeature`.

        Args:
            category: The morphological feature category.
            value: The morphological feature value.
            confidence: Optional confidence score.

        Returns:
            The newly created and attached ``MorphologyFeature``.
        """
        feature = MorphologyFeature(category=category, value=value, confidence=confidence)
        self.morphology_features.append(feature)
        return feature

    def add_semantic_feature(self, category: str, value: str,
                              confidence: Optional[float] = None) -> SemanticFeature:
        """Construct, attach, and return a new :class:`SemanticFeature`.

        Args:
            category: The semantic feature category.
            value: The semantic feature value.
            confidence: Optional confidence score.

        Returns:
            The newly created and attached ``SemanticFeature``.
        """
        feature = SemanticFeature(category=category, value=value, confidence=confidence)
        self.semantic_features.append(feature)
        return feature


@dataclass
class Sentence:
    """An ordered sequence of :class:`Word` objects forming a sentence.

    Attributes:
        id: Unique identifier for this sentence.
        words: Ordered list of words. Must contain at least one word.
        terminator: Optional sentence-terminating punctuation surface
            form, e.g. ``"।"`` or ``"॥"``.
        metadata: Arbitrary additional metadata.
    """

    words: list[Word]
    terminator: Optional[str] = None
    id: str = field(default_factory=_new_id)
    metadata: Metadata = field(default_factory=Metadata)

    def __post_init__(self) -> None:
        if not self.words:
            raise ValidationError("Sentence.words must contain at least one Word.")

    @property
    def surface(self) -> str:
        """Return the reconstructed surface form of the sentence.

        Joins each word's surface form with a single space, and appends
        the terminator if one is present.

        Returns:
            The reconstructed surface text of the sentence.
        """
        body = " ".join(word.surface for word in self.words)
        return f"{body}{self.terminator}" if self.terminator else body


@dataclass
class Document:
    """The top-level container for a fully parsed Sanskrit text.

    A ``Document`` is the root of the ASR object graph: it is what
    :func:`archana.parser.parse` returns, what :mod:`archana.encoder`
    serializes, and what :mod:`archana.decoder` reconstructs.

    Attributes:
        id: Unique identifier for this document.
        sentences: Ordered list of sentences. May be empty for an
            empty document.
        title: Optional title of the document.
        metadata: Arbitrary additional metadata, e.g. source corpus,
            author, or parser provenance.
    """

    sentences: list[Sentence] = field(default_factory=list)
    title: Optional[str] = None
    id: str = field(default_factory=_new_id)
    metadata: Metadata = field(default_factory=Metadata)

    @property
    def surface(self) -> str:
        """Return the reconstructed surface form of the entire document.

        Returns:
            The sentences' surface forms joined by single spaces.
        """
        return " ".join(sentence.surface for sentence in self.sentences)

    @property
    def word_count(self) -> int:
        """Return the total number of words across all sentences.

        Returns:
            The count of :class:`Word` objects in this document.
        """
        return sum(len(sentence.words) for sentence in self.sentences)

    def iter_words(self):
        """Iterate over every word in the document, in order.

        Yields:
            Each :class:`Word` in document order (sentence order, then
            word order within each sentence).
        """
        for sentence in self.sentences:
            yield from sentence.words