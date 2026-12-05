"""F2e.2: pin measured identity candidates, classify literal namespace call sites,
and exercise the actual legacy persisted scientific-state reader.

This is a finite compatibility ledger, not proof of external/dynamic closure.
No prospective codec is implemented or authorized here.
"""
import ast
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

import pytest

from tools.scan_f1_compatibility import git, scan
from audit_engine.semantic_audit.graph.persistent_domain_state import (
    PersistentDomainGraphStore, GraphStoreError,
)

ROOT = Path(__file__).resolve().parents[2]
PREFIX = "audit_engine.semantic_audit.graph.analysis"
IDENTITY = PREFIX + ".identity"
SYMBOLS = ("deterministic_id", "edge_payload", "edge_fingerprint", "graph_fingerprint")
ANCHORS = {IDENTITY, PREFIX}
RUNTIME = "audit_engine/semantic_audit/"
MEASURED_CANDIDATE_SHA256 = "6c341dc8920f8cda562e4822b602f269ef72f8b819a6e4f93dc183f9943918d5"
MEASURED_DIRECT_SHA256 = "982fcfa911354d5430921acd2c35e485eb5fbf4ddc288376e522c105db60307e"
# Exact measured candidate blobs on the four edited paths that were candidates.
MEASURED_EDITED = {
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "b896d4cc8ae68ca93a5ce031bff90cc82cd520dc",
    "docs/audit-engine/AE-46-S1.20-F2e.1-Identity-and-Computational-Boundary-Reconciliation.md": "16022935ed200753ac1ae16b7bd436155b4c2c28",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "f08cf2c10354b5f1bf73e7473574d3e7b1c3daee",
    "tests/structural_organization/test_f2e1_identity_boundary.py": "3c7c574eb799515bf09ce67011272fdf8386bc23",
}
INTERVENTION = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py",
    "tests/structural_organization/test_f2d1_query_boundary.py",
    "tests/structural_organization/test_f2e1_identity_boundary.py",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md",
    "docs/audit-engine/AE-46-S1.20-F2e.1-Identity-and-Computational-Boundary-Reconciliation.md",
    "docs/audit-engine/AE-46-S1.20-F2e.2-Identity-Contract-and-Consumer-Ledger.md",
    "tests/structural_organization/test_f2e2_identity_contract.py",
    "validation/profiles/G3.0.18.yaml",
}
# All 24 directly importing runtime files with deterministic_id, plus its
# defining module. Sites here are literal direct calls, not indirect aliases.
NAMESPACE_SITES = {
    "graph/analysis/identity.py": [["edge",24],["graph",32]],
    "ae13/bindings.py": [["verification-receipt",24]],
    "evolution/delta.py": [["graph-delta",28]],
    "evolution/execution.py": [["reverification-execution",28]],
    "evolution/memory.py": [["memory-record",28]],
    "evolution/memory_queries.py": [["memory-query",24]],
    "evolution/reverification.py": [["reverification-task",24],["reverification-plan",28]],
    "evolution/snapshots.py": [["node",24],["edge-occurrence",28],["graph-snapshot",28]],
    "evolution/topology.py": [["topology-summary",24],["topology-delta",24]],
    "findings/factory.py": [["finding",24]],
    "graph/analysis/context.py": [["semantic-context",24]],
    "graph/analysis/helpers.py": [["analysis",24]],
    "graph/analysis/impact.py": [["dependency-cycle",24]],
    "graph/analysis/observations.py": [["obs",24]],
    "high_assurance/models.py": [["validation-envelope",24],["verification-witness",24],["high-assurance-request",24],["high-assurance-result",24],["high-assurance-execution",24]],
    "integration/reverification_orchestration.py": [["reverification-orchestration-preparation",28],["reverification-orchestration-reconciliation",28],["budget-aware-reverification",28]],
    "orchestration/adaptive.py": [["adaptive-verification-session",28]],
    "orchestration/execution.py": [["audit-orchestration-execution",28]],
    "orchestration/models.py": [["verification-objective",24],["orchestration-action",24]],
    "orchestration/planner.py": [["audit-orchestration-plan",28]],
    "orchestration/replanning.py": [["audit-orchestration-plan",28],["adaptive-verification-replan",28]],
    "verification/candidates.py": [["candidate",24]],
    "verification/integrity.py": [["obligation",24],["verification-attempt",24],["verification-receipt",24]],
    "verification/models.py": [["obligation",24],["verification-attempt",24]],
    "verification/receipts.py": [["verification-receipt",24]],
}
STATE = ".graph-state/scientific/"
RECEIPT = "1196f2b4619d9c4624bc154cd958cdc5f1c14b1d90abbc6ee26e56c004400771"
OBJECT = "b8d639fc22229c8861249483273b28d569dc268e77e22268472aa3ffbbaf9aa6"
FINGERPRINT = "graph:f171ca9d4f1eb9be4a4f35f1fcc555c1"


def digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=True, sort_keys=True,
                                     separators=(",", ":")).encode()).hexdigest()


def role(path, direct):
    if path == RUNTIME + "graph/analysis/identity.py":
        return "legacy-definition"
    if path.startswith("audit_engine/"):
        return "runtime-direct-import" if path in direct else "runtime-field-or-token"
    if path.startswith("tests/"):
        return "test"
    if path.startswith("tools/"):
        return "tool-direct-import" if path in direct else "tool-field-or-token"
    if path.startswith((".graph-state/", "artifacts/", "docs/audit-engine/evidence/")):
        return "persisted-artifact"
    if path.startswith(("specs/", "evaluation/", "docs/schemas/")):
        return "schema-or-specification"
    if path.startswith("docs/"):
        return "documentation"
    raise AssertionError("unclassified candidate: " + path)


@pytest.fixture(scope="module")
def census():
    token = re.compile(r"\b(?:" + "|".join(SYMBOLS) + r")\b", re.ASCII)
    dotted = re.compile(r"audit_engine[./]semantic_audit[./]graph[./]analysis[./]identity", re.ASCII)
    report = scan(ROOT, symbols=SYMBOLS, anchors=ANCHORS, token=token,
                  dotted=dotted, all_regular=True, schema="ae46/f2e2-identity-census/v1")
    rows = {r["path"]: r for r in report["rows"]}
    assert len(rows) == 2567 and report["entry_count"] == 2567
    assert report["statuses"] == {"excluded_opaque_format": 13, "scanned": 2554}
    direct = {p: sorted({i["symbol"] for i in r.get("target_imports", [])
                         if i["module"] in ANCHORS}) for p, r in rows.items()}
    direct = {p: names for p, names in direct.items() if names}
    candidates = {}
    for p, row in rows.items():
        raw = row.get("raw_ascii_signals", {})
        if (row.get("symbol_lines") or row.get("dotted_lines") or row.get("target_imports")
                or raw.get("symbol_lines") or raw.get("dotted_lines")):
            candidates[p] = row["blob"]
    return report, direct, candidates


