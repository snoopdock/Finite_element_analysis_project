"""Typed source-reader contract shared by snapshot-bound extraction stages."""
from __future__ import annotations

import hashlib
from typing import Any, Protocol, runtime_checkable
from collections.abc import Mapping


class SourceReaderError(ValueError):
    """A source reader cannot prove that returned bytes belong to the requested snapshot."""


@runtime_checkable
class SourceReader(Protocol):
    """Minimal immutable-source interface required by extractor stages."""
    def snapshot_identity(self) -> dict[str, Any]: ...
    def entry_metadata(self, path: str) -> dict[str, Any]: ...
    def read_entry(self, path: str) -> bytes: ...


def verify_source_reader(reader: SourceReader, source_manifest: Mapping[str, Any],
                         inventory: Mapping[str, Any]) -> dict[str, Any]:
    if not isinstance(reader, SourceReader):
        raise SourceReaderError("source_reader_protocol_incomplete")
    try:
        identity = reader.snapshot_identity()
    except Exception as exc:
        raise SourceReaderError("snapshot_identity_unavailable") from exc
    if not isinstance(identity, Mapping):
        raise SourceReaderError("snapshot_identity_invalid")
    if identity.get("source_snapshot_id") != source_manifest.get("source_snapshot_id"):
        raise SourceReaderError("source_snapshot_id_mismatch")
    expected_inventory = inventory.get("inventory_sha256") or source_manifest.get("source_inventory", {}).get("sha256")
    if identity.get("source_inventory_sha256") != expected_inventory:
        raise SourceReaderError("source_inventory_sha256_mismatch")
    source = source_manifest.get("source", {})
    for provider_key, manifest_key in (("commit_oid", "commit_oid"),
                                        ("root_tree_oid", "root_tree_oid"),
                                        ("object_hash_algorithm", "commit_oid_algorithm")):
        expected = source.get(manifest_key)
        if expected is not None and identity.get(provider_key) != expected:
            raise SourceReaderError(provider_key + "_mismatch")
    return dict(identity)


def read_source_entry(reader: SourceReader, path: str,
                      expected_content_sha256: str | None = None) -> bytes:
    if not isinstance(path, str) or not path or path.startswith("/") or "\\" in path or any(
        part in {"", ".", ".."} for part in path.split("/")
    ):
        raise SourceReaderError("unsupported_entry:unsafe_relative_source_path")
    try:
        metadata = reader.entry_metadata(path)
    except Exception as exc:
        raise SourceReaderError("entry_metadata_unavailable:" + path) from exc
    if not isinstance(metadata, Mapping):
        raise SourceReaderError("entry_metadata_invalid:" + path)
    if metadata.get("object_type") != "blob" or metadata.get("mode") not in {"100644", "100755"}:
        raise SourceReaderError("unsupported_entry:source_not_regular_file_blob")
    declared = metadata.get("content_sha256")
    if not isinstance(declared, str) or (expected_content_sha256 is not None and declared != expected_content_sha256):
        raise SourceReaderError("entry_content_identity_mismatch:" + path)
    try:
        raw = reader.read_entry(path)
    except Exception as exc:
        raise SourceReaderError("entry_read_failed:" + path) from exc
    if not isinstance(raw, bytes):
        raise SourceReaderError("entry_bytes_invalid:" + path)
    if hashlib.sha256(raw).hexdigest() != declared:
        raise SourceReaderError("entry_content_sha256_mismatch:" + path)
    return raw
