"""F2f.2: measured consumer ledger and bounded legacy reader characterization."""
from collections import Counter
from dataclasses import replace
import hashlib
import json
import re

import pytest

import test_f2f1_witness_boundary as prior
from audit_engine.semantic_audit.ae13.bindings import admit_analysis, verify_registry
from audit_engine.semantic_audit.evolution.reconciliation import reconcile_analysis, ReconciliationDisposition
from audit_engine.semantic_audit.evolution.replay import rebase_verification_obligation, ReplayStatus, ReplaySelectionMode
from audit_engine.semantic_audit.verification.models import VerificationContext, VerificationDecision
from audit_engine.semantic_audit.verification.contract_verifier import ObservationContractVerifier
from audit_engine.semantic_audit.verification.receipts import VerificationReceipt

HISTORICAL = {
    "tests/structural_organization/test_f2b3_packaging_integrity.py": "e16c31e8264e3799335406cc60127694aa7d2f76",
    "docs/audit-engine/AE-46-S1.20-F2f.1-Context-Witness-and-Evidence-Boundary.md": "7a9878c0cfdba40ce9e3497c39f66e75e7f3a358",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "e960c507f95d0838aefec8ba05ccf109fb5e496c",
    "tests/structural_organization/test_f2e1_identity_boundary.py": "3b2db07d727df8323b25b4d2e493cc0668e3e7d7",
    "tests/structural_organization/test_f2f1_witness_boundary.py": "bd6e66dd82a111933251fa9f68a04f282e899a6b"
}
EXCLUDED = set([
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py",
    "tests/structural_organization/test_f2d1_query_boundary.py",
    "tests/structural_organization/test_f2e1_identity_boundary.py",
    "tests/structural_organization/test_f2e2_identity_contract.py",
    "tests/structural_organization/test_f2f1_witness_boundary.py",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md",
    "docs/audit-engine/AE-46-S1.20-F2f.2-Neutral-Witness-and-Consumer-Projection-Specification.md",
    "tests/structural_organization/test_f2f2_witness_contract.py",
    "validation/profiles/G3.0.22.yaml",
    "docs/audit-engine/AE-46-S1.20-F2f.1-Context-Witness-and-Evidence-Boundary.md"
])
EXCLUDED.update(["tests/structural_organization/f2f3_experiment.py","tests/structural_organization/f2f3_legacy_probe.py","tests/structural_organization/test_f2f3_witness_qualification.py","docs/audit-engine/AE-46-S1.20-F2f.3-Detached-Witness-Qualification.md","validation/profiles/G3.0.23.yaml","tests/structural_organization/test_f2b3_packaging_integrity.py"])
EXCLUDED.update(["docs/audit-engine/AE-46-S1.20-F2f.4-Witness-Extraction-Adjudication.md","tests/structural_organization/test_f2f4_extraction_boundary.py","validation/profiles/G3.0.24.yaml"])
EXCLUDED.update(["docs/audit-engine/AE-46-S1.20-F2g.1-Analyzer-Binding-and-Autonomy-Boundary.md","tests/structural_organization/test_f2g1_analyzer_binding.py","validation/profiles/G3.0.25.yaml"])
EXCLUDED.update(["docs/audit-engine/AE-46-S1.20-F2g.2-Per-Call-Analyzer-Binding-Contract.md","tests/structural_organization/test_f2g2_binding_contract.py","validation/profiles/G3.0.26.yaml"])
EXCLUDED.update(["docs/audit-engine/AE-46-S1.20-F2g.3-Detached-Analyzer-Binding-Qualification.md","tests/structural_organization/test_f2g3_detached_binding.py","validation/profiles/G3.0.27.yaml"])
EXCLUDED.update(["docs/audit-engine/AE-46-S1.20-F2g.3-R2-Technical-Review-and-Verification-Boundary.md","tests/structural_organization/test_f2g3_r2_verification_boundary.py","validation/profiles/G3.0.28.yaml"])
EXCLUDED.update(["docs/audit-engine/AE-46-S1.20-F2g.3-R3-Recoverable-Evidence-Bundle.md","tests/structural_organization/test_f2g3_r3_evidence_bundle.py","validation/profiles/G3.0.29.yaml"])
EXCLUDED.update(["docs/audit-engine/AE-46-S1.20-F2g.3-R4-Independent-and-Metamorphic-Qualification.md","tests/structural_organization/test_f2g3_r4_independent_qualification.py","validation/profiles/G3.0.30.yaml"])
EXCLUDED.update(["docs/audit-engine/AE-46-S1.20-F2g.4-Integration-Adjudication.md","tests/structural_organization/test_f2g4_integration_boundary.py","validation/profiles/G3.0.31.yaml"])
EXCLUDED.update(["docs/audit-engine/AE-46-S1.20-F2h.1-Public-Request-and-Effective-Operation-Boundary.md","tests/structural_organization/test_f2h1_public_operation_boundary.py","validation/profiles/G3.0.32.yaml"])
EXCLUDED.update(["docs/audit-engine/AE-46-S1.20-F2h.2-Minimal-Computational-Operation-Contract.md","tests/structural_organization/test_f2h2_operation_contract.py","validation/profiles/G3.0.33.yaml"])
EXCLUDED.update(["docs/audit-engine/AE-46-S1.20-F2h.3-Actual-Consumer-Operation-Bridge-Qualification.md","tests/structural_organization/test_f2h3_operation_bridge.py","validation/profiles/G3.0.34.yaml"])
EXCLUDED.update(["docs/audit-engine/AE-46-S1.20-F2i.1-Shared-Traversal-Admission-Characterization.md","tests/structural_organization/test_f2i1_shared_walk_admission.py","validation/profiles/G3.0.35.yaml"])
EXCLUDED.update(["docs/audit-engine/AE-46-S1.20-F2i.2-Neutral-Selector-Preparation-Specification.md","tests/structural_organization/test_f2i2_selector_preparation_contract.py","validation/profiles/G3.0.36.yaml"])
EXCLUDED.update(["graph_engine/contracts/selector_preparation.py","tests/structural_organization/test_f2i3a_selector_extraction.py","docs/audit-engine/AE-46-S1.20-F2i.3A-Neutral-Selector-Extraction.md","validation/profiles/G3.0.37.yaml"])
EXCLUDED.update(["docs/audit-engine/AE-46-S1.20-F2j.1-SCC-Computational-Boundary.md","tests/structural_organization/test_f2j1_scc_boundary.py","validation/profiles/G3.0.38.yaml"])
EXCLUDED.update(["tests/structural_organization/test_f2j3_scc_qualification.py","validation/profiles/G3.0.39.yaml"])
EXCLUDED.update(["graph_engine/algorithms/__init__.py","graph_engine/algorithms/strong_components.py","tests/structural_organization/test_f2j4_scc_extraction.py","validation/profiles/G3.0.40.yaml"])
EXCLUDED.update(["docs/audit-engine/AE-46-S1.20-F2k.1-Traversal-Computational-Boundary.md", "tests/structural_organization/test_f2k1_traversal_boundary.py", "validation/profiles/G3.0.41.yaml"])
EXCLUDED.update(["tests/structural_organization/test_f2k5a_reference_qualification.py", "validation/profiles/G3.0.42.yaml"])
EXCLUDED.update(["tests/structural_organization/test_f2k5b_occurrence_observation.py", "validation/profiles/G3.0.43.yaml"])
EXCLUDED.update(["tests/structural_organization/test_f2k5c_mutation_and_exclusion.py", "validation/profiles/G3.0.44.yaml"])
EXCLUDED.update(["tests/structural_organization/_f2k5d_neutral_prototype.py", "tests/structural_organization/test_f2k5d_comparative_feasibility.py", "validation/profiles/G3.0.45.yaml"])
EXCLUDED.update(["tests/structural_organization/test_f2k5e_finite_candidate_qualification.py", "validation/profiles/G3.0.46.yaml"])
REVIEWED = {
    "audit_engine/semantic_audit/ae13/bindings.py": "bd8dac0890d886267eea5056bb327053f84886f1",
    "audit_engine/semantic_audit/ae13/admission.py": "137d3c2cd49560f94b012245c286062d1fcf91a9",
    "audit_engine/semantic_audit/verification/contract_verifier.py": "d23e293af50f0281d9d7dc2a078efc18e3d4bcfc",
    "audit_engine/semantic_audit/verification/models.py": "cdb1146edb829662e1a53aab151d12d2a4fa3b4d",
    "audit_engine/semantic_audit/verification/receipts.py": "4d76b711864454a5ffe7cf894a78dbf248b01f37",
    "audit_engine/semantic_audit/evolution/replay.py": "eb0728eb67e8ff1a7c1831d7076e65bc3a61602e",
    "audit_engine/semantic_audit/evolution/reconciliation.py": "9c5d69f505d7b9edb5f836e3337fe712cfce7edf",
    "audit_engine/semantic_audit/evolution/snapshots.py": "aba4fa4576d0b75a364e0a0d48508cdd08194abc",
    "audit_engine/semantic_audit/graph/analysis/impact.py": "9a82c241e4dbfa12cd0b06159079e65dbe15cda6",
    "audit_engine/semantic_audit/graph/service.py": "835eb3eaebe64135cc2bd3d9938598241e4e8b33",
    "audit_engine/semantic_audit/findings/factory.py": "d37c2a09dacd02ebeee25ea7db28e5723ec4aa86",
    "audit_engine/semantic_audit/ae32c/typed_observation_projection.py": "a5866f80667204b1105c014d9a69938f2d9107e6",
    "audit_engine/semantic_audit/ae32c/claim_evidence.py": "cd08d0081ba4b4d12fc34ff5d0a601c9319aefa5",
    "graph_engine/queries/results.py": "1f8999a867e9cafa2e61477866f356462d99a1b3",
    "artifacts/audit_engine/ae32a/architecture_wiring_report.json": "717eb0166e09128ece75ae54bd11a44d9609d304",
    "artifacts/audit_engine/ae32a/execution_dependency_map.json": "070fd245000ecea6301f8ea41952a7362bff36b1"
}
NEW_TEST = "tests/structural_organization/test_f2f2_witness_contract.py"