def test_measured_f2e1_candidate_inventory_and_classification(census, record_testsuite_property):
    report, direct, candidates = census
    # Current source is protected by the independent exact inverse-tree gate.
    # Restore measured candidate membership using explicit intervention paths,
    # not a historical Git checkout (the dispatcher can be shallow).
    f2e3_intervention = {
        "tests/structural_organization/test_f2b3_packaging_integrity.py",
        "docs/audit-engine/AE-46-S1.20-F2e.3-Experimental-Identity-Qualification.md",
        "tests/structural_organization/test_f2e3_identity_qualification.py",
        "tests/structural_organization/f2e3_experiment.py",
        "validation/profiles/G3.0.19.yaml",
    }
    f2e4_intervention = {
        "audit_engine/semantic_audit/graph/analysis/identity.py",
        "tests/structural_organization/test_f1_packaging_baseline.py",
        "graph_engine/model/edge_projection.py",
        "docs/audit-engine/AE-46-S1.20-F2e.4-Edge-Projection-Extraction.md",
        "tests/structural_organization/test_f2e4_edge_projection.py",
        "validation/profiles/G3.0.20.yaml",
    }
    f2f1_intervention = {
        "docs/audit-engine/AE-46-S1.20-F2f.1-Context-Witness-and-Evidence-Boundary.md",
        "tests/structural_organization/test_f2f1_witness_boundary.py",
        "validation/profiles/G3.0.21.yaml",
    }
    f2f2_intervention = set(["docs/audit-engine/AE-46-S1.20-F2f.2-Neutral-Witness-and-Consumer-Projection-Specification.md","tests/structural_organization/test_f2f2_witness_contract.py","validation/profiles/G3.0.22.yaml"])
    f2f3_intervention = set(["tests/structural_organization/f2f3_experiment.py","tests/structural_organization/f2f3_legacy_probe.py","tests/structural_organization/test_f2f3_witness_qualification.py","docs/audit-engine/AE-46-S1.20-F2f.3-Detached-Witness-Qualification.md","validation/profiles/G3.0.23.yaml"])
    f2f4_intervention = set(["docs/audit-engine/AE-46-S1.20-F2f.4-Witness-Extraction-Adjudication.md","tests/structural_organization/test_f2f4_extraction_boundary.py","validation/profiles/G3.0.24.yaml"])
    f2g1_intervention = set(["docs/audit-engine/AE-46-S1.20-F2g.1-Analyzer-Binding-and-Autonomy-Boundary.md","tests/structural_organization/test_f2g1_analyzer_binding.py","validation/profiles/G3.0.25.yaml"])
    f2g2_intervention = set(["docs/audit-engine/AE-46-S1.20-F2g.2-Per-Call-Analyzer-Binding-Contract.md","tests/structural_organization/test_f2g2_binding_contract.py","validation/profiles/G3.0.26.yaml"])
    f2g3_intervention = set(["docs/audit-engine/AE-46-S1.20-F2g.3-Detached-Analyzer-Binding-Qualification.md","tests/structural_organization/test_f2g3_detached_binding.py","validation/profiles/G3.0.27.yaml"])
    f2g3r2_intervention = set(["docs/audit-engine/AE-46-S1.20-F2g.3-R2-Technical-Review-and-Verification-Boundary.md","tests/structural_organization/test_f2g3_r2_verification_boundary.py","validation/profiles/G3.0.28.yaml"])
    f2g3r3_intervention = set(["docs/audit-engine/AE-46-S1.20-F2g.3-R3-Recoverable-Evidence-Bundle.md","tests/structural_organization/test_f2g3_r3_evidence_bundle.py","validation/profiles/G3.0.29.yaml"])
    f2g3r4_intervention = set(["docs/audit-engine/AE-46-S1.20-F2g.3-R4-Independent-and-Metamorphic-Qualification.md","tests/structural_organization/test_f2g3_r4_independent_qualification.py","validation/profiles/G3.0.30.yaml"])
    f2g4_intervention = set(["docs/audit-engine/AE-46-S1.20-F2g.4-Integration-Adjudication.md","tests/structural_organization/test_f2g4_integration_boundary.py","validation/profiles/G3.0.31.yaml"])
    f2h1_intervention = set(["docs/audit-engine/AE-46-S1.20-F2h.1-Public-Request-and-Effective-Operation-Boundary.md","tests/structural_organization/test_f2h1_public_operation_boundary.py","validation/profiles/G3.0.32.yaml"])
    f2h2_intervention = set(["docs/audit-engine/AE-46-S1.20-F2h.2-Minimal-Computational-Operation-Contract.md","tests/structural_organization/test_f2h2_operation_contract.py","validation/profiles/G3.0.33.yaml"])
    f2h3_intervention = set(["docs/audit-engine/AE-46-S1.20-F2h.3-Actual-Consumer-Operation-Bridge-Qualification.md","tests/structural_organization/test_f2h3_operation_bridge.py","validation/profiles/G3.0.34.yaml"])
    f2i1_intervention = set(["docs/audit-engine/AE-46-S1.20-F2i.1-Shared-Traversal-Admission-Characterization.md","tests/structural_organization/test_f2i1_shared_walk_admission.py","validation/profiles/G3.0.35.yaml"])
    f2i2_intervention = set(["docs/audit-engine/AE-46-S1.20-F2i.2-Neutral-Selector-Preparation-Specification.md","tests/structural_organization/test_f2i2_selector_preparation_contract.py","validation/profiles/G3.0.36.yaml"])
    f2j4_intervention = set(["graph_engine/algorithms/__init__.py","graph_engine/algorithms/strong_components.py","tests/structural_organization/test_f2j4_scc_extraction.py","validation/profiles/G3.0.40.yaml"])
    f2j3_intervention = set(["tests/structural_organization/test_f2j3_scc_qualification.py","validation/profiles/G3.0.39.yaml"])
    f2j1_intervention = set(["docs/audit-engine/AE-46-S1.20-F2j.1-SCC-Computational-Boundary.md","tests/structural_organization/test_f2j1_scc_boundary.py","validation/profiles/G3.0.38.yaml"])
    f2i3a_intervention = set(["graph_engine/contracts/selector_preparation.py","tests/structural_organization/test_f2i3a_selector_extraction.py","docs/audit-engine/AE-46-S1.20-F2i.3A-Neutral-Selector-Extraction.md","validation/profiles/G3.0.37.yaml"])
    f2k1_intervention = {"docs/audit-engine/AE-46-S1.20-F2k.1-Traversal-Computational-Boundary.md", "tests/structural_organization/test_f2k1_traversal_boundary.py", "validation/profiles/G3.0.41.yaml"}
    f2k5a_intervention = {"tests/structural_organization/test_f2k5a_reference_qualification.py", "validation/profiles/G3.0.42.yaml"}
    f2k5b_intervention = {"tests/structural_organization/test_f2k5b_occurrence_observation.py", "validation/profiles/G3.0.43.yaml"}
    f2k5c_intervention = {"tests/structural_organization/test_f2k5c_mutation_and_exclusion.py", "validation/profiles/G3.0.44.yaml"}
    f2k5d_intervention = {"tests/structural_organization/_f2k5d_neutral_prototype.py", "tests/structural_organization/test_f2k5d_comparative_feasibility.py", "validation/profiles/G3.0.45.yaml"}
    f2k5e_intervention = {"tests/structural_organization/test_f2k5e_finite_candidate_qualification.py", "validation/profiles/G3.0.46.yaml"}
    unchanged = {p: sha for p, sha in candidates.items()
                 if p not in INTERVENTION | f2e3_intervention | f2e4_intervention | f2f1_intervention | f2f2_intervention | f2f3_intervention | f2f4_intervention | f2g1_intervention | f2g2_intervention | f2g3_intervention | f2g3r2_intervention | f2g3r3_intervention | f2g3r4_intervention | f2g4_intervention | f2h1_intervention | f2h2_intervention | f2h3_intervention | f2i1_intervention | f2i2_intervention | f2i3a_intervention | f2j1_intervention | f2j3_intervention | f2j4_intervention | f2k1_intervention | f2k5a_intervention | f2k5b_intervention | f2k5c_intervention | f2k5d_intervention | f2k5e_intervention}
    # The exact prior identity blob is restored by the inverse tree gate.
    unchanged["audit_engine/semantic_audit/graph/analysis/identity.py"] = "cba61758a5727d24f7494b79c1616b9947c2fa0a"
    # Packaging probe was a measured historical candidate; restore its exact
    # original blob, already enforced by the cumulative inverse tree gate.
    unchanged["tests/structural_organization/test_f2b3_packaging_integrity.py"] = "1191bd53ae7f944e6272b54938d772b2723badaa"
    # Historical traversal bytes are recovered by the F2i.3A inverse gate.
    unchanged["audit_engine/semantic_audit/graph/analysis/traversal.py"] = "48e136af7a14f1a3217d4202a6319c4b158912b1"
    # Exact F2j.4 inverse independently reconstructs the historical SCC caller.
    unchanged["audit_engine/semantic_audit/graph/analysis/impact.py"] = "b75f2185d1f8776be644c8a6d84d54f166d80ef7"
    assert len(unchanged) == 201
    assert digest(sorted(unchanged.items())) == "d82c0175257f2bb047e9b43468c6624130ea8e973e7f568b657673aa6de790c8"
    measured = {**unchanged, **MEASURED_EDITED}
    assert len(measured) == 205 and digest(sorted(measured.items())) == MEASURED_CANDIDATE_SHA256
    assert len(direct) == 58 and digest(direct) == MEASURED_DIRECT_SHA256
    assert sum(p.startswith("audit_engine/") for p in direct) == 49
    classified = [{"path": p, "blob": sha, "role": role(p, direct),
                   "direct_symbols": direct.get(p, [])} for p, sha in sorted(measured.items())]
    assert len(classified) == 205 and all(x["role"] for x in classified)
    record_testsuite_property("f2e2_measured_consumer_ledger", json.dumps({
        "measured_commit": "701678f69abfde60e457def6d4c6db9b9ac374ef", "current_commit": report["commit"],
        "historical_candidate_sha256": MEASURED_CANDIDATE_SHA256,
        "direct_import_sha256": MEASURED_DIRECT_SHA256,
        "classification_counts": dict(Counter(x["role"] for x in classified)),
        "entries": classified, "current_candidates": sorted(candidates),
        "interpretation": "path-level routing only for token/field references; external and dynamic closure open",
    }, sort_keys=True))


