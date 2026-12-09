"""Standalone installed end-to-end envelope campaign, with separate writer/read phases."""
import hashlib
import importlib.metadata as md
import itertools
import json
from pathlib import Path
import sys
import sysconfig
from unittest.mock import patch

from audit_engine.semantic_audit.core.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
from audit_engine.semantic_audit.graph.analysis import intent_capture as v2, ordered_capture as ordered, canonical_capture as canonical
from audit_engine.semantic_audit.graph.analysis.context import SemanticContext
from audit_engine.semantic_audit.graph.queries import GraphQuery
from audit_engine.semantic_audit.evolution.envelope_catalog import EnvelopeEvidenceCatalog
from audit_engine.semantic_audit.evolution.envelope_replay import replay_envelope
from audit_engine.semantic_audit.evolution import envelope_replay, envelope_archive, envelope_link, envelope_planning
from audit_engine.semantic_audit.evolution.ordered_admission import read_ordered
from audit_engine.semantic_audit.evolution.canonical_admission import read_canonical
from audit_engine.semantic_audit.evolution.intent_execution import _materialize
from audit_engine.semantic_audit.evolution.service import SemanticGraphEvolutionService
from audit_engine.semantic_audit.evolution.incremental import IncrementalReverificationService
from audit_engine.semantic_audit.evolution.conservative_path import assess_conservative_path
from audit_engine.semantic_audit.verification import (
    ObservationContractVerifier, VerificationObligation, VerificationService, VerifierRegistry,
    VerificationDecision,
)
from audit_engine.semantic_audit.rules import RuleEvaluator, SemanticAuditRule, RuleDisposition
from audit_engine.semantic_audit.findings import FindingFactory

MODES = ("ordered", "canonical")
BACKENDS = ("reference", "networkx")
CASES = ("order", "source_absent", "target_absent", "no_match", "incomplete", "context")
FLAGS = (*envelope_link.FLAGS, "execution_authorized", "currentness_established")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def fixture(mode, backend, case, commit):
    before = SemanticGraph([SemanticNode(n, "Module") for n in "abc"],
        [SemanticEdge("a", "c", "IMPORTS", {"variant": v}) for v in (1, 2)])
    after = SemanticGraph([SemanticNode(n, "Module") for n in "abc"],
        [SemanticEdge("a", "c", "IMPORTS", {"variant": v}) for v in (2, 1)])
    bc = SemanticContext()
    ac = bc
    constraints = {"target_entity": "c", "relation_types": ["IMPORTS"], "max_depth": 2}
    if case in ("source_absent", "target_absent"):
        missing = "a" if case == "source_absent" else "c"
        after.nodes = [n for n in after.nodes if n.node_id != missing]
        after.edges = []
    elif case == "no_match":
        after.edges = []
    elif case == "incomplete":
        after.edges = [SemanticEdge("a", "b", "IMPORTS"), SemanticEdge("b", "c", "IMPORTS")]
        constraints["max_traversal_steps"] = 1
    elif case == "context":
        ac = SemanticContext(relationship_vocabulary_version="installed-r3d5/v2")
    query = GraphQuery("installed-r3d5-" + case, "path", ["a"], constraints)
    return dict(mode=mode, query=query, predecessor_graph=before, predecessor_context=bc,
                successor_graph=after, successor_context=ac, backend=backend, producer_revision=commit)


def args_for(scope, side):
    return dict(graph=scope[side + "_graph"], semantic_context=scope[side + "_context"],
                query=scope["query"], backend=scope["backend"], producer_revision=scope["producer_revision"])


def capture(mode, args):
    return (canonical.capture_canonical if mode == "canonical" else ordered.capture_ordered)(**args)


def result_for(raw, mode, args):
    result = (read_canonical if mode == "canonical" else read_ordered)(
        raw, expected_sha256=sha(raw), **args)
    if mode == "canonical":
        cap = result.ordered.capture
        graph = canonical.normalize_graph(args["graph"])
        ctx = canonical.canonical_context(args["semantic_context"])
    else:
        cap = result.capture
        graph, ctx = args["graph"], args["semantic_context"]
    typed, _, _ = _materialize(cap, graph, ctx)
    assert v2._wire(typed.to_dict()) == cap.result_bytes
    return typed, graph


