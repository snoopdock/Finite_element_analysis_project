# M7.5.47 — Declarative graph-rule query contract

**Branch:** `stage1/section-uuids`  
**Status:** positive-pattern evaluator and 6-test conformance suite passed exact-source CI  
**Prerequisites:** M7.5.42u/v projection, M7.5.43 v2 snapshots, M7.5.44 AE-32B installation, M7.5.45 investigator provenance, M7.5.46 orchestration

## 1. Purpose

The canonical graph now contains operational AE-32B structure and, through the explicit M7.5.46 orchestration path, source-bound typed observations. The next graph-native audit capability is to evaluate declarative rule patterns against that graph and return the matched subgraph as evidence.

The existing `ae32c/rule_contracts.py` and `epistemic/rule_coverage.py` define rule identity, polarity, required evidence kinds and coverage obligations. They do **not** yet define executable graph queries. Do not overload the coverage registry with query syntax or assume that a coverage obligation is a graph predicate.

## 2. First evaluator scope: positive patterns only

The first graph-rule evaluator is a constrained, versioned graph-pattern DSL over the existing `SemanticGraph`. It is not a general SPARQL/Cypher implementation.

Supported v1 constructs:

- typed node patterns with exact attribute predicates;
- typed directed edge patterns between named node variables;
- conjunction of node and edge patterns;
- deterministic binding and match output;
- explicit rule metadata and required evidence/coverage kinds.

Unsupported in v1:

- negation and absence tests;
- recursion and variable-length paths;
- aggregates, counts, min/max, top-k and global ranking;
- optional patterns, disjunction and arbitrary expressions;
- executable user-supplied code.

An unsupported construct must return `UNSUPPORTED_QUERY_SEMANTICS`, never an empty match list that could be mistaken for a negative result.

## 3. Rule registry separation

Create a separate versioned graph-query rule registry. Each rule definition records:

- stable `rule_id` and `rule_version`;
- severity and concise intent;
- query-language and evaluator versions;
- typed node and edge patterns;
- claim polarity;
- required evidence kinds and coverage dimensions;
- positive dependency footprint (node types, relation types, attribute keys);
- explicit scope and source-snapshot binding;
- deterministic output semantics.

The graph-query registry must bind to the existing coverage registry digest and selected `RuleCoveragePlan`, but it must not redefine the latter's expected-obligation universe.

## 4. Evaluation semantics

- **Set semantics:** identical variable bindings are emitted once, even if multiple derivations produce them. Preserve distinct source occurrences as distinct bindings.
- **Deterministic ordering:** bindings, node IDs, edge IDs and match records are sorted by canonical identity, not insertion order.
- **Unbound attributes:** a missing attribute is `UNBOUND`; it is not implicitly false or equal to null.
- **Positive matches:** a match establishes only that the declared graph pattern exists in the represented graph.
- **No matches:** return `NO_MATCH_WITHIN_DECLARED_SCOPE`; do not call the rule satisfied and do not infer repository-wide absence.
- **Incomplete scope:** return an explicit incomplete/unknown status when the source/graph coverage required by the rule is not complete.
- **Absence claims:** remain disabled until a separate closed-world contract proves the relevant source universe, extraction completeness, relation coverage, query semantics and invalidation behavior.

The v1 evaluator must not emit a negative finding, mark an obligation satisfied, or create truth/acceptance relations. The implementation is `audit_engine/semantic_audit/ae32c/graph_rule_engine.py`; its initial conformance suite is `tests/semantic_graph/test_ae32c_graph_rule_engine.py`. Exact-source CI passed in [run 46357985776](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46357985776), on commit `93960a42b6788dd4347868508b8d3fe449f552d5`; see `AE-32C-M7.5.47-Validation-Record-46357985776.md`.

## 5. Evaluation result and provenance

Each evaluation result binds:

- source snapshot ID;
- parent and v2 graph snapshot IDs;
- graph content digest/fingerprint;
- graph schema version;
- graph-query registry digest;
- rule ID/version and query digest;
- evaluator version;
- coverage manifest ID/digest and required-scope status;
- sorted match bindings;
- matched subgraph node/edge identities and digest;
- source paths, content hashes and source occurrences;
- evaluation status and explicit limitations.

The matched subgraph is evidence of what the graph contains. It is not proof that the graph is complete, the policy is correct, or the real-world interpretation is true.

## 6. Dependency metadata and future incremental evaluation

The registry records positive node-type, relation-type and attribute-key dependencies from the start. V1 does not perform incremental re-evaluation.

Future support for negation, aggregates, recursion, reachability and top-k must add corresponding negative, aggregate, recursive and global dependency classes. If the evaluator cannot compute a sound blast radius, it must conservatively re-evaluate the broader rule or reject incremental execution. A bounded neighborhood is not a substitute for dependency semantics.

## 7. Required acceptance tests

- positive typed node/edge pattern returns the expected binding and matched subgraph;
- changing graph insertion order does not change result bytes;
- duplicate derivations produce one binding, while distinct source occurrences remain distinct;
- missing attributes are unbound and do not become false;
- graph snapshot, rule registry, coverage manifest or source snapshot mismatch is rejected;
- unsupported negation, recursion, aggregates, disjunction and variable-length paths are rejected explicitly;
- incomplete source/graph coverage never yields a negative or satisfied result;
- no-match output remains `NO_MATCH_WITHIN_DECLARED_SCOPE`, not “rule passed”;
- match evidence contains exact source path/hash/occurrence and is independently reproducible;
- inputs are not mutated;
- evaluator does not create findings, satisfy obligations, or emit acceptance/truth relations.

## 8. Pipeline and authority boundary

The intended fixed pipeline is:

`verified source → canonical graph → graph-rule evaluation → matched evidence subgraph → evidence/coverage assessment → graph-derived triage`.

Remediation is a later, separately authorized stage. This increment does not implement triage scores, repair operators, graph rewrites, source writes, persistence, publication, autonomous planning or solver selection.

## 9. Scientific and domain boundary

The evaluator concerns repository software/execution semantics and the correctness of represented graph patterns. It does not validate FEM equations, physical assumptions, discretization, numerical convergence, solver correctness or literature claims. Graph libraries remain alternative computation backends selected by relevance to the query; they are not performance competitors.
