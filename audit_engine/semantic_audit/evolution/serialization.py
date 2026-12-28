"""Serialization helpers for G3.2 evolution artifacts."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from audit_engine.semantic_audit.graph.analysis.serialization import (
    publish_json_artifact, read_json_artifact as _read_json_artifact,
)


def write_json_artifact(payload: Any, path: str | Path) -> None:
    if hasattr(payload, "to_dict"):
        payload = payload.to_dict()
    publish_json_artifact(payload, path)


def read_json_artifact(path: str | Path, *, expected: Any) -> Any:
    """Recover a complete artifact against a trusted expected value."""
    if hasattr(expected, "to_dict"):
        expected = expected.to_dict()
    return _read_json_artifact(path, expected=expected)
