from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import sys

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPOSITORY_ROOT))

from audit_engine.decision_ledger.github_store import GitHubGitStore
from audit_engine.decision_ledger.ledger import LedgerPolicy, verify_snapshot


EXPECTED_REPOSITORY = "snoopdock/Finite_element_analysis_project"
EXPECTED_BRANCH = "stage1/section-uuids"


def main() -> int:
    repository = os.environ.get("GITHUB_REPOSITORY", "")
    branch = os.environ.get("AE_LEDGER_BRANCH", "")
    source_sha = os.environ.get("GITHUB_SHA", "")
    token = os.environ.get("GITHUB_TOKEN", "")

    if repository != EXPECTED_REPOSITORY:
        raise SystemExit("unexpected_repository")
    if branch != EXPECTED_BRANCH:
        raise SystemExit("unexpected_ledger_branch")
    if not re.fullmatch(r"[0-9a-f]{40}", source_sha):
        raise SystemExit("workflow_source_sha_invalid")
    if not token:
        raise SystemExit("read_only_github_token_missing")

    store = GitHubGitStore(
        repository=repository,
        branch=branch,
        token=token,
        timeout=20,
    )
    snapshot = store.read_snapshot()

    # This integration stage is intentionally restricted to the currently
    # documented empty ledger. It must not silently accept new records before
    # external trust roots/checkpoints and a separate acceptance plan exist.
    event_paths = sorted(path for path in snapshot.records if path != "README.md")
    if event_paths:
        raise SystemExit("unexpected_authoritative_ledger_records_present")

    readme = snapshot.records.get("README.md")
    if not isinstance(readme, bytes) or b"No records are currently provisioned." not in readme:
        raise SystemExit("ledger_empty_state_documentation_missing")

    policy = LedgerPolicy(trusted_signers={})
    verified = verify_snapshot(snapshot, policy)
    if verified.ordered_events or verified.tip_digest is not None:
        raise SystemExit("empty_ledger_reconstruction_not_empty")

    if snapshot.commit_sha == source_sha:
        ancestry = True
    else:
        ancestry = store.is_descendant(source_sha, snapshot.commit_sha)
    if not ancestry:
        raise SystemExit("observed_ledger_ref_not_descendant_of_workflow_source")

    receipt = {
        "schema": "ae-a4-github-ledger-readonly-integration/v1",
        "result": "READ_ONLY_GITHUB_ADAPTER_INTEGRATION_VERIFIED",
        "repository": repository,
        "branch": branch,
        "workflow_source_sha": source_sha,
        "observed_ref_commit_sha": snapshot.commit_sha,
        "observed_tree_sha": snapshot.tree_sha,
        "source_is_ancestor_of_observed_ref": ancestry,
        "ledger_event_count": 0,
        "ledger_readme_sha256": hashlib.sha256(readme).hexdigest(),
        "ledger_disposition": "EMPTY_UNPROVISIONED_UNCHECKPOINTED",
        "signature_verification": "NOT_APPLICABLE_NO_EVENTS",
        "approval_state": "NOT_PROVISIONED",
        "write_attempted": False,
        "write_authority_requested": False,
        "execution_authorized": False,
        "repository_mutation_authorized": False,
    }
    output = Path("a4-github-ledger-readonly-receipt.json")
    output.write_text(
        json.dumps(receipt, sort_keys=True, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(receipt, sort_keys=True, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
