"""
archana.exceptions
===================

Defines the exception hierarchy used throughout Archana.

All exceptions raised by this library inherit from :class:`ArchanaError`,
so downstream code can catch every Archana-specific failure with a single
``except ArchanaError:`` clause while still being able to discriminate on
more specific subclasses when needed.
"""

from __future__ import annotations


class ArchanaError(Exception):
    """Base class for all exceptions raised by the Archana package.

    Never raised directly; always raised via one of its subclasses.
    """


class ParsingError(ArchanaError):
    """Raised when raw input text cannot be parsed into an ASR.

    This covers failures in the tokenization and parsing stages, such as
    malformed input, unsupported script detection, or internal invariants
    being violated while constructing a :class:`~archana.models.Document`.
    """


class TokenizationError(ParsingError):
    """Raised when the tokenizer fails to segment input text into tokens.

    A subclass of :class:`ParsingError` since tokenization is the first
    phase of parsing.
    """


class EncodingError(ArchanaError):
    """Raised when an ASR cannot be serialized via the ACE encoding layer.

    Examples include attempting to encode into an unsupported
    :class:`~archana.constants.ACEFormat`, or encountering an object graph
    that contains data the target format cannot represent.
    """


class DecodingError(ArchanaError):
    """Raised when serialized data cannot be reconstructed into an ASR.

    Examples include malformed JSON, an unsupported or missing schema
    version, or a checksum/format mismatch in binary payloads.
    """


class SchemaVersionError(DecodingError):
    """Raised when decoding data whose ASR schema version is incompatible.

    A subclass of :class:`DecodingError` so existing decode-error handling
    continues to work, while callers that care specifically about version
    skew can catch this more specific type.
    """

    def __init__(self, found_version: str, expected_version: str) -> None:
        self.found_version = found_version
        self.expected_version = expected_version
        super().__init__(
            f"Incompatible ASR schema version: found '{found_version}', "
            f"this version of Archana expects '{expected_version}'."
        )


class ValidationError(ArchanaError):
    """Raised when a constructed model object fails structural validation.

    Used by the dataclasses in :mod:`archana.models` to reject
    inconsistent states eagerly (e.g. a :class:`~archana.models.Sentence`
    referencing a word span that is out of bounds) rather than allowing
    corrupt objects to propagate silently through the pipeline.
    """


class UnsupportedFeatureError(ArchanaError):
    """Raised when a caller requests functionality that is not yet implemented.

    Archana deliberately ships thin interfaces for grammar, morphology,
    semantics, and phonetics ahead of full implementations (see the
    respective subpackages). Calling into a stub that has not been
    implemented for a given language feature raises this error rather
    than failing silently or returning incorrect results.
    """