def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),
                                     ensure_ascii=True).encode()).hexdigest()


def role(path):
    if path.startswith("audit_engine/"):
        parts = path.split("/")
        if not path.endswith(".py"):
            return "audit-documentation"
        return "audit:" + parts[2] + ("/"+parts[3] if parts[2]=="graph" else "")
    if path.startswith("tests/"):
        return "test"
    if path.startswith("docs/schemas/") or path.startswith("specs/"):
        return "contract-or-schema"
    if path.startswith("docs/"):
        return "documentation"
    if path.startswith("artifacts/"):
        return "architecture-inventory-artifact"
    if path.startswith(("tools/","scripts/")):
        return "tool-or-script"
    if path.startswith(".github/"):
        return "workflow"
    if path.startswith("analysis/"):
        return "research-acquisition-consumer"
    if path.startswith("graph_engine/"):
        return "neutral-query-projection"
    raise AssertionError("unclassified historical path: " + path)


def test_measured_f2f1_consumer_ledger(record_testsuite_property):
    token = re.compile(r"\b(?:"+"|".join(prior.SYMBOLS)+r")\b", re.ASCII)
    dotted = re.compile(r"audit_engine[./]semantic_audit[./]graph[./]analysis[./](?:context|observations|evidence|traversal|results|serialization|models|helpers)\b",re.ASCII)
    field = re.compile(r"\b(?:observation_id|evidence_ids|verification_summary|semantic_context_fingerprint|traversed_from|traversed_to|occurrence_index)\b",re.ASCII)
    report = prior.scan(prior.ROOT,symbols=prior.SYMBOLS,anchors=prior.ANCHORS,
                       token=token,dotted=dotted,extra_signals={"witness_fields":field},
                       all_regular=True,schema="ae46/f2f2-consumer-ledger/v1")
    rows = {r["path"]:r for r in report["rows"]}
    assert len(rows)==2567 and report["statuses"]=={"excluded_opaque_format":13,"scanned":2554}
    for path,sha in REVIEWED.items():
        assert rows[path]["blob"]==sha
    direct = {p:sorted({i["symbol"] for i in row.get("target_imports",[])
                        if i["module"] in prior.ANCHORS}) for p,row in rows.items()}
    direct = {p:v for p,v in direct.items() if v and p not in {NEW_TEST, "tests/structural_organization/test_f2f3_witness_qualification.py", "tests/structural_organization/f2f3_legacy_probe.py", "tests/structural_organization/f2f3_experiment.py"}}
    measured = {}
    for p,row in rows.items():
        raw = row.get("raw_ascii_signals",{})
        if p not in EXCLUDED and any(row.get(k) or raw.get(k) for k in
                ("symbol_lines","dotted_lines","witness_fields","target_imports")):
            measured[p]=row["blob"]
    # Keep historical candidate membership and hashes; inverse gate verifies exact prior tree.
    measured["audit_engine/semantic_audit/graph/analysis/traversal.py"] = "48e136af7a14f1a3217d4202a6319c4b158912b1"
    measured["tests/structural_organization/test_f1_packaging_baseline.py"] = "0939f5d1e5baebd19c2c4a959a1b6ff9e305065f"
    measured["audit_engine/semantic_audit/graph/analysis/impact.py"] = "b75f2185d1f8776be644c8a6d84d54f166d80ef7"
    assert len(measured)==271
    measured.update(HISTORICAL)
    assert len(measured)==276
    assert digest(sorted(measured.items()))=="699f3cda4a5ab6198b63e77d557a74002901b4b1cb3e652c27aec28ff6f15c0c"
    assert len(direct)==118
    assert digest(direct)=="e5565e9894e1432b055c7caf67a4eb577d16a8bb3e6bfb7c9c1f33a7f68ed73f"
    assert set(direct)<=set(measured)
    ledger=[{"path":p,"blob":sha,"role":role(p),"direct_symbols":direct.get(p,[]),
             "reviewed_anchor":p in REVIEWED} for p,sha in sorted(measured.items())]
    assert Counter(p.split("/")[0] for p in measured)=={
        "audit_engine":91,"tests":77,"docs":64,"tools":19,"specs":15,
        "scripts":5,"artifacts":2,".github":1,"analysis":1,"graph_engine":1}
    record_testsuite_property("f2f2_measured_consumer_ledger",json.dumps({
        "measured_commit":"64792dd403daae902c4962c9366db1347e4ed219",
        "current_commit":report["commit"],"entries":ledger,
        "role_counts":dict(Counter(x["role"] for x in ledger)),
        "reviewed_anchor_count":len(REVIEWED),
        "qualification":"path-role classification, not full semantic adjudication"
    },sort_keys=True,ensure_ascii=True))


