"""
archana.grammar.analyzer
========================

Defines the abstract interface for grammatical analysis components.

Grammar analyzers inspect an Archana Structured Representation (ASR)
and annotate words with grammatical information such as part of speech,
case, number, gender, person, tense, and other grammatical features.

This module defines only the interface. Concrete implementations
(rule-based, Paninian, statistical, or neural) will be added in
future versions of Archana.
"""

from __future__ import annotations

from abc import ABC, abstractmethod


from archana.models import Word
from archana.representation import ASR


class GrammarAnalyzer(ABC):
    """
    Abstract base class for grammatical analyzers.

    A GrammarAnalyzer receives an ASR produced by the parser and
    enriches it by attaching grammatical features to individual words.

    Concrete subclasses must implement both document-level and
    word-level analysis.
    """

    @abstractmethod
    def analyze(self, asr: ASR) -> ASR:
        """
        Analyze an entire ASR.

        Args:
            asr:
                The Archana Structured Representation to analyze.

        Returns:
            The same ASR (or an equivalent copy) with grammatical
            features attached.
        """
        raise NotImplementedError

    @abstractmethod
    def analyze_word(self, word: Word) -> Word:
        """
        Analyze a single word.

        Args:
            word:
                The word to analyze.

        Returns:
            The same Word (or an equivalent copy) with grammatical
            features attached.
        """
        raise NotImplementedError