def test_runtime_literal_namespace_sites(census, record_testsuite_property):
    _, direct, _ = census
    selected = {p.removeprefix(RUNTIME) for p, names in direct.items()
                if p.startswith(RUNTIME) and "deterministic_id" in names}
    assert selected == set(NAMESPACE_SITES) - {"graph/analysis/identity.py"}
    observed = {}
    for path, expected in NAMESPACE_SITES.items():
        tree = ast.parse(git(ROOT, "show", "HEAD:" + RUNTIME + path))
        sites = []
        for call in ast.walk(tree):
            if not isinstance(call, ast.Call) or not isinstance(call.func, ast.Name):
                continue
            if call.func.id != "deterministic_id":
                continue
            assert call.args and isinstance(call.args[0], ast.Constant)
            width = [k.value for k in call.keywords if k.arg == "length"]
            assert len(width) == 1 and isinstance(width[0], ast.Constant)
            assert type(width[0].value) is int
            sites.append((call.args[0].value, width[0].value, call.lineno))
        assert Counter((n, w) for n, w, _ in sites) == Counter(map(tuple, expected)), path
        observed[path] = sorted(sites)
    flat = [(n, w) for sites in observed.values() for n, w, _ in sites]
    assert len(flat) == 41 and len({n for n, _ in flat}) == 36
    assert {w for _, w in flat} == {24, 28, 32}
    record_testsuite_property("f2e2_literal_namespace_sites", json.dumps(observed, sort_keys=True))


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def wire(value):
    # Independent byte framing of the existing GE-02 store contract.
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8") + b"\n"


