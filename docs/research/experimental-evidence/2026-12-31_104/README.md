# S1.104 — Source transformations and compiled-method identity

[Candidate](https://github.com/snoopdock/Finite_element_analysis_project/commit/0db666f3ee7a6e7531744f7922cf5802481fc6a7) · [Per-ID comparison](ids104.csv) · [Occurrence ledger](occurrences104.csv) · [Summary](summary104.json) · [Runs](runs.md) · [Manifest](manifest.json)

**The five sites explain how 8,800 historical checks arose across 216 IDs.** The current harness still constructs the original A comparison in some tests. It no longer constructs every historical variant. Matching compiler labels alone cannot prove method execution or behavioral equivalence. All 336 wrapper failures retain zero credit.

## Decisions by site

| Site | Gap occurrences | Evidence | Remaining obligation |
| --- | ---: | --- | --- |
| 187 | 2,682 | 992 B/E rewrite checks, 1,680 P rewrite checks and 10 mutation edits. Each historical edit found one anchor. | Retain variant construction as historical evidence. For mutation edits independently require the changed code to run and the intended failure to occur. |
| 195 | 2,590 | 2,004 variant method labels, 576 original A comparison labels and 10 mutation labels. The 768 previously measured labels are excluded. | Check the actual code and receiver on each route. Preserve the A comparison multiplicities and mutation reach limits below. |
| 283 | 1,680 | The original P transformation preserved the argument AST of five producers. | The corresponding current arguments match. Defaults expressed in source, runtime defaults, decorators and method behavior have distinct verification requirements. |
| 284 | 1,008 | All historical comparisons matched the frozen module after excluding producer definitions. Each of the three current residual ASTs differs. | Check changes separately, including walk admission and native projection integrity. No unchanged-module claim transfers. |
| 337 | 840 | The U transformation preserved the same five argument ASTs. | Keep P and U visits separate. A common signature cannot establish the same dispatch, token or output behavior. |

The five producers are the reference and adapter adjacency builders plus the reference, adapter and NetworkX candidate methods. On the observed Stage 1 checkout all six registered methods including walk matched fresh compilation of their defining modules and used the defining globals. The probe checked restoration around each selected procedure. These checks do not prove each registered method ran for every ID.

## Why site 195 requires special treatment

The historical replay covered 124 e46 and 212 e54 IDs. All 9,568 selected passes matched their original positions and normalized diagnostics. Of these, 768 were already in the measured prefix and 8,800 were gaps. The current inner procedures reached 1,380 selected visits, all historical A comparisons at site 195.

| IDs | Frozen A visits per ID | Current A visits per ID | Interpretation |
| ---: | ---: | ---: | --- |
| 120 | 6 | 6 | Same ordered source and compiler labels, previously measured |
| 48 | 12 | 6 | Each historical group of six has the same descriptors as the one current group. The evidence cannot distinguish which group it replaces. |
| 62 | 0 | 6 | Current B procedure adds the comparison |
| 8 | 6 | 0 | Mutation successor has no A compilation at this site |
| 36 | 0 | 0 | Neither route constructs A |
| 62 | 0 | — | Historical E only, excluded from current replay |

This accounts for all 274 successor IDs and 62 historical E IDs. The 48 paired cases explain all 576 site 195 A gaps. No single current visit earns two historical passes. The eight mutations include two multi-method edits. The [S1.91 evidence](../2026-12-31_91/) retains the distinction between compiling a mutation and reaching its changed method.

## Methods and falsification

The [observer](probe104.py) recorded actual pytest assertion passes, caller stacks and operand identities. At each pass it evaluated an isolated copy of the exact source assertion with unchanged inputs, altered inputs and restored inputs. Missing and duplicate anchors were tested separately. The other substitutions changed a compiled filename, appended a method argument or inserted a statement in a copied module AST. All 11,482 isolated adverse checks for the 8,800 gap occurrences raised AssertionError. These were local expression checks. They do not establish rejection by an enclosing test.

The [baseline reconstruction](baseline104.py) verifies the original S1.87 ZIP and the S1.100 ledger. Positions are one-based pass numbers. Event offsets are zero-based and include entry records. Hexadecimal address tokens are masked in the original truncated pytest explanations before comparing digests. The [source comparison](sources104.py) uses CPython 3.11 for both snapshots. CPython 3.12 adds type parameter fields to AST dumps, so a cross-version digest mismatch is insufficient evidence of source drift.

The [review](review104.py) checks both input archive digests, commit and tree IDs, fixtures, event order, assertion diagnostics, source arguments, residual ASTs, rejection counts and comparison multiplicity. Eleven [negative tests](challenge104.py) challenge the joins. Extract the original ZIPs from the release bundles and run these commands from this directory.

```sh
python review104.py 18350281277.zip 18350736323.zip
python challenge104.py 18350281277.zip 18350736323.zip
git diff --exit-code -- ids104.csv occurrences104.csv summary104.json
```

## Next scope

27,842 occurrences at 309 other sites remain outside this five-site review. All 36,642 remain unmatched for credit. S1.105 should pair the adjacent method-change, signature, admission and residual checks at sites 189–194 and 338–339 with closure binding and restoration checks at 196–198. Require separate evidence of dispatch and rejection. OI-10, OI-11 and OI-12 remain open. C09 remains blocked and authority stays on hold.

## Candidate validation

[Validation and candidate replay](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/53015087612) passed. All 274 route records and the six-method registry matched the predecessor after excluding the two revision identifiers. All seven Stage 1 push workflows passed. The archive workflow checks 3,837 targeted passes with no errors, failures or skips, 60 engine tests and the candidate and summary digest.
