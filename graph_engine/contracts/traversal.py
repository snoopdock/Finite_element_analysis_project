"""Domain-neutral direction vocabulary for directed graph traversal."""

from enum import Enum


class TraversalDirection(str, Enum):
    OUTGOING = "outgoing"
    INCOMING = "incoming"
    BOTH = "both"
