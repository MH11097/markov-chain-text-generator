"""
Transition Graph Builder for Markov Chain Visualization

Builds graph data structures suitable for D3.js visualization.
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict

import markovify


@dataclass
class GraphNode:
    """A node in the transition graph."""
    id: str
    label: str
    frequency: int = 0  # How often this state appears


@dataclass
class GraphEdge:
    """An edge (transition) in the graph."""
    source: str
    target: str
    probability: float
    count: int


@dataclass
class TransitionGraph:
    """Complete graph data for visualization."""
    nodes: List[GraphNode]
    edges: List[GraphEdge]

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "nodes": [asdict(n) for n in self.nodes],
            "edges": [asdict(e) for e in self.edges]
        }


def build_transition_graph(
    model: markovify.Text,
    start_word: Optional[str] = None,
    max_nodes: int = 20,
    max_edges_per_node: int = 5
) -> TransitionGraph:
    """
    Build a transition graph from a Markov model.

    Args:
        model: Trained markovify model
        start_word: Optional word to center the graph around
        max_nodes: Maximum number of nodes to include
        max_edges_per_node: Max outgoing edges per node

    Returns:
        TransitionGraph suitable for D3.js visualization
    """
    chain = model.chain
    model_dict = chain.model

    nodes: Dict[str, GraphNode] = {}
    edges: List[GraphEdge] = []

    # Helper to add a node
    def add_node(word: str, freq: int = 0):
        if word not in nodes and len(nodes) < max_nodes:
            nodes[word] = GraphNode(id=word, label=word, frequency=freq)

    # If start_word provided, build graph centered on it
    if start_word:
        add_node(start_word, freq=1)
        _build_from_word(
            model_dict, start_word, nodes, edges,
            max_nodes, max_edges_per_node, depth=2
        )
    else:
        # Build from most common states
        _build_overview_graph(
            model_dict, nodes, edges,
            max_nodes, max_edges_per_node
        )

    return TransitionGraph(
        nodes=list(nodes.values()),
        edges=edges
    )


def _build_from_word(
    model_dict: Dict,
    word: str,
    nodes: Dict[str, GraphNode],
    edges: List[GraphEdge],
    max_nodes: int,
    max_edges: int,
    depth: int
):
    """Recursively build graph from a starting word."""
    if depth <= 0 or len(nodes) >= max_nodes:
        return

    # Find states containing this word
    for state, next_words in model_dict.items():
        if not isinstance(state, tuple):
            continue

        # Check if word is the last element of state (most relevant)
        if state[-1] != word:
            continue

        # Get top transitions
        total = sum(next_words.values())
        sorted_next = sorted(next_words.items(), key=lambda x: x[1], reverse=True)

        for next_word, count in sorted_next[:max_edges]:
            if next_word == "___END__":
                continue

            prob = count / total if total > 0 else 0

            # Add node if space
            if next_word not in nodes and len(nodes) < max_nodes:
                nodes[next_word] = GraphNode(
                    id=next_word, label=next_word, frequency=count
                )

            # Add edge
            edge = GraphEdge(
                source=word,
                target=next_word,
                probability=round(prob, 3),
                count=count
            )
            edges.append(edge)

            # Recurse
            _build_from_word(
                model_dict, next_word, nodes, edges,
                max_nodes, max_edges, depth - 1
            )


def _build_overview_graph(
    model_dict: Dict,
    nodes: Dict[str, GraphNode],
    edges: List[GraphEdge],
    max_nodes: int,
    max_edges: int
):
    """Build overview graph from most frequent transitions."""
    # Collect all word frequencies
    word_freq: Dict[str, int] = {}

    for state, next_words in model_dict.items():
        if isinstance(state, tuple):
            for word in state:
                if word != "___BEGIN__":
                    word_freq[word] = word_freq.get(word, 0) + 1

    # Get top words
    top_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
    top_words = [(w, f) for w, f in top_words if w != "___END__"][:max_nodes]

    # Add nodes
    for word, freq in top_words:
        nodes[word] = GraphNode(id=word, label=word, frequency=freq)

    # Add edges between top words
    for state, next_words in model_dict.items():
        if not isinstance(state, tuple):
            continue

        source = state[-1]
        if source not in nodes:
            continue

        total = sum(next_words.values())
        for target, count in next_words.items():
            if target in nodes and target != source:
                prob = count / total if total > 0 else 0
                edges.append(GraphEdge(
                    source=source,
                    target=target,
                    probability=round(prob, 3),
                    count=count
                ))

    # Limit edges
    edges.sort(key=lambda e: e.probability, reverse=True)
    edges[:] = edges[:max_nodes * max_edges]
