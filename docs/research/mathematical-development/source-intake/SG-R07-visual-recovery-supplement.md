# SG-R07 — Visual recovery and mathematical source clarification

2026-12-14 | Supplemental acquisition under MDP-HOLD-001 | Research only; main, stage1 read-only. Additive, no frozen denominator change, no qualification, no experiments, no production or official OI disposition.

## Source and recovery

Jean-François Baget and Marie-Laure Mugnier (2002), Extensions of Simple Conceptual Graphs: The Complexity of Rules and Constraints, JAIR 16, 425–465. DOI https://doi.org/10.1613/jair.918. Both owner-supplied copies have 41 pages, printed page = one-based PDF page +424.

- Extension of simple conceptual graphs.pdf: 580061 bytes, SHA-256 c18739d82d00d2a610f18e046d3f20688e078ca3694cd801397a6186dedc2c0b.
- Extension of simple conceptual graphs img.pdf: 27530173 bytes, SHA-256 6ad337f5aeafa78d21548e9b7483d273e20889e9f1e7d582d0f3adabc235e0a0.

Measured directly from supplied bytes. Original first page uses Type3 fonts A (xref 9) and B (xref 266), both with custom encoding object 8, glyph names a0 etc., and absent ToUnicode entries. Direct text extraction yields control codes and unrelated characters. This establishes a missing semantic character mapping on inspected fonts, not the exact historical export pipeline. Image print has no fonts or text on first page; embedded raster tiles 1275 pixels wide. All 41 rendered pages available. Original PDF renders legibly; high-resolution original page render preferable for tiny mathematical symbols. No conventional OCR run: direct visual reading sufficient for this targeted recovery and more reliable for symbols. No exhaustive glyph map or transcription generated. No PDFs or full text redistributed.

## Source anchors (visual reading)

The source's SG denotes simple conceptual graph. R inference rules, E evolution rules, C constraints. All statements below are source-profile summaries, not proof of actual engine equivalence.

- pp427–429, Definitions 1–3, Theorem 1: support provides partially ordered concept types and arity-partitioned relation types, markers and typing; SG finite bipartite labelled multigraph with ordered relation arguments; projection preserves incidence and argument index and allows more specific target labels. No injectivity requirement. Q projects into normal form of G iff corresponding positive existential conjunctive FOL entailment holds given support axioms. Fig3 shows logically equivalent graphs can be incomparable by raw projection before normalizing repeated individual markers.
- pp430–432, Properties 1–2, Theorems 2–3: embeddings between SG and existential conjunctive positive FOL without functions; SG deduction NP-complete with type checks in NP; redundancy NP-complete, unique irredundant representative up to isomorphism per projection-equivalence class. Fig4 exhibits 3-SAT reduction, seven satisfying tuples for each ordinary three-literal clause on three distinct variables. Distinguish normal form (individual-marker merging) from irredundant form.
- pp434–438, Figs5–9, Definition 5: colored graphs distinguish hypothesis/conclusion or trigger/obligation; inference enriches description, evolution models permitted world transitions. Six source models SG, SR, SGC, SRC, SEC, SREC. Same rule shape is not the same operational authority.
- pp439–440, Definitions 6–9, Theorems 4–5: projection-based additive rule application, finite derivation, query projection into derived graph. SR deduction sound and complete for stated FOL translation with normal-form convention, semi-decidable in general. Fig10 encodes word rewriting; no general terminating deduction algorithm.
- pp441–444, Definitions 10–11, Properties 4–7, Theorems 6–8: positive violation is a trigger projection into irredundant form which lacks an extension to whole constraint. Negative violation is a projection of forbidden whole pattern into G (equivalently extension of a trigger). Positive satisfaction universally quantifies trigger projections and existentially quantifies extending projections, not independent matches. Fig11 distinguishes redundancy-sensitive satisfaction; consistency/deduction separated. General SGC consistency and deduction Pi_2^P-complete (Corollary 2 p445); negative-only consistency coNP-complete.
- pp445–447, Definitions 12–14, Theorems 9–10: SEC admits a path through consistent worlds, including initial and final. SRC consistency quantifies every reachable inferred graph, every violating trigger and existence of a further inference derivation restoring that same trigger via an appropriate projection into irredundant form. SREC allows inference closure reasoning around evolution with consistency gates. SRC consistency/deduction truly undecidable, SEC deduction semi-decidable in general. Fig13 illustrates repeated successor obligations; restoring one does not ensure global consistency. Fig14 witnesses failure of converse of stated FOL inconsistency condition; do not identify operational consistency with ordinary classical inconsistency.
- pp448–452, Definition 15, Properties 8–11, Theorem 11: full graph entails no further nonredundant information; finite expansion set means every starting graph has a derivation whose irredundant form is full. Not equivalent to raw rewriting termination. Range-restricted rule conclusion contains no generic concept nodes (in source colored rule representation); implies finite expansion. R and E each finite expansion does not imply combined SREC decidability (Property 10); union finite expansion suffices (Property 9). Fig16 illustrates reduction with separately finite expansion sets.
- p453, Property 12/Theorem 12: bounded maximum relation arity and range restriction give polynomial productive derivation length under paper's redundancy conventions; complexity table below. This is not a bound for unrestricted raw duplicate-generating applications, or fixed-size historical test fixtures.
- pp455–459, Theorems 13–15, Property 13, Table 1: negative constraints and disconnected constraints yield different complexity classes. Figure 19 p460 visualizes classifications; unresolved table cells remain unknown in source, not a result to fill by analogy.
- pp459–463, §8–9: projection/CSP correspondence, mixed-CSP relation to consistency (Fig20 p461), source acknowledges lack of global logical semantics for combined nonmonotone models at conclusion. No authority to transfer all properties into audit graph or arbitrary DPO.

