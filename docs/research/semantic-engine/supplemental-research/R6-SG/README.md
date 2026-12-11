# R6-SG recovered research evidence — 2026-12-11

Research only. Owner-authorized archival recovery before SG04. Main is the designated research branch under Literature-review-proposal-R6-SG.md; stage1/section-uuids remains the engineering target. No production, official OI, qualification or migration change. SG01 and SG02 pass reports already present in the parent research tree. Preserve their historical archive limitation (indexed text rather than verified original bytes). SG03 is Alpha (SG-R04/05); SG-R03 is the Chein–Mugnier book supporting SG02/05; do not identify them. SG03's three exploratory passes are preserved, but full SG-R05 proof access remains outstanding. The three SG-R03 passes are document-specific and complete within stated scope; no new research unit activated.

## Exact artifact manifest

All listed Git blob IDs verified against local git hash-object; original report bodies unchanged. Historical statements about lack of commits describe the earlier work, not the current archival state. No source PDF committed. Supplied SG-R03 book SHA256 498a8fa8050f5e4957d3dd406cad161b9655baefdc9da31226178dd0df3c25f4 matches existing source intake. SG-R04/05 copies not reopened here.

| File | Git blob SHA-1 |
|---|---|
| [SG03/R6-SG_SG03_Pass1.md](SG03/R6-SG_SG03_Pass1.md) | e1e336ea72a865c9f3b845e8c425f60427ac2fde |
| [SG03/R6-SG_SG03_Pass2.md](SG03/R6-SG_SG03_Pass2.md) | 270dda374c7b682e5936767cfdf50a0faa7c2978 |
| [SG03/R6-SG_SG03_Pass3.md](SG03/R6-SG_SG03_Pass3.md) | 386abc456ed76b32e6fc51e1c4ca588012ca1b78 |
| [SG03/SG03_P1_discriminators.py](SG03/SG03_P1_discriminators.py) | ed81a3c48ea34afbfcc6183a2c39b7ab67245b2a |
| [SG03/SG03_P2_replay.py](SG03/SG03_P2_replay.py) | cef928d84d9c08bd1bbac8773a9956f031e9a98e |
| [SG03/SG03_P3_construct.py](SG03/SG03_P3_construct.py) | 3b32bd17e5f94b4470951af83115143348264db8 |
| [SG03/SG03_P2_results.json](SG03/SG03_P2_results.json) | c25aa316c0a72230f4d02ae8ad5611eb47a00c05 |
| [SG03/SG03_P3_results.json](SG03/SG03_P3_results.json) | 09211e098498e77c69e9407f25008e9e9700dd77 |
| [SG-R03/R6-SG_SG-R03_Pass1.md](SG-R03/R6-SG_SG-R03_Pass1.md) | 3ae8e60a9208a7e6b2d03585ce018aa9a0c07fdb |
| [SG-R03/R6-SG_SG-R03_Pass2.md](SG-R03/R6-SG_SG-R03_Pass2.md) | 90e6f0ee65c7fd169523e7d0018405e8ad3afd21 |
| [SG-R03/R6-SG_SG-R03_Pass3.md](SG-R03/R6-SG_SG-R03_Pass3.md) | b8ad994e5f53d4d32f5467214cc7b60ddc16e846 |
| [SG-R03/SG_R03_P1_discriminators.py](SG-R03/SG_R03_P1_discriminators.py) | 851d2536d795e31ea1c4343d2d0d592b29499e78 |
| [SG-R03/SG_R03_P2_computations.py](SG-R03/SG_R03_P2_computations.py) | cb119df1e99b2372e3caf22319b370ef3dbb249f |
| [SG-R03/SG_R03_P3_extensions.py](SG-R03/SG_R03_P3_extensions.py) | 8ce6a946a021f0899a33214d2c843cfc4fe909ea |
| [SG-R03/SG_R03_P1_results.json](SG-R03/SG_R03_P1_results.json) | 885b131ce5051df4b076716b30d61eebeb3be423 |
| [SG-R03/SG_R03_P2_results.json](SG-R03/SG_R03_P2_results.json) | 8c3f8c60b0ba191cadce435d18da796906fa78a3 |
| [SG-R03/SG_R03_P3_results.json](SG-R03/SG_R03_P3_results.json) | dbc20599481e933ad2ac2cd0ff18e99aa91cbf74 |

## Replay in isolated temporary directory

Copy each group's Python and JSON files to a disposable directory; use Python 3 standard library only. Run SG03_P1_discriminators.py, SG03_P2_replay.py (stdout JSON), SG03_P3_construct.py (writes result beside script), SG_R03_P1_discriminators.py, SG_R03_P2_computations.py, SG_R03_P3_extensions.py. All six rerun successfully on 2026-12-11, 218, 488, 1152, 45619, 146037, 3735 assertions respectively. Five result JSONs matched original bytes exactly (SG03 P2 stdout also matched the stored count and the original JSON remained unchanged; verify stdout separately if exact byte match desired). Tests reuse fixtures and assumptions, not independent samples or formal proofs. Source theorem profiles, increased exploratory scope, fixture-count ceilings and pending independent qualification must be reconciled separately. No production testing or validation dispatch.


## Reconciliation verification addendum
SG03 P2 regenerated stdout explicitly compared byte-for-byte to original SG03_P2_results.json and matched. Four writing scripts regenerated original JSON bytes, not just checked copies. Python 3.13.5. See [canonical reconciliation](../../R6-SG-pre-SG04-reconciliation.md) for all MF routes and retrospective scope exceptions.
