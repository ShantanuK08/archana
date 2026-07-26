"""
archana.parser
================

Defines the :class:`Parser` interface and :class:`DefaultParser`, which
turn raw Sanskrit text into an :class:`~archana.representation.ASR`.

Per the architecture's core rule, *every parser returns ASR*. This
module intentionally does not implement Sanskrit grammar: it groups
tokens produced by :mod:`archana.tokenizer` into
:class:`~archana.models.Word` and :class:`~archana.models.Sentence`
objects using surface-level rules (whitespace-delimited words,
danda-delimited sentences), and leaves every deeper linguistic field
(:attr:`Word.category`, :attr:`Word.root`, grammar/morphology/semantic
features) at its default/unknown value, ready for later components to
populate once implemented.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from archana.constants import TokenKind
from archana.exceptions import ParsingError
from archana.models import Document, Metadata, Sentence, Word
from archana.representation import ASR
from archana.tokenizer import DefaultTokenizer, Tokenizer


class Parser(ABC):
    """Abstract interface for all Archana parsers.

    Implementations must provide :meth:`parse`, converting raw input
    text into a fully-formed :class:`~archana.representation.ASR`.
    """

    @abstractmethod
    def parse(self, text: str, title: str | None = None) -> ASR:
        """Parse raw text into an ASR.

        Args:
            text: The raw input text to parse.
            title: Optional title to attach to the resulting
                :class:`~archana.models.Document`.

        Returns:
            A fully constructed :class:`~archana.representation.ASR`.

        Raises:
            archana.exceptions.ParsingError: If the input cannot be
                parsed.
        """
        raise NotImplementedError


class DefaultParser(Parser):
    """Baseline parser that groups tokens into words and sentences.

    ``DefaultParser`` delegates tokenization to a configurable
    :class:`~archana.tokenizer.Tokenizer` (defaulting to
    :class:`~archana.tokenizer.DefaultTokenizer`), then applies two
    surface-level grouping rules:

    1. Consecutive non-punctuation tokens become a single
       :class:`~archana.models.Word` (one token per word, in the
       baseline case, since the tokenizer already produces
       whitespace-delimited units).
    2. A sentence boundary is introduced after any punctuation token
       whose text is a sentence terminator (see
       :data:`archana.constants.SENTENCE_TERMINATORS`); the terminator
       itself is attached to the sentence rather than becoming a word.

    Non-terminating punctuation and digit tokens are currently attached
    as their own single-token words with an
    :attr:`~archana.constants.GrammaticalCategory.UNKNOWN` category, so
    that no information from the input is silently dropped.

    Args:
        tokenizer: The tokenizer to use. Defaults to a new
            :class:`~archana.tokenizer.DefaultTokenizer` instance.
    """

    def __init__(self, tokenizer: Tokenizer | None = None) -> None:
        self._tokenizer = tokenizer or DefaultTokenizer()

    def parse(self, text: str, title: str | None = None) -> ASR:
        """Parse raw text into an ASR using surface-level grouping rules.

        Args:
            text: The raw input text to parse.
            title: Optional title to attach to the resulting document.

        Returns:
            An :class:`~archana.representation.ASR` wrapping a
            :class:`~archana.models.Document` built from ``text``.

        Raises:
            archana.exceptions.ParsingError: If tokenization fails or the
                input produces no content and is not empty-input-safe.
        """
        if not isinstance(text, str):
            raise ParsingError(f"DefaultParser.parse expects a str, got {type(text)!r}.")

        tokens = self._tokenizer.tokenize(text)

        sentences: list[Sentence] = []
        current_words: list[Word] = []

        from archana.constants import SENTENCE_TERMINATORS

        for token in tokens:
            if token.kind == TokenKind.PUNCTUATION and token.text in SENTENCE_TERMINATORS:
                if current_words:
                    sentences.append(Sentence(words=current_words, terminator=token.text))
                    current_words = []
                elif sentences:
                    # A terminator with no preceding words in this group:
                    # attach it to the previous sentence if there is one
                    # and it has no terminator yet, otherwise drop a
                    # duplicate terminator silently rather than crash.
                    if sentences[-1].terminator is None:
                        sentences[-1].terminator = token.text
                continue

            current_words.append(Word(tokens=[token]))

        if current_words:
            sentences.append(Sentence(words=current_words))

        document = Document(
            sentences=sentences,
            title=title,
            metadata=Metadata(attributes={"parser": type(self).__name__}),
        )
        return ASR.from_document(document)


def parse(text: str, title: str | None = None) -> ASR:
    """Convenience module-level function to parse text with the default parser.

    Equivalent to ``DefaultParser().parse(text, title=title)``. Provided
    so that simple use cases do not need to instantiate a parser
    explicitly.

    Args:
        text: The raw input text to parse.
        title: Optional title to attach to the resulting document.

    Returns:
        An :class:`~archana.representation.ASR` for ``text``.
    """
    return DefaultParser().parse(text, title=title)