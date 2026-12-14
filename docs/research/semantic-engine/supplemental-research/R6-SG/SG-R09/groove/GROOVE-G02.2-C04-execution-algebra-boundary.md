# G02.2-C04 — Resource algebra versus executable host algebra

2026-12-14 | Separate GROOVE research, main only. MDP-HOLD-001 unchanged.

## Observations

Run [49196149008 / job 151342484594](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/49196149008/job/151342484594), attempt 1, dispatched head 1b0957786803d67813834221b1b5b714da8dc4e6. Native C03 diagnostic completed, strict census then failed again, exit 1, FAILED_NATIVE_ADMISSION, grammar_unchanged=true. All four initial dangling obstructions reconfirmed. Both archives accepted, Java 8. Artifact 16709933073, 20000 bytes, reported SHA-256 b197705de7a68f69933f82c3cfc04f67964691b2a43b3b406cff6e30839adb7b; upload log and API agree, artifact bytes not independently rehashed.

| Path | Admitted creation deltas after create2 | Duplicate |
|---|---|---|
| reused-direct | P1:M1, P2:M2, P3:M3, P4:M4 | yes |
| fresh-direct | same four | yes |
| direct-on-gts-host | P1:M1, P3:M3, P4:M4 | no |
| fresh-gts | same three | no |

The raw direct maps bind x4 to tint:2; GTS host maps bind x4 to jint:2. Duplicate targets contain two distinct Msg nodes held by P2, both nr=2; direct multiplicity {P2:M2=2}. Compiled condition is existential Proc with nr→x4, child Negated root x4, pattern includes Msg with nr→x7, variables x4/x7, bool:true and OperatorNode p6. RHS creates Msg and has and nr edge to x4. Thus negative condition is present and rooted in the original numerical value; a missing NAC is not the explanation. The precise operator evaluation mechanism was not independently traced in this step.

## Source reconciliation

Upstream historical source ref ef6db92181efb45a4a482c78668d147cf62fc002:
- [HostModel.java lines 110–116](https://github.com/nl-utwente-groove/code/blob/ef6db92181efb45a4a482c78668d147cf62fc002/src/groove/grammar/model/HostModel.java#L110-L116): host resource in grammar uses TERM family; effective family applied later.
- [GTS.java lines 135–145](https://github.com/nl-utwente-groove/code/blob/ef6db92181efb45a4a482c78668d147cf62fc002/src/groove/lts/GTS.java#L135-L145): start graph cloned with getAlgebraFamily(), then fixed.
- [DefaultHostGraph.java lines 75–88](https://github.com/nl-utwente-groove/code/blob/ef6db92181efb45a4a482c78668d147cf62fc002/src/groove/grammar/host/DefaultHostGraph.java#L75-L88): value nodes reconstructed using selected algebra and evaluated term.
- [AlgebraFamily.java lines 48–59](https://github.com/nl-utwente-groove/code/blob/ef6db92181efb45a4a482c78668d147cf62fc002/src/groove/algebra/AlgebraFamily.java#L48-L59): DEFAULT Java concrete values, TERM symbolic.
- ValueNode.toJavaValue() converts representations for presentation; equal displayed integers do not imply equal computational algebra.

Our direct-rule probe omitted the GTS conversion. This is a probe precondition flaw, not established defect in original grammar or native GTS. C03 supplies strong evidence; controlled conversion of the same symbolic held graph is the decisive next test. No native duplicate on tested GTS state. No unboundedness conclusion. Initial process-deletion obstruction was observed on symbolic host and must still be verified on configured executable algebra.

## Correction

Preserve C03 negative control (two symbolic paths) and both GTS positive controls, require all four observed deltas, no suppression. Clone original resource with effective DEFAULT family exactly as GTS does, fix clone, require all value nodes belong to expected family (nonvacuous), compare initial projection and original resource snapshot. Run original strict admission suite on converted host; check source/target/query/dangling algebra at native operation boundaries. Convert the very same symbolic held graph and compare its strict NAC census with normalised direct and GTS controls; require exactly three creation deltas. Keep original uniqueness, all four dangling witnesses, alias test, positive forwarding/discard/leader traces, GTS initial coverage, 200 applications, 180s native timeout, 1024 MiB heap and 15-minute workflow limit. Controller requires diagnostic and algebra marker in addition to original coverage. Original grammar and binary unmodified. No JUnit changes. This is a source-derived correction to execution setup, not adjustment of the expected unique-message invariant.

## Scope and next gate

Source-level review and committed readback only; revised Java code not locally compiled or run in this turn. Hosted Java 8 validation required. If other tests fail, preserve actual results and investigate. C03 was a diagnostic success, not G02.2 qualification. Do not start G02.3 until native admission gate reviewed. Even success of the finite test does not alone prove global message uniqueness or a finite GTS. Reference models remain conditional, not native-equivalent. Stage1 untouched.
