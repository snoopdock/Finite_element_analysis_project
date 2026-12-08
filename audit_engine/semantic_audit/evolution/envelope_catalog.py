"""Bounded task-local historical evidence catalog; no currentness or replay authority."""
from __future__ import annotations

from dataclasses import dataclass
import json
import re

from audit_engine.semantic_audit.graph.analysis import intent_capture as v2
from audit_engine.semantic_audit.graph.analysis import ordered_capture as ordered
from audit_engine.semantic_audit.graph.analysis import canonical_capture as canonical
from .ordered_admission import read_ordered
from .canonical_admission import read_canonical

MAX_ENTRIES = 1024
MAX_BYTES = 64 * 1024 * 1024
MAX_APPROVALS = 10000
BASE_CONTEXT = canonical.BASE_CONTEXT


def _digest(value):
    return type(value) is str and re.fullmatch(r"[0-9a-f]{64}", value) is not None


@dataclass(frozen=True)
class EnvelopeEntry:
    """Immutable historical bytes and descriptive indexes, not a result capability."""
    mode: str
    envelope_sha256: str
    source_binding_sha256: str
    computation_sha256: str
    receipt_sha256: str
    attempt_id: str
    analysis_alias: str
    result_sha256: str
    raw: bytes
    publication_authorized: bool = False
    reuse_authorized: bool = False
    producer_authenticated: bool = False
    planning_authorized: bool = False


class EnvelopeEvidenceCatalog:
    """Explicit digest allowlist; synchronous, task-local and bounded.

    No alias-based result retrieval, no trusted-context inference, no conversion
    of legacy artifacts, no mutable approval API. A digest approval and exact
    expected input scope are external premises, not producer authentication.
    Not a durable archive, a concurrent registry or a working-memory adapter.
    """

    def __init__(self, approved_envelope_digests, *, max_entries=MAX_ENTRIES, max_bytes=MAX_BYTES):
        require = ordered.require
        require(type(approved_envelope_digests) in (tuple, list, set, frozenset),
                "catalog_allowlist_shape")
        require(len(approved_envelope_digests) <= MAX_APPROVALS and
                all(_digest(x) for x in approved_envelope_digests), "catalog_allowlist_digest")
        require(type(max_entries) is int and 1 <= max_entries <= MAX_ENTRIES and
                type(max_bytes) is int and 1 <= max_bytes <= MAX_BYTES, "catalog_limits")
        self._approved = frozenset(approved_envelope_digests)
        self._max_entries = max_entries
        self._max_bytes = max_bytes
        self._entries: dict[str, EnvelopeEntry] = {}

    def _checked(self, raw, *, expected_sha256, mode, graph, query, semantic_context,
                 backend, producer_revision):
        require = ordered.require
        require(_digest(expected_sha256) and expected_sha256 in self._approved,
                "catalog_unapproved")
        require(type(mode) is str and mode in ("ordered", "canonical"), "catalog_mode")
        # No reserved canonical label on the ordered route and no automatic
        # reinterpretation of arbitrary existing semantic contracts.
        require(type(semantic_context) is v2.SemanticContext and
                semantic_context.schema_version == "semantic_context/v1" and
                semantic_context.analysis_contract_version == BASE_CONTEXT, "catalog_context_scope")
        require(type(raw) is bytes and len(raw) <= self._max_bytes, "catalog_wire_size")
        args = dict(expected_sha256=expected_sha256, graph=graph, query=query,
                    semantic_context=semantic_context, backend=backend,
                    producer_revision=producer_revision)
        if mode == "ordered":
            result = read_ordered(raw, **args)
            source = computation = result.binding_sha256
            capture = result.capture
        else:
            result = read_canonical(raw, **args)
            source = result.source_binding_sha256
            computation = result.computation_sha256
            capture = result.ordered.capture
        require(result.envelope_sha256 == expected_sha256 and
                not result.reuse_authorized and not result.publication_authorized and
                not result.producer_authenticated, "catalog_correspondence")
        receipt = json.loads(capture.receipt_bytes)
        return EnvelopeEntry(mode, expected_sha256, source, computation,
                             capture.receipt_sha256, receipt["attempt_id"],
                             receipt["legacy_analysis_id"], receipt["result_sha256"], raw)

    def admit(self, raw, *, expected_sha256, mode, graph, query, semantic_context,
              backend, producer_revision):
        """Check exact correspondence before any state mutation; idempotent by bytes."""
        entry = self._checked(raw, expected_sha256=expected_sha256, mode=mode, graph=graph,
                              query=query, semantic_context=semantic_context, backend=backend,
                              producer_revision=producer_revision)
        require = ordered.require
        prior = self._entries.get(expected_sha256)
        if prior is not None:
            require(prior == entry, "catalog_envelope_collision")
            return prior
        require(all(row.attempt_id != entry.attempt_id for row in self._entries.values()),
                "catalog_attempt_collision")
        require(len(self._entries) < self._max_entries, "catalog_entry_limit")
        require(sum(len(row.raw) for row in self._entries.values()) + len(raw) <= self._max_bytes,
                "catalog_byte_limit")
        self._entries[expected_sha256] = entry
        return entry

    def read(self, *, expected_sha256, mode, graph, query, semantic_context, backend,
             producer_revision):
        """Retrieve only after revalidating complete historical evidence against scope."""
        require = ordered.require
        require(_digest(expected_sha256) and expected_sha256 in self._approved,
                "catalog_unapproved")
        prior = self._entries.get(expected_sha256)
        require(prior is not None, "catalog_unknown")
        entry = self._checked(prior.raw, expected_sha256=expected_sha256, mode=mode, graph=graph,
                              query=query, semantic_context=semantic_context, backend=backend,
                              producer_revision=producer_revision)
        require(entry == prior, "catalog_record_changed")
        return prior

    def digests_for_analysis_alias(self, analysis_id):
        """Diagnostic one-to-many lookup only; no result selection or authority."""
        if type(analysis_id) is not str:
            return ()
        return tuple(sorted(key for key, entry in self._entries.items()
                            if entry.analysis_alias == analysis_id))

    def __len__(self):
        return len(self._entries)
