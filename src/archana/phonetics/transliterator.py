"""
archana.phonetics.transliterator
================================

Defines the abstract interface for transliteration components.

A Transliterator converts Sanskrit text between different scripts
or transliteration schemes, such as Devanagari, IAST, Harvard-Kyoto,
ITRANS, Velthuis, and ISO 15919.

This module defines only the interface. Concrete transliterators
will be added in future versions of Archana.
"""

from __future__ import annotations

from abc import ABC, abstractmethod


class Transliterator(ABC):
    """
    Abstract base class for transliteration engines.

    A Transliterator converts text from one writing system
    or transliteration scheme to another.
    """

    @abstractmethod
    def transliterate(
        self,
        text: str,
        source_scheme: str,
        target_scheme: str,
    ) -> str:
        """
        Convert text from one transliteration scheme to another.

        Args:
            text:
                The input text.

            source_scheme:
                The name of the source script or transliteration
                scheme.

            target_scheme:
                The name of the target script or transliteration
                scheme.

        Returns:
            The transliterated text.
        """
        raise NotImplementedError