def chain(analysis, graph):
    observation = analysis.observations[0]
    assert (observation.subject_id, observation.predicate, observation.object_id) == ("a", "IMPORTS", "c")
    obligation = VerificationObligation.from_analysis_result(
        analysis, obligation_type="observation_contract",
        observation_ids=[observation.observation_id], evidence_ids=list(observation.evidence_ids),
        requested_verifier_ids=["observation-contract"],
        parameters={"subject_id": "a", "predicate": "IMPORTS", "object_id": "c"})
    registry = VerifierRegistry()
    registry.register(ObservationContractVerifier())
    receipt = VerificationService(registry).verify(obligation, analysis, verifier_id="observation-contract")
    assert receipt.decision is VerificationDecision.CONFIRMED
    rule = SemanticAuditRule(rule_id="installed.r3d5.fixture", version="1",
        obligation_type="observation_contract", title="Verified fixture observation",
        finding_message="The explicit fixture observation matched.")
    evaluation = RuleEvaluator().evaluate(rule, obligation, receipt)
    assert evaluation.disposition is RuleDisposition.TRIGGERED
    finding = FindingFactory.create_verified(rule, evaluation, receipt, obligation, analysis, semantic_graph=graph)
    assert finding.receipt_id == receipt.receipt_id
    return [analysis, receipt, finding]


def produce_one(root, mode, backend, case, commit):
    scope = fixture(mode, backend, case, commit)
    args = args_for(scope, "predecessor")
    prior = capture(mode, args)
    key = sha(prior)
    cat = EnvelopeEvidenceCatalog([key])
    entry = cat.admit(prior, expected_sha256=key, mode=mode, **args)
    assert cat.read(expected_sha256=key, mode=mode, **args) == entry
    replayed = replay_envelope(cat, predecessor_sha256=key, **scope)
    assert len(cat) == 1
    assert replayed.status == (case if case in ("source_absent","target_absent","incomplete") else "replayed")
    anchors = dict(expected_link_sha256=replayed.link_sha256, expected_predecessor_sha256=key)
    raw = envelope_archive.encode_archive(replayed.link_bytes, predecessor_raw=prior,
        successor_raw=replayed.successor_raw, **anchors, **scope)
    digest = sha(raw)
    target = envelope_archive.store_archive(root, raw, expected_archive_sha256=digest, **anchors, **scope)
    assert target.read_bytes() == raw
    assert envelope_archive.store_archive(root, raw, expected_archive_sha256=digest, **anchors, **scope) == target
    return dict(mode=mode, backend=backend, case=case, archive_sha256=digest, size=len(raw), **anchors)


def check_requirements(result, population, scope, disposition, expected_status):
    value = result.to_dict()
    assert not hasattr(result, "reverification_plan")
    assert all(getattr(result, flag) is False and value[flag] is False for flag in FLAGS)
    assert value["target_correspondence"] == disposition and value["transition_status"] == expected_status
    rows = {r["artifact_id"]: r for r in value["requirements"]}
    analysis, receipt, finding = population
    assert set(rows) == {analysis.analysis_id, receipt.receipt_id, finding.finding_id}
    assert rows[receipt.receipt_id]["prerequisite_artifact_ids"] == [analysis.analysis_id]
    assert rows[finding.finding_id]["prerequisite_artifact_ids"] == [receipt.receipt_id]
    assert rows[analysis.analysis_id]["requirement"] == (
        "review_policy_preserving_replay" if disposition == "historical_correspondence" else "resolve_envelope_correspondence")
    ctx = lambda c: canonical.canonical_context(c) if scope["mode"] == "canonical" else c
    ev = SemanticGraphEvolutionService().compare(
        before_graph=scope["predecessor_graph"], after_graph=scope["successor_graph"],
        before_context=ctx(scope["predecessor_context"]), after_context=ctx(scope["successor_context"]),
        artifacts=population)
    for name, result in (("legacy", IncrementalReverificationService().assess(evolution=ev, artifacts=population)),
                         ("conservative", assess_conservative_path(evolution=ev, artifacts=population))):
        plan = result.reverification_plan
        assert value["baseline"][name]["plan_sha256"] == sha(v2._wire(plan.to_dict()))
        assert sorted(t for row in rows.values() for t in row["baseline_task_ids"][name]) == sorted(t.task_id for t in plan.tasks)
        for t in plan.tasks:
            row = rows[t.artifact_id]
            assert set(t.reasons) <= set(row["reasons"])
            assert set(t.change_ids) <= set(row["change_ids"])
            assert list(t.prerequisite_artifact_ids) == row["prerequisite_artifact_ids"]
            if t.validity.value == "stale":
                assert row["validity_floor"] == "stale"
    return value


# Literal fixture oracle, independent of the runtime traversal and its counters.
# Tuple fields: native expansions, native occurrences fetched, examined edges,
# visited nodes (including root), truncated. Fetch precedes the step-cap check.
PREDECESSOR_WALK = {
    "order": (2, 2, 2, 2, False),
    "source_absent": (2, 2, 2, 2, False),
    "target_absent": (2, 2, 2, 2, False),
    "no_match": (2, 2, 2, 2, False),
    "incomplete": (1, 2, 1, 2, True),
    "context": (2, 2, 2, 2, False),
}
SUCCESSOR_WALK = {
    "order": (2, 2, 2, 2, False),
    "source_absent": None,
    "target_absent": None,
    "no_match": (1, 0, 0, 1, False),
    "incomplete": (2, 2, 1, 2, True),
    "context": (2, 2, 2, 2, False),
}


