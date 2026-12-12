"""Detached exact ordered graph-content witness, without identity or admission policy.

Consumers supply live identity and binding callbacks. A miss or unsupported
payload is not an integrity verdict: the original verifier remains authoritative.
The caller must provide stable synchronous ordinary graph content and retain
all existing verification boundaries.
"""
from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge

UNSUPPORTED = object()


def plain_payload(graph, original_to_dict):
    """Only ordinary model records with the original projection are eligible."""
    if (type(graph) is not SemanticGraph or SemanticGraph.to_dict is not original_to_dict
            or "to_dict" in vars(graph) or type(graph.nodes) is not list
            or type(graph.edges) is not list):
        return UNSUPPORTED
    if any(type(node) is not SemanticNode or type(node.node_id) is not str
           or type(node.entity_type) is not str for node in graph.nodes):
        return UNSUPPORTED
    if any(type(edge) is not SemanticEdge or type(edge.source_id) is not str
           or type(edge.target_id) is not str or type(edge.relation_type) is not str
           for edge in graph.edges):
        return UNSUPPORTED
    return graph.to_dict()


def freeze_ordered(value):
    """Detached, ordered and type-exact witness of the supported JSON subset."""
    kind = type(value)
    if kind is dict:
        if any(type(key) is not str for key in value):
            raise ValueError("unsupported witness key")
        return (dict, tuple((key, freeze_ordered(item)) for key, item in value.items()))
    if kind is list:
        return (list, tuple(freeze_ordered(item) for item in value))
    if kind is float:
        # hex distinguishes signed zero; non-finite values use legacy path.
        encoded = value.hex()
        if encoded in ("nan", "inf", "-inf"):
            raise ValueError("unsupported witness float")
        return (float, encoded)
    if kind in (str, int, bool, type(None)):
        return (kind, value)
    raise ValueError("unsupported witness value")


def equal_ordered(value, witness):
    """No overloaded equality, approximate numeric comparison, or aliases."""
    kind, expected = witness
    if type(value) is not kind:
        return False
    if kind is dict:
        return len(value) == len(expected) and all(
            type(key) is str and key == old_key and equal_ordered(item, old_item)
            for (key, item), (old_key, old_item) in zip(value.items(), expected)
        )
    if kind is list:
        return len(value) == len(expected) and all(
            equal_ordered(item, old_item) for item, old_item in zip(value, expected)
        )
    if kind is float:
        return value.hex() == expected
    return value == expected


def capture_witness(graph, expected, *, bindings_current, payload_of, freeze, equal, fingerprint):
    """Capture only against the consumer's live identity authority."""
    if not bindings_current():
        return None
    payload = payload_of(graph)
    if payload is UNSUPPORTED:
        return None
    try:
        witness = freeze(payload)
    except (ValueError, RecursionError):
        return None
    # Independently bind the detached witness to the original digest once.
    if fingerprint(graph) != expected or not equal(payload_of(graph), witness):
        return None
    return (expected, witness)


def matches_witness(graph, captured, expected, *, bindings_current, payload_of, equal):
    """False means use the consumer's original verifier, not refusal."""
    if captured is None or not bindings_current() or captured[0] != expected:
        return False
    try:
        payload = payload_of(graph)
        return payload is not UNSUPPORTED and equal(payload, captured[1])
    except (AttributeError, TypeError, ValueError, RecursionError):
        return False
