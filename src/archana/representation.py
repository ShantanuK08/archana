"""
archana.representation
=======================

Defines :class:`ASR`, the Archana Structured Representation.

The ASR is the single canonical object that flows through every stage of
the Archana pipeline:

* :mod:`archana.parser` produces an ASR from raw text.
* :mod:`archana.encoder` consumes an ASR and produces serialized bytes.
* :mod:`archana.decoder` consumes serialized bytes and produces an ASR.
* Every linguistic subpackage (:mod:`archana.grammar`,
  :mod:`archana.morphology`, :mod:`archana.semantics`,
  :mod:`archana.phonetics`, :mod:`archana.graph`) operates on an ASR.

Architecturally, ``ASR`` is intentionally a thin wrapper around a single
:class:`~archana.models.Document` plus schema/versioning metadata. This
indirection exists so that:

1. The wire format (schema version, envelope metadata) is decoupled from
   the in-memory object model in :mod:`archana.models`, which is free to
   evolve independently.
2. Future ASR versions can be represented as distinct wrapper shapes
   (e.g. an ``ASRv2`` with additional top-level fields) without forcing
   changes onto :class:`~archana.models.Document` itself.
3. Every component that operates on "the central representation" has one
   unambiguous type to depend on, satisfying the architecture's core
   requirement that "every parser returns ASR; every encoder accepts
   ASR; every serializer accepts ASR."
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional

from archana.constants import ASR_SCHEMA_VERSION
from archana.models import Document, Metadata


@dataclass
class ASR:
    """The Archana Structured Representation: the library's central object.

    An ``ASR`` instance wraps a parsed :class:`~archana.models.Document`
    together with schema versioning and provenance metadata. It is the
    only type that :mod:`archana.encoder` and :mod:`archana.decoder`
    operate on, and the return type of every public parsing entry point
    in :mod:`archana.parser`.

    Attributes:
        document: The root parsed document.
        schema_version: The ASR schema version this instance conforms to.
            Defaults to the current version defined in
            :data:`archana.constants.ASR_SCHEMA_VERSION`. Decoders use
            this field to detect and reject incompatible payloads (see
            :exc:`archana.exceptions.SchemaVersionError`).
        envelope_metadata: Metadata about the ASR instance itself, as
            opposed to :attr:`Document.metadata`, which describes the
            document's content/provenance. Envelope metadata is meant for
            information about *this representation object*, such as
            which parser version and configuration produced it.
    """

    document: Document = field(default_factory=Document)
    schema_version: str = ASR_SCHEMA_VERSION
    envelope_metadata: Metadata = field(default_factory=Metadata)

    @property
    def word_count(self) -> int:
        """Return the total number of words in the wrapped document.

        Returns:
            The word count of :attr:`document`.
        """
        return self.document.word_count

    @property
    def sentence_count(self) -> int:
        """Return the total number of sentences in the wrapped document.

        Returns:
            The number of sentences in :attr:`document`.
        """
        return len(self.document.sentences)

    def is_schema_current(self) -> bool:
        """Check whether this ASR's schema version matches the library's.

        Returns:
            ``True`` if :attr:`schema_version` equals
            :data:`archana.constants.ASR_SCHEMA_VERSION`, ``False``
            otherwise.
        """
        return self.schema_version == ASR_SCHEMA_VERSION

    def describe(self) -> dict[str, Any]:
        """Produce a small human-readable summary of this ASR instance.

        Intended for logging, debugging, and REPL exploration -- not a
        substitute for the full serialization provided by
        :mod:`archana.encoder`.

        Returns:
            A dictionary with summary statistics and metadata about this
            ASR instance.
        """
        return {
            "schema_version": self.schema_version,
            "document_id": self.document.id,
            "title": self.document.title,
            "sentence_count": self.sentence_count,
            "word_count": self.word_count,
        }

    @classmethod
    def from_document(cls, document: Document,
                       envelope_metadata: Optional[Metadata] = None) -> "ASR":
        """Construct an ASR wrapping an already-built Document.

        Args:
            document: The parsed document to wrap.
            envelope_metadata: Optional envelope-level metadata. Defaults
                to an empty :class:`~archana.models.Metadata` instance.

        Returns:
            A new ``ASR`` instance at the current schema version.
        """
        return cls(
            document=document,
            schema_version=ASR_SCHEMA_VERSION,
            envelope_metadata=envelope_metadata or Metadata(),
        )