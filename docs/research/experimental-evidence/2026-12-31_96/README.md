# S1.96 — Producer, builder and provider predicates

All 51 IDs have one qualified predicate on frozen P, frozen U and the measured registered-method path. **45 IDs exercised graph producers.** The remaining six qualify storage or provider behavior only.

| Scope | IDs | Measured producer calls | What the selected checks cover |
| --- | ---: | ---: | --- |
| Legacy | 42 | 88 | Row transformations, effects, step refusal, aliasing, list behavior, sorting and native subclass overrides |
| Trusted | 3 | 16 | Bypass, growth and explicitly forced fallback |
| Untagged provider | 5 | 0 | Effect calls for a list, tuple, slice, copy and iterator |
| Builder | 1 | 0 | Detached rows after further builder changes |

[Evidence by ID](report96.json) · [Assertion selection](plan96.py) · [Probe](probe.py) · [Verifier](review96.py)

## What was tested

The e54 wrapper runs P and U in sequence. The measured S1.87 replay invokes the same inner procedure using [registered methods](../2026-12-30_88/measure.py). The experiment ran five separate CPython 3.11 processes. Two clean runs contained 153 procedure invocations across the three paths. Each of the three negative runs targeted one path on all 51 IDs. In the U challenge P first passed and emitted its complete receipt. All 153 altered witnesses were rejected at their selected assertion. These counts exclude the clean P setup invocations in the U challenge.

The trace substitutes one local value before the selected assertion. Examples include an extra observed effect, an incremented examined count, reversed expected positions and missing rows. The same witness change was required on all three paths. The 51 results span 14 assertion sites. This establishes sensitivity of a named check per fixture. It does not establish every assertion, production fault detection or routine use of the forced SciPy fallback.

## Independent checks

The verifier requires exact population, revision trees, dependency hashes, full fixture and helper identity, matched assertion sites, ordered producer calls, call prefixes at rejection, restoration and complete receipts. It compares P and U with the measured output and the [S1.88 receipt hashes](../2026-12-30_88/producer.json). For every case it also checks the frozen method counts against the separate [S1.91 census](../2026-12-31_91/README.md). The clean paths each have 104 producer entries. A compiled filename alone also matches module and nested frames. The first probe used that criterion and is preserved for diagnosis only. The corrected probe checks the method name too and separately records excluded frames. The measured side uses registered method code and receiver policy.

## Reproduce

Recover 18315226412.zip from observations.zip and 18301213242.zip from the S1.91 archive. Run from this directory with Python 3.11 and assertions enabled.

```sh
python -m unittest -v test_review96
python review96.py 18315226412.zip ../s187/cases.json ../2026-12-31_92/decisions.json ../2026-12-30_88/producer.json 18301213242.zip > rebuilt.json
cmp rebuilt.json report96.json
```

## Disposition

Across the 336 IDs, 254 have a named predicate result, 62 E installation obligations are historical and 20 IDs await classification. Next address 14 empty traversals separately from six historical igraph cases. All 336 original wrapper failures retain zero credit. The other 789 structural cases remain separate. OI-10, OI-11 and OI-12 remain open. C09 stays blocked and authority remains on hold.

## Validation

[Stage 1 commit](https://github.com/snoopdock/Finite_element_analysis_project/commit/4049116267cfeb638556096f4fdd1f1415173fbc) · [Run index](runs.md) · [Manifest](manifest.json)

Seven Stage 1 push workflows passed. G3.0.115 passed on the first attempt within the existing 1,800-second limit. JUnit recorded 3,837 targeted passes in 1,332.313 seconds with zero skips, failures or errors. All 60 independent tests passed. Evidence and catalog verification succeeded. The 51-ID digest and report hash match the independent reconstruction.
