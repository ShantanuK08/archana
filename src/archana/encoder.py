"""
archana.encoder
=================

Defines the ACE (Archana Canonical Encoding) encoder interface and its
concrete implementations.

Per the architecture's core rule, *every encoder accepts ASR*. ``ACE`` is
the abstract encoding interface; :class:`JSONEncoder` and
:class:`BinaryEncoder` are the two encodings implemented today, with the
interface designed so that additional formats (e.g. a future Protobuf or
MessagePack backend) can be added as new ``ACEEncoder`` subclasses
without changing any calling code.
"""

from __future__ import annotations

import dataclasses
import json
import pickle
from abc import ABC, abstractmethod
from enum import Enum
from typing import Any

from archana.constants import ACEFormat
from archana.exceptions import EncodingError
from archana.representation import ASR


class ACEEncoder(ABC):
    """Abstract base class for all ACE (Archana Canonical Encoding) encoders.

    Every concrete encoder consumes an :class:`~archana.representation.ASR`
    and produces a ``bytes`` payload in its target wire format. Encoders
    are stateless and safe to reuse across many calls.
    """

    #: The :class:`~archana.constants.ACEFormat` this encoder produces.
    format: ACEFormat

    @abstractmethod
    def encode(self, asr: ASR) -> bytes:
        """Serialize an ASR into this encoder's wire format.

        Args:
            asr: The ASR instance to serialize.

        Returns:
            The serialized payload as bytes.

        Raises:
            archana.exceptions.EncodingError: If ``asr`` cannot be
                represented in this format.
        """
        raise NotImplementedError


class JSONEncoder(ACEEncoder):
    """Encodes an ASR into a human-readable JSON payload.

    The JSON encoding is the recommended default for interoperability,
    debugging, and long-term archival, since it is self-describing and
    can be inspected without Archana installed.

    Dataclasses are converted recursively into plain dictionaries; enums
    are converted to their ``.value``. The resulting structure mirrors
    the object graph in :mod:`archana.models` and
    :mod:`archana.representation` field-for-field.
    """

    format = ACEFormat.JSON

    def __init__(self, *, indent: int | None = 2, ensure_ascii: bool = False) -> None:
        """Configure JSON output formatting.

        Args:
            indent: Indentation level passed to :func:`json.dumps`. Use
                ``None`` for compact single-line output.
            ensure_ascii: Whether to escape non-ASCII characters. Since
                Sanskrit text routinely contains Devanagari and IAST
                diacritics, this defaults to ``False`` to keep encoded
                output readable.
        """
        self._indent = indent
        self._ensure_ascii = ensure_ascii

    def encode(self, asr: ASR) -> bytes:
        """Serialize an ASR into UTF-8 encoded JSON bytes.

        Args:
            asr: The ASR instance to serialize.

        Returns:
            UTF-8 encoded JSON bytes representing ``asr``.

        Raises:
            archana.exceptions.EncodingError: If the object graph
                contains a value that is not JSON-serializable.
        """
        try:
            payload = _to_jsonable(asr)
            text = json.dumps(payload, indent=self._indent, ensure_ascii=self._ensure_ascii)
        except (TypeError, ValueError) as exc:
            raise EncodingError(f"Failed to JSON-encode ASR: {exc}") from exc
        return text.encode("utf-8")

    def encode_str(self, asr: ASR) -> str:
        """Serialize an ASR into a JSON string (convenience method).

        Args:
            asr: The ASR instance to serialize.

        Returns:
            The JSON-encoded string representation of ``asr``.
        """
        return self.encode(asr).decode("utf-8")


class BinaryEncoder(ACEEncoder):
    """Encodes an ASR into an opaque binary payload.

    The current implementation uses Python's :mod:`pickle` protocol
    under the hood as a pragmatic baseline. This is explicitly an
    interim choice: :mod:`pickle` payloads are Python-specific and not
    forward-compatible across incompatible library versions, so this
    format should be treated as a fast, same-process/same-version
    round-trip mechanism (e.g. caching) rather than a durable
    interchange format. A future, language-neutral binary format
    (e.g. Protobuf or a custom compact schema) is expected to replace
    this implementation behind the same :class:`ACEEncoder` interface.
    """

    format = ACEFormat.BINARY

    def encode(self, asr: ASR) -> bytes:
        """Serialize an ASR into a binary payload.

        Args:
            asr: The ASR instance to serialize.

        Returns:
            A binary payload representing ``asr``.

        Raises:
            archana.exceptions.EncodingError: If ``asr`` cannot be
                pickled.
        """
        try:
            return pickle.dumps(asr, protocol=pickle.HIGHEST_PROTOCOL)
        except (pickle.PicklingError, TypeError) as exc:
            raise EncodingError(f"Failed to binary-encode ASR: {exc}") from exc


_ENCODERS: dict[ACEFormat, type[ACEEncoder]] = {
    ACEFormat.JSON: JSONEncoder,
    ACEFormat.BINARY: BinaryEncoder,
}


def get_encoder(fmt: ACEFormat) -> ACEEncoder:
    """Retrieve an encoder instance for the requested ACE format.

    Args:
        fmt: The desired output format.

    Returns:
        A new encoder instance implementing :class:`ACEEncoder` for
        ``fmt``.

    Raises:
        archana.exceptions.EncodingError: If ``fmt`` has no registered
            encoder.
    """
    encoder_cls = _ENCODERS.get(fmt)
    if encoder_cls is None:
        raise EncodingError(f"No ACE encoder registered for format {fmt!r}.")
    return encoder_cls()


def encode(asr: ASR, fmt: ACEFormat = ACEFormat.JSON) -> bytes:
    """Convenience function to encode an ASR using the requested format.

    Args:
        asr: The ASR instance to serialize.
        fmt: The desired output format. Defaults to
            :attr:`~archana.constants.ACEFormat.JSON`.

    Returns:
        The serialized payload as bytes.
    """
    return get_encoder(fmt).encode(asr)


def _to_jsonable(value: Any) -> Any:
    """Recursively convert dataclasses/enums into plain JSON-serializable data.

    Args:
        value: Any value appearing within an ASR object graph.

    Returns:
        A structure composed only of ``dict``, ``list``, ``str``,
        ``int``, ``float``, ``bool``, and ``None``, suitable for
        :func:`json.dumps`.
    """
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        return {
            f.name: _to_jsonable(getattr(value, f.name))
            for f in dataclasses.fields(value)
        }
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, (list, tuple)):
        return [_to_jsonable(item) for item in value]
    if isinstance(value, dict):
        return {key: _to_jsonable(item) for key, item in value.items()}
    return value