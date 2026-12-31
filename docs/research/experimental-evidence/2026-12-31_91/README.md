# S1.91 | Historical installation and mutation qualification

[Full-ID report](report91.json) · [Census](probe.py) · [Reconciliation](review91.py) · [Additional mutation experiment](split.py)

## Decision

Frozen wrappers passed all 336 cases. All 336 wrappers still failed on the pinned current measurement target 7bc0961fbb92ae975de4c3acca74195460813baa. The first failing checks protected a source rewrite in 208 cases and a normalized source blob in 128. The current runs reached historical A code in 52 controls, but no current wrapper completed its historical variant comparison. The method identities tracked at entry were restored across both populations. A historical pass cannot confer current wrapper credit.

## Consolidated review

The report joins all five pinned ledgers across S1.87 through S1.90. Each full ID belongs to one row of this partition.

| Evidence scope | IDs | Interpretation |
|---|---:|---|
| S1.89 registered methods | 153 | Current inner comparisons including the B counterparts of E |
| S1.90 paired receivers | 62 | 29 focused controls and 33 producer controls |
| S1.88 other producer receipts | 51 | Additional P digest matches including six non-dispatch controls |
| Historical E | 62 | Paired with B on the frozen e46 revision |
| Historical mutations | 8 | Compared with corresponding S1.87 current-source observations |
| Total | 336 | Zero original credit |

### Alternative E

All 62 B/E pairs installed six changed methods per architecture. The exact compiled call counts matched each recorded method counter. In 58 pairs the traversal state was entered. The remaining four cover invalid admissions and context operations. Their zero state counts are retained. The comparison preserves architecture and variant identities and checks driver B separately. E recorded zero B driver calls. Fifty-six pairs matched the remaining fields exactly. Six had a single historical fault source difference, verified against the indexed source location. This experiment does not install E in current production.

### Producer installation

All 84 historical P/U pairs installed five producer methods in each phase and returned matching raw receipt digests and typed payloads. Of these, 36 invoked the paired P implementation and 42 invoked its legacy implementation. Both groups also invoked compiled U methods. The other six exercised association storage or untagged provider behavior without calling a compiled producer. These 84 overlap the review groups above.

The first instrument counted module and factory execution sharing the compiled filename. That run is preserved for diagnosis and excluded from execution counts. The corrected census retains the returned method code objects and matches calls by identity. Compilation, installation, dispatch and restoration are separate observations.

### Mutation sensitivity

All eight frozen mutations reached their markers. The ordered candidate and effect checks rejected all eight, while the mathematical checks rejected FIFO to LIFO, mark on pop and reverse direction. The comparison uses the same cases, methods, marker sequences, actual events, verdicts and restoration results from the earlier current-source probes. FIFO to LIFO differs in one generator address in its distance diagnostic. The mutant sources differ by revision. Five successor mutants operated on the trusted neutral path. Three changed receiver methods and ran with trust disabled.

The original visited-before-examination fixture changed both begin and commit. It returned early in begin without executing commit. The separate current-source experiment used both the original M4 parallel-edge case and an M6 diamond. The counts below are examined edges.

| Fixture | Original | Begin only | Commit only | Both |
|---|---:|---:|---:|---:|
| M4, visited limit 1 | 1 | 0 | 4 | 0 |
| M6, visited limit 2 | 2 | 1 | 5 | 1 |

The M6 joint mutant entered begin twice and commit once. The commit-only intervention removed the visited stop on each fixture. All six mutants passed the mathematical check and failed the ordered check. Restoration reproduced the positive result and trace every time. This additional evidence leaves the original early-stop outcome intact.

## Reproduction

Use Python 3.11 in this folder with the adjacent historical ledgers. The second ZIP is from the [S1.87 observation archive](https://github.com/snoopdock/Finite_element_analysis_project/releases/tag/research-2026-12-30_87). Use the inner artifact ZIPs by ID.

```sh
python -m unittest -v test_review91
python review91.py 18301213242.zip 18251581427.zip > rebuilt.json
cmp rebuilt.json report91.json
python split_review.py 18301499072.zip
```

The report SHA-256 is 6dcf45e9020859320ea7631d486ce02cff8f8cc5add282b1b1669a2a4b6ac3f6. The S1.91 stage1 change checks inventory and historical reconstruction only. The research runs test behavior independently.

## Remaining decision

Classify exact source and obsolete installer requirements separately from enduring behavior. Preserve all original failures, six producer non-entry cases, four E state non-entry cases, and 789 other structural cases. All full wrapper dispositions remain INSUFFICIENT_EVIDENCE. OI-12 OPEN, C09 BLOCKED, authority HOLD.

## Validation

[Run index](runs.md) · [Manifest](manifest.json) · [Stage1 commit](https://github.com/snoopdock/Finite_element_analysis_project/commit/e378b1375dcc3b23ad16c50aaa22ef27380b6cc1)

G3.0.115 passed 3,837 targeted tests with zero skips, errors or failures in 1,373.104 seconds, plus 60 independent engine tests. Evidence verification, split publication and catalog verification succeeded. Seven automatic stage1 workflows passed. The s91_review inventory records 336 IDs and separate group digests. A separate clean runner reproduced the experiment report byte for byte. The measured code remains at the pinned S1.87 target. The stage1 commit updates the cumulative gate and milestone records only.
