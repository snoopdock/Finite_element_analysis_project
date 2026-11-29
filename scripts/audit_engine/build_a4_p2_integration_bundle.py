"""Build a test-only evidence envelope from a completed producer workflow run.

This is an integration smoke, not a trust-root bootstrap. The workflow digest
is measured from the exact fetched source bytes for consistency testing only;
it is NOT independently provisioned and must never authorize a writer.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import sys
import time
import zipfile
from io import BytesIO

# Direct script execution sets sys.path[0] to this subdirectory, not the repo root.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from audit_engine.decision_ledger.evidence import (
    EVIDENCE_BUNDLE_SCHEMA_VERSION,
    canonical_evidence_json,
    inspect_evidence_bundle,
)
from audit_engine.decision_ledger.github_provenance import (
    GitHubReadOnlyEvidenceSource,
    TrustedWorkflow,
    verify_github_provenance,
)
from audit_engine.decision_ledger.github_artifact_attestation import (
    ExpectedGitHubAttestation,
    verify_github_artifact_attestation,
)


def _write_json(path: str, value: object) -> None:
    Path(path).write_text(
        json.dumps(value, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
    )


def main() -> int:
    repository = os.environ["GITHUB_REPOSITORY"]
    expected_branch = os.environ.get("EXPECTED_SOURCE_BRANCH", "stage1/section-uuids")
    source = GitHubReadOnlyEvidenceSource(
        repository=repository,
        timeout=25,
        max_pages=10,
        max_archive_bytes=25_000_000,
        token=os.environ.get("GITHUB_TOKEN"),
    )

    requested_run_id = os.environ.get("SOURCE_RUN_ID", "").strip()
    if requested_run_id:
        source_run_id = int(requested_run_id)
    else:
        producer_workflow_id = int(os.environ["SOURCE_WORKFLOW_ID"])
        # Push-triggered producer and builder workflows start concurrently.
        # Wait for the producer run for this exact source revision; never
        # silently fall back to an older successful run.
        expected_revision = os.environ["GITHUB_SHA"]
        deadline = time.monotonic() + 240
        eligible = []
        while time.monotonic() < deadline:
            candidates = source.list_successful_workflow_runs(
                workflow_id=producer_workflow_id,
                branch=expected_branch,
                per_page=50,
            )
            eligible = [
                item for item in candidates
                if item.get("workflow_id") == producer_workflow_id
                and item.get("status") == "completed"
                and item.get("conclusion") == "success"
                and item.get("head_branch") == expected_branch
                and item.get("head_sha") == expected_revision
                and item.get("event") in {"push", "workflow_dispatch"}
            ]
            if eligible:
                break
            time.sleep(5)
        if len(eligible) != 1:
            raise RuntimeError(
                "exact_revision_producer_run_not_found_or_ambiguous:"
                + expected_revision
            )
        source_run_id = eligible[0]["id"]

    run = source.get_run(source_run_id)
    if run.get("status") != "completed" or run.get("conclusion") != "success":
        raise RuntimeError("source_run_not_completed_successfully")
    if run.get("head_branch") != expected_branch:
        raise RuntimeError("source_run_branch_not_allowed")
    if run.get("event") not in {"push", "workflow_dispatch"}:
        raise RuntimeError("source_run_event_not_allowed")

    artifacts = source.list_all_artifacts(source_run_id)
    matching = [item for item in artifacts if item.get("name") == "ae-p2-source-evidence"]
    if len(matching) != 1 or len(artifacts) != 1:
        raise RuntimeError("source_run_artifact_set_not_exact")
    artifact_meta = matching[0]
    if artifact_meta.get("expired") is not False:
        raise RuntimeError("source_artifact_expired")
    artifact_id = artifact_meta.get("id")
    archive = source.download_artifact_archive(artifact_id)

    archive_digest = artifact_meta.get("digest")
    actual_archive_digest = "sha256:" + hashlib.sha256(archive).hexdigest()
    if archive_digest != actual_archive_digest:
        raise RuntimeError("source_artifact_archive_digest_mismatch")
    if artifact_meta.get("size_in_bytes") != len(archive):
        raise RuntimeError("source_artifact_archive_size_mismatch")

    with zipfile.ZipFile(BytesIO(archive)) as zipped:
        entries = [item for item in zipped.infolist() if not item.is_dir()]
        if len(entries) != 1 or entries[0].filename != "audit-report.json":
            raise RuntimeError("source_artifact_archive_contents_invalid")
        payload = zipped.read(entries[0])

    revision = run.get("head_sha")
    workflow_path = run.get("path")
    workflow_bytes = source.get_workflow_bytes(
        revision=revision,
        path=workflow_path,
    )
    workflow_digest = hashlib.sha256(workflow_bytes).hexdigest()

    now = datetime.now(timezone.utc).replace(microsecond=0)
    created_at = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    expiry = int((now + timedelta(days=1)).timestamp())
    policy_bytes = b"AE-P2-INTEGRATION-SMOKE-ONLY-NOT-A-TRUST-POLICY-V1"
    approval_bytes = b"NO-REAL-APPROVAL-TEST-ONLY-NOT-A-SIGNATURE"
    operation_id = "p2-smoke-" + str(source_run_id)
    bundle = {
        "schema_version": EVIDENCE_BUNDLE_SCHEMA_VERSION,
        "repository": {"full_name": repository},
        "source_revision": revision,
        "workflow": {
            "workflow_id": run["workflow_id"],
            "path": workflow_path,
            "run_id": run["id"],
            "run_attempt": run["run_attempt"],
            "event": run["event"],
            "status": run["status"],
            "conclusion": run["conclusion"],
        },
        "validator": {
            "implementation_revision": os.environ["GITHUB_SHA"],
            "schema_version": EVIDENCE_BUNDLE_SCHEMA_VERSION,
        },
        "policy": {
            "policy_id": "test-only-a4-p2",
            "version": "integration-smoke-1",
            "sha256": hashlib.sha256(policy_bytes).hexdigest(),
        },
        "approval": {
            "approval_id": "test-only-approval-" + str(source_run_id),
            "nonce": "test-only-nonce-" + str(source_run_id),
            "record_sha256": hashlib.sha256(approval_bytes).hexdigest(),
            "expires_at": expiry,
            "signer_key_ids": ["test-only-no-signer"],
        },
        "ledger": {
            "expected_commit_sha": revision,
            "expected_tip_digest": None,
        },
        "artifacts": [{
            "artifact_id": artifact_id,
            "name": "ae-p2-source-evidence",
            "sha256": hashlib.sha256(payload).hexdigest(),
            "size": len(payload),
            "kind": "audit_report",
            "media_type": "application/json",
        }],
        "created_at": created_at,
        "expires_at": expiry,
        "operation_id": operation_id,
    }
    raw_bundle = canonical_evidence_json(bundle)
    inspection = inspect_evidence_bundle(
        raw_bundle,
        {"ae-p2-source-evidence": payload},
    )

    # This allowlist is deliberately ephemeral and self-measured. It tests
    # metadata/archive consistency, not independent trust establishment.
    trusted = {
        run["workflow_id"]: TrustedWorkflow(
            workflow_id=run["workflow_id"],
            path=workflow_path,
            sha256=workflow_digest,
            branch=expected_branch,
        )
    }
    provenance = verify_github_provenance(
        bundle,
        repository_id=run["repository"]["id"],
        repository_full_name=repository,
        trusted_workflows=trusted,
        run=run,
        artifacts=artifacts,
        workflow_file_bytes=workflow_bytes,
        archive_bytes={artifact_id: archive},
    )

    output_dir = Path("a4-p2-output")
    output_dir.mkdir(exist_ok=True)
    subject_path = output_dir / "attested-subject.json"
    subject_path.write_bytes(payload)
    attestation = verify_github_artifact_attestation(
        subject_path,
        ExpectedGitHubAttestation(
            repository=repository,
            signer_workflow=repository + "/" + workflow_path,
            source_digest=revision,
            source_ref="refs/heads/" + run["head_branch"],
            subject_sha256=hashlib.sha256(payload).hexdigest(),
        ),
    )
    (output_dir / "evidence-bundle.json").write_bytes(raw_bundle)
    report = {
        "classification": "P1_P2_P4C_LIVE_INTEGRATION_SMOKE_NOT_AUTHENTICATION",
        "source_run_id": source_run_id,
        "source_revision": revision,
        "source_workflow_id": run["workflow_id"],
        "source_workflow_path": workflow_path,
        "source_artifact_id": artifact_id,
        "source_artifact_name": artifact_meta["name"],
        "source_archive_size": len(archive),
        "source_archive_sha256": hashlib.sha256(archive).hexdigest(),
        "payload_name": "audit-report.json",
        "github_artifact_name": "ae-p2-source-evidence",
        "payload_size": len(payload),
        "payload_sha256": hashlib.sha256(payload).hexdigest(),
        "structural_disposition": inspection.disposition,
        "github_provenance_disposition": provenance.disposition,
        "artifact_attestation_disposition": attestation.disposition,
        "attested_subject_sha256": attestation.subject_sha256,
        "attested_signer_workflow": attestation.signer_workflow,
        "attested_source_ref": attestation.source_ref,
        "verified_attestation_count": attestation.verified_attestation_count,
        "workflow_digest_trust_basis": (
            "self-measured from fetched bytes for smoke testing only; "
            "not externally provisioned"
        ),
        "approval_authorization": "UNAVAILABLE_TEST_PLACEHOLDERS",
        "ledger_authority": "UNAVAILABLE_NOT_CHECKED",
        "runner_identity": "UNAVAILABLE_NOT_ATTESTED",
        "write_ready": False,
    }
    _write_json("a4-p2-output/integration-report.json", report)
    print(json.dumps(report, sort_keys=True))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print("A4_P2_INTEGRATION_FAILURE:", type(exc).__name__, str(exc), file=sys.stderr)
        raise
