from __future__ import annotations

import dataclasses
import hashlib
import unittest

import test_m7542_projection_input as projection_fixture
from audit_engine.semantic_audit.ae32b.evidence_tools import RepositoryEvidenceTools
from audit_engine.semantic_audit.ae32c.ae32b_projection_orchestrator import (
    install_prepared_ae32b_projection,
    prepare_ae32b_projection,
)
from audit_engine.semantic_audit.ae32c.assessment_trust import (
    CanonicalAssessmentScope,
    canonical_trust_json,
)
from audit_engine.semantic_audit.ae32c.graph_rule_finding_candidates import (
    build_graph_rule_finding_candidates,
)
from audit_engine.semantic_audit.ae32c.source_scope_inventory import (
    SourceScopeInventoryError,
    verify_source_scope_inventory,
)
from audit_engine.semantic_audit.epistemic.coverage import (
    CoverageObligation,
    ObligationDisposition,
)
from audit_engine.semantic_audit.epistemic.rule_coverage import (
    build_rule_derived_coverage_manifest,
)


def _scope(scope_id, include_paths, exclude_paths=()):
    payload = {
        "scope_id": scope_id,
        "scope_version": "1",
        "repository_id": 12345,
        "include_paths": list(include_paths),
        "exclude_paths": list(exclude_paths),
    }
    digest = hashlib.sha256(canonical_trust_json(payload)).hexdigest()
    return CanonicalAssessmentScope(
        scope_id, "1", 12345, tuple(include_paths), tuple(exclude_paths), digest,
    )


class SourceScopeInventoryTests(unittest.TestCase):
    def setUp(self):
        self.fixture = projection_fixture.ProjectionInputEnvelopeTests()
        self.fixture.setUp()
        self.tools = RepositoryEvidenceTools(
            self.fixture.root,
            source_revision=self.fixture.source["source"]["commit_oid"],
            graph_backend="reference",
            source_provider=self.fixture.reader,
            defer_graph_service=True,
        )
        preparation = prepare_ae32b_projection(
            self.tools,
            source_manifest=self.fixture.source,
            source_reader=self.fixture.reader,
            claim=self.fixture.claim,
            rule_ids=("AE32A-GRAPH-SERVICE-UNUSED",),
            python_runtime="3.11.test",
        )
        assessments = {
            obligation_id: CoverageObligation(
                obligation_id, ObligationDisposition.UNKNOWN,
                limitation="structural observation is not semantic acceptance",
            )
            for obligation_id in preparation.plan.expected_obligation_ids
        }
        coverage = build_rule_derived_coverage_manifest(
            self.fixture.claim, preparation.plan, assessments=assessments,
        )
        self.installation = install_prepared_ae32b_projection(
            preparation, coverage_manifest=coverage, scope_exclusions={},
        )
        self.candidates = build_graph_rule_finding_candidates(
            rule_id="AE32C-GRAPH-IMPORT-OBSERVATION-SOURCE-TRACE",
            tools=self.tools,
            installation=self.installation,
        )
        self.scope = _scope(self.fixture.claim.scope_id, ("src",))

    def tearDown(self):
        self.tools.close()
        self.fixture.tearDown()

    def _verify(self, *, scope=None, installation=None, candidates=None):
        return verify_source_scope_inventory(
            tools=self.tools,
            installation=installation or self.installation,
            candidate_set=candidates or self.candidates,
            scope=scope or self.scope,
            policy_id="assessment-policy-test",
            policy_sha256="a" * 64,
        )

    def test_exact_git_inventory_and_base_child_graph_nodes_reconcile(self):
        receipt = self._verify()
        self.assertTrue(receipt.source_scope_verified)
        self.assertEqual(receipt.source_snapshot_id, self.fixture.source["source_snapshot_id"])
        self.assertEqual(receipt.source_entry_count, 1)
        self.assertEqual(receipt.in_scope_source_count, 1)
        self.assertEqual(receipt.excluded_source_count, 0)
        self.assertEqual(receipt.out_of_scope_source_count, 0)
        self.assertEqual(receipt.source_units[0][0], "src/graph.py")
        self.assertEqual(receipt.scope_id, self.fixture.claim.scope_id)
        self.assertEqual(receipt.candidate_set_sha256, self.candidates.candidate_set_sha256)

    def test_scope_must_equal_the_verified_claim_scope(self):
        wrong_scope = _scope("scope:other", ("src",))
        with self.assertRaisesRegex(
            SourceScopeInventoryError, "claim_scope_does_not_match_canonical_scope",
        ):
            self._verify(scope=wrong_scope)

    def test_scope_without_source_units_cannot_be_verified(self):
        empty_scope = _scope(self.fixture.claim.scope_id, ("docs",))
        with self.assertRaisesRegex(
            SourceScopeInventoryError, "canonical_scope_contains_no_source_units",
        ):
            self._verify(scope=empty_scope)

    def test_in_scope_file_missing_from_base_graph_fails_closed(self):
        changed_base = {
            "nodes": [],
            "edges": [],
        }
        changed_installation = dataclasses.replace(
            self.installation, base_graph=changed_base,
        )
        with self.assertRaises(SourceScopeInventoryError):
            self._verify(installation=changed_installation)

    def test_candidate_set_from_another_scope_or_snapshot_is_rejected(self):
        changed_candidates = dataclasses.replace(
            self.candidates,
            candidate_set_sha256="f" * 64,
        )
        with self.assertRaisesRegex(
            SourceScopeInventoryError, "candidate_set_identity_invalid",
        ):
            self._verify(candidates=changed_candidates)

    def test_path_aliases_and_windows_device_names_are_rejected(self):
        from audit_engine.semantic_audit.ae32c.source_scope_inventory import (
            _validate_portable_path,
        )
        for path in ("src/trailing.", "src/trailing ", "src/CON.txt", "src/a:b.py"):
            with self.subTest(path=path):
                with self.assertRaises(SourceScopeInventoryError):
                    _validate_portable_path(path)


if __name__ == "__main__":
    unittest.main()
