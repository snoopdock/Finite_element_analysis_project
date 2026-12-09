"""Single-object content-addressed retention for independently checked replay links."""
from __future__ import annotations

from dataclasses import dataclass
import json
import os
from pathlib import Path
import stat
import tempfile

from audit_engine.semantic_audit.graph.analysis import intent_capture as v2
from audit_engine.semantic_audit.graph.analysis import ordered_capture as ordered
from audit_engine.semantic_audit.graph.analysis import canonical_capture as canonical
from .envelope_link import (LINK_LIMIT, FLAGS, VerifiedReplayLink, canonical_object,
                            digest_text, read_replay_link)

SCHEMA = "semantic_envelope_transition_archive/v1"
LIMIT = 2 * canonical.ENVELOPE_LIMIT + LINK_LIMIT + 4096
MAX_POPULATION = 64
MAX_POPULATION_BYTES = 64 * 1024 * 1024


@dataclass(frozen=True)
class VerifiedEnvelopeArchive:
    archive_sha256: str
    raw: bytes
    transition: VerifiedReplayLink
    publication_authorized: bool = False
    reuse_authorized: bool = False
    producer_authenticated: bool = False
    planning_authorized: bool = False
    incremental_coverage_established: bool = False


def encode_archive(link_raw, *, predecessor_raw, successor_raw, **scope):
    """Frame already generated evidence after independent link correspondence.

    The caller must separately approve any subsequent archive digest.
    """
    checked = read_replay_link(link_raw, predecessor_raw=predecessor_raw,
                               successor_raw=successor_raw, **scope)
    raw = v2._wire({"schema": SCHEMA, "link": json.loads(checked.link_bytes),
                    "predecessor": json.loads(checked.predecessor_raw),
                    "successor": (json.loads(checked.successor_raw)
                                  if checked.successor_raw is not None else None),
                    **{k: False for k in FLAGS}})
    ordered.require(len(raw) <= LIMIT, "archive_size")
    return raw


def read_archive(raw, *, expected_archive_sha256, **scope):
    """Independent integrity and correspondence, never a currentness judgment."""
    require = ordered.require
    require(type(raw) is bytes and len(raw) <= LIMIT, "archive_size")
    require(digest_text(expected_archive_sha256) and
            v2.sha256(raw) == expected_archive_sha256, "archive_digest")
    value = canonical_object(raw, LIMIT, "archive")
    require(set(value) == {"schema", "link", "predecessor", "successor", *FLAGS}
            and value["schema"] == SCHEMA, "archive_schema")
    require(all(value[k] is False for k in FLAGS), "archive_authority")
    require(type(value["link"]) is dict and type(value["predecessor"]) is dict and
            (value["successor"] is None or type(value["successor"]) is dict), "archive_shape")
    checked = read_replay_link(v2._wire(value["link"]), predecessor_raw=v2._wire(value["predecessor"]),
                              successor_raw=(None if value["successor"] is None else
                                             v2._wire(value["successor"])), **scope)
    return VerifiedEnvelopeArchive(expected_archive_sha256, raw, checked)


def read_archive_population(requests):
    """Check a finite, explicitly supplied population; no directory-wide inference.

    Each request contains raw and all independent read_archive anchors/scope.
    Identical envelope bytes may occur in multiple transitions. Distinct
    envelope identities for one execution attempt are refused within this set.
    No global attempt uniqueness, discovery, or durable index is asserted.
    """
    require = ordered.require
    require(type(requests) in (tuple, list) and 1 <= len(requests) <= MAX_POPULATION,
            "archive_population_scope")
    require(all(type(r) is dict and type(r.get("raw")) is bytes for r in requests),
            "archive_population_shape")
    require(sum(len(r["raw"]) for r in requests) <= MAX_POPULATION_BYTES, "archive_population_size")
    verified = []
    attempts = {}
    for request in requests:
        item = read_archive(**request)
        link = json.loads(item.transition.link_bytes)
        for descriptor in (link["predecessor"], link["successor"]):
            if descriptor is None:
                continue
            attempt, key = descriptor["attempt_id"], descriptor["envelope_sha256"]
            require(attempts.get(attempt, key) == key, "archive_population_attempt_collision")
            attempts[attempt] = key
        verified.append(item)
    return tuple(verified)


def _path(root, digest):
    ordered.require(digest_text(digest), "archive_digest")
    root = Path(root)
    ordered.require(root.is_dir(), "archive_root")
    return root / (digest + ".json")


def _read_object(path):
    # Trusted existing directory, not an adversarial filesystem sandbox.
    # Refuse non-regular objects and symlinks at the observed endpoint.
    ordered.require(stat.S_ISREG(path.lstat().st_mode), "archive_object_type")
    with path.open("rb") as stream:
        return stream.read(LIMIT + 1)


def load_archive(root, *, expected_archive_sha256, **scope):
    target = _path(root, expected_archive_sha256)
    return read_archive(_read_object(target), expected_archive_sha256=expected_archive_sha256,
                        **scope)


def store_archive(root, raw, *, expected_archive_sha256, **scope):
    """Verify before write; same-directory fsynced temp, atomic no-overwrite link.

    No replacement fallback; identical existing bytes are idempotent.
    Directory fsync on POSIX. No universal power-loss or hostile-path claim.
    If failure follows publication the caller must re-read, not infer success.
    """
    read_archive(raw, expected_archive_sha256=expected_archive_sha256, **scope)
    target = _path(root, expected_archive_sha256)
    fd, temp = tempfile.mkstemp(prefix=".envelope-", dir=target.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        try:
            os.link(temp, target)
        except FileExistsError:
            ordered.require(_read_object(target) == raw, "archive_object_conflict")
        if os.name == "posix":
            directory = os.open(target.parent, os.O_RDONLY)
            try:
                os.fsync(directory)
            finally:
                os.close(directory)
    finally:
        os.unlink(temp)
    return target
