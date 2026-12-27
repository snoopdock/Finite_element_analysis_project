"""R3c.5: actual consumer characterization, not lifecycle or activation repair."""
import ast
import copy
import json
from pathlib import Path

import pytest

from audit_engine.semantic_audit.core.semantic_graph import SemanticNode
from audit_engine.semantic_audit.graph.analysis import intent_capture as v2
from audit_engine.semantic_audit.graph.analysis import ordered_capture as ordered
from audit_engine.semantic_audit.graph.analysis import canonical_capture as canonical
from audit_engine.semantic_audit.graph.analysis.memory import GraphAnalysisMemory
from audit_engine.semantic_audit.evolution.canonical_admission import read_canonical
from audit_engine.semantic_audit.evolution.ordered_admission import read_ordered
from audit_engine.semantic_audit.evolution.intent_execution import _materialize
from audit_engine.semantic_audit.evolution import intent_archive, intent_replay
from audit_engine.semantic_audit.evolution.replay import replay_analysis
from audit_engine.semantic_audit.evolution.memory import AuditLongTermMemory
from audit_engine.semantic_audit.evolution import SemanticGraphEvolutionService, IncrementalReverificationService
from audit_engine.semantic_audit.evolution.conservative_path import assess_conservative_path

import test_oi10_r1_path_frontier_characterization as r1
import test_oi10_r3c1_identity_order as r3c

REV = "0c497d49d0d7a030947c9c7f3062fe543563b234"
ROOT = Path(__file__).resolve().parents[2]


def scope(graph, query, backend):
    return dict(graph=graph, query=query, semantic_context=r1.CTX,
                backend=backend, producer_revision=REV)


def typed(cap, graph, context):
    result, _, _ = _materialize(cap, graph, context)
    assert v2._wire(result.to_dict()) == cap.result_bytes
    return result


def variant(result, kind):
    return r3c.variant(result, kind)


def fixture(kind, backend):
    left, right = r3c.pair(kind)
    q = r3c.query("path", "system-" + kind)
    args = scope(right, q, backend)
    raw = canonical.capture_canonical(**args)
    cap = read_canonical(raw, expected_sha256=v2.sha256(raw), **args)
    ctx = canonical.canonical_context(r1.CTX)
    good = typed(cap.ordered.capture, canonical.normalize_graph(right), ctx)
    ordered_raw = ordered.capture_ordered(**args)
    oc = read_ordered(ordered_raw, expected_sha256=v2.sha256(ordered_raw), **args)
    historical = typed(oc.capture, right, r1.CTX)
    # Legitimate legacy API call with the canonical context label, but no
    # canonical producer or envelope. Characterize it, do not approve it.
    label = v2.capture_analysis(right, q, semantic_context=ctx, backend=backend)
    noncanonical = typed(label, right, ctx)
    assert variant(good, kind) == [1]
    assert variant(historical, kind) == variant(noncanonical, kind) == [2]
    assert historical.analysis_id != good.analysis_id == noncanonical.analysis_id
    assert good.to_dict() != noncanonical.to_dict()
    assert historical.graph_fingerprint == good.graph_fingerprint == noncanonical.graph_fingerprint
    return left, right, q, raw, cap, ctx, good, historical, noncanonical


def emit(record, name, **values):
    record("oi10_r3c5_" + name, json.dumps({"planning_authorized": False,
           "reuse_authorized": False, "publication_authorized": False, **values}, sort_keys=True))


def assert_detached(stored, expected):
    assert stored is not expected and type(stored) is type(expected)
    assert v2._wire(stored.to_dict()) == v2._wire(expected.to_dict())


@pytest.mark.parametrize("backend", r3c.BACKENDS)
@pytest.mark.parametrize("kind", ("attributes", "metadata"))
def test_working_memory_label_only_collision(kind, backend, record_testsuite_property):
    left, right, q, raw, cap, ctx, good, historical, label = fixture(kind, backend)
    mem = GraphAnalysisMemory()
    mem.record(historical)
    mem.record(label)
    args = dict(current_graph_fingerprint=good.graph_fingerprint,
                current_semantic_context_fingerprint=ctx.fingerprint)
    assert mem.get(historical.analysis_id, **args) is None
    prior = mem.get(historical.analysis_id, current_graph_fingerprint=good.graph_fingerprint)
    assert_detached(prior, historical)
    retrieved = mem.get(good.analysis_id, **args)
    assert_detached(retrieved, label)
    assert variant(retrieved, kind) == [2]
    retrieved.evidence[0].provenance["edge_" + kind]["variant"] = 99
    assert variant(label, kind) == [2]
    assert mem.stale_analysis_ids(good.graph_fingerprint,
                                  semantic_context_fingerprint=ctx.fingerprint) == (historical.analysis_id,)
    with pytest.raises(ValueError, match="Analysis identity collision"):
        mem.record(good)
    assert len(mem) == 2
    assert_detached(mem.get(good.analysis_id, **args), label)
    emit(record_testsuite_property,"working_"+kind+"_"+backend,
         legacy_context_separated=True, label_only_lookup_accepted=True,
         actual_canonical_record_refused=True, existing_witness=2, canonical_witness=1)


