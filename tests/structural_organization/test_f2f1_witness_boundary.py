"""F2f.1: characterize actual witness-to-v1 projection, not a new contract."""
from dataclasses import replace
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re

import pytest
from jsonschema import Draft202012Validator

from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
from graph_engine.contracts.traversal import TraversalDirection
from audit_engine.semantic_audit.graph.analysis.context import SemanticContext
from audit_engine.semantic_audit.graph.analysis.observations import SemanticObservation
from audit_engine.semantic_audit.graph.analysis.evidence import EvidenceRecord
from audit_engine.semantic_audit.graph.analysis.traversal import GraphTraversalEngine
from audit_engine.semantic_audit.graph.analysis.helpers import observations_from_traversal
from audit_engine.semantic_audit.graph.analysis.engine import GraphAnalysisEngine
from audit_engine.semantic_audit.graph.analysis.structural import StructuralAnalyzer
from audit_engine.semantic_audit.graph.analysis.models import AnalysisStatus, VerificationStatus
from audit_engine.semantic_audit.graph.analysis.serialization import AnalysisArtifactSerializer
from audit_engine.semantic_audit.graph.queries import GraphQuery, QueryType
from audit_engine.semantic_audit.verification.models import VerificationObligation
from audit_engine.semantic_audit.verification.integrity import validate_selected_associations
from tools.scan_f1_compatibility import git, scan

ROOT = Path(__file__).resolve().parents[2]
PREFIX = "audit_engine.semantic_audit.graph.analysis"
SYMBOLS = ("SemanticContext", "SemanticObservation", "EvidenceRecord", "TraversalStep",
           "TraversalHit", "TraversalResult", "GraphAnalysisResult",
           "AnalysisArtifactSerializer", "VerificationStatus", "observations_from_traversal")
ANCHORS = {PREFIX, *(PREFIX + "." + n for n in
           ("context", "observations", "evidence", "traversal", "results",
            "serialization", "models", "helpers"))}
PINS = {
    "audit_engine/semantic_audit/graph/analysis/context.py": "5dc0f205aa77ebc51808a3d1be49e1ba9f4a779b",
    "audit_engine/semantic_audit/graph/analysis/observations.py": "9081a6ab6ae7a09bb86be16b597bbd8bf63821fb",
    "audit_engine/semantic_audit/graph/analysis/evidence.py": "0f3ad4ed9a9ea29af99c6e71bfa1a36f5bba0ee2",
    "audit_engine/semantic_audit/graph/analysis/traversal.py": "48e136af7a14f1a3217d4202a6319c4b158912b1",
    "audit_engine/semantic_audit/graph/analysis/helpers.py": "303bf586465d173cbce01104303d396c64bcb57a",
    "audit_engine/semantic_audit/graph/analysis/results.py": "ddbfebe12ef4519afb25f17559ef6432862ccddc",
    "audit_engine/semantic_audit/graph/analysis/serialization.py": "7c260855ce25be31faa6d24498a47e9a24181ccd",
    "audit_engine/semantic_audit/graph/analysis/engine.py": "ffd87a826eb67fe40f6a9a25d2b501410bc38511",
    "audit_engine/semantic_audit/graph/analysis/models.py": "1f2a4bfc595579199861b6bbaada6f6239a004cb",
    "audit_engine/semantic_audit/graph/analysis/structural.py": "f056140e633d6df41e6fa2f10d18e588e2d3f93f",
    "audit_engine/semantic_audit/graph/analysis/path.py": "66baeaa9a651c99ccf106de4dd67caef2a364d6a",
    "audit_engine/semantic_audit/graph/analysis/memory.py": "ae0977ccddbb861de731976eb3fe9f1589b68707",
    "audit_engine/semantic_audit/graph/backend/adapter_traversal.py": "7abf3a93e397db94ec80ad1024cc28c38566d85a",
    "audit_engine/semantic_audit/verification/integrity.py": "4463570f9784b2eda4b9851a45b2c413f10c60a7",
    "specs/contracts/semantic_graph_analysis_contract.yaml": "826370df6b6b186a96f1c2ba764901270e077064",
    "docs/schemas/semantic_graph_analysis_schema.json": "c6d73a65b226eb3771240aa10c48a48588e732b2",
    "audit_engine/semantic_audit/graph/analysis/dependency.py": "516f0dc2eaaea40b46573d2df74554a40811df87",
    "audit_engine/semantic_audit/verification/models.py": "cdb1146edb829662e1a53aab151d12d2a4fa3b4d"
}


