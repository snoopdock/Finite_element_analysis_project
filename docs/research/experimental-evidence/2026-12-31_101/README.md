# S1.101 — Execution routes and adverse controls

**All 336 historical failures remain open.** The selected assertions detected each substitution locally. Three successor IDs accepted another failure in place of the one their enclosing test intended to check. Treat these as limits on the evidence. No change to production behavior follows.

[Per-ID ledger](routes.csv) · [Summary](summary101.json) · [Runs](runs.md) · [Inputs](manifest.json) · [S1.100 inventory](../2026-12-31_100/occurrences.csv)

## What ran

The [route probe](routes101.py) ran on CPython 3.11. It replayed 124 e46 and 212 e54 historical IDs and exercised the 274 successor procedures on both the S1.87 measurement tree and the S1.100 predecessor. The 62 E installations remain historical only. The newer checkouts used the existing inner procedure harnesses and mutation controls. Their recorded calls, visit order, challenge outcomes and restoration flags matched. The full historical wrappers still stop at their source prerequisites.

| Observed on S1.100 | IDs | Interpretation |
| --- | ---: | --- |
| Registered method code entered | 268 | 2,497 entries, including comparison and control phases |
| Kernel drive entered | 233 | Includes five untagged providers with no registered method entry |
| Backend projection comparison | 140 | 7,983 calls from 11 distinct source lines |
| Selected passing assertion visited | 148 | Each visit received its own adverse run |

These counts overlap. The receiver policy at registered method entry was always eligible in 87 IDs, always ineligible in 96 and mixed in 85. Five untagged providers and one storage-only case had no registered entry. Entry is not a successful return or proof that a particular operation consumed the result. A mixed trace cannot qualify every visit as trusted.

## Three partially covered sites

Each challenge starts from a clean baseline, changes one local value at a selected visit, checks the call and assertion prefix, and records the exact local rejection. A final clean replay checks the recorded route and receipts. The probe checks trace and profile hooks, saved method identities and selected installation hooks after each attempt. A target can be rejected locally and caught by an enclosing negative test.

| Site | Historical passes challenged | Passes challenged per successor checkout | Perturbation |
| --- | ---: | ---: | --- |
| 47 | 9 | 6 | Substitute None for the expected pickle result |
| 63 | 251 | 166 | Append a spurious effect to the observed event sequence |
| 91 | 211 | 142 | Substitute None for the bound result |
| Total | 471 | 314 | All targeted visits rejected locally |

The ledger gives one-based historical positions with their S1.100 codes. Successor visits record the site, preceding call count and helper. Pass and caught indices are one-based within those visits. Eight successor visits already rejected in the baseline and were excluded from the 314. In 33 paired IDs a single successor sequence corresponds to two historical sequences. Eight mutation procedures omit an original comparison prefix. The other 233 successor IDs retain the same selected pass sequence, including empty sequences. No credit transfers to other sites or to a second lane.

## Exception discrimination

The [reason probe](reason101.py) repeated clean, injected and clean calls on S1.100. It captured the first failing line and the diagnostic at propagation. All three procedures returned successfully even with the substituted failure.

| Cases | Intended rejection | Accepted substitute |
| --- | --- | --- |
| p7_wrong_mapping-B and control_p7_wrong_mapping | C keyed reference, line 262 | C result binding, line 329 |
| mutation_false_exact_cap | B terminal, line 350 | B ordered candidate/effect events, line 345 |

The enclosing checks match a broad C or B prefix. The historical E counterpart accounts for the fourth caught historical substitution. OI-12 should require the intended reason and point of rejection in successor evidence. Preserve the historical tests as frozen comparisons.

## Separate controls

- On the S1.100 checkout, the [unguarded witness](../2026-12-31_92/witness.py) accepted False for integer zero in all 47 substitutions. Of 47 missing tokens, 41 failed explicitly and six igraph cases raised an incidental list-index TypeError. The [research guard](../2026-12-31_93/challenge.py) rejected all 94 invalid inputs with the expected reasons, restored the original pending occurrence and replayed cleanly. This guard is an observation control.
- The [native checks](projection101.py) challenged the second occurrence of a shared edge in real NetworkX and SciPy walks. The matrix covers attributes and metadata, both operand directions, nested Boolean versus integer, numeric key types, integer versus float, and signed zero. All 32 equal controls succeeded. All 32 substitutions that Python equality accepts triggered the expected backend projection error. Subsequent clean walks matched the originals. This is a local adjacency check, without a claim about every adapter or construction path.

## Reproduction and corrections

Extract observations.zip from the [release](https://github.com/snoopdock/Finite_element_analysis_project/releases/tag/research-2026-12-31_101) into this directory. Keep the sibling S1.93 and S1.100 ledgers available.

```sh
python -m unittest -v test_review101
python review101.py 18330903241.zip 18329129782.zip 18330547385.zip 18331882339.zip rebuilt
cmp routes.csv rebuilt/routes.csv
cmp summary101.json rebuilt/summary101.json
```

[Independent reconstruction](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/52969872919) passed 12 controls and reproduced both files byte for byte. The first verifier pin included a local trailing newline absent from the committed positions file. All 62 parsed records matched. The corrected pin leaves both expected outputs unchanged.

The initial route probe treated repeated visits in one frame as one and compared process-specific generator addresses. The corrected probe resets visit tracking after each pass or rejection. It retains both raw receipts and masks only the check_math generator address in the FIFO mutation diagnostic for replay comparison. The initial reason probe lacked REVIEW_ROOT and stopped before measurement. The archive separates these attempts from the four deciding inputs.

## Disposition

S1.102 owns independent disposition. OI-10, OI-11 and OI-12 remain open, C09 remains blocked and authority stays on hold. The three reason substitutions, 47 Boolean observations and six incidental exceptions remain explicit limitations. No historical wrapper or production approval is granted.

## Validation

[Stage 1 commit](https://github.com/snoopdock/Finite_element_analysis_project/commit/4df2aa172aee7ce44a957ff1fad46e92120b70b8) · [G3.0.115](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/52969662659)

Seven Stage 1 push workflows passed. G3.0.115 passed all 16 steps on attempt one, including 60 engine tests and evidence and catalog verification. The archive workflow independently requires 3,837 targeted passes with no errors, failures or skips and checks the candidate revision and S1.101 summary digest. Timeout and scope remain unchanged.
