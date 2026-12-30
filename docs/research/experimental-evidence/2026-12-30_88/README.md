# S1.88 | Historical predicates and current behavior

[Individual results](report.json) · [Run index](runs.md) · [Previous review](../2026-12-30_87/README.md)

All four experiments used stage1 commit 7bc0961fbb92ae975de4c3acca74195460813baa and the same dependency listing. The review joins all 336 IDs to the S1.87 ledger. Historical source identity (128), B/E installation (124) and P/U installation (84) remain distinct obligations. Every original wrapper failure stands. No production change or original credit. C09 remains BLOCKED with authority HOLD.

## What the measurements establish

The direct probe covered 266 IDs. It omitted 62 E installations and eight mutations. Of 212 passes, 153 had a separate method identity probe, eight had paired receiver probes and 51 had neither. These groups are disjoint.

All 54 failures had paired receiver controls. The failure signatures were 41 missing tokens, six null indices, one absent tokens attribute, four missing trusted calls and two observations of legacy calls. In all 62 pairs, a forwarding override revoked trust. The clean route supplied integer occurrence tokens and the override supplied absent tokens. Both preserved the observed neighbor order, effect sequence apart from tokens, stop and counter delta. In 48 pairs at least one edge was examined. Fourteen were empty, including all six reach failures. Empty effects cannot demonstrate token propagation. The independent structure study recorded 23 rejected bindings across four backends with restoration. These results identify a measurement hazard. They do not prove the cause of every failure or certify P/U equivalence.

The 153 identity probes preserved registered methods. Comparing the historical B payload (for production controls, its nested production receipt) with the observed payload gives 141 differing only in variant ID and 12 also differing at one indexed fault source. Of the 141, 85 also matched the nonempty ordered helper pass sites, including blob and repeat count. The other 56 require further helper review. Site agreement cannot establish equal witnesses or sensitivity. The report excludes entry-module passes from this projection and retains the original full events in the archives.

## Prior discrepancies

All 18 fault comparisons, including six E observations from S1.87, agree on the complete nested receipt after replacing only the individually pinned source leaf. Keep the historical and production locations in the [prior ledger](../s187/cases.json). The FIFO to LIFO mutation was rejected for both distance and order. The A diagnostic differed only at one generator address. The B diagnostic, actual events, case, reach and restoration fields matched exactly. These comparisons qualify specific observations only. They leave the source, installation, reach and independent negative-control obligations in force.

## Reproduction

Use the seven ZIPs named by artifact ID in [runs.md](runs.md) in a single directory. From this folder run `python -m unittest -v test_qualify` and `python qualify.py /path/to/zips > rebuilt.json`. Compare with report.json (SHA-256 30ff2fafacd332dd3b5a664860f8ab9bcae423d4eb577e16e9b1ba5d05d20ed7). The checker verifies input hashes before reading members. Typed comparisons distinguish Boolean and integer tokens and retain the recorded NaN parameter. No code from the ZIPs runs.

## Supplemental comparisons

[Producer checks](producer.py) · [113 results](producer.json) · [Helper comparison](witnesses.py) · [153 results](witnesses.json)

The 51 remaining producer passes reproduced the exact historical live P receipt SHA-256 after deterministic serialization, including the baseline metadata. Every observation field also matched the historical U record. The current inner procedure used a profiling context in place of installation. These are matches to the recorded outputs. They supply no evidence of a fresh dual installation.

For the other 62 cases the comparison uses the unwrapped clean receiver. The 48 native and P6 cases matched ordered candidate indices, effects, examined count, stop and counter delta. Eight igraph cases matched candidate batches and effect indices separately, with parity verified. This projection does not compare the interleaving or edge IDs. Four alias cases matched candidate indices, effects, count and stop. One trusted alias matched effect tuples, count and stop. One reversed occurrence test retained the public result while the position discriminator rejected the swap. Empty rows do not exercise occurrence identity.

For the separate 153 method identity cases, 91 had identical nonempty ordered helper pass sites. Of 3,875 aligned pass events, 3,274 explanation strings matched and 601 differed. In 587 the differences were confined to 12-digit hexadecimal strings. The mask is diagnostic only and never grants equivalence. The other 14 differences occur in 14 cases. Across the 91 cases, 43 explanations reached the length limit. The remaining 62 method cases lack an alignment under this strict site rule. They are distinct from the 62 receiver controls.

The witness index uses zero-based offsets into the ordered helper pass events, excluding the entry module. To inspect either side, use helpers(doc, key) on the historical epoch JSON and unwrapped.json. Preserve differences even when they look incidental. Neither abbreviated displays nor recorded truth values prove semantic identity.

From the same directory run `python producer.py /path/to/zips > rebuilt-producer.json` and `python witnesses.py /path/to/zips > rebuilt-witnesses.json`. Compare with the checked-in JSON files. Run `python -m unittest -v test_qualify test_producer` for six controls including receipt substitution and same-neighbor occurrence reversal.

## Remaining work

The 14 remaining differences comprise eight exception displays with traceback length reduced by one frame, two dictionary displays with changed decimal keys, and four abbreviated receipts showing different checkout paths. The index records the differing offsets. Source paths were checked independently on complete nested receipts. The shortened tracebacks do not establish which frame disappeared.

Prioritize truncated observations, unavailable helper alignments and exception propagation. Keep the 54 direct failures, historical E and mutation obligations, P/U installation and source checks open. An independent replay with identity-preserving instrumentation and negative controls is required before upgrading a full wrapper.