def check_walk(analysis, backend, expected):
    if expected is None:
        assert analysis is None
        return None
    assert analysis is not None
    lookups, occurrences, examined, visited, truncated = expected
    m = analysis.metadata
    assert (m["examined_edges"], m["visited_node_count"], m["truncated"],
            m["stop_reason"]) == (
                examined, visited, truncated,
                "max_traversal_steps" if truncated else None)
    if backend == "reference":
        assert "backend_analysis_execution" not in m
        assert "backend_native_query_metrics" not in m
        return None
    assert backend == "networkx"
    counts = m["backend_analysis_execution"]
    assert counts == {
        "schema_version": "graph_analysis_execution/v1",
        "scope": "all_traversal_walks_in_analysis",
        "analysis_status": analysis.status.value,
        "walks_attempted": 1,
        "walks_succeeded": 1,
        "walks_failed": 0,
        "parity_verified_walks": 1,
        "parity_failures": 0,
        "native_adjacency_lookups": lookups,
        "native_edge_occurrences_read": occurrences,
    }, (expected, counts)
    assert m["backend_native_query_metrics"] == {
        "native_adjacency_lookups": lookups,
        "native_edge_occurrences_read": occurrences,
    }
    return counts


def read_one(root, anchor, commit):
    mode, backend, case = (anchor[k] for k in ("mode","backend","case"))
    scope = fixture(mode, backend, case, commit)
    anchors = {k: anchor[k] for k in ("expected_link_sha256", "expected_predecessor_sha256")}
    anchors["expected_archive_sha256"] = anchor["archive_sha256"]
    # No capture, replay, or implicit historical-result recomputation in read.
    with patch.object(ordered, "capture_ordered", side_effect=AssertionError("unexpected compute")), \
         patch.object(canonical, "capture_canonical", side_effect=AssertionError("unexpected compute")), \
         patch.object(v2, "capture_analysis", side_effect=AssertionError("unexpected compute")), \
         patch.object(envelope_replay, "replay_envelope", side_effect=AssertionError("unexpected replay")):
        stored = envelope_archive.load_archive(root, **anchors, **scope)
        transition = stored.transition
        assert stored.archive_sha256 == anchor["archive_sha256"] and len(stored.raw) == anchor["size"]
        assert transition.link_sha256 == anchors["expected_link_sha256"]
        assert sha(transition.predecessor_raw) == anchors["expected_predecessor_sha256"]
        expected_status = case if case in ("source_absent","target_absent","incomplete") else "replayed"
        assert transition.status == expected_status
        old, graph = result_for(transition.predecessor_raw, mode, args_for(scope,"predecessor"))
        assert old.status.value == "completed" and old.metadata["path_length"] == 1
        assert old.evidence[0].provenance["edge_attributes"] == {"variant":1}
        new = None
        if transition.successor_raw is not None:
            new, _ = result_for(transition.successor_raw, mode, args_for(scope,"successor"))
            assert new.status.value == (case if case in ("incomplete","no_match") else "completed")
            if case in ("order","context"):
                assert new.evidence[0].provenance["edge_attributes"] == {"variant":1 if mode=="canonical" else 2}
                assert new.metadata["path_length"] == 1
        else:
            assert case in ("source_absent","target_absent")
        counts = check_walk(old, backend, PREDECESSOR_WALK[case])
        successor_counts = check_walk(new, backend, SUCCESSOR_WALK[case])
        population = chain(old, graph)
        inputs = dict(artifacts=population, target_analysis_id=old.analysis_id, **scope, **anchors)
        result = envelope_planning.assess_envelope_requirements(archive_raw=stored.raw, **inputs)
        value = check_requirements(result, population, scope, "historical_correspondence", expected_status)
        assert result == envelope_planning.assess_envelope_requirements(
            archive_raw=stored.raw, **dict(inputs, artifacts=list(reversed(population))))
        floor = "recheck_required" if case=="order" else "stale"
        assert all(r["validity_floor"] == floor for r in value["requirements"])
        assert value["baseline"]["conservative"]["task_count"] == (0 if case=="order" else 3)
        missing = envelope_planning.assess_envelope_requirements(**inputs)
        check_requirements(missing, population, scope, "missing_archive_evidence", None)
        wrong = envelope_planning.assess_envelope_requirements(
            archive_raw=stored.raw, **dict(inputs, expected_link_sha256="0"*64))
        check_requirements(wrong, population, scope, "archive_correspondence_refused", None)
        # Directly compare all original obligations and require conservative floors.
        for bad in (missing, wrong):
            assert [r["validity_floor"] for r in bad.to_dict()["requirements"]] == [
                r["validity_floor"] for r in value["requirements"]]
    label_refused = False
    if mode=="canonical" and case=="order":
        # Actual legacy API with reserved context label, not a fabricated artifact.
        g = scope["successor_graph"]
        ctx = canonical.canonical_context(scope["predecessor_context"])
        label = v2.capture_analysis(g, scope["query"], semantic_context=ctx, backend=backend)
        bad, _, _ = _materialize(label, g, ctx)
        assert bad.analysis_id == old.analysis_id and bad.evidence[0].provenance["edge_attributes"] == {"variant":2}
        pop = chain(bad,g)
        denied = envelope_planning.assess_envelope_requirements(
            archive_raw=stored.raw, **dict(inputs, artifacts=pop))
        rejected = check_requirements(denied,pop,scope,"artifact_correspondence_refused",expected_status)
        assert all(r["validity_floor"] == "recheck_required" for r in rejected["requirements"])
        label_refused = True
    semantic = dict(mode=mode, backend=backend, case=case, status=expected_status,
        predecessor_result_sha256=sha(v2._wire(old.to_dict())),
        successor_result_sha256=None if new is None else sha(v2._wire(new.to_dict())),
        receipt_sha256=sha(v2._wire(population[1].to_dict())),
        finding_sha256=sha(v2._wire(population[2].to_dict())),
        rule_triggered=True, actual_protected_finding=True, native_counts=counts,
        successor_native_counts=successor_counts,
        requirements=[{k:r[k] for k in ("artifact_id","artifact_sha256","requirement","validity_floor",
            "prerequisite_artifact_ids","baseline_task_ids","reasons","change_ids")} for r in value["requirements"]],
        baseline=value["baseline"], label_only_refused=label_refused,
        missing_archive_requires_review=True, invalid_archive_requires_review=True,
        no_currentness_or_execution=True)
    return dict(archive_sha256=stored.archive_sha256, requirement_sha256=result.requirement_sha256,
        predecessor_sha256=sha(transition.predecessor_raw),
        successor_sha256=None if transition.successor_raw is None else sha(transition.successor_raw),
        link_sha256=transition.link_sha256, semantic=semantic)


