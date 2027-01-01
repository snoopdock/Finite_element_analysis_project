# S1.112 · Traversal, observation, failure and recovery

[Candidate](https://github.com/snoopdock/Finite_element_analysis_project/commit/7f782694c2fc80c01d08caf58e0c7ca7e6deb3b3) · [Probe](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/53160779418) · [Validation](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/53161508982) · [Archives](runs.md)

This batch expands the proposed 78 positions to every outstanding position in three related modules. It classifies 6,137 unique historical gaps in 225 IDs, including 51 historical E IDs. The three modules have no unclassified positions left. A classification describes evidence correspondence. It does not resolve the underlying wrapper failure.

| Area | Sites | Direct | Shared successor | No live visit | Historical E | Total |
|---|---:|---:|---:|---:|---:|---:|
| Reference qualification | 20 | 2,930 | 1,624 | 48 | 1,029 | 5,631 |
| Occurrence observation | 1 | 119 | 0 | 79 | 59 | 257 |
| Faults, exclusion and recovery | 42 | 166 | 0 | 0 | 83 | 249 |
| Total | 63 | 3,215 | 1,624 | 127 | 1,171 | 6,137 |

## Evidence and limits

The [ledger](occurrences112.csv) joins original offsets to historical positions, operand digests and successor positions. The [ID table](ids112.csv) retains all 336 IDs. Replay covered 6,391 historical passes, including 254 previously linked visits excluded from the new count. The [review](review112.py) checks prior ledgers for overlap, ordered visits, registered dispatch counts, test phases and restoration. In 34 unified producer cases two passes reduce to one. In eight mutation cases a repeated prefix reduces to one copy. The review requires matching operand digests and control outcomes before mapping either copy. Sites 61, 62 and 71 account for the 127 missing live visits.

The [probe](probe112.py) checks assertion source before evaluating selected operands and captures recovery returns without repeating the service call. The [38 diagnostic differences](diagnostics112.json) are all at site 61, where the length explanation includes decimal object identities. Their raw diagnostic hashes remain distinct. For the four live visits the candidate compares explanations to original S1.87 text after replacing only decimal keys of at least ten digits before a colon and space. The historical differences are recorded, with no claim that their raw text matched.

Original gap assertions rejected 12,226 changes and accepted 6,355 numeric aliases. The [candidate replay](candidate112.py) checks the pinned representation of selected operands at each live ID, position and site. This includes collection keys for selected publication checks and an identity predicate for site 155. It does not establish complete object equivalence or generalize to arbitrary inputs. All 274 routes passed. Across 4,149 live visits the test guard rejected all 12,647 changes, including 4,312 aliases accepted by the original predicates. These live and historical populations differ. The [verifier](verify_candidate.py) also rejected 14 evidence perturbations in [challenge112.py](challenge112.py).

The validation job passed with 3,837 targeted tests and 60 independent engine tests. The archive workflow checks these counts, the candidate SHA and the summary digest against the validation artifact.

## Milestones and next batches

The [remaining inventory](remaining112.csv) is computed by subtracting each reviewed ID and position exactly once. Coverage rose from 20,283 to 26,420 of 36,642 gaps (72.1%). C09 remains BLOCKED, authority HOLD. All 336 historical wrapper failures remain open with zero acceptance credit. OI-10, OI-11 and OI-12 remain open. Production behavior and validation timeouts are unchanged.

| Proposed batch | Modules | Sites | Positions |
|---|---|---:|---:|
| S1.113 | Production traversal and unified producer | 41 | 5,350 |
| S1.114 | Comparative feasibility, correction candidates and finite qualification | 89 | 4,416 |
| S1.115 | Selector extraction, traversal boundary and shared admission | 44 | 456 |

These are planning targets. Combine checks that share an evidence method and separate exceptions when the source, control or successor cannot be verified. Reconcile the complete ledger and reassess wrapper failures before any closure decision.

## Reproduction

Use Python 3.11 from this directory. Run baseline112.py with the original S1.87 ZIP, then review112.py with the probe ZIP, remaining112.py without arguments, and verify_candidate.py and challenge112.py with probe and replay ZIPs in that order. Use the artifact IDs in [runs.md](runs.md). The original probe artifact name carries the prefix s1121. Its run ID and digest identify it unambiguously.
