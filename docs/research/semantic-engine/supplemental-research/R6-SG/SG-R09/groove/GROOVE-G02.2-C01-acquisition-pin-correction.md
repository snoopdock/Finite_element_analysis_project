# G02.2-C01 — Acquisition rejection: malformed expected grammar fingerprint

2026-12-14 | Separate GROOVE research, main only. MDP-HOLD-001 unchanged. Failed run [49189273188](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/49189273188/job/151320335153), job 151320335153, attempt 1, dispatched head 1351bf3cbcddec9be5162b67f7f7c9d94a40db6b. Actual admit.py blob 4e187469d5902523a673adc92cf0c497a2b1b4da (matches original published implementation). Job failed in ACQUISITION before runtime requalification, extraction, compilation or native grammar execution.

## Evidence and cause

Java Temurin 8.0.514+1 setup passed. SourceForge downloaded exact historical 32988998-byte binary, expected SHA verified. Grammar curl exit 0, bytes 8139, observed SHA-256 a2a1f146c3d689001d96f02acd9fa468658520a2a6ca57e754bd331b3ec5ce71. Controller recorded accepted=false, error "No pinned grammar archive", status FAILED_ACQUISITION, exit 1. Artifact ID 16707308010, 1251 bytes, SHA-256 07b73f963922279ed59ffc47d7ded864efe594d6ac219d2ba37960dd3195a569 (GitHub-reported metadata corroborated by upload log, not independently downloaded/rehashed). Full job logs inspected.

Configured GRAMMAR_SHA was a2a1f146c3d689001d96f02acd9fa468520a2a6ca57e754bd331b3ec5ce71 (61 characters), missing the three characters 658 after the initial 32 characters. The correct 64-character hash is independently anchored in the pre-G02.2 G01 report, reference-model results JSON, frozen suspension checkpoint and G02.2 specification; all agree with observed digest. No input change or trust-on-first-use re-pinning. Strict dictionary comparison correctly rejected a malformed expected value; defect is in our transcription, not GROOVE or a changed upstream archive. No native admission verdict or JUnit conclusion follows.

## Correction

- Restore exact existing G01 pin; preserve exact byte-length and hash checks. No change to binary, grammar, reference results, Java investigation, mathematical expectations or budgets.
- Validate expected fingerprint schema (positive integer byte count and canonical lowercase 64-hex digest) before network access. Cross-check grammar pin against existing G01 reference JSON. Record expected_inputs and expected/observed in each candidate receipt; reject malformed pin at PIN_VALIDATION rather than report remote acquisition failure.
- Add eight offline Python regression tests: historical anchor, exact known digest, original malformed pin, well-formed wrong pin, wrong size, wrong same-size digest, actual file mutation, binary pin. Run as a separate mandatory workflow step with preserved log; tests do not require downloads. These test admission logic, not the native graph engine.
- No changes to stage1, no dependency installation, no fallback binary upload. SourceForge again succeeded. Native test still requires a new manual dispatch from corrected main (rerun of old attempt uses old commit). G02.2 remains pending. Do not proceed to G02.3 until native evidence reviewed. No official mathematical OI disposition; local correction ID G02.2-C01.

## Validation scope

Source-level review and repository readback; hosted corrected tests and actual native results not yet available. Regression fixture values are the historical observed digest and a standard SHA-256 abc test vector; they are not synthetic native graph results. Original diagnostic artifact remains at its run, retention applies.
