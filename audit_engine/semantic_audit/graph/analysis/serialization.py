"""Serialization of reusable semantic graph analysis artifacts."""

from __future__ import annotations

import json
import math
import os
import stat
import tempfile
from pathlib import Path
from typing import Iterable

from .results import ANALYSIS_SCHEMA_VERSION, GraphAnalysisResult


class AnalysisArtifactSerializer:
    @staticmethod
    def result_to_dict(result: GraphAnalysisResult) -> dict:
        return result.to_dict()

    @staticmethod
    def bundle_to_dict(results: Iterable[GraphAnalysisResult]) -> dict:
        materialized = list(results)
        return {
            "schema_version": ANALYSIS_SCHEMA_VERSION,
            "result_count": len(materialized),
            "results": [result.to_dict() for result in materialized],
        }

    @classmethod
    def write_bundle(
        cls,
        results: Iterable[GraphAnalysisResult],
        output_path: str | Path,
    ) -> Path:
        return publish_json_artifact(cls.bundle_to_dict(results), output_path, evolution=False)

    @classmethod
    def read_bundle(cls, path, *, expected_results):
        """Read only a bundle matching the supplied trusted results."""
        return read_json_artifact(path, expected=cls.bundle_to_dict(expected_results), evolution=False)


MAX_ARTIFACT_BYTES = 64 * 1024 * 1024


class PublicationUncertain(OSError):
    """Replacement completed but the directory sync failed. Read back before retry."""


def _unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON member")
        result[key] = value
    return result


def _finite(text):
    number = float(text)
    if not math.isfinite(number):
        raise ValueError("Non-finite JSON number")
    return number


def _decode(raw):
    if len(raw) > MAX_ARTIFACT_BYTES:
        raise ValueError("Artifact exceeds size limit")
    try:
        value = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_pairs,
                           parse_float=_finite, parse_constant=_finite)
        # Reject unpaired surrogate escapes even in ASCII-escaped artifacts.
        json.dumps(value, ensure_ascii=False, allow_nan=False).encode("utf-8")
        return value
    except RecursionError as exc:
        raise ValueError("Excessive JSON nesting") from exc


def _encode(value, *, evolution):
    raw = json.dumps(value, indent=2, ensure_ascii=evolution, sort_keys=evolution,
                     allow_nan=False).encode("utf-8")
    _decode(raw)
    return raw


def read_json_artifact(path, *, expected, evolution=True):
    """Verify exact bytes against a separately trusted payload before returning data."""
    target = Path(path)
    if not stat.S_ISREG(target.lstat().st_mode):
        raise ValueError("Expected a regular artifact")
    with target.open("rb") as stream:
        raw = stream.read(MAX_ARTIFACT_BYTES + 1)
    value = _decode(raw)
    if raw != _encode(expected, evolution=evolution):
        raise ValueError("Artifact differs from expected publication")
    return value


def _sync_directory(directory):
    if os.name == "posix":
        fd = os.open(directory, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
        try:
            os.fsync(fd)
        finally:
            os.close(fd)


def publish_json_artifact(payload, path, *, evolution=True):
    """Atomic replacement for a single writer in a trusted local directory.

    Use a private sibling file. A retry replaces the entire artifact. Readers
    never consume staging files. Directory sync is available on POSIX only.
    """
    raw = _encode(payload, evolution=evolution)
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    try:
        previous = target.lstat()
    except FileNotFoundError:
        previous = None
    if previous is not None and not stat.S_ISREG(previous.st_mode):
        raise ValueError("Refusing to replace non-regular artifact")
    with tempfile.NamedTemporaryFile(dir=target.parent, prefix=".audit-", delete=False) as stream:
        stage = Path(stream.name)
        try:
            if stream.write(raw) != len(raw):
                raise OSError("Incomplete artifact write")
            stream.flush()
            if previous is not None:
                os.chmod(stage, previous.st_mode & 0o777)
            os.fsync(stream.fileno())
            stream.close()
            with stage.open("rb") as check:
                if check.read(len(raw) + 1) != raw:
                    raise OSError("Staged artifact differs from encoded payload")
            os.replace(stage, target)
            try:
                _sync_directory(target.parent)
            except OSError as exc:
                raise PublicationUncertain(str(target)) from exc
        finally:
            try:
                stream.close()
            finally:
                stage.unlink(missing_ok=True)
    return target
