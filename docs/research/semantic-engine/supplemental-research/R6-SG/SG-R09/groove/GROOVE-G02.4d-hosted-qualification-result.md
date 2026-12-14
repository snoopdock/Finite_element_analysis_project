# G02.4d — Hosted native LTL qualification, expansion accounting and CLI findings

2026-12-14 | Separate historical GROOVE investigation on main; MDP-HOLD-001 remains suspended. Status PASS_SCOPED_HISTORICAL_LTL_CAMPAIGN. G02.4d-C01 live revalidation achieved; G02.4e pending. Original failed run and C01 protocol retained without retrospective changes.

## Execution and evidence identity

[Run 49294865192 / job 151671468446](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/49294865192/job/151671468446), attempt 1, all eight steps successful, dispatch main c0b41f408a3e7a9a5eb60060ed74b0f12237b3f4. Relative to correction a8ebc9ffa136be3c89aed546cff608f0dde375c1 only generated graphify files changed. Exact historical distribution 5.7.0 SHA256 c8f879793d0936543963bb849ffc82109cfc6c796c115a42f79db4c50a50bd93, original grammar SHA256 a2a1f146c3d689001d96f02acd9fa468658520a2a6ca57e754bd331b3ec5ce71, Temurin 1.8.0_514-b01. Original grammar before/after inventories byte-identical; known missing historical JUnit manifest entry unchanged. No native binary or grammar modification.

At dispatch the following exact blob identities were reverified: HistoricalLtl.java d28df7f7a6ff1bb7766edf02fcc9b4d28f22d004; verify_g024d.py d9ee8b8426476d7c274c98e28f7df1a5b418918f; g024d_expansion_audit.py e7511ab1365a46293546832c9de3333bc4372fb7; verify_g024c.py ad6666747c092e9293024f65a32d323b7ff7d157; run_g024d.py 9db3329b9ac19dccc94b989d517637d3fd0fb2c0. Frozen contract 7f8df272b92968d193741980376c969277aab207, certificate a33635615f95fd853f50b7ea0e41409914c9783f, relation 502296b81330c12f25c8f73930865018dbff3468, reference summary 7204faf46624af6c0723572d2bfab79eb4ed43c8. All five frozen T verdicts independently read back and equal actual native verdicts; diagnostic index 6 remains separate from reference-only LTL-06.

[Artifact 16756260289](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/49294865192/artifacts/16756260289) downloaded, 257308 bytes, SHA256 f3036229f5efe0be79ff8fcf1921271b5f4fd3f08669bc549d6c426dfbf746dd, 30 unique files, CRC pass. Initial local inventory assertion incorrectly expected 29, corrected to actual 30 without altering evidence. Actual original receipt SHA256 8c10303dc4c927516c76ac4843d696898f7c580386b9a8148ce94ceea7dcb06e, exact receipt blob 7b072829e1ca75e527774ec8b96a41026e8fdd79. All six result JSONs equal corresponding receipt entries. Each raw native log digest and each CLI diagnostic digest verified. Local rerun using exact dispatched graph, product, expansion and lasso functions agrees field-for-field on product stats, verdicts and reconstructed lassos. Full frozen-file checks executed on host; local review calls verifier components rather than full verify() because frozen files were not present in local working directory; separate GitHub readback confirmed pins and T verdicts. Native JVM not rerun locally. Reproduce local review with ordinary Python (not -O): python g024d-c01-success-review.py /path/to/groove-g024d-c01-success.zip review.json. Raw archive not duplicated in repository; owner should retain it before 14-day artifact expiry. Exact hosted receipt, CLI logs, executed local review source and result preserved.

## Product and expansion results

Each formula uses a fresh native GTS, complete BFS admission, exact 240-state relation with 806 BINARY and 358 FLAG transitions, original algebra/dangling/isomorphism semantics. Native product uses BINARY progression and null completion at transformer deadlock, with FLAG observations contributing to propositions but never progression. 4560 actual guard receipts independently match literal evaluation on exact semantic atoms. 949 actual STEP records and 3490 APPEND records verified; native stored occurrences accounted for exactly.

| Formula index | Verdict | Native states / complete | Native distinct edges / complete | Native stored occurrences | Steps | Open | Repeated nonempty expansions |
|---|---|---|---|---:|---:|---:|---:|
| 1 | true | 240 / 240 | 807 / 807 | 927 | 270 | 0 | 30 |
| 2 | false | 29 / 144 | 29 / 480 | 29 | 8 | 29 | 0 |
| 3 | false | 22 / 384 | 22 / 1767 | 22 | 4 | 22 | 0 |
| 4 | true | 359 / 359 | 1457 / 1457 | 1533 | 378 | 0 | 19 |
| 5 | true | 244 / 244 | 811 / 811 | 907 | 268 | 0 | 24 |
| 6 | false | 65 / 359 | 72 / 1457 | 72 | 21 | 61 | 0 |