@pytest.mark.parametrize("backend", r3c.BACKENDS)
@pytest.mark.parametrize("kind", ("attributes", "metadata"))
def test_durable_memory_alias_and_explicit_envelope(kind, backend, tmp_path, record_testsuite_property):
    left, right, q, raw, cap, ctx, good, historical, label = fixture(kind, backend)
    memory = AuditLongTermMemory()
    for artifact in (good, historical, label):
        memory.append_artifact(artifact_type="analysis", artifact_id=artifact.analysis_id,
                               snapshot_id="fixture-snapshot", payload=artifact.to_dict())
    assert len(memory.records_for_artifact("analysis", good.analysis_id)) == 2
    key = v2.sha256(raw)
    memory.append_artifact(artifact_type="canonical_capture_evidence", artifact_id=key,
                           snapshot_id="fixture-snapshot", payload=json.loads(raw))
    path = tmp_path / "historical-memory.json"
    memory.write_json(path)
    restored = AuditLongTermMemory.read_json(path)
    assert restored.to_dict() == memory.to_dict() and len(restored) == 4
    records = restored.records_for_artifact("analysis", good.analysis_id)
    assert {v2._wire(r.to_dict()["payload"]) for r in records} == {
        v2._wire(good.to_dict()), v2._wire(label.to_dict())}
    assert all("source_binding" not in r.to_dict()["payload"] for r in records)
    evidence = restored.records_for_artifact("canonical_capture_evidence", key)
    assert len(evidence) == 1 and v2._wire(evidence[0].to_dict()["payload"]) == raw
    assert read_canonical(raw, expected_sha256=key, **scope(right,q,backend)) == cap
    emit(record_testsuite_property,"durable_"+kind+"_"+backend,
         alias_records=2, retained_records=4, explicit_envelope_exact=True,
         implicit_envelope_in_analysis=False, authority_inferred=False)


@pytest.mark.parametrize("backend", r3c.BACKENDS)
@pytest.mark.parametrize("kind", ("attributes", "metadata"))
def test_nested_v2_replay_drops_canonical_semantics(kind, backend, record_testsuite_property):
    left, right, q, raw, cap, ctx, good, historical, label = fixture(kind, backend)
    inner = cap.ordered.capture
    key = inner.receipt_sha256
    catalog = intent_replay.CaptureCatalog([key])
    # Explicit fixture approval of inner v2 only, not canonical admission.
    assert catalog.admit(intent_replay.encode_bundle(inner), expected_receipt_sha256=key,
                         predecessor_graph=right, predecessor_context=ctx) == key
    out = intent_replay.replay_capture(catalog,key,predecessor_graph=right,
          predecessor_context=ctx,successor_graph=right,successor_context=ctx,backend=backend)
    assert out.succeeded and out.status.value == "replayed"
    actual = typed(out.capture,right,ctx)
    assert actual.analysis_id == good.analysis_id and variant(actual,kind) == [2]
    assert out.capture.result_bytes == v2._wire(label.to_dict())
    assert out.capture.result_bytes != inner.result_bytes
    assert catalog.get(key) == inner and len(catalog) == 1
    assert not out.to_dict()["publication_authorized"] and not out.to_dict()["incremental_coverage_established"]
    assert read_canonical(raw,expected_sha256=v2.sha256(raw),**scope(right,q,backend)) == cap
    emit(record_testsuite_property,"v2_replay_"+kind+"_"+backend,
         nested_admitted=True, replayed=True, same_analysis_id=True,
         prior_witness=1, successor_witness=2, canonical_envelope_preserved=True,
         old_result_reused=False)


@pytest.mark.parametrize("kind", ("attributes", "metadata"))
def test_legacy_replay_uses_context_label_without_policy(kind, record_testsuite_property):
    left, right, q, raw, cap, ctx, good, historical, label = fixture(kind,"reference")
    out = replay_analysis(good,graph=right,semantic_context=ctx)
    assert out.status.value == "replayed" and out.analysis is not None
    assert out.analysis.analysis_id == good.analysis_id
    assert variant(out.analysis,kind) == [2]
    assert out.analysis.to_dict() == label.to_dict()
    emit(record_testsuite_property,"legacy_replay_"+kind,
         same_analysis_id=True, canonical_witness=1, replay_witness=2,
         canonical_policy_executed=False)