def install_historical_state(root):
    for rel in ("HEAD.json", "commits/" + RECEIPT + ".json", "objects/" + OBJECT + ".json"):
        raw = git(ROOT, "show", "HEAD:" + STATE + rel)
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        if rel != "HEAD.json":
            assert sha(raw) == path.stem
        assert wire(json.loads(raw)) == raw
    head = json.loads((root / "HEAD.json").read_bytes())
    assert head["receipt_sha256"] == RECEIPT
    assert head["head_sha256"] == sha(wire({k: v for k, v in head.items() if k != "head_sha256"}))
    return PersistentDomainGraphStore(root)


def test_historical_scientific_store_reader_exact_bytes(tmp_path, record_testsuite_property):
    root = tmp_path / "historical"
    store = install_historical_state(root)
    result = store.verify()
    assert result["status"] == "verified" and result["commits_verified"] == 1
    assert result["head"] == RECEIPT and result["generation"] == 1
    assert result["graph_fingerprint"] == FINGERPRINT
    snapshot = json.loads((root / "objects" / (OBJECT + ".json")).read_bytes())
    assert store.current_view().snapshot() == snapshot
    assert snapshot["authoritative_mutation_permitted"] is False
    assert snapshot["scientific_truth_established"] is False
    record_testsuite_property("f2e2_historical_scientific_store", json.dumps(result, sort_keys=True))


@pytest.mark.parametrize("layer,message", [
    ("receipt", "Graph receipt and snapshot mismatch"),
    ("snapshot", "Persisted graph failed independent structural reconstruction"),
])
def test_rehashed_inconsistent_graph_fingerprint_is_refused(tmp_path, layer, message):
    root = tmp_path / "historical"
    store = install_historical_state(root)
    assert store.verify()["status"] == "verified"
    receipt = json.loads((root / "commits" / (RECEIPT + ".json")).read_bytes())
    forged = "graph:" + "0" * 32
    assert forged != receipt["graph_fingerprint"]
    receipt["graph_fingerprint"] = forged
    if layer == "snapshot":
        snapshot = json.loads((root / "objects" / (OBJECT + ".json")).read_bytes())
        snapshot["graph_fingerprint"] = forged
        # GE-01 snapshot_sha256 uses no newline, unlike GE-02 CAS framing.
        snapshot["snapshot_sha256"] = sha(wire({
            k: v for k, v in snapshot.items() if k != "snapshot_sha256"
        })[:-1])
        raw = wire(snapshot)
        receipt["snapshot_object_sha256"] = sha(raw)
        (root / "objects" / (sha(raw) + ".json")).write_bytes(raw)
    raw = wire(receipt)
    (root / "commits" / (sha(raw) + ".json")).write_bytes(raw)
    head = {"schema_version": "ge02-state-head/v1", "receipt_sha256": sha(raw)}
    head["head_sha256"] = sha(wire(head))
    (root / "HEAD.json").write_bytes(wire(head))
    with pytest.raises(GraphStoreError, match=message):
        store.verify()