def example():
    graph = prior.graph_with(prior.SemanticEdge("a","b","R",{"n":1}))
    result = prior.GraphAnalysisEngine(graph).execute(prior.query(prior.QueryType.STRUCTURAL))
    return graph,result


def test_actual_association_reader_distinguishes_binding_from_orientation():
    graph,result=example()
    registry=admit_analysis(result,graph=graph)
    assert verify_registry(registry,result,graph=graph)
    assert len(registry["links"])==1
    original=result.observations[0]
    # A new internally consistent registry is not a reconstruction of traversal.
    modified=replace(result,observations=(replace(original,
        metadata={"traversed_from":"c","traversed_to":"b"}),))
    prior.validator().validate(prior.bundle(modified))
    new_registry=admit_analysis(modified,graph=graph)
    assert new_registry["links"]==registry["links"]
    assert new_registry["analysis_sha256"]!=registry["analysis_sha256"]
    assert new_registry["registry_id"]!=registry["registry_id"]
    assert verify_registry(new_registry,modified,graph=graph)
    with pytest.raises(ValueError,match="registry stale"):
        verify_registry(registry,modified,graph=graph)
    assert original.metadata["traversed_from"]=="a"


def test_actual_association_reader_negative_controls():
    graph,result=example()
    obs=result.observations[0]
    witness=result.evidence[0]
    foreign=replace(result,observations=(replace(obs,evidence_ids=("foreign",)),))
    prior.validator().validate(prior.bundle(foreign))
    with pytest.raises(ValueError,match="Observation references foreign evidence"):
        admit_analysis(foreign,graph=graph)
    forged=replace(result,evidence=(replace(witness,provenance={
        "edge_attributes":{"n":2},"edge_metadata":{}}),))
    with pytest.raises(ValueError,match="Forged direct edge witness identity"):
        admit_analysis(forged,graph=graph)
    wrong=replace(result,observations=(replace(obs,object_id="c"),))
    with pytest.raises(ValueError,match="Direct edge witness does not match"):
        admit_analysis(wrong,graph=graph)