def test_context_witness_consumer_census(record_testsuite_property):
    token = re.compile(r"\b(?:" + "|".join(SYMBOLS) + r")\b", re.ASCII)
    dotted = re.compile(r"audit_engine[./]semantic_audit[./]graph[./]analysis[./](?:context|observations|evidence|traversal|results|serialization|models|helpers)\b", re.ASCII)
    field = re.compile(r"\b(?:observation_id|evidence_ids|verification_summary|semantic_context_fingerprint|traversed_from|traversed_to|occurrence_index)\b", re.ASCII)
    report = scan(ROOT, symbols=SYMBOLS, anchors=ANCHORS, token=token,
                  dotted=dotted, extra_signals={"witness_fields": field},
                  all_regular=True, schema="ae46/f2f1-witness-census/v1")
    rows = {r["path"]: r for r in report["rows"]}
    assert len(rows) == report["entry_count"] == 2531
    assert report["commit"] == git(ROOT,"rev-parse","HEAD").decode().strip()
    assert report["statuses"] == {"excluded_opaque_format":13,"scanned":2518}
    assert not any(r.get("ast_status") == "parse_error" or r.get("unresolved_relative")
                   for r in rows.values())
    for path, digest in PINS.items():
        assert rows[path]["blob"] == digest
    for module, symbol in (("context","SemanticContext"),("observations","SemanticObservation"),
                           ("evidence","EvidenceRecord"),("traversal","TraversalResult"),
                           ("results","GraphAnalysisResult"),("serialization","AnalysisArtifactSerializer")):
        row = rows[PREFIX.replace(".","/")+"/"+module+".py"]
        assert symbol in {d["name"] for d in row["symbol_definitions"]}
    direct = {p: sorted({i["symbol"] for i in row.get("target_imports", [])
                         if i["module"] in ANCHORS}) for p,row in rows.items()}
    direct = {p:v for p,v in direct.items() if v}
    assert {"EvidenceRecord","TraversalResult"} - set(direct[PREFIX.replace(".","/")+"/traversal.py"]) == {"TraversalResult"}
    assert {"SemanticObservation","TraversalResult"} <= set(direct[PREFIX.replace(".","/")+"/helpers.py"])
    assert {"SemanticContext","GraphAnalysisResult"} <= set(direct[PREFIX.replace(".","/")+"/engine.py"])
    assert "GraphAnalysisResult" in direct[PREFIX.replace(".","/")+"/serialization.py"]
    candidates = []
    for p,row in sorted(rows.items()):
        raw = row.get("raw_ascii_signals",{})
        if any(row.get(k) or raw.get(k) for k in ("symbol_lines","dotted_lines","witness_fields","target_imports")):
            candidates.append({k:row[k] for k in ("path","blob","status","symbol_lines",
                "dotted_lines","witness_fields","raw_ascii_signals","target_imports",
                "symbol_definitions","dynamic_calls") if k in row})
    record_testsuite_property("f2f1_witness_census",json.dumps({
        "commit":report["commit"],"tree":report["tree"],"entries":len(rows),
        "statuses":report["statuses"],"direct_imports":direct,"candidates":candidates,
        "possible_python_dependents":report["possible_python_dependents"],
        "interpretation":"field/token and import candidates, not resolved call graph or external closure",
    },sort_keys=True,ensure_ascii=True))


def graph_with(*edges):
    return SemanticGraph(nodes=[SemanticNode(n,"T") for n in ("a","b","c")],edges=list(edges))


def query(kind, source="a", **constraints):
    return GraphQuery("witness-fixture",kind,(source,),constraints)


def validator():
    return Draft202012Validator(json.loads(
        (ROOT/"docs/schemas/semantic_graph_analysis_schema.json").read_text(encoding="utf-8")))


def bundle(result):
    return AnalysisArtifactSerializer.bundle_to_dict([result])


def test_duplicate_occurrences_survive_steps_not_v1_observation_cardinality():
    edge = SemanticEdge("a","b","R",{"n":1},{"m":"x"})
    graph = graph_with(edge,deepcopy(edge))
    walk = GraphTraversalEngine(graph).walk("a")
    assert walk.visited_nodes == ("b",)
    assert walk.examined_edges == len(walk.steps) == 2
    assert walk.steps[0] == walk.steps[1]
    assert len(walk.evidence) == 1
    assert len(observations_from_traversal(walk)) == 1
    result = GraphAnalysisEngine(graph).execute(query(QueryType.STRUCTURAL))
    assert len(result.observations) == len(result.evidence) == 1
    assert result.to_dict()["verification_summary"] == {"observed":1}
    assert result.evidence[0].verification_status is VerificationStatus.OBSERVED
    assert "examined_edges" not in result.metadata
    validator().validate(bundle(result))


def test_orientation_metadata_is_not_observation_identity():
    graph = graph_with(SemanticEdge("a","b","R"))
    engine = GraphTraversalEngine(graph)
    forward = observations_from_traversal(engine.walk("a"))[0]
    reverse = observations_from_traversal(engine.walk("b",direction=TraversalDirection.INCOMING))[0]
    assert (forward.subject_id,forward.predicate,forward.object_id) == ("a","R","b")
    assert (reverse.subject_id,reverse.predicate,reverse.object_id) == ("a","R","b")
    assert forward.evidence_ids == reverse.evidence_ids
    assert forward.observation_id == reverse.observation_id
    assert forward.metadata == {"traversed_from":"a","traversed_to":"b"}
    assert reverse.metadata == {"traversed_from":"b","traversed_to":"a"}
    assert forward.to_dict() != reverse.to_dict()


