"""
archana.semantics
=================

Interfaces for semantic analysis of Sanskrit text.

This subpackage defines the extension points for analyzing
meaning, semantic roles, relationships, and conceptual
structures represented within an Archana Structured
Representation (ASR).

Only abstract interfaces are provided in this version of
Archana. Concrete semantic analyzers will be introduced
in future releases.
"""

from .analyzer import SemanticAnalyzer

__all__ = [
    "SemanticAnalyzer",
]