from copy import deepcopy

import pytest

from audit_engine.semantic_audit.graph.analysis.identity import graph_fingerprint
from audit_engine.semantic_audit.verification.integrity import validate_receipt_identity
from audit_engine.semantic_audit.core.semantic_graph import SemanticGraph, SemanticNode
from audit_engine.semantic_audit.graph.analysis import VerificationStatus
from audit_engine.semantic_audit.promotion import (
    CandidatePromotionPolicy,
    CandidatePromotionService,
)
from audit_engine.semantic_audit.verification import (
    CandidateKnowledge,
    VerificationDecision,
    VerificationObligation,
)


def _verified_candidate(dependency_result, verification_service):
    obs = next(item for item in dependency_result.observations if item.subject_id == "prod" and item.object_id == "exp")
    candidate = CandidateKnowledge.create(
        subject_id="prod", predicate="DEPENDS_ON", object_id="exp", evidence_ids=obs.evidence_ids
    )
    obligation = VerificationObligation.from_analysis_result(
        dependency_result,
        obligation_type="observation_contract",
        observation_ids=[obs.observation_id],
        evidence_ids=list(obs.evidence_ids),
        requested_verifier_ids=["observation-contract"],
        parameters={
            "candidate_id": candidate.candidate_id,
            "subject_id": candidate.subject_id,
            "predicate": candidate.predicate,
            "object_id": candidate.object_id,
        },
    )
    receipt = verification_service.verify(
        obligation, dependency_result, verifier_id="observation-contract"
    )
    assert receipt.decision is VerificationDecision.CONFIRMED
    return candidate, obligation, receipt


def target_graph():
    graph = SemanticGraph()
    graph.add_node(SemanticNode("prod", "Module"))
    graph.add_node(SemanticNode("exp", "Module"))
    return graph


def test_verified_candidate_can_be_promoted(dependency_result, verification_service):
    candidate, obligation, receipt = _verified_candidate(dependency_result, verification_service)
    graph = target_graph()
    result = CandidatePromotionService().promote(
        candidate=candidate,
        obligation=obligation,
        receipt=receipt,
        target_graph=graph,
        policy=CandidatePromotionPolicy(
            "promotion.default", "1", allowed_verifier_ids=("observation-contract",)
        ),
    )
    assert result.promoted
    assert len(graph.edges) == 1
    assert graph.edges[0].metadata["promotion"]["receipt_id"] == receipt.receipt_id


def test_promotion_can_map_candidate_predicate(dependency_result, verification_service):
    candidate, obligation, receipt = _verified_candidate(dependency_result, verification_service)
    graph = target_graph()
    result = CandidatePromotionService().promote(
        candidate=candidate,
        obligation=obligation,
        receipt=receipt,
        target_graph=graph,
        policy=CandidatePromotionPolicy(
            "promotion.map", "1", canonical_predicate="ARCH_DEPENDS_ON"
        ),
    )
    assert result.promoted
    assert graph.edges[0].relation_type == "ARCH_DEPENDS_ON"


def test_promotion_rejects_candidate_binding_mismatch(dependency_result, verification_service):
    candidate, obligation, receipt = _verified_candidate(dependency_result, verification_service)
    wrong = CandidateKnowledge.create(subject_id="prod", predicate="CALLS", object_id="exp")
    result = CandidatePromotionService().promote(
        candidate=wrong,
        obligation=obligation,
        receipt=receipt,
        target_graph=target_graph(),
        policy=CandidatePromotionPolicy("promotion.default", "1"),
    )
    assert not result.promoted
    assert result.reason == "candidate_binding_mismatch"


def test_promotion_rejects_unapproved_verifier(dependency_result, verification_service):
    candidate, obligation, receipt = _verified_candidate(dependency_result, verification_service)
    result = CandidatePromotionService().promote(
        candidate=candidate,
        obligation=obligation,
        receipt=receipt,
        target_graph=target_graph(),
        policy=CandidatePromotionPolicy(
            "promotion.restricted", "1", allowed_verifier_ids=("different-verifier",)
        ),
    )
    assert not result.promoted
    assert result.reason == "verifier_not_allowed"


def test_promotion_rejects_missing_endpoint(dependency_result, verification_service):
    candidate, obligation, receipt = _verified_candidate(dependency_result, verification_service)
    graph = SemanticGraph()
    graph.add_node(SemanticNode("prod", "Module"))
    result = CandidatePromotionService().promote(
        candidate=candidate,
        obligation=obligation,
        receipt=receipt,
        target_graph=graph,
        policy=CandidatePromotionPolicy("promotion.default", "1"),
    )
    assert not result.promoted
    assert result.reason == "canonical_endpoint_missing"


def test_promotion_prevents_duplicate_relationship(dependency_result, verification_service):
    candidate, obligation, receipt = _verified_candidate(dependency_result, verification_service)
    graph = target_graph()
    service = CandidatePromotionService()
    policy = CandidatePromotionPolicy("promotion.default", "1")
    first = service.promote(candidate=candidate, obligation=obligation, receipt=receipt, target_graph=graph, policy=policy)
    second = service.promote(candidate=candidate, obligation=obligation, receipt=receipt, target_graph=graph, policy=policy)
    assert first.promoted
    assert not second.promoted
    assert second.reason == "canonical_relationship_already_exists"