All positives show complete exact semantic product support and closed frontier, no reachable accepting cycle, no native result. All negatives contain reachable accepting cycles and independently checked violating traces, no unexplained edge. Native observed product multiplicities are preserved separately from semantic support. 73 repeated nonempty open expansions, at 73 distinct run-qualified product sources, each repeated once; 292 excess occurrences (120, 76, 96 in positives). Every repeated nonterminal block matches its complete enabled product multiset; no unaccounted extras. Previous 300 excess occurrences across 75 sources remain original failed-run facts, not forced target cardinalities. Mechanism of repeated open-state expansion is now observed, rather than only source-supported. G02.4d-L02 confirmed native storage behavior in tested profile; no demonstrated wrong verdict, no proven causal role of ProductTransition.equals (G02.4d-L01 remains source-only), no generalized performance claim. C01 validates append accounting and semantic closure, not every DFS stack/colour invariant. Existing caps and timeouts unchanged.

## Counterexample representation and temporal semantics

| Negative formula | Native result states / transitions | Reconstructed prefix / cycle |
|---|---|---|
| F hasLeader | 8 / 7 | 6 / 2 |
| GF hasLeader | 4 / 3 | 2 / 2 |
| G !hasLeader (diagnostic) | 21 / 20 | 20 / 1 |

All reconstructed lassos are reachable from initial product state, continuous, nonempty closed cycle, contain accepting Büchi location and violate stated formula. Native RT records checked for membership in actual system GTS. Diagnostic cycle is explicit native null completion at semantic (1,4,4,4,4), absent in raw result transition list, present in product graph. G02.4a-L04 confirmed scoped raw witness insufficiency: result list is not a self-contained acceptance certificate; reconstruction is from actual native product, not claimed engine-emitted lasso. G02.4a-L01 confirmed distinction for tested profiles: native CTLMarker full N, native LTLStrategy T. Next-message guarantee true in LTL on T, false in CTL on N (119 satisfying states), no contradiction once path semantics separated. Fairness overlays not native tested; reference-only properties excluded. Observer search starts with a fully qualified closed GTS; no general qualification for on-the-fly grammar exploration. Independent product verifier shares native translator; independent property-specific reference and trace checks do not prove universal translator correctness.

## Historical CLI defect G02.4a-L03: confirmed

Three diagnostic invocations, exact raw output preserved separately, no timeout. CTL control (-ctl AG !twoLeaders) exits 0 and prints satisfaction over 240 states/1164 transitions. Combined CTL and -ltl F hasLeader exits 1 with: Temporal operator 'F' should be nested inside path quantifier in CTL formula. Combined CTL and -ltl false exits 0, generates 240/1164 and prints only CTL satisfaction, no false property verdict. This is accepted input without reported LTL outcome, not satisfaction or a native violation verdict. Historical [CTLModelChecker.java](https://github.com/nl-utwente-groove/code/blob/ef6db92181efb45a4a482c78668d147cf62fc002/src/groove/verify/CTLModelChecker.java#L115-L150) modelCheck loops only over ctlProps; [lines 178–183](https://github.com/nl-utwente-groove/code/blob/ef6db92181efb45a4a482c78668d147cf62fc002/src/groove/verify/CTLModelChecker.java#L178-L183) attach CLTFormulaHandler to both -ltl and -ctl; [lines 220–247](https://github.com/nl-utwente-groove/code/blob/ef6db92181efb45a4a482c78668d147cf62fc002/src/groove/verify/CTLModelChecker.java#L220-L247) distinguish CTL parse route from unused LTL handler. Observations match source prediction. Restrict defect to historical ModelChecker.jar -ltl entry route in tested distribution. Does not invalidate verified LTLStrategy + CycleAcceptor route, Generator LTL route not separately tested, modern versions not examined here. Zero process exit cannot replace formula-level result completeness. CLI diagnostics intentionally not core PASS criteria, and are now explicitly classified unqualified. No binary patch.

## Disposition and next gate

G02.4d achieved within declared historical scoped native strategy/profile. G02.4e temporal correspondence and consolidated qualification boundary next: reconcile N/T semantics, fairness overlays, raw CTL operators, LTL CLI, incomplete witnesses and storage multiplicity; preserve source-only equals finding separately; distinguish what may be used for audit-engine capability from what requires further qualification. No G03 or engineering changes, no official MDP OI allocation, no MDP resumption. Stage1 observed 905c52a8c1b38b4612b911d793e6c0f3bda23360 before publication; only main targeted. No workflow/code changes in this review.

## Preserved records
- GROOVE-G02.4d-hosted-receipt.json 7b072829e1ca75e527774ec8b96a41026e8fdd79
- g024d-c01-success-review.json ba088541164bc17deaaa1464e39b80f1b4286308
- g024d-hosted-cli-ctl-control.log fc05220b685be41605d5d601e79149f2a31aed65
- g024d-hosted-cli-ltl-constant.log 3939c967f832494d9023b31fe08526804d537300
- g024d-hosted-cli-ltl-temporal.log 9a712ab09570ea800a1a8c681b259969ec3fee8a
- g024d-c01-success-review.py 67a5525783151042d2b6306fb7829af8ba21a984
