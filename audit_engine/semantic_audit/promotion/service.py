"""Guarded promotion of verified candidate relations into a canonical graph."""

from __future__ import annotations

from collections.abc import Mapping

from audit_engine.semantic_audit.core.semantic_graph import SemanticEdge, SemanticGraph
from audit_engine.semantic_audit.graph.analysis.identity import edge_fingerprint, graph_fingerprint
from audit_engine.semantic_audit.graph.analysis.models import VerificationStatus
from audit_engine.semantic_audit.verification import (
    CandidateKnowledge,
    VerificationDecision,
    VerificationObligation,
    VerificationReceipt,
)

from audit_engine.semantic_audit.verification.integrity import validate_receipt_identity

from .models import CandidatePromotionPolicy, CandidatePromotionResult


_STATE_RANK = {
    VerificationStatus.PROPOSED: 0,
    VerificationStatus.OBSERVED: 1,
    VerificationStatus.CORROBORATED: 2,
    VerificationStatus.VALIDATED: 3,
}


class CandidatePromotionService:
    """Promote only candidates explicitly bound to a confirmed receipt.

    The service mutates only the target canonical graph supplied by the caller.
    It never promotes from a model response directly and never infers missing
    semantic identities. The supported admission proof is a full-triple
    observation-contract v1.0.0 receipt from the trusted verification service,
    with one selected matching observation and its associated evidence.
    Digest validation is integrity checking, not author authentication or
    current-source freshness validation; callers retain those responsibilities.
    """

    @staticmethod
    def _binding_matches(candidate: CandidateKnowledge, obligation: VerificationObligation) -> bool:
        params = obligation.parameters
        expected = {
            "candidate_id": candidate.candidate_id,
            "subject_id": candidate.subject_id,
            "predicate": candidate.predicate,
            "object_id": candidate.object_id,
        }
        return all(
            params.get(key) is not None and str(params[key]) == value
            for key, value in expected.items()
        )

    @staticmethod
    def _relation_proof_refusal(
        candidate: CandidateKnowledge,
        obligation: VerificationObligation,
        receipt: VerificationReceipt,
    ) -> str | None:
        # Admit only the understood v1.0.0 observation-contract property.
        # An allowlist restricts verifier eligibility; it does not turn a
        # provenance or other property confirmation into a relation proof.
        if (
            obligation.obligation_type != "observation_contract"
            or receipt.verifier_id != "observation-contract"
            or receipt.verifier_version != "1.0.0"
            or (
                obligation.requested_verifier_ids
                and receipt.verifier_id not in obligation.requested_verifier_ids
            )
        ):
            return "relationship_verification_scope_unsupported"

        expected = {
            "subject_id": candidate.subject_id,
            "predicate": candidate.predicate,
            "object_id": candidate.object_id,
        }
        actual = receipt.details.get("expected")
        if not isinstance(actual, Mapping):
            return "relationship_verification_scope_unsupported"
        if set(actual) != set(expected) or any(
            str(actual[key]) != value for key, value in expected.items()
        ):
            return "relationship_verification_scope_unsupported"

        # The existing verifier confirms any matching observation and returns
        # the selected evidence union. For a single selected matching
        # observation the existing service validates the witness association.
        # Multiple observations require separate association-bound proofs;
        # do not infer which witness belongs to the match from the union.
        matched = receipt.details.get("matched_observation_ids")
        if (
            len(obligation.observation_ids) != 1
            or not isinstance(matched, (list, tuple))
            or tuple(matched) != obligation.observation_ids
        ):
            return "relationship_witness_scope_ambiguous"

        if (
            not candidate.evidence_ids
            or not receipt.evidence_ids
            or not set(candidate.evidence_ids).issubset(receipt.evidence_ids)
            or set(receipt.evidence_ids) != set(obligation.evidence_ids)
        ):
            return "candidate_evidence_not_verified"
        return None

    def promote(
        self,
        *,
        candidate: CandidateKnowledge,
        obligation: VerificationObligation,
        receipt: VerificationReceipt,
        target_graph: SemanticGraph,
        policy: CandidatePromotionPolicy,
    ) -> CandidatePromotionResult:
        before = graph_fingerprint(target_graph)
        if candidate.state is not VerificationStatus.PROPOSED:
            return CandidatePromotionResult(candidate.candidate_id, False, "candidate_not_proposed")
        if receipt.obligation_id != obligation.obligation_id:
            return CandidatePromotionResult(candidate.candidate_id, False, "receipt_obligation_mismatch")
        try:
            validate_receipt_identity(receipt, obligation)
        except (ValueError, TypeError, AttributeError):
            return CandidatePromotionResult(candidate.candidate_id, False, "receipt_integrity_invalid")
        if receipt.decision is not VerificationDecision.CONFIRMED:
            return CandidatePromotionResult(candidate.candidate_id, False, "verification_not_confirmed")
        actual_rank = _STATE_RANK.get(receipt.evidence_state, -1)
        required_rank = _STATE_RANK.get(policy.minimum_evidence_state, 999)
        if actual_rank < required_rank:
            return CandidatePromotionResult(candidate.candidate_id, False, "evidence_state_below_policy")
        if policy.allowed_verifier_ids and receipt.verifier_id not in policy.allowed_verifier_ids:
            return CandidatePromotionResult(candidate.candidate_id, False, "verifier_not_allowed")
        if not self._binding_matches(candidate, obligation):
            return CandidatePromotionResult(candidate.candidate_id, False, "candidate_binding_mismatch")
        refusal = self._relation_proof_refusal(candidate, obligation, receipt)
        if refusal is not None:
            return CandidatePromotionResult(candidate.candidate_id, False, refusal)
        if not target_graph.has_node(candidate.subject_id) or not target_graph.has_node(candidate.object_id):
            return CandidatePromotionResult(candidate.candidate_id, False, "canonical_endpoint_missing")

        predicate = policy.canonical_predicate or candidate.predicate
        for edge in target_graph.edges:
            if (
                edge.source_id == candidate.subject_id
                and edge.target_id == candidate.object_id
                and edge.relation_type == predicate
            ):
                return CandidatePromotionResult(
                    candidate.candidate_id,
                    False,
                    "canonical_relationship_already_exists",
                    relationship_fingerprint=edge_fingerprint(edge),
                    canonical_predicate=predicate,
                    graph_fingerprint_before=before,
                    graph_fingerprint_after=before,
                )

        edge = SemanticEdge(
            source_id=candidate.subject_id,
            target_id=candidate.object_id,
            relation_type=predicate,
            metadata={
                "promotion": {
                    "candidate_id": candidate.candidate_id,
                    "policy_id": policy.policy_id,
                    "policy_version": policy.version,
                    "receipt_id": receipt.receipt_id,
                    "verifier_id": receipt.verifier_id,
                    "source_analysis_id": receipt.source_analysis_id,
                    "semantic_context_fingerprint": receipt.semantic_context_fingerprint,
                    "evidence_ids": list(receipt.evidence_ids),
                }
            },
        )
        target_graph.add_edge(edge)
        after = graph_fingerprint(target_graph)
        return CandidatePromotionResult(
            candidate_id=candidate.candidate_id,
            promoted=True,
            reason="promoted",
            relationship_fingerprint=edge_fingerprint(edge),
            canonical_predicate=predicate,
            graph_fingerprint_before=before,
            graph_fingerprint_after=after,
            metadata={"receipt_id": receipt.receipt_id},
        )
