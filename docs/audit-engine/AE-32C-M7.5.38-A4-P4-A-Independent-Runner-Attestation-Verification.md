# AE-32C M7.5.38-A4-P4-A — Independent runner-attestation verification contract

**Branch:** `stage1/section-uuids`  
**Status:** retained legacy external-attestor contract; dormant for the GitHub-only execution path  
**Disposition:** `RUNNER_ATTESTATION_VERIFIED_NOT_EXECUTION_AUTHORIZED`  
**Authority:** none. This milestone does not enable a privileged writer, repair execution, repository mutation, merge, deployment, or production approval.

## 1. Why this is a separate trust boundary

P3-C verifies the authoritative ledger's Git identity, checkpoint ancestry, signed event chain, and current event prefix. It does not prove that the machine executing an audit workflow is the machine or image that the system intended to run.

A GitHub-hosted runner label (for example, `ubuntu-24.04`), workflow YAML, environment variables, a reported image version, or a runner-generated JSON file is not independent runner attestation. A compromised job can falsify all of those values.

P4-A therefore defines a separate trust path:

1. An independent attestor, outside the audited job's control, obtains platform-issued machine evidence.
2. That attestor validates the platform evidence, including the runner identity, boot state, and measured image digest, using a platform-specific verifier.
3. The attestor signs a DSSE/in-toto statement with a dedicated Ed25519 key.
4. The audit verifier loads a separately provisioned attestor trust document whose SHA-256 digest is pinned outside the repository and evidence bundle.
5. The audit verifier checks the signature, attestor validity/revocation, exact workflow/run/job/source/artifact bindings, challenge nonce, runner provider, ephemeral-runner requirement, image digest allowlist, and the attestor's explicit measurement-verification claims.

The intended signer is one independent attestor service identity. It is not a human auditor, committee, or quorum of people. The deterministic audit program remains the auditor. LLMs and solvers remain bounded analytical components and do not participate in runner trust.

## 2. Implemented verifier

New module: `audit_engine/decision_ledger/runner_attestation.py`

Public interfaces:
- `load_runner_attestor_trust(raw, expected_sha256, now_epoch)`
- `verify_runner_attestation(envelope_bytes, trust, expected, now_epoch)`
- `RunnerAttestorTrust`
- `ExpectedRunnerExecution`
- `RunnerAttestationResult`
- `RunnerAttestationError`

The trust loader requires canonical UTF-8 JSON and an externally supplied SHA-256 pin. Its v1 schema pins:
- repository numeric ID and canonical full name;
- workflow ID, path, workflow-file SHA-256, and exact ref;
- one runner provider;
- an explicit allowlist of immutable runner image SHA-256 digests;
- whether ephemeral execution, Secure Boot, TPM quote verification, and image-measurement verification are mandatory;
- a maximum attestation age; and
- Ed25519 attestor keys with validity and revocation times.

The envelope is a canonical DSSE envelope with the in-toto statement payload type. Exactly one designated attestor signature is accepted. This is deliberate: the system has one independently trusted attestor service, not a multi-human approval committee. The Ed25519 signature covers DSSE pre-authentication encoding (PAE), not an ad hoc JSON serialization.

The statement must contain exactly one subject, whose name and SHA-256 digest match the independently expected evidence artifact. Its predicate binds:
- repository ID/name;
- workflow ID/path, workflow-file digest, ref, and workflow revision;
- run ID and attempt;
- job ID and source revision;
- per-execution challenge nonce;
- runner provider and unique runner identity;
- ephemeral status and immutable image digest;
- digest of the platform evidence;
- verifier identity/version and `VERIFIED` disposition; and
- explicit Secure Boot, TPM quote, image measurement, and nonce-binding results.

Unknown fields, missing fields, duplicate JSON keys, noncanonical JSON, multiple signatures, untrusted/revoked/expired keys, wrong context, unapproved image digests, stale statements, and failed required measurements are rejected.

## 3. Critical limitation: this verifies an attestor's signed claim, not a hardware quote

