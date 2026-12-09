"""R3d.4: correspondence-aware conservative requirements; no currentness or dispatch."""
import ast
import copy
from dataclasses import replace
import json
from pathlib import Path
from unittest.mock import patch

import pytest

from audit_engine.semantic_audit.core.semantic_graph import SemanticNode
from audit_engine.semantic_audit.findings.models import AuditFinding
from audit_engine.semantic_audit.graph.analysis import intent_capture as v2
from audit_engine.semantic_audit.graph.analysis import canonical_capture as canonical
from audit_engine.semantic_audit.graph.analysis import ordered_capture as ordered
from audit_engine.semantic_audit.graph.analysis.context import SemanticContext
from audit_engine.semantic_audit.evolution import envelope_archive as archive
from audit_engine.semantic_audit.evolution import envelope_replay as replay
from audit_engine.semantic_audit.evolution import envelope_planning as planning
from audit_engine.semantic_audit.evolution.service import SemanticGraphEvolutionService
from audit_engine.semantic_audit.evolution.incremental import IncrementalReverificationService
from audit_engine.semantic_audit.evolution.conservative_path import assess_conservative_path
from audit_engine.semantic_audit.verification import (
    ObservationContractVerifier, VerificationObligation, VerificationService, VerifierRegistry,
)

import test_oi10_r1_path_frontier_characterization as r1
import test_oi10_r3c1_identity_order as r3c
import test_oi10_r3c5_system_qualification as r3c5
import test_oi10_r3d2_envelope_replay as r3d2
import test_oi10_r3d3_envelope_archive as r3d3

ROOT = Path(__file__).resolve().parents[2]
MODES = ("ordered","canonical")


def emit(record,name,**values):
    record("oi10_r3d4_"+name,json.dumps({"planning_authorized":False,
           "reuse_authorized":False,"publication_authorized":False,**values},sort_keys=True))


def typed_prior(prior,scope):
    mode=scope["mode"]
    g=scope["predecessor_graph"]
    ctx=scope["predecessor_context"]
    q=scope["query"]
    cap=r3d2.checked(mode,prior,r3d2.scope(g,q,scope["backend"],ctx))
    return r3c5.typed(cap,canonical.normalize_graph(g) if mode=="canonical" else g,
                      canonical.canonical_context(ctx) if mode=="canonical" else ctx)


def chain(result):
    # Actual verifier service; finding is a typed dependency fixture, not a
    # claim that an actual rule has been evaluated for this test.
    observation=result.observations[0]
    obligation=VerificationObligation.from_analysis_result(
        result,obligation_type="observation_contract",observation_ids=[observation.observation_id],
        evidence_ids=list(observation.evidence_ids),requested_verifier_ids=["observation-contract"],
        parameters={"subject_id":observation.subject_id,"predicate":observation.predicate,
                    "object_id":observation.object_id})
    registry=VerifierRegistry()
    registry.register(ObservationContractVerifier())
    receipt=VerificationService(registry).verify(obligation,result,verifier_id="observation-contract")
    finding=AuditFinding(finding_id="finding:r3d4-fixture",rule_id="fixture-rule",rule_version="1",
        receipt_id=receipt.receipt_id,obligation_id=receipt.obligation_id,severity="high",
        title="fixture",message="dependency fixture",evidence_ids=receipt.evidence_ids,
        graph_fingerprint=receipt.graph_fingerprint,
        semantic_context_fingerprint=receipt.semantic_context_fingerprint)
    return [result,receipt,finding]


def setup(mode="canonical",backend="reference",kind="attributes",case="order"):
    prior,out,scope,_=r3d3.fixture(mode,backend,kind,case)
    raw,request=r3d3.frame(prior,out,scope)
    result=typed_prior(prior,scope)
    args={k:v for k,v in request.items() if k!="raw"}
    args.update(archive_raw=raw,artifacts=chain(result),target_analysis_id=result.analysis_id)
    return prior,out,result,args


