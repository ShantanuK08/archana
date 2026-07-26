"""
archana.morphology
==================

Interfaces for morphological analysis of Sanskrit words.

This subpackage defines the extension points for analyzing
morphological features such as case, number, gender, person,
tense, mood, and other inflectional properties.

Only abstract interfaces are provided in this version of Archana.
Concrete morphology analyzers will be introduced in future releases.
"""

from .analyzer import MorphologyAnalyzer

__all__ = [
    "MorphologyAnalyzer",
]