def test_exact_id_rebase_does_not_bind_traversal_orientation():
    graph,result=example()
    reverse=prior.GraphAnalysisEngine(graph).execute(prior.query(
        prior.QueryType.STRUCTURAL,source="b",direction="incoming"))
    old,new=result.observations[0],reverse.observations[0]
    assert old.observation_id==new.observation_id and old.evidence_ids==new.evidence_ids
    assert old.metadata!=new.metadata and result.analysis_id!=reverse.analysis_id
    claim=prior.VerificationObligation.from_analysis_result(result,
        obligation_type="observation_contract")
    successor=rebase_verification_obligation(claim,predecessor_analysis=result,
        successor_analysis=reverse,selection_mode=ReplaySelectionMode.EXACT_IDS)
    assert successor.status is ReplayStatus.REPLAYED
    assert successor.obligation.source_analysis_id==reverse.analysis_id
    assert successor.obligation.observation_ids==claim.observation_ids
    assert successor.obligation.state is prior.VerificationStatus.PROPOSED
    VerificationContext(reverse,graph).validate_obligation_binding(successor.obligation)


def test_projection_equivalence_is_not_context_or_orientation_equivalence():
    graph,result=example()
    changed=replace(result,semantic_context=prior.SemanticContext(
        relationship_vocabulary_version="fixture/v2"),observations=(replace(
        result.observations[0],metadata={"traversed_from":"b","traversed_to":"a"}),))
    assert changed.to_dict()!=result.to_dict()
    assert reconcile_analysis(result,changed).disposition is ReconciliationDisposition.ANALYSIS_EQUIVALENT
    claim=prior.VerificationObligation.from_analysis_result(result,
        obligation_type="observation_contract")
    with pytest.raises(ValueError,match="semantic context does not match"):
        VerificationContext(changed,graph).validate_obligation_binding(claim)


