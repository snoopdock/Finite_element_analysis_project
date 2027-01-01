# S1.106 — Occurrence, payload, backend reference and result binding

The [Stage 1 candidate](https://github.com/snoopdock/Finite_element_analysis_project/commit/f06d8b56018f7db99d3aa8b83324d8a44ba18d36) adds a test helper that checks each record against its fixture occurrence using type-sensitive equality. A valid integer token alone leaves room for a Boolean to replace an integer in the payload or backend reference. The historical observer and production code are unchanged.

## Coverage and decision

The [occurrence ledger](occurrences106.csv) covers 5,278 historical gaps at sites 72–91 across 162 IDs. Site 91 also has 34 prior direct links and 17 historical E references. The review excludes these 51 visits from new coverage. Each gap retains its original pass position and event offset. The operand digest describes the material selected by [the probe](probe106.py). It does not certify equality of every local variable.

The [ID ledger](ids106.csv) retains all 336 IDs. The [probe](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/53099400012) recorded 5,329 selected historical visits and 3,576 current visits. Of 274 successor procedures, 101 match the selected historical sequence once, 25 match two historical copies of one current sequence, and 148 have no selected visits. The remaining 62 historical E IDs have no current route in this comparison, including 36 with gaps. The candidate replay reproduced the complete pre-change observation document apart from commit and tree.

S1.104–106 classify 18,722 of 36,642 gaps. Another 17,920 await review. All 336 original wrapper failures remain open and all 36,642 gaps retain zero credit. The replay exercised inner procedures. It cannot certify wrapper recovery or restore the missing second execution. OI-10, OI-11 and OI-12 remain open. C09 remains blocked and authority stays on hold.

## What the controls show

On historical gap visits, isolated predicates rejected 15,141 ordinary changes and accepted 1,923 Boolean substitutions. Those trials evaluate a predicate in its captured context and say nothing about later rejection. Separate calls to the historical helper rejected three ordinary changes on each of 764 complete records. Three historical wrong-mapping visits ended before a complete reference check.

The [candidate comparison](candidate_summary.json) used 298 NetworkX and 214 SciPy complete records, with clean checks before and after mutation. Two current partial visits were excluded. Counts measure repeated trials, not distinct graph edges.

| Changed value | Trials | Historical helper rejected | Checked helper rejected |
| --- | ---: | ---: | ---: |
| Token replaced by False, float, None or −1 | 2,048 | 2,048 | 2,048 |
| Variant replaced by a Boolean | 512 | 0 | 512 |
| Backend reference integer replaced by a Boolean | 776 | 0 | 776 |

The checked helper derives the NetworkX parallel-edge key from earlier occurrences and the SciPy coordinates from vertex order. The [comparison driver](compare106.py) requires the expected failure reason. Its four token trials share a label in the saved rows. Their identities come from the pinned driver. The offline checker validates schedule, association and outcomes against the pinned archives. These findings apply to the selected fixtures and test helpers. No production defect is established.

## Reproduction

Use the [run index](runs.md) and [manifest](manifest.json) to locate the original ZIPs inside the release bundles. From this directory in a checkout of main, use the following commands with the original ZIP paths.

```sh
python3 review106.py "$PROBE"
python3 verify_candidate.py "$PROBE" "$REPLAY"
python3 challenge106.py "$PROBE" "$REPLAY"
git diff --exit-code -- ids106.csv occurrences106.csv summary106.json candidate_summary.json
```

The optional command `python3 baseline106.py "$ORIGINAL"` regenerates the pinned diagnostic baseline from the original S1.87 observation ZIP. [Validation and replay](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/53099882979) bind the candidate to the cumulative gate. The preservation job checks JUnit, the engine log, the recorded [review digest](summary106.json), the 20 negative tests and the artifact digests before publishing.

## Proposed S1.107

Start with sites 92–95, covering 1,119 gaps in request parameters, expansion order and direction, selector binding and reference-only batch claims. Preserve the existing distinction between classification and credit.
