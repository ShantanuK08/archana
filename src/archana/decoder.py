"""
archana.decoder
=================

Defines the ACE (Archana Canonical Encoding) decoder interface and its
concrete implementations, the inverse of :mod:`archana.encoder`.

Per the architecture's core rule, decoders reconstruct *ASR*: every
decoder in this module takes a serialized payload and returns a fully
rehydrated :class:`~archana.representation.ASR`, including nested
:class:`~archana.models.Document`, :class:`~archana.models.Sentence`,
:class:`~archana.models.Word`, :class:`~archana.models.Token`, and
feature objects.
"""

from __future__ import annotations

import json
import pickle
from abc import ABC, abstractmethod
from typing import Any

from archana.constants import ACEFormat, ASR_SCHEMA_VERSION, GrammaticalCategory, ScriptSystem, TokenKind
from archana.exceptions import DecodingError, SchemaVersionError
from archana.models import (
    Document,
    GrammarFeature,
    Metadata,
    MorphologyFeature,
    Root,
    SemanticFeature,
    Sentence,
    Token,
    Word,
)
from archana.representation import ASR


class ACEDecoder(ABC):
    """Abstract base class for all ACE (Archana Canonical Encoding) decoders.

    Every concrete decoder consumes a ``bytes`` payload produced by the
    corresponding :class:`~archana.encoder.ACEEncoder` and reconstructs
    an :class:`~archana.representation.ASR`. Decoders are stateless and
    safe to reuse across many calls.
    """

    #: The :class:`~archana.constants.ACEFormat` this decoder consumes.
    format: ACEFormat

    @abstractmethod
    def decode(self, payload: bytes) -> ASR:
        """Deserialize a payload into an ASR.

        Args:
            payload: The serialized bytes to decode.

        Returns:
            The reconstructed :class:`~archana.representation.ASR`.

        Raises:
            archana.exceptions.DecodingError: If ``payload`` is malformed
                or otherwise cannot be decoded.
            archana.exceptions.SchemaVersionError: If ``payload`` encodes
                an ASR schema version incompatible with this library
                version.
        """
        raise NotImplementedError