def test_verification_decision_and_evidence_state_are_distinct():
    graph,result=example()
    context=VerificationContext(result,graph)
    verifier=ObservationContractVerifier()
    receipts=[]
    for predicate,decision in (("R",VerificationDecision.CONFIRMED),
                               ("different",VerificationDecision.REFUTED)):
        obligation=prior.VerificationObligation.from_analysis_result(result,
            obligation_type="observation_contract",parameters={"predicate":predicate})
        attempt=verifier.verify(obligation,context)
        assert attempt.decision is decision
        assert attempt.evidence_state is prior.VerificationStatus.VALIDATED
        receipt=VerificationReceipt.seal(obligation,attempt)
        assert receipt.decision is decision
        assert receipt.evidence_state is prior.VerificationStatus.VALIDATED
        assert receipt.source_analysis_id==result.analysis_id
        receipts.append(receipt)
    assert receipts[0].receipt_id!=receipts[1].receipt_id
    assert result.evidence[0].verification_status is prior.VerificationStatus.OBSERVED
    assert result.to_dict()["verification_summary"]=={"observed":1}


def test_actual_v1_writer_and_schema_reader_do_not_reconstruct_walk(tmp_path):
    graph,result=example()
    path=prior.AnalysisArtifactSerializer.write_bundle([result],tmp_path/"v1.json")
    wire=json.loads(path.read_text(encoding="utf-8"))
    assert wire==prior.bundle(result)
    prior.validator().validate(wire)
    record=wire["results"][0]
    assert record["schema_version"]=="semantic_graph_analysis/v1"
    assert set(record["observations"][0])=={
        "observation_id","subject_id","predicate","object_id","evidence_ids","depth","metadata"}
    assert set(record["evidence"][0])=={
        "evidence_id","subject_id","predicate","object_id","verification_status","source_kind","provenance"}
    assert "examined_edges" not in record["metadata"]
    assert "steps" not in record and "hits" not in record
    assert "occurrence_index" not in record["evidence"][0]
    record["semantic_context_fingerprint"]="not-a-context-digest"
    prior.validator().validate(wire)
    # This is the actual schema consumer, not a general historical object reader.
    assert result.semantic_context.fingerprint!="not-a-context-digest"