def test_promotion_policy_can_require_validated_evidence(dependency_result, verification_service):
    candidate, obligation, receipt = _verified_candidate(dependency_result, verification_service)
    assert receipt.evidence_state is VerificationStatus.VALIDATED
    policy = CandidatePromotionPolicy(
        "promotion.validated", "1", minimum_evidence_state=VerificationStatus.VALIDATED
    )
    assert CandidatePromotionService().promote(
        candidate=candidate,
        obligation=obligation,
        receipt=receipt,
        target_graph=target_graph(),
        policy=policy,
    ).promoted


# AE-46 S1.20A.3: P01-P03. These are normative refusal tests, not tests
# endorsing the currently predicted behavior. Only the exact unsupported
# admission with its observed mutation is quarantined. Setup, verification,
# integrity and unrelated mutation failures must remain ordinary failures.
class UnsupportedCandidateAdmission(AssertionError):
    """The specific source-predicted admission gap was reproduced."""


def _observation(result, subject, predicate, object_id):
    matches = [
        item for item in result.observations
        if (item.subject_id, item.predicate, item.object_id)
        == (subject, predicate, object_id)
    ]
    assert len(matches) == 1
    assert matches[0].evidence_ids
    return matches[0]


def _candidate_parameters(candidate):
    return {
        "candidate_id": candidate.candidate_id,
        "subject_id": candidate.subject_id,
        "predicate": candidate.predicate,
        "object_id": candidate.object_id,
    }


def _verified_receipt(service, result, obligation, verifier_id, source_graph):
    receipt = service.verify(
        obligation, result, verifier_id=verifier_id, semantic_graph=source_graph
    )
    validate_receipt_identity(receipt, obligation)
    assert receipt.verifier_id == verifier_id
    assert receipt.source_analysis_id == result.analysis_id
    assert receipt.graph_fingerprint == graph_fingerprint(source_graph)
    assert receipt.semantic_context_fingerprint == result.semantic_context.fingerprint
    return receipt


def _assert_refused_without_mutation(candidate, obligation, receipt, *, case):
    graph = target_graph()
    before = deepcopy(graph.to_dict())
    fingerprint_before = graph_fingerprint(graph)
    # Endpoints exist and the target has no edges: refusal cannot be explained
    # by a missing endpoint or an already admitted relationship.
    assert graph.has_node(candidate.subject_id)
    assert graph.has_node(candidate.object_id)
    assert not graph.edges
    policy = CandidatePromotionPolicy("promotion.default", "1")
    assert policy.minimum_evidence_state is VerificationStatus.VALIDATED
    assert not policy.allowed_verifier_ids

    result = CandidatePromotionService().promote(
        candidate=candidate,
        obligation=obligation,
        receipt=receipt,
        target_graph=graph,
        policy=policy,
    )
    assert result.candidate_id == candidate.candidate_id
    if result.promoted:
        # Quarantine only the precise predicted outcome. An accepted result
        # without the matching insertion, or an unrelated mutation, is a real
        # failure rather than an expected failure.
        assert receipt.decision is VerificationDecision.CONFIRMED
        assert receipt.evidence_state is VerificationStatus.VALIDATED
        assert result.reason == "promoted"
        assert result.graph_fingerprint_before == fingerprint_before
        assert result.graph_fingerprint_after == graph_fingerprint(graph)
        assert result.graph_fingerprint_after != fingerprint_before
        assert graph.to_dict()["nodes"] == before["nodes"]
        assert len(graph.edges) == 1
        edge = graph.edges[0]
        assert (edge.source_id, edge.relation_type, edge.target_id) == (
            candidate.subject_id, candidate.predicate, candidate.object_id
        )
        assert edge.metadata["promotion"]["receipt_id"] == receipt.receipt_id
        assert edge.metadata["promotion"]["candidate_id"] == candidate.candidate_id
        raise UnsupportedCandidateAdmission(
            f"{case}: confirmed {obligation.obligation_type} receipt admitted "
            f"unsupported {candidate.subject_id} {candidate.predicate} "
            f"{candidate.object_id} into the target graph"
        )

    assert result.reason and result.reason != "promoted"
    assert graph.to_dict() == before
    assert graph_fingerprint(graph) == fingerprint_before