class JSONDecoder(ACEDecoder):
    """Decodes an ASR from a JSON payload produced by :class:`~archana.encoder.JSONEncoder`.

    Reconstructs the full object graph -- :class:`~archana.models.Document`,
    :class:`~archana.models.Sentence`, :class:`~archana.models.Word`,
    :class:`~archana.models.Token`, :class:`~archana.models.Root`, and all
    feature types -- from plain JSON data, restoring enum members from
    their string values.

    Args:
        strict_schema: If ``True`` (the default), raise
            :exc:`~archana.exceptions.SchemaVersionError` when the
            payload's schema version does not exactly match
            :data:`archana.constants.ASR_SCHEMA_VERSION`. Set to ``False``
            to attempt a best-effort decode regardless of version skew.
    """

    format = ACEFormat.JSON

    def __init__(self, *, strict_schema: bool = True) -> None:
        self._strict_schema = strict_schema

    def decode(self, payload: bytes) -> ASR:
        """Deserialize JSON bytes into an ASR.

        Args:
            payload: UTF-8 encoded JSON bytes, as produced by
                :class:`~archana.encoder.JSONEncoder`.

        Returns:
            The reconstructed :class:`~archana.representation.ASR`.

        Raises:
            archana.exceptions.DecodingError: If ``payload`` is not valid
                JSON or does not match the expected ASR structure.
            archana.exceptions.SchemaVersionError: If schema versions
                are incompatible and ``strict_schema`` is ``True``.
        """
        try:
            data = json.loads(payload.decode("utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            raise DecodingError(f"Failed to parse JSON payload: {exc}") from exc

        if not isinstance(data, dict):
            raise DecodingError(
                f"Expected top-level JSON object for ASR payload, got {type(data)!r}."
            )

        schema_version = data.get("schema_version")
        if self._strict_schema and schema_version != ASR_SCHEMA_VERSION:
            raise SchemaVersionError(
                found_version=str(schema_version), expected_version=ASR_SCHEMA_VERSION
            )

        try:
            document = _document_from_dict(data["document"])
            envelope_metadata = _metadata_from_dict(data.get("envelope_metadata", {}))
        except (KeyError, TypeError, ValueError) as exc:
            raise DecodingError(f"Malformed ASR payload structure: {exc}") from exc

        return ASR(
            document=document,
            schema_version=schema_version or ASR_SCHEMA_VERSION,
            envelope_metadata=envelope_metadata,
        )

    def decode_str(self, text: str) -> ASR:
        """Deserialize a JSON string into an ASR (convenience method).

        Args:
            text: The JSON string to decode.

        Returns:
            The reconstructed :class:`~archana.representation.ASR`.
        """
        return self.decode(text.encode("utf-8"))


class BinaryDecoder(ACEDecoder):
    """Decodes an ASR from a binary payload produced by :class:`~archana.encoder.BinaryEncoder`.

    See the caveats documented on
    :class:`~archana.encoder.BinaryEncoder` regarding the current
    pickle-based implementation's lack of cross-version durability.
    """

    format = ACEFormat.BINARY

    def decode(self, payload: bytes) -> ASR:
        """Deserialize a binary payload into an ASR.

        Args:
            payload: The binary payload to decode.

        Returns:
            The reconstructed :class:`~archana.representation.ASR`.

        Raises:
            archana.exceptions.DecodingError: If ``payload`` cannot be
                unpickled or does not contain an ASR instance.
        """
        try:
            obj = pickle.loads(payload)
        except (pickle.UnpicklingError, EOFError, AttributeError, ImportError) as exc:
            raise DecodingError(f"Failed to binary-decode payload: {exc}") from exc

        if not isinstance(obj, ASR):
            raise DecodingError(
                f"Binary payload decoded to {type(obj)!r}, expected ASR."
            )
        return obj


_DECODERS: dict[ACEFormat, type[ACEDecoder]] = {
    ACEFormat.JSON: JSONDecoder,
    ACEFormat.BINARY: BinaryDecoder,
}


def get_decoder(fmt: ACEFormat) -> ACEDecoder:
    """Retrieve a decoder instance for the requested ACE format.

    Args:
        fmt: The format of the payload to decode.

    Returns:
        A new decoder instance implementing :class:`ACEDecoder` for
        ``fmt``.

    Raises:
        archana.exceptions.DecodingError: If ``fmt`` has no registered
            decoder.
    """
    decoder_cls = _DECODERS.get(fmt)
    if decoder_cls is None:
        raise DecodingError(f"No ACE decoder registered for format {fmt!r}.")
    return decoder_cls()


def decode(payload: bytes, fmt: ACEFormat = ACEFormat.JSON) -> ASR:
    """Convenience function to decode a payload using the requested format.

    Args:
        payload: The serialized bytes to decode.
        fmt: The format the payload is encoded in. Defaults to
            :attr:`~archana.constants.ACEFormat.JSON`.

    Returns:
        The reconstructed :class:`~archana.representation.ASR`.
    """
    return get_decoder(fmt).decode(payload)


# ---------------------------------------------------------------------------
# Internal reconstruction helpers (JSON path only; binary path relies on
# pickle's native object reconstruction).
# ---------------------------------------------------------------------------

def _metadata_from_dict(data: dict[str, Any]) -> Metadata:
    return Metadata(
        source=data.get("source"),
        attributes=dict(data.get("attributes", {})),
    )


def _token_from_dict(data: dict[str, Any]) -> Token:
    return Token(
        text=data["text"],
        kind=TokenKind(data.get("kind", TokenKind.UNKNOWN.value)),
        script=ScriptSystem(data.get("script", ScriptSystem.UNKNOWN.value)),
        start=data.get("start"),
        end=data.get("end"),
        id=data.get("id"),
        metadata=_metadata_from_dict(data.get("metadata", {})),
    )


def _root_from_dict(data: dict[str, Any] | None) -> Root | None:
    if data is None:
        return None
    return Root(
        surface=data["surface"],
        gloss=data.get("gloss"),
        script=ScriptSystem(data.get("script", ScriptSystem.UNKNOWN.value)),
        id=data.get("id"),
        metadata=_metadata_from_dict(data.get("metadata", {})),
    )


def _grammar_feature_from_dict(data: dict[str, Any]) -> GrammarFeature:
    return GrammarFeature(
        category=data["category"], value=data["value"], confidence=data.get("confidence")
    )


def _morphology_feature_from_dict(data: dict[str, Any]) -> MorphologyFeature:
    return MorphologyFeature(
        category=data["category"], value=data["value"], confidence=data.get("confidence")
    )


def _semantic_feature_from_dict(data: dict[str, Any]) -> SemanticFeature:
    return SemanticFeature(
        category=data["category"], value=data["value"], confidence=data.get("confidence")
    )


def _word_from_dict(data: dict[str, Any]) -> Word:
    return Word(
        tokens=[_token_from_dict(t) for t in data["tokens"]],
        lemma=data.get("lemma"),
        category=GrammaticalCategory(data.get("category", GrammaticalCategory.UNKNOWN.value)),
        root=_root_from_dict(data.get("root")),
        grammar_features=[_grammar_feature_from_dict(f) for f in data.get("grammar_features", [])],
        morphology_features=[
            _morphology_feature_from_dict(f) for f in data.get("morphology_features", [])
        ],
        semantic_features=[
            _semantic_feature_from_dict(f) for f in data.get("semantic_features", [])
        ],
        id=data.get("id"),
        metadata=_metadata_from_dict(data.get("metadata", {})),
    )


def _sentence_from_dict(data: dict[str, Any]) -> Sentence:
    return Sentence(
        words=[_word_from_dict(w) for w in data["words"]],
        terminator=data.get("terminator"),
        id=data.get("id"),
        metadata=_metadata_from_dict(data.get("metadata", {})),
    )


def _document_from_dict(data: dict[str, Any]) -> Document:
    return Document(
        sentences=[_sentence_from_dict(s) for s in data.get("sentences", [])],
        title=data.get("title"),
        id=data.get("id"),
        metadata=_metadata_from_dict(data.get("metadata", {})),
    )