"""
archana.tokenizer
==================

Defines the :class:`Tokenizer` interface and a default implementation,
:class:`DefaultTokenizer`, responsible for segmenting raw input text into
a flat sequence of :class:`~archana.models.Token` objects.

Tokenization is deliberately kept separate from parsing
(see :mod:`archana.parser`): the tokenizer only answers "where are the
surface-level unit boundaries in this text", while the parser is
responsible for grouping tokens into words and sentences and attaching
whatever linguistic structure is available.

This separation allows alternative tokenization strategies (e.g. a
future sandhi-aware tokenizer, or one backed by a statistical model) to
be swapped in without touching the parser, as long as they honor the
:class:`Tokenizer` protocol.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from archana.constants import SENTENCE_TERMINATORS, TokenKind, WORD_SEPARATORS
from archana.exceptions import TokenizationError
from archana.models import Token
from archana.utils import detect_script


class Tokenizer(ABC):
    """Abstract interface for all Archana tokenizers.

    Implementations must provide :meth:`tokenize`, which converts a raw
    input string into an ordered list of :class:`~archana.models.Token`
    objects covering (in aggregate) the meaningful content of the input.
    """

    @abstractmethod
    def tokenize(self, text: str) -> list[Token]:
        """Segment raw text into a list of tokens.

        Args:
            text: The raw input string to tokenize.

        Returns:
            An ordered list of :class:`~archana.models.Token` instances.

        Raises:
            archana.exceptions.TokenizationError: If the input cannot be
                tokenized.
        """
        raise NotImplementedError


class DefaultTokenizer(Tokenizer):
    """Whitespace- and punctuation-aware baseline tokenizer.

    This implementation performs surface-level segmentation only: it
    splits on whitespace and separates trailing/leading punctuation
    (including the Sanskrit danda ``।`` and double danda ``॥``) from
    adjacent word characters. It does **not** perform sandhi splitting,
    compound segmentation, or any grammar-aware analysis -- those are
    explicitly out of scope for the tokenizer and belong in
    :mod:`archana.grammar` and :mod:`archana.morphology` once
    implemented.

    This is intended as a solid, dependency-free baseline that produces
    correct token *boundaries* and offsets, which is what the rest of the
    pipeline (and future, smarter tokenizers) depend on.
    """

    def tokenize(self, text: str) -> list[Token]:
        """Segment raw text into tokens using whitespace and punctuation rules."""

        if not isinstance(text, str):
            raise TokenizationError(
                f"DefaultTokenizer.tokenize expects a str, got {type(text)!r}."
            )

        tokens: list[Token] = []
        buffer_start: int | None = None
        buffer_chars: list[str] = []

        def flush() -> None:
            nonlocal buffer_start

            if buffer_chars:
                surface = "".join(buffer_chars)
                tokens.append(
                    Token(
                        text=surface,
                        kind=TokenKind.WORD,
                        script=detect_script(surface),
                        start=buffer_start,
                        end=buffer_start + len(surface)
                        if buffer_start is not None
                        else None,
                    )
                )
                buffer_chars.clear()
                buffer_start = None

        index = 0

        while index < len(text):
            char = text[index]

            # Whitespace / separators
            if char in WORD_SEPARATORS or char.isspace():
                flush()
                index += 1
                continue

            # Punctuation
            if char in SENTENCE_TERMINATORS or _is_punctuation(char):
                flush()

                tokens.append(
                    Token(
                        text=char,
                        kind=TokenKind.PUNCTUATION,
                        script=detect_script(char),
                        start=index,
                        end=index + 1,
                    )
                )

                index += 1
                continue

            # Consecutive digits
            if char.isdigit():
                flush()

                digit_start = index

                while index < len(text) and text[index].isdigit():
                    index += 1

                digit_text = text[digit_start:index]

                tokens.append(
                    Token(
                        text=digit_text,
                        kind=TokenKind.DIGIT,
                        script=detect_script(digit_text),
                        start=digit_start,
                        end=index,
                    )
                )

                continue

            # Normal word characters
            if not buffer_chars:
                buffer_start = index

            buffer_chars.append(char)
            index += 1

        flush()

        return tokens


def _is_punctuation(char: str) -> bool:
    """Check whether a character is a general (non-Sanskrit-specific) punctuation mark.

    Args:
        char: A single character.

    Returns:
        ``True`` if the character's Unicode category is a punctuation
        category (categories starting with ``"P"``).
    """
    import unicodedata

    return unicodedata.category(char).startswith("P")