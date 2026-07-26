"""
archana.morphology.analyzer
===========================

Defines the abstract interface for morphological analysis components.

Morphology analyzers inspect an Archana Structured Representation (ASR)
and annotate words with morphological information such as case,
number, gender, person, tense, mood, and other inflectional features.

This module defines only the interface. Concrete implementations
(rule-based, dictionary-based, statistical, or neural) will be added
in future versions of Archana.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from archana.models import Word
from archana.representation import ASR


class MorphologyAnalyzer(ABC):
    """
    Abstract base class for morphological analyzers.

    A MorphologyAnalyzer receives an ASR produced by the parser and
    enriches it by attaching morphological features to individual
    words.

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
            The same ASR (or an equivalent copy) with morphological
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
            The same Word (or an equivalent copy) with morphological
            features attached.
        """
        raise NotImplementedError