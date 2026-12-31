# S1.100 — Historical assertions by occurrence

All 336 original failures remain open with zero credit. This review joins the [source assignments](../2026-12-31_99/obligations.csv) to the [frozen wrappers](../2026-12-31_98/wrappers.csv), their [site dictionary](../2026-12-31_98/sites.csv), archived event streams and individual probe records. The measured trace is the pinned S1.87 observation. Running the S1.100 gate does not repeat that observation.

[Occurrences by ID](occurrences.csv) · [Totals by site](coverage.csv) · [Summary](summary100.json) · [Verifier](reconcile100.py) · [Tests](test_reconcile100.py)

## How to read the ledger

Read one character of codes for each space-separated site in site_order, from left to right. Each row retains the original nodeid. The same site can occur many times. The offsets point into that ID's raw events array starting at zero. Detail positions start at one in the pass sequence. An entered event alone never counts as a pass. The final measured entry is stored separately as stop.

| Code | Historical passes | Interpretation |
| --- | ---: | --- |
| M | 3,116 | Same path, blob, line and assertion text in the measured wrapper prefix |
| W | 159 | A specific exception, first challenged visit or single B event probe |
| P | 65 | First lane in a paired historical procedure |
| U | 65 | Second lane in that procedure |
| E | 62 | Historical E helper with a B review reference only |
| G | 36,642 | No direct match under the rules below |
| **Total** | **40,109** | **351 distinct sites** |

A gap identifies missing evidence under this matching rule. It does not imply that a previously passing assertion would now fail. Even a direct probe tests a narrower proposition than executing the complete original procedure.

## Evidence joins

Use report and evidence_id to locate the relevant rows in the linked ledgers.

- [S1.92](../2026-12-31_92/decisions.json) supplies seven message and one identity checks. The historical and successor exception sites must share file, helper and line. Retain 41 explicit absent-token rejections, eight mutation/restoration records and one alias reversal as 50 separate observations. None uniquely identifies a passed assertion occurrence.
- [S1.94](../2026-12-31_94/report94.json) keys the pair by E and records the B ID. Only the first targeted B visit for each of 62 pairs gets W. E remains historical, even when its helper matches. Non-entry observations do not prove state entry.
- [S1.95](../2026-12-31_95/report95.json) supplies 83 first-hit controls. Later visits remain unmatched.
- [S1.96](../2026-12-31_96/report96.json) supplies 51 P/U pairs. [S1.97](../2026-12-31_97/report97.json) supplies 14 more and six single B visits. Separate historical lane challenges can refer to a single measured procedure. They do not establish two independent production executions.

The 289 direct links span 37 sites. Three retain unmatched visits as well. Site 47 has six unmatched restoration checks, site 63 has 209 unmatched event checks and site 91 has 160 unmatched binding checks. All 336 IDs and 314 sites contain G. Source checks account for many gaps, including 2,682 unique-rewrite checks at site 187 and 2,590 filename checks at site 195. Apply S1.99 before designing substitutes.

## Entry and explanation diagnostics

Each row records call counts, exact common prefix length and SHA-256 of the ordered call lists. Resolve the first divergence at that zero-based prefix length in the original calls arrays. In 208 IDs the measured calls form a prefix. In 128 production-source cases the lists diverge. The first mismatch is blob versus historical_comparison in 120 and a selector or values helper versus a class-node generator in eight. These are trace positions, not evidence that one helper replaced another.

Among measured prefix passes, 1,204 raw explanations differ. A diagnostic preserves repeated identity labels within each explanation while masking hexadecimal addresses after “at” and long decimal position-map keys only at site 61. This leaves 128 differences, all at site 253. Both source strings pass the import-count assertion while displaying different implementation text. No normalization changes an assertion assignment or erases the raw evidence.

## Reproduction

From the [S1.87 archive](https://github.com/snoopdock/Finite_element_analysis_project/releases/tag/research-2026-12-30_87), extract 18251226582.zip from observations.zip. In this directory with the sibling ledgers present, run with Python 3.11.

```sh
python -m unittest -v test_reconcile100
python reconcile100.py /path/to/18251226582.zip rebuilt
for f in occurrences.csv coverage.csv summary100.json
do
  cmp "rebuilt/$f" "$f"
done
```

The verifier checks the archive and eight ledger digests. [Independent reconstruction](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/52958306326) passed 11 tests and reproduced all three files byte for byte.

## Decision

C09 remains BLOCKED, authority HOLD and OI-10 through OI-12 OPEN. S1.101 should challenge actual route entry, later repeated visits, restoration and rejection, keeping 47 unguarded Boolean cases and the six missing-token cases separate from projection comparisons. S1.102 owns the independent disposition.

## Validation

[Stage 1 commit](https://github.com/snoopdock/Finite_element_analysis_project/commit/9c9bc3f370de3aba213263d14f45add439778145) · [Run index](runs.md) · [Manifest](manifest.json)

Seven Stage 1 push workflows passed. Attempt 1 stopped at the 1,800-second limit after 1,432 progress markers. The active test and cause remain unconfirmed. Catalog publication correctly rejected the failed outcome. Attempt 2 used the same source, engine, scope and timeout. JUnit recorded 3,837 targeted passes in 1,750.533 seconds with zero skips, failures or errors. All 60 independent tests passed. All 16 steps passed, including verification of the evidence and catalog. The published summary digest matches reconstruction. The 49.467-second difference between suite time and command limit leaves little margin for overhead or variation. Reliable completion within the limit remains open.