def installed_origins(manifest, checkout, commit):
    assert sys.flags.isolated == 1 and sys.prefix != sys.base_prefix
    assert not Path.cwd().resolve().is_relative_to(checkout)
    assert all(not Path(p or ".").resolve().is_relative_to(checkout) for p in sys.path)
    hashes = json.loads(manifest.read_text(encoding="utf-8"))["runtime_sha256"]
    dist = md.distribution("fea-pipeline")
    direct_url = json.loads(dist.read_text("direct_url.json") or "{}")
    assert not direct_url.get("dir_info", {}).get("editable", False)
    lib = Path(sysconfig.get_paths()["purelib"]).resolve()
    verified = {}
    for name, module in sorted(sys.modules.items()):
        if not (name == "audit_engine" or name.startswith("audit_engine.") or
                name == "graph_engine" or name.startswith("graph_engine.")):
            continue
        origin = getattr(module, "__file__", None)
        if origin is None:
            continue
        path = Path(origin).resolve()
        assert path.is_relative_to(lib), (name,str(path))
        relative = path.relative_to(lib).as_posix()
        assert relative in hashes and sha(path.read_bytes()) == hashes[relative], relative
        verified[relative] = hashes[relative]
    assert {"audit_engine/semantic_audit/evolution/" + name + ".py" for name in
            ("envelope_catalog","envelope_replay","envelope_link","envelope_archive","envelope_planning")} <= set(verified)
    return dict(commit=commit, isolated=True, distribution=dist.version,
                networkx_version=md.version("networkx"), verified_source=verified)


def main():
    manifest, checkout, commit, phase, root = Path(sys.argv[1]), Path(sys.argv[2]).resolve(), sys.argv[3], sys.argv[4], Path(sys.argv[5])
    combinations = list(itertools.product(MODES,BACKENDS,CASES))
    if phase == "produce":
        rows = [produce_one(root,*combo,commit) for combo in combinations]
        extra = {}
    else:
        assert phase == "read"
        raw = Path(sys.argv[6]).read_bytes()
        anchors = json.loads(raw)
        assert [(a["mode"],a["backend"],a["case"]) for a in anchors] == combinations
        rows = [read_one(root,anchor,commit) for anchor in anchors]
        extra = dict(anchors_sha256=sha(raw))
    print(json.dumps({**installed_origins(manifest,checkout,commit), "cases":rows, **extra},sort_keys=True))


if __name__ == "__main__":
    main()
