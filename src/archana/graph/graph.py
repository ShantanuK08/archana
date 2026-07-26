"""
archana.graph.graph
===================

Defines the abstract interface for graph representations.

Graph implementations model relationships between linguistic
elements such as words, phrases, and semantic concepts.

Concrete graph implementations will be added in future
versions of Archana.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from archana.models import Word


class Graph(ABC):
    """
    Abstract base class for graph representations.
    """

    @abstractmethod
    def add_node(self, node: Word) -> None:
        """
        Add a node to the graph.

        Args:
            node:
                The linguistic node to add.
        """
        raise NotImplementedError

    @abstractmethod
    def add_edge(
        self,
        source: Word,
        target: Word,
        relation: str,
    ) -> None:
        """
        Add a directed edge between two nodes.

        Args:
            source:
                Source node.

            target:
                Destination node.

            relation:
                Relationship label.
        """
        raise NotImplementedError

    @abstractmethod
    def neighbors(self, node: Word) -> list[Word]:
        """
        Return neighboring nodes.

        Args:
            node:
                Node whose neighbors are requested.

        Returns:
            A list of adjacent nodes.
        """
        raise NotImplementedError