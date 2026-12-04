"""Deterministic iterative strongly connected components on an admitted graph."""
from __future__ import annotations

from graph_engine.model.semantic_graph import SemanticEdge


def strongly_connected_components(nodes: list[str], edges: list[SemanticEdge]) -> list[list[str]]:
    """Partition sorted unique nodes using admitted directed edge occurrences.

    Return components in legacy finishing-order traversal order, including
    isolated vertices. Admission, evidence and interpretation belong to callers.
    """
    adjacency: dict[str, set[str]] = {node: set() for node in nodes}
    reverse: dict[str, set[str]] = {node: set() for node in nodes}
    for edge in edges:
        adjacency[edge.source_id].add(edge.target_id)
        reverse[edge.target_id].add(edge.source_id)

    # Iterative Kosaraju avoids recursion limits on generated repositories.
    visited: set[str] = set()
    finish_order: list[str] = []
    for start in nodes:
        if start in visited:
            continue
        visited.add(start)
        stack: list[tuple[str, int, list[str]]] = [
            (start, 0, sorted(adjacency[start]))
        ]
        while stack:
            current, index, neighbors = stack[-1]
            if index < len(neighbors):
                neighbor = neighbors[index]
                stack[-1] = (current, index + 1, neighbors)
                if neighbor not in visited:
                    visited.add(neighbor)
                    stack.append((neighbor, 0, sorted(adjacency[neighbor])))
            else:
                finish_order.append(current)
                stack.pop()

    assigned: set[str] = set()
    components: list[list[str]] = []
    for start in reversed(finish_order):
        if start in assigned:
            continue
        component: list[str] = []
        stack = [start]
        assigned.add(start)
        while stack:
            current = stack.pop()
            component.append(current)
            for neighbor in sorted(reverse[current], reverse=True):
                if neighbor not in assigned:
                    assigned.add(neighbor)
                    stack.append(neighbor)
        components.append(sorted(component))

    return components
