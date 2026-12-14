# G03.4d-C01 — Public AST evidence access correction and reconciliation

2026-12-14 | Supplemental GROOVE research on main; MDP-HOLD-001 unchanged. Disposition C01_CORRECTION_AWAITING_HOSTED_VALIDATION.

## Failed campaign

Run [49379247860/job 151973106811](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/49379247860/job/151973106811), dispatch bcdd0af75b1a8ec6027d78a67553f239316b66dc. 63 regression tests passed and Python compilation passed. Runtime requalification and original grammar/distribution fingerprints passed. javac exit 1, ModernLtl.java:108: toLtlFormula() is not public in nl.utwente.groove.verify.Formula; cannot be accessed from outside package. No native LTL exploration, verdict or witness evidence reached. Original 15-file inventory exists, after-inventory not reached. [Failure receipt](GROOVE-G03.4d-C01-failed-compile-receipt.json) records provenance. Artifact 16802247809, 21544 bytes, SHA256 2c718b44a981209d23ac3f3dfb833f39d710eb677cd7564890e32533b6931c23; independently downloaded and recomputed, 21 unique entries, all CRC valid. Retain failed artifact; expires December 28. No reinterpretation as native solver failure.

## Correction reconciliation

The failed harness directly called package-private Formula.toLtlFormula() from outside nl.utwente.groove.verify. Pinned Formula.java blob 3026dbf073527db8405336a9479ef2dab3d5443a at upstream 77cf7e7b46933bba7a14f1ddb00babd8e86df414 lines 335–347 confirms package-private visibility; lines 512–514 public neg() returns not(this). Native LTLStrategy.setProperty and BuchiGraph.newBuchiGraph still perform the actual native translation. At reconciliation the public-API correction was already committed on main, so it was retained rather than overwritten or supplemented by a package-access bridge.

ModernLtl.java now emits ModernCtl.ast(f) and ModernCtl.ast(f.neg()). Inspector verifies exact NOT(raw) wrapper, stores negated_source_ast rather than incorrectly labeling it a translated AST. Three controls verify correct, mismatched and empty-source AST handling. This changes the auxiliary evidence type: the private NASA translator expression text is no longer exported. It is not a claim of identical diagnostic evidence. The actual reachable native Buchi automaton, native guard truth tables, independent product reconstruction, reference verdict, native search, acceptance and lasso verification remain unchanged. The actual native automaton is still the primary translation-output witness. No upstream patch or visibility bypass. No reduction of formula or fixture denominator. No change to runtime limits, original grammar, reference or stage1.

Fresh independent readback at ffab07b6ced624fe123bcef948d2aedd39c93079 reconciled exact three correction file diffs and preserved receipt. Local rerun of all 19 LTL helper controls passed using copied original helper segment plus exact new check_source_asts function, exact corrected test blob f1fc793c48acf4e26ba2db282c282e05ebdd78ed. This is not full verifier or actual modern Java compilation. New hosted scheduled denominator 66 tests (8+7+19+13+19). Source-level reason for compilation error removed, but corrected Java code must compile and execute in the hosted environment. The prior 63 successful tests remain historical evidence. No new native LTL verdict admitted.

## Next dispatch

Use [GROOVE - G03.4d Modern Native LTL](https://github.com/snoopdock/Finite_element_analysis_project/actions/workflows/groove_modern_ltl_qualification.yml), main, no inputs. Start a new dispatch at corrected main, not rerun the old SHA. Existing 180s native timeout, 1024 MiB heap, 15min job. Preserve any subsequent native exceptions and partial evidence; no advance to G03.4e until scope-specific LTL dispositions established.

## Verified repository pins

- ModernLtl.java c87ff98d70359647008768ee9e31f4459b3c7ce5
- inspect_modern_ltl.py f5086b6d1d84adce16a2320a857109bb734eb9d6
- test_inspect_modern_ltl.py f1fc793c48acf4e26ba2db282c282e05ebdd78ed
- qualify_modern_ltl.py 77c82ec29f63e16a1e313cab90c718ee54785130
- ModernBfs.java 5248506d428021fd8a5e3a9c9143617017774002
- ModernCtl.java 751b115bdb3243987997c3bf4c3688e2e3e8f4ef
- g034b-reference-certificates.json ba155ce4f592ae75b1a167a000091401002002be
- g034d-terminal-diagnostic-reference.json 9bd1c905666281af4ea374c32ce4986c989c55ac
- GROOVE-G03.4d-C01-failed-compile-receipt.json 281021b44569954ca12f4eb1e209537f839b2beb
- .github/workflows/groove_modern_ltl_qualification.yml 77fb312ff144b8d0b2f02e35320c3156325cd539
