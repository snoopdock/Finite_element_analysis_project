# S1.105 — Method transformations, admission, closure binding and restoration

[Stage 1 candidate](https://github.com/snoopdock/Finite_element_analysis_project/commit/8f66b214ba8fcc4224229ed14aaf120c6ed7a7b2) · [Per-ID calls](ids105.csv) · [Occurrences](occurrences105.csv) · [Summary](summary105.json) · [Runs](runs.md) · [Manifest](manifest.json)

The historical replay matched 4,900 passes. Of these, 256 were already in the measured prefix. The other **4,644 occurrences cover 208 IDs** and are disjoint from the 8,800 occurrences reviewed in [S1.104](../2026-12-31_104/README.md). The two reviews classify 13,444 of the original 36,642 gaps. No historical wrapper receives credit.

## Site decisions

| Sites | Gaps | Finding and remaining limit |
| --- | ---: | --- |
| 189–190 | 248 | B and E require a unique edit anchor and exact suffixes. These checks construct the old variants. They do not prove live query admission. |
| 191–192 | 1,488 | Six methods changed per historical fixture. Argument ASTs match each other and the current registration. None of the six B/E method ASTs is identical to its current counterpart. |
| 193 | 124 | The reference walk prefix through assignment of normalized relations matches the original and the current method. This statement-level comparison does not compare the internals of helpers called by that prefix. |
| 194 | 372 | Removing the selected methods left identical module ASTs within each frozen edit. S1.104 retains changes in the current modules. |
| 196–197 | 944 | The adapter candidate method captured the defining class in each observed compilation. The name of a class alone cannot satisfy the identity check. Preserve multiplicity when two original A compilations correspond to one current comparison. |
| 198 | 124 | Each B/E installation restored the six saved methods on normal exit. The separate exception controls below inspect the bindings after unwinding. |
| 338–339 | 1,344 | The unified edit changed five producer methods while preserving the rest of each module within the historical transformation. Only the two reference producer ASTs match current bodies, covering 336 of 840 method-change visits. The other 504 concern NetworkX and adapter code. |

## Dispatch and restoration

The [observer](probe105.py) matched frames to the six saved function code objects by identity and tracked compiled comparison methods by synthetic filename. It inspected the actual class object in frames with a class cell. A frame entry does not prove that a particular branch inside the method ran.

| Current route observation | IDs | Entries |
| --- | ---: | ---: |
| Registered methods | 268 | 2,497 |
| Registered native adapter candidate method | 66 | 215 |
| Historical A adapter candidate method | 27 | 48 |

The last two ID populations can overlap. The probe verified 230 pairs of historical A closure checks across 274 successor procedures. No current execution of the B/E or unified installation assertions is claimed. The other 62 E IDs retain historical scope. The per-ID ledger distinguishes a zero count from an absent live route.

For every historical and successor procedure, the observer checked six class methods plus the state constructor, begin, commit and driver after return. In a separate forced exception inside each installation context, B and E replaced ten monitored bindings each, P and U five each, and the current historical A comparison six. All returned to their original identities. This tests exit after completed installation. Partial setup failure and concurrent modification are outside the experiment.

## Reproduction and limits

The [baseline](baseline105.py) derives ordered positions, fixtures and normalized diagnostics from S1.87 artifact 18251226582 and S1.100. It masks hexadecimal addresses in the recorded pytest explanations. The [review](review105.py) verifies the input digests, ordered historical visits, prior prefix, actual registered entry counts against S1.101 and A comparison counts against S1.104. Event offsets start at zero. Pass positions start at one.

The probe evaluated each source assertion in isolation, substituting a missing or repeated edit anchor, wrong suffix, unchanged method, extra argument, changed prefix or module, missing class variable, wrong same-named class, or a wrong saved binding. It then rechecked the clean inputs. These checks rejected 5,512 substitutions across the 4,644 gap visits. This does not establish enclosing-test rejection. The [reviewer tests](challenge105.py) challenge 13 falsified records.

From this directory, use the original ZIP from the observations bundle.

```sh
python review105.py 18382608028.zip
python challenge105.py 18382608028.zip
git diff --exit-code -- ids105.csv occurrences105.csv summary105.json
```

## Next scope

23,198 occurrences remain outside the two reviews across 298 sites. S1.106 should examine sites 72–91 together, covering 5,278 occurrences of token, payload, keyed and sparse reference, expansion and result-binding checks. Preserve the distinctions between current, historical and partial results. All 336 original failures remain open. OI-10, OI-11 and OI-12 remain open. C09 is blocked and authority remains on hold.

## Candidate validation

[Validation and candidate replay](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/53093896297) passed. All 274 route records and the six-method registry matched the predecessor after excluding the two revision identifiers. The [admission probe](admission105.py) compared seven exact rejections and four accepted walks before, during and after installing historical A. The check included Boolean limits, error precedence, depth zero, selector conversion and empty versus unrestricted selectors. All seven Stage 1 push workflows passed. Archive checks require 3,837 targeted passes with no errors, failures or skips, 60 engine tests and the candidate and summary digest.
