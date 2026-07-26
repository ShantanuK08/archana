"""
archana.phonetics
=================

Interfaces for phonetic processing and transliteration.

This subpackage defines the extension points for phonetic
transformations, transliteration between writing systems,
and pronunciation-related processing.

Only abstract interfaces are provided in this version of
Archana. Concrete implementations will be introduced in
future releases.
"""

from .transliterator import Transliterator

__all__ = [
    "Transliterator",
]