@pytest.mark.parametrize("backend", r3c.BACKENDS)
@pytest.mark.parametrize("kind", ("attributes", "metadata"))
@pytest.mark.parametrize("change", ("order_only","represented_change"))
def test_actual_planners_do_not_bind_canonical_evidence(kind,backend,change,record_testsuite_property):
    left,right,q,raw,cap,ctx,good,historical,label=fixture(kind,backend)
    successor=copy.deepcopy(left)
    if change == "represented_change":
        successor.add_node(SemanticNode("f","Module"))
    rows={}
    for name,artifact in (("canonical",good),("label_only",label)):
        ev=SemanticGraphEvolutionService().compare(before_graph=right,after_graph=successor,
                    before_context=ctx,after_context=ctx,artifacts=[artifact])
        prior=IncrementalReverificationService().assess(evolution=ev,artifacts=[artifact])
        safe=assess_conservative_path(evolution=ev,artifacts=[artifact])
        expected="current" if change=="order_only" else "recheck_required"
        assert ev.graph_delta.is_noop is (change=="order_only")
        assert safe.impact_report.by_id(artifact.analysis_id).validity.value==expected
        assert len(safe.reverification_plan.tasks)==(0 if change=="order_only" else 1)
        if change=="order_only":
            assert prior.impact_report.by_id(artifact.analysis_id).validity.value=="current"
            assert len(prior.reverification_plan.tasks)==0
        rows[name]={"legacy_validity":prior.impact_report.by_id(artifact.analysis_id).validity.value,
                    "conservative_validity":expected,
                    "conservative_tasks":len(safe.reverification_plan.tasks)}
    fresh_args=scope(successor,q,backend)
    fresh_raw=canonical.capture_canonical(**fresh_args)
    fresh=read_canonical(fresh_raw,expected_sha256=v2.sha256(fresh_raw),**fresh_args)
    actual=typed(fresh.ordered.capture,canonical.normalize_graph(successor),ctx)
    assert variant(actual,kind)==[1] and variant(label,kind)==[2]
    if change=="order_only":
        assert actual.analysis_id==label.analysis_id
        assert fresh.ordered.capture.result_bytes==cap.ordered.capture.result_bytes
        assert fresh.source_binding_sha256!=cap.source_binding_sha256
    emit(record_testsuite_property,"planner_"+change+"_"+kind+"_"+backend,
         represented_noop=ev.graph_delta.is_noop, results=rows,
         canonical_witness=1, label_only_witness=2,
         consumer_distinguishes_provenance=False)


@pytest.mark.parametrize("kind", ("attributes", "metadata"))
def test_cross_backend_canonical_memory_alias(kind,record_testsuite_property):
    left,right,q,raw,cap,ctx,good,historical,label=fixture(kind,"reference")
    args=scope(right,q,"networkx")
    other=canonical.capture_canonical(**args)
    native=read_canonical(other,expected_sha256=v2.sha256(other),**args)
    actual=typed(native.ordered.capture,canonical.normalize_graph(right),ctx)
    assert actual.analysis_id==good.analysis_id
    assert cap.computation_sha256!=native.computation_sha256
    assert actual.to_dict()!=good.to_dict()
    assert variant(actual,kind)==variant(good,kind)==[1]
    mem=GraphAnalysisMemory()
    mem.record(good)
    with pytest.raises(ValueError,match="Analysis identity collision"):
        mem.record(actual)
    assert len(mem) == 1
    assert_detached(mem.get(good.analysis_id), good)
    emit(record_testsuite_property,"cross_backend_"+kind,
         same_analysis_id=True, distinct_computational_binding=True,
         different_result_bytes=True, conflict_refused=True)


@pytest.mark.parametrize("mode", ("ordered","canonical"))
def test_existing_archive_schema_refuses_new_envelopes(mode,record_testsuite_property):
    left,right=r3c.pair("attributes")
    q=r3c.query("path","archive-schema")
    args=scope(right,q,"reference")
    raw=(ordered.capture_ordered if mode=="ordered" else canonical.capture_canonical)(**args)
    with pytest.raises(intent_replay.CaptureAdmissionError,match="archive_schema"):
        intent_archive.read_archive(raw,expected_archive_sha256=v2.sha256(raw),
             expected_request_sha256="0"*64,before_graph=right,before_context=r1.CTX,
             after_graph=right,after_context=r1.CTX)
    emit(record_testsuite_property,"archive_"+mode, refused=True, implicit_conversion=False)


def test_installed_probe_is_standalone_and_uses_actual_producers():
    p=ROOT / "tests/structural_organization/oi10_r3c5_installed_probe.py"
    parsed=ast.parse(p.read_bytes())
    imports=[n.module or "" for n in ast.walk(parsed) if isinstance(n,ast.ImportFrom)]
    imports += [a.name for n in ast.walk(parsed) if isinstance(n,ast.Import) for a in n.names]
    assert not any(n.startswith(("tests","test_","tools")) for n in imports)
    assert "audit_engine.semantic_audit.evolution.canonical_admission" in imports
    assert "audit_engine.semantic_audit.evolution.ordered_admission" in imports
    names={n.attr for n in ast.walk(parsed) if isinstance(n,ast.Attribute)}
    assert {"capture_canonical","capture_ordered","isolated","is_relative_to"} <= names
    source=(ROOT / "tests/structural_organization/test_f2b3_packaging_integrity.py").read_text()
    assert '"--no-index"' in source and "installed[\"direct\"][\"result\"] == installed[\"rebuilt\"][\"result\"]" in source