def test_examined_edge_is_not_admitted_discovery():
    graph = graph_with(SemanticEdge("a","b","IMPORTS"))
    walk = GraphTraversalEngine(graph).walk("a",max_visited_nodes=1)
    assert walk.truncated and walk.stop_reason == "max_visited_nodes"
    assert walk.visited_nodes == ()
    assert walk.examined_edges == len(walk.steps) == len(walk.evidence) == 1
    assert walk.steps[0].traversed_to == "b"
    result = GraphAnalysisEngine(graph).execute(query(QueryType.DEPENDENCY,max_visited_nodes=1))
    assert result.status is AnalysisStatus.INCOMPLETE
    assert result.discovered_entities == ()
    assert len(result.observations) == len(result.evidence) == 1
    assert result.metadata["visited_node_count"] == 1
    assert result.metadata["stop_reason"] == "max_visited_nodes"


def test_path_existence_can_complete_while_walk_is_truncated():
    graph = graph_with(SemanticEdge("a","b","R"),SemanticEdge("a","c","R"))
    result = GraphAnalysisEngine(graph).execute(query(QueryType.PATH,target_entity="b",max_traversal_steps=1))
    assert result.status is AnalysisStatus.COMPLETED
    assert result.discovered_entities == ("b",)
    assert result.metadata["truncated"] is True
    assert result.metadata["stop_reason"] == "max_traversal_steps"
    assert result.metadata["path_length"] == 1
    assert len(result.evidence) == len(result.observations) == 1
    assert result.evidence[0].verification_status is VerificationStatus.OBSERVED


def test_context_binding_at_orchestration_and_obligation_boundary():
    graph = graph_with(SemanticEdge("a","b","R"))
    q = query(QueryType.STRUCTURAL)
    direct = StructuralAnalyzer(graph).analyze(q)
    context = SemanticContext(relationship_vocabulary_version="fixture-vocabulary/v2")
    wire = b'{"analysis_contract_version":"semantic_graph_analysis_contract/v2","graph_schema_version":"semantic_graph/v1","projection_contract_version":null,"relationship_vocabulary_version":"fixture-vocabulary/v2","schema_version":"semantic_context/v1"}'
    assert context.fingerprint == "semantic-context:" + hashlib.sha256(wire).hexdigest()[:24]
    engine = GraphAnalysisEngine(graph,semantic_context=context)
    result = engine.execute(q)
    assert direct.semantic_context == SemanticContext()
    assert result.semantic_context is context
    assert result.analysis_id != direct.analysis_id
    assert result.graph_fingerprint == direct.graph_fingerprint
    assert result.observations == direct.observations and result.evidence == direct.evidence
    claim = VerificationObligation.from_analysis_result(result,obligation_type="observation_contract")
    assert claim.semantic_context_fingerprint == context.fingerprint
    assert claim.source_analysis_id == result.analysis_id
    assert claim.state is VerificationStatus.PROPOSED
    validate_selected_associations(claim,result)
    validator().validate(bundle(result))


def test_schema_shape_does_not_establish_witness_correspondence():
    graph = graph_with(SemanticEdge("a","b","R"),SemanticEdge("a","c","R"))
    result = GraphAnalysisEngine(graph).execute(query(QueryType.STRUCTURAL))
    validator().validate(bundle(result))
    first,second = result.observations
    foreign = replace(first,evidence_ids=("not-in-result",))
    malformed = replace(result,observations=(foreign,second))
    validator().validate(bundle(malformed))
    claim = VerificationObligation.from_analysis_result(
        result,obligation_type="observation_contract",
        observation_ids=(first.observation_id,),evidence_ids=second.evidence_ids)
    with pytest.raises(ValueError,match="Selected evidence is unrelated"):
        validate_selected_associations(claim,result)
    # Runtime context accepts an arbitrary nonempty schema label, unlike wire schema.
    changed = replace(result,semantic_context=SemanticContext(schema_version="future/fixture"))
    assert not validator().is_valid(bundle(changed))


def test_observation_metadata_alias_differs_from_evidence_export():
    graph = graph_with(SemanticEdge("a","b","R",{"nested":{"v":1}}))
    evidence = EvidenceRecord.from_edge(graph.edges[0])
    nested = {"orientation":{"from":"a"}}
    obs = SemanticObservation.create(subject_id="a",predicate="R",object_id="b",
                                    evidence_ids=(evidence.evidence_id,),depth=1,metadata=nested)
    oid = obs.observation_id
    nested["orientation"]["from"] = "c"
    assert obs.metadata["orientation"]["from"] == "c"
    obs.to_dict()["metadata"]["orientation"]["from"] = "b"
    assert obs.metadata["orientation"]["from"] == "b"
    assert obs.observation_id == oid
    graph.edges[0].attributes["nested"]["v"] = 2
    assert evidence.provenance["edge_attributes"]["nested"]["v"] == 1
    evidence.to_dict()["provenance"]["edge_attributes"]["nested"]["v"] = 3
    assert evidence.provenance["edge_attributes"]["nested"]["v"] == 1