## Complexity disambiguation (visually checked high-resolution original pp453,457,459)

Source Table 1 p459 and Theorems 12–14 give these selected classifications. "Undec." = undecidable; semi-dec. = semidecidable. r.r. = range-restricted rules, with bounded relation arity as stated in section 7.2.

| Problem | General | r.r. | Negative only, unrestricted rules | r.r. and negative only |
|---|---|---|---|---|
| SG deduction | NP-complete | n/a | n/a | n/a |
| SGC consistency | Pi_2^P-complete | n/a | coNP-complete | coNP-complete |
| SGC deduction | Pi_2^P-complete | n/a | DP-complete | DP-complete |
| SR deduction | semi-dec. | NP-complete | n/a | NP-complete |
| SRC consistency | undec. | Pi_2^P-complete | co-semi-dec. | coNP-complete |
| SRC deduction | undec. | Pi_2^P-complete | undec. | DP-complete |
| SEC deduction | semi-dec. | Sigma_3^P-complete | semi-dec. | Sigma_2^P-complete |
| SREC deduction | undec. | Sigma_3^P-complete | undec. | Sigma_2^P-complete |

Important: the paragraph p457 after proof of Th14 says SRC-consistency drops from Pi_2^P to DP with negative constraints and range restriction. Th14 p455 and Table1 p459 instead classify SRC-consistency as coNP-complete and SRC-deduction as DP-complete. The distinction is visibly present in the source, not an OCR error. Treat theorem/table as controlling source-reported classification; preserve contradiction as unresolved editorial discrepancy, not an author-confirmed erratum. Also clarify shorthand in B12-15: the reduced SRC/SEC/SREC classes require range restriction IN ADDITION TO negative constraints, not negativity alone. Historical record not overwritten.

## Project routing and limitations

Historical B12 and SG05 remain unchanged; related MF-A-0137–0141 pending. Fixed-trigger restoration, diagnostic closure equality, grouped head/gated reachability and saturation quotient are project-specific fixed finite named relational reconstructions, not direct general theorem transfer. MF-A-0142–0144 are separate Alpha routes. Existing B12 proof, source normalization/core correspondence, hardness reconstruction, complete resource accounting and independent receipt verification remain deferred. No new experiments or canonical allocations. No OCR benchmark or whole-text exact transcription; key complexity notation and p457 contradiction visually verified; full figure and formal proof collation remains open. Acquisition/readability obstacle resolved for selected mathematical intake; no further rasterization needed. Retain originals outside Git. MDP resumes only on explicit owner request at B16/SG-P08.
