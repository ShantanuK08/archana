"""
archana.semantics.analyzer
==========================

Defines the abstract interface for semantic analysis components.

Semantic analyzers inspect an Archana Structured Representation
(ASR) and enrich it with semantic information such as roles,
relationships, references, and conceptual meaning.

This module defines only the interface. Concrete implementations
(rule-based, ontology-driven, knowledge graph, or neural) will
be added in future versions of Archana.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from archana.models import Word
from archana.representation import ASR


class SemanticAnalyzer(ABC):
    """
    Abstract base class for semantic analyzers.

    A SemanticAnalyzer receives an ASR produced by previous
    linguistic stages and enriches it with semantic
    information.

    Concrete subclasses must implement both document-level
    and word-level analysis.
    """

    @abstractmethod
    def analyze(self, asr: ASR) -> ASR:
        """
        Analyze the semantics of an ASR.

        Args:
            asr:
                The Archana Structured Representation to analyze.

        Returns:
            The same ASR (or an equivalent copy) with semantic
            information attached.
        """
        raise NotImplementedError

    @abstractmethod
    def analyze_word(self, word: Word) -> Word:
        """
        Analyze the semantics of a single word.

        Args:
            word:
                The word to analyze.

        Returns:
            The same Word (or an equivalent copy) enriched with
            semantic information.
        """
        raise NotImplementedError