def evaluate(args):
    with patch.object(ordered,"capture_ordered",side_effect=AssertionError("unexpected compute")), \
         patch.object(canonical,"capture_canonical",side_effect=AssertionError("unexpected compute")), \
         patch.object(v2,"capture_analysis",side_effect=AssertionError("unexpected compute")), \
         patch.object(replay,"replay_envelope",side_effect=AssertionError("unexpected replay")):
        result=planning.assess_envelope_requirements(**args)
    assert type(result) is planning.EnvelopePlanningRequirements
    assert not hasattr(result,"reverification_plan")
    value=result.to_dict()
    assert result.requirement_sha256==v2.sha256(result.requirement_bytes)
    assert value["schema"]==planning.SCHEMA and value["policy"]==planning.POLICY
    for flag in ("planning_authorized","reuse_authorized","publication_authorized","producer_authenticated",
                 "incremental_coverage_established","execution_authorized","currentness_established"):
        assert not getattr(result,flag) and value[flag] is False
    rows={r["artifact_id"]:r for r in value["requirements"]}
    assert len(rows)==len(args["artifacts"])
    for row in rows.values():
        assert row["validity_floor"] in ("stale","recheck_required")
        assert "no_currentness_authority" in row["reasons"]
    # Independent call to both actual baseline planners, verify every obligation.
    ctx=lambda c:canonical.canonical_context(c) if args["mode"]=="canonical" else c
    ev=SemanticGraphEvolutionService().compare(before_graph=args["predecessor_graph"],
        after_graph=args["successor_graph"],before_context=ctx(args["predecessor_context"]),
        after_context=ctx(args["successor_context"]),artifacts=args["artifacts"])
    for name,baseline in (("legacy",IncrementalReverificationService().assess(evolution=ev,artifacts=args["artifacts"])),
                          ("conservative",assess_conservative_path(evolution=ev,artifacts=args["artifacts"]))):
        expected=baseline.reverification_plan
        assert value["baseline"][name]["task_count"]==len(expected.tasks)
        assert value["baseline"][name]["plan_sha256"]==v2.sha256(v2._wire(expected.to_dict()))
        assert sorted(t for row in rows.values() for t in row["baseline_task_ids"][name])==sorted(t.task_id for t in expected.tasks)
        for t in expected.tasks:
            row=rows[t.artifact_id]
            assert set(t.reasons)<=set(row["reasons"]) and set(t.change_ids)<=set(row["change_ids"])
            assert list(t.prerequisite_artifact_ids)==row["prerequisite_artifact_ids"]
            if t.validity.value=="stale":
                assert row["validity_floor"]=="stale"
    return result,value,rows


@pytest.mark.parametrize("backend",r3c.BACKENDS)
@pytest.mark.parametrize("mode",MODES)
@pytest.mark.parametrize("kind",("attributes","metadata"))
def test_genuine_historical_correspondence_no_currentness(kind,mode,backend,record_testsuite_property):
    prior,out,old,args=setup(mode,backend,kind)
    result,value,rows=evaluate(args)
    assert value["target_correspondence"]=="historical_correspondence"
    assert value["represented_noop"] and value["transition_status"]=="replayed"
    assert value["archive_sha256"]==args["expected_archive_sha256"]
    assert value["predecessor_descriptor"]["result_sha256"]==v2.sha256(v2._wire(old.to_dict()))
    assert rows[old.analysis_id]["requirement"]=="review_policy_preserving_replay"
    assert all(r["validity_floor"]=="recheck_required" for r in rows.values())
    assert value["baseline"]["legacy"]["task_count"]==value["baseline"]["conservative"]["task_count"]==0
    receipt,finding=args["artifacts"][1:]
    assert rows[receipt.receipt_id]["prerequisite_artifact_ids"]==[old.analysis_id]
    assert rows[finding.finding_id]["prerequisite_artifact_ids"]==[receipt.receipt_id]
    assert evaluate(dict(args,artifacts=list(reversed(args["artifacts"]))))[0]==result
    emit(record_testsuite_property,"matched_"+kind+"_"+mode+"_"+backend,
         result=value,deterministic_permutation=True,old_obligations_omitted=False)


