"""
archana.grammar
===============

Interfaces for grammatical analysis of Sanskrit words.

This subpackage defines the extension points for future grammatical
analysis, including karaka assignment, samasa analysis, sandhi
resolution, and other linguistic phenomena.

Only abstract interfaces are provided in this version of Archana.
Concrete grammar analyzers will be introduced in future releases.
"""

from .analyzer import GrammarAnalyzer

__all__ = [
    "GrammarAnalyzer",
]