# M7.5.49 — Finding-candidate assessment contract

**Branch:** `stage1/section-uuids`  
**Status:** explicit non-authoritative candidate assessment adapter passed exact-source CI; authoritative finding materialization remains unimplemented  
**Prerequisites:** M7.5.47 positive graph-rule evaluation; M7.5.48 non-authoritative candidate materialization

## 1. Purpose

M7.5.48 converts a verified positive graph-rule match into a deterministic candidate record. This does not establish that the candidate is an audit finding. The next transition requires an explicit, attributable assessment against the declared rule, evidence, scope and coverage contracts.

The assessment layer must distinguish:

`CANDIDATE → ASSESSED / DISPUTED / UNKNOWN / REJECTED / NEEDS_REVIEW`

It must not silently convert a graph match into a finding or semantic acceptance.

## 2. Assessment decisions

Use a finite decision vocabulary:

- `CONFIRMED_WITHIN_DECLARED_SCOPE`: the candidate is accepted as a structural audit finding under the named rule and scope. This is not a claim of scientific truth or unrestricted repository completeness.
- `DISPUTED`: relevant evidence conflicts or the rule interpretation is contested.
- `UNKNOWN`: required evidence or coverage is insufficient.
- `REJECTED`: an authorized assessor rejects the candidate with a recorded reason and supporting evidence.
- `NEEDS_REVIEW`: the candidate requires a named human/policy review before adjudication.

A missing assessment is not a rejection, a pass, or an implicit confirmation.

## 3. Confirmation requirements

A `CONFIRMED_WITHIN_DECLARED_SCOPE` assessment requires:

- exact candidate ID, rule ID/version, graph-rule evaluation digest and matched-subgraph digest;
- exact source snapshot and v2 graph snapshot binding;
- an explicit assessor identity and assessment-policy version;
- a declared scope and evidence threshold;
- all rule-required evidence kinds bound to source references;
- complete required coverage for the rule's declared dimensions;
- no unresolved evidence gap that blocks the claim;
- a rationale and evidence references supporting the assessment.

A candidate with incomplete source coverage may remain a useful positive observation, but it cannot be confirmed under this decision vocabulary unless the rule's explicit scope contract proves the exclusion is irrelevant. Such a proof must be a separate, inspectable input—not inferred from the candidate itself.

## 4. Decision provenance

Each assessment record binds:

- candidate ID and candidate-set digest;
- rule ID/version and rule-registry digest;
- graph-rule evaluation digest;
- source snapshot ID and v2 graph snapshot ID;
- coverage manifest ID and registry digest;
- assessor ID, authority/policy ID and policy version;
- decision, rationale, evidence references and explicit limitations.

Assessment identity is deterministic over these fields. Wall-clock time may be recorded as external audit metadata, but must not be used as the deterministic assessment identity.

## 5. Authority and LLM boundary

Only an explicitly authorized human or deterministic policy evaluator may supply the assessment decision. An LLM may annotate a held candidate, summarize evidence or identify gaps under the declared invocation policy; it must not independently confirm a finding, alter the decision vocabulary, or override hard evidence/coverage requirements.

This assessment layer does not mutate the existing finding ledger. Authoritative finding materialization requires a separate contract and validation gate. The adapter is `audit_engine/semantic_audit/ae32c/graph_rule_candidate_assessment.py`; its conformance suite is `tests/semantic_graph/test_ae32c_graph_rule_candidate_assessment.py`. All six tests passed in [run 46358510850](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46358510850), on commit `ffac623d08c8bbbe7df78d0a489a68e32d86dd02`; see `AE-32C-M7.5.49-Validation-Record-46358510850.md`.

## 6. Required tests

- candidate from another source/v2 snapshot is rejected;
- candidate/evaluation/match digest tampering is rejected;
- missing assessor, authority or policy version is rejected;
- confirmation with incomplete required coverage is rejected;
- confirmation with unresolved blocking evidence gaps is rejected;
- rejected/disputed/unknown/needs-review decisions require explicit rationale and appropriate evidence;
- deterministic assessment identity is stable under mapping order changes;
- LLM annotation cannot set the assessment decision;
- no assessment mutates graph, source, coverage, v1/v2 manifests or finding ledgers;
- absence of an assessment remains `UNASSESSED`, not rejected or confirmed.

## 7. Relationship to remediation decisions

Only an assessed finding may enter the later decision-frame pipeline described in M7.5.48. Remediation alternatives, criteria, weights, utility estimates, ranking and patch application remain separate. Evidence strength/provenance must not be collapsed into preference scores.

No action catalogue execution, scoring, repair, source writes, persistence, publication or autonomous remediation is enabled here.