@pytest.mark.parametrize("backend",r3c.BACKENDS)
@pytest.mark.parametrize("kind",("attributes","metadata"))
def test_genuine_label_only_same_alias_refused(kind,backend,record_testsuite_property):
    prior,out,old,args=setup("canonical",backend,kind)
    g=args["successor_graph"]
    ctx=canonical.canonical_context(args["predecessor_context"])
    # Actual ordinary producer on reversed source, not a fabricated typed result.
    cap=v2.capture_analysis(g,args["query"],semantic_context=ctx,backend=backend)
    label=r3c5.typed(cap,g,ctx)
    assert label.analysis_id==old.analysis_id and label.graph_fingerprint==old.graph_fingerprint
    assert r3c.variant(label,kind)==[2] and r3c.variant(old,kind)==[1]
    args["artifacts"]=chain(label)
    _,value,rows=evaluate(args)
    assert value["target_correspondence"]=="artifact_correspondence_refused"
    assert value["archive_sha256"]==args["expected_archive_sha256"]
    assert value["predecessor_descriptor"] is None
    assert rows[label.analysis_id]["requirement"]=="resolve_envelope_correspondence"
    assert value["baseline"]["legacy"]["task_count"]==value["baseline"]["conservative"]["task_count"]==0
    assert all(r["validity_floor"]=="recheck_required" for r in rows.values())
    emit(record_testsuite_property,"label_"+kind+"_"+backend,result=value,
         same_alias=True,actual_witness=2,archived_witness=1)


@pytest.mark.parametrize("case",("missing","archive_digest","link_digest","predecessor_digest",
                                  "wrong_graph","wrong_query","wrong_backend","wrong_mode"))
def test_refused_correspondence_retains_requirements(case,record_testsuite_property):
    prior,out,old,args=setup()
    if case=="missing":
        args["archive_raw"]=None
    elif case in ("archive_digest","link_digest","predecessor_digest"):
        args["expected_"+case.replace("_digest","_sha256")]="0"*64
    elif case=="wrong_graph":
        args["successor_graph"]=args["predecessor_graph"]
    elif case=="wrong_query":
        args["query"]=r3c.query("path","wrong-planning-query")
    elif case=="wrong_backend":
        args["backend"]="networkx"
    else:
        args["mode"]="ordered"
    _,value,rows=evaluate(args)
    assert value["target_correspondence"]==("missing_archive_evidence" if case=="missing" else
                                            "archive_correspondence_refused")
    assert value["archive_sha256"] is None and value["predecessor_descriptor"] is None
    assert rows[old.analysis_id]["requirement"]=="resolve_envelope_correspondence"
    assert len(rows)==3
    emit(record_testsuite_property,"refusal_"+case,result=value,old_obligations_omitted=False)


@pytest.mark.parametrize("backend",r3c.BACKENDS)
@pytest.mark.parametrize("mode",MODES)
@pytest.mark.parametrize("case",("source_absent","target_absent","incomplete","no_match"))
def test_archived_outcomes_do_not_discharge_stale_obligations(case,mode,backend,record_testsuite_property):
    prior,out,old,args=setup(mode,backend,case=case)
    _,value,rows=evaluate(args)
    assert value["target_correspondence"]=="historical_correspondence"
    assert value["transition_status"]==("replayed" if case=="no_match" else case)
    assert not value["represented_noop"]
    assert value["baseline"]["conservative"]["task_count"]==3
    assert all(r["validity_floor"]=="stale" for r in rows.values())
    assert rows[old.analysis_id]["requirement"]=="review_policy_preserving_replay"
    emit(record_testsuite_property,"outcome_"+case+"_"+mode+"_"+backend,result=value)