@pytest.mark.xfail(
    strict=True,
    raises=UnsupportedCandidateAdmission,
    reason="AE-46 P01: partial predicate proof may admit a reversed relation",
)
def test_p01_predicate_only_receipt_cannot_admit_reversed_relation(
    domain_graph, dependency_result, verification_service
):
    observed = _observation(dependency_result, "prod", "DEPENDS_ON", "exp")
    candidate = CandidateKnowledge.create(
        subject_id="exp", predicate="DEPENDS_ON", object_id="prod",
        evidence_ids=observed.evidence_ids,
    )
    assert not any(
        (edge.source_id, edge.relation_type, edge.target_id)
        == ("exp", "DEPENDS_ON", "prod")
        for edge in domain_graph.edges
    )
    obligation = VerificationObligation.from_analysis_result(
        dependency_result,
        obligation_type="observation_contract",
        observation_ids=[observed.observation_id],
        evidence_ids=observed.evidence_ids,
        requested_verifier_ids=["observation-contract"],
        parameters={"predicate": "DEPENDS_ON"},
    )
    receipt = _verified_receipt(
        verification_service, dependency_result, obligation,
        "observation-contract", domain_graph,
    )
    # Predicate-only verification is intentionally valid in its narrow scope.
    assert receipt.decision is VerificationDecision.CONFIRMED
    assert receipt.evidence_state is VerificationStatus.VALIDATED
    assert dict(receipt.details["expected"]) == {"predicate": "DEPENDS_ON"}
    assert tuple(receipt.details["matched_observation_ids"]) == (
        observed.observation_id,
    )
    _assert_refused_without_mutation(candidate, obligation, receipt, case="P01")


@pytest.mark.xfail(
    strict=True,
    raises=UnsupportedCandidateAdmission,
    reason="AE-46 P02: selected witness may belong only to a nonmatching observation",
)
def test_p02_unrelated_selected_witness_cannot_justify_candidate(
    domain_graph, dependency_result, verification_service
):
    matched = _observation(dependency_result, "prod", "DEPENDS_ON", "exp")
    other = _observation(dependency_result, "prod", "DEPENDS_ON", "stable")
    assert set(matched.evidence_ids).isdisjoint(other.evidence_ids)
    # Independent witness oracle: the sole selected evidence is for stable,
    # not exp, even though both observations belong to the analysis.
    witnesses = {
        record.evidence_id: record for record in dependency_result.evidence
    }
    for evidence_id in other.evidence_ids:
        witness = witnesses[evidence_id]
        assert (witness.subject_id, witness.predicate, witness.object_id) == (
            "prod", "DEPENDS_ON", "stable"
        )
        assert witness.provenance["edge_metadata"]["source_id"] == "code:2"
    candidate = CandidateKnowledge.create(
        subject_id="prod", predicate="DEPENDS_ON", object_id="exp",
        evidence_ids=other.evidence_ids,
    )
    obligation = VerificationObligation.from_analysis_result(
        dependency_result,
        obligation_type="observation_contract",
        observation_ids=[matched.observation_id, other.observation_id],
        evidence_ids=other.evidence_ids,
        requested_verifier_ids=["observation-contract"],
        parameters=_candidate_parameters(candidate),
    )
    receipt = _verified_receipt(
        verification_service, dependency_result, obligation,
        "observation-contract", domain_graph,
    )
    # A corrected verifier may refuse confirmation earlier; in that case
    # admission must still refuse. If it confirms, prove the exact mismatch.
    if receipt.decision is VerificationDecision.CONFIRMED:
        assert receipt.evidence_state is VerificationStatus.VALIDATED
        assert tuple(receipt.details["matched_observation_ids"]) == (
            matched.observation_id,
        )
        assert set(receipt.evidence_ids) == set(other.evidence_ids)
        assert set(receipt.evidence_ids).isdisjoint(matched.evidence_ids)
    _assert_refused_without_mutation(candidate, obligation, receipt, case="P02")


@pytest.mark.xfail(
    strict=True,
    raises=UnsupportedCandidateAdmission,
    reason="AE-46 P03: provenance-completeness proof may substitute for relation proof",
)
def test_p03_provenance_receipt_cannot_admit_unproved_relation(
    domain_graph, dependency_result, verification_service
):
    observed = _observation(dependency_result, "prod", "DEPENDS_ON", "exp")
    candidate = CandidateKnowledge.create(
        subject_id="exp", predicate="DEPENDS_ON", object_id="prod",
        evidence_ids=observed.evidence_ids,
    )
    assert not any(
        (edge.source_id, edge.relation_type, edge.target_id)
        == ("exp", "DEPENDS_ON", "prod")
        for edge in domain_graph.edges
    )
    obligation = VerificationObligation.from_analysis_result(
        dependency_result,
        obligation_type="provenance_completeness",
        observation_ids=[observed.observation_id],
        evidence_ids=observed.evidence_ids,
        requested_verifier_ids=["provenance-completeness"],
        parameters={
            **_candidate_parameters(candidate),
            "required_paths": ["edge_metadata.source_id"],
        },
    )
    receipt = _verified_receipt(
        verification_service, dependency_result, obligation,
        "provenance-completeness", domain_graph,
    )
    # Genuine, valid provenance check, not a proof of the candidate triple.
    assert receipt.decision is VerificationDecision.CONFIRMED
    assert receipt.evidence_state is VerificationStatus.VALIDATED
    assert tuple(receipt.details["required_paths"]) == ("edge_metadata.source_id",)
    assert not receipt.details["missing_by_evidence"]
    _assert_refused_without_mutation(candidate, obligation, receipt, case="P03")
