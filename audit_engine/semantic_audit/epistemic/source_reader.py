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
    expected_inventory = source_manifest.get("source_inventory", {}).get("sha256")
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
    # When the provider declares a Git object format, independently verify the
    # Git blob OID as well as the manifest's SHA-256 content digest.
    try:
        identity = reader.snapshot_identity()
    except Exception as exc:
        raise SourceReaderError("snapshot_identity_unavailable") from exc
    algorithm = identity.get("object_hash_algorithm") if isinstance(identity, Mapping) else None
    git_oid = metadata.get("git_object_oid")
    if algorithm is not None:
        if not isinstance(algorithm, str) or not algorithm or not isinstance(git_oid, str):
            raise SourceReaderError("git_blob_identity_missing:" + path)
        try:
            object_digest = hashlib.new(algorithm)
        except ValueError as exc:
            raise SourceReaderError("git_object_hash_algorithm_unsupported") from exc
        object_digest.update(f"blob {len(raw)}\\0".encode("ascii"))
        object_digest.update(raw)
        if object_digest.hexdigest() != git_oid:
            raise SourceReaderError("git_blob_oid_mismatch:" + path)
    return raw