@pytest.mark.parametrize("mode",MODES)
@pytest.mark.parametrize("backend",r3c.BACKENDS)
def test_context_transition_stale_precedence(mode,backend,record_testsuite_property):
    left,right=r3c.pair("attributes")
    q=r3c.query("path","planning-context")
    ctx=SemanticContext(relationship_vocabulary_version="planning-context/v2")
    prior,entry,ra=r3d2.setup(mode,left,right,q,backend,ctx)
    out=replay.replay_envelope(**ra)
    scope={k:v for k,v in ra.items() if k not in ("catalog","predecessor_sha256")}
    scope.update(expected_link_sha256=out.link_sha256,expected_predecessor_sha256=entry.envelope_sha256)
    raw,request=r3d3.frame(prior,out,scope)
    result=typed_prior(prior,scope)
    args={k:v for k,v in request.items() if k!="raw"}
    args.update(archive_raw=raw,artifacts=chain(result),target_analysis_id=result.analysis_id)
    _,value,rows=evaluate(args)
    assert value["target_correspondence"]=="historical_correspondence"
    assert value["baseline"]["legacy"]["task_count"]==value["baseline"]["conservative"]["task_count"]==3
    assert all(r["validity_floor"]=="stale" for r in rows.values())
    assert "semantic_context_changed" in rows[result.analysis_id]["reasons"]
    emit(record_testsuite_property,"context_"+mode+"_"+backend,result=value)


@pytest.mark.parametrize("case",("duplicate","same_alias_different","missing_target","unresolved_upstream",
                                  "other_analysis","invalid_context"))
def test_population_boundaries(case,record_testsuite_property):
    prior,out,old,args=setup()
    if case=="duplicate":
        args["artifacts"].append(old)
    elif case=="same_alias_different":
        label=replace(old,metadata={**old.metadata,"fixture_difference":True})
        args["artifacts"].append(label)
    elif case=="missing_target":
        args["target_analysis_id"]="unknown"
    elif case=="invalid_context":
        args["successor_context"]=canonical.canonical_context(r1.CTX)
    elif case=="unresolved_upstream":
        receipt=args["artifacts"][1]
        args["artifacts"][1]=replace(receipt,source_analysis_id="missing-upstream")
    else:
        other=v2.capture_analysis(args["predecessor_graph"],r3c.query("path","unbound-other"),
                semantic_context=canonical.canonical_context(r1.CTX),backend="reference")
        item=r3c5.typed(other,args["predecessor_graph"],canonical.canonical_context(r1.CTX))
        args["artifacts"].append(item)
    if case in ("duplicate","same_alias_different","missing_target","invalid_context"):
        with pytest.raises(ordered.OrderedBindingError):
            planning.assess_envelope_requirements(**args)
        emit(record_testsuite_property,"population_"+case,refused=True)
    else:
        _,value,rows=evaluate(args)
        if case=="unresolved_upstream":
            assert value["unresolved_upstream_ids"]==["missing-upstream"]
            assert "upstream_artifact_unavailable" in rows[receipt.receipt_id]["reasons"]
        else:
            assert rows[item.analysis_id]["correspondence"]=="no_independent_binding_for_artifact"
            assert rows[item.analysis_id]["requirement"]=="resolve_envelope_correspondence"
        emit(record_testsuite_property,"population_"+case,result=value)


@pytest.mark.parametrize("fault",("graph","artifact"))
def test_persistent_input_mutation_refused(fault,record_testsuite_property):
    prior,out,old,args=setup()
    real=planning.assess_conservative_path
    def changed(**kw):
        result=real(**kw)
        if fault=="graph":
            args["successor_graph"].edges.reverse()
        else:
            old.metadata["injected_change"]=True
        return result
    with patch.object(planning,"assess_conservative_path",side_effect=changed):
        with pytest.raises(ordered.OrderedBindingError,match="planning_"+("scope_changed" if fault=="graph" else "artifacts_changed")):
            planning.assess_envelope_requirements(**args)
    emit(record_testsuite_property,"mutation_"+fault,refused=True)


def test_architecture_and_bounded_population():
    tree=ast.parse((ROOT/"audit_engine/semantic_audit/evolution/envelope_planning.py").read_bytes())
    imports=[n.module or "" for n in ast.walk(tree) if isinstance(n,ast.ImportFrom)]
    assert not any(any(t in n for t in ("envelope_replay","intent_execution","memory","executor")) for n in imports)
    calls={n.func.attr for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)}
    assert not calls & {"capture_analysis","capture_ordered","capture_canonical","replay_envelope","admit","execute","analyze"}
    for bad in ([],[None],[None]*129,iter([])):
        with pytest.raises(ordered.OrderedBindingError):
            planning._population(bad)