The Python verifier does **not** parse or cryptographically validate a TPM quote, cloud-vendor attestation document, measured-boot event log, or confidential-computing report. It validates the independent attestor's signature and the exact claim that the attestor made.

Therefore, the attestor must be a separately operated trust service that:
- receives evidence through a channel not controlled by the audited job;
- validates the platform certificate chain and revocation status;
- verifies nonce freshness and binds the nonce to the expected job;
- verifies the measured boot chain and image measurement against an independently provisioned allowlist;
- obtains runner identity from the platform evidence, not a runner-supplied environment variable;
- signs only after all required checks pass; and
- protects its signing key in an HSM or equivalent managed key boundary.

A future provider adapter must be selected only after the actual execution substrate is chosen (for example, a TPM-backed ephemeral VM or a confidential-computing platform). The current GitHub-hosted `ubuntu-24.04` workflow does not itself supply this proof. No provider-specific claim is made in this milestone.

The signed evidence digest is recorded so the evidence object can be retained and independently audited. P4-A does not fetch or verify that evidence object. A separate evidence-retention and platform-verification integration is still required.

## 4. Challenge and replay boundary

The expected challenge nonce is supplied by the verifier's caller and must be a fresh, unpredictable value issued for the exact repository/workflow/run-attempt/job/subject context. The attestor must bind the same nonce into its signed statement.

P4-A compares the signed nonce with the expected nonce. It does not issue challenges or maintain a durable consumed-nonce registry. The coordinator must enforce one-time challenge issuance/consumption using a durable compare-and-swap record before treating the result as fresh. Replaying an identical envelope against an identical still-accepted challenge is not prevented by this pure verification function alone.

## 5. Result semantics

Successful verification returns:

`RUNNER_ATTESTATION_VERIFIED_NOT_EXECUTION_AUTHORIZED`

This result means only that the attestor's signed statement matches the externally pinned runner policy and the exact expected execution/artifact context. It does not authorize a repair, repository write, approval consumption, commit, merge, deployment, or workflow privilege escalation.

A runner attestation is one evidence input to a later readiness decision. It is not a substitute for the P3-C authoritative-ledger result, the approval verifier, policy checks, independent evidence validation, or recovery controls.

## 6. Tests and workflow

New suite: `tests/semantic_graph/test_m7_5_38_a4_runner_attestation.py` (27 tests; passed in run `46270153952`).

Coverage includes:
- valid designated attestor signature and exact execution binding;
- invalid signature and untrusted key ID;
- repository/workflow/run/attempt/job/source/nonce substitution;
- artifact subject and digest substitution;
- provider and image digest not allowlisted;
- non-ephemeral runner;
- failed Secure Boot, TPM quote, image measurement, or nonce-binding claims;
- unverified measurement verdict;
- stale/over-age statement;
- revoked attestor key;
- tampered external trust digest;
- multiple signatures and noncanonical envelope; and
- expired external runner trust.

The existing A4 conformance workflow now compiles the package and runs this suite. Run `46270153952` passed all six A4 suites (105 tests total), including 27 runner-attestation tests. It remains `contents: read` with checkout credentials disabled. No runner trust secret, signing key, writer token, or mutation step was added.

## 7. Current status in the GitHub-only architecture

The repository has no separately operated cloud attestor, self-hosted runner, TPM-backed host, or external signing service. P4-A is therefore retained as a dormant optional adapter contract; it is not part of the active GitHub-hosted path. Do not configure it with runner labels, job environment variables, or values inferred from GitHub metadata.

P4-C implements the available GitHub-native alternative: GitHub artifact attestations verified with the GitHub CLI. This proves signed artifact provenance and workflow identity, not TPM, Secure Boot, measured boot, hardware identity, or runner-image integrity. P4-A must not be represented as completed hardware attestation, and its result disposition is not interchangeable with P4-C's GitHub provenance disposition.

The active path remains read-only and no privileged writer is permitted.
