# R6-SG | SG05 — Rules and constraints | Pass 1

2026-12-12 · Research only · COMPLETE_WITHIN_SCOPE of first conceptual/source pass, SG05 OPEN. Owner supplied SG-R05 (Alpha), separately examined in `R6-SG_SG-R05_Pass1.md`; not substituted for designated SG-R07. No canonical intake, no engineering changes, no SG06 activation.

## 1. Sources, scope and method

SG-R07 J.-F. Baget and M.-L. Mugnier, *Extensions of Simple Conceptual Graphs: the Complexity of Rules and Constraints*, JAIR 16 (2002), 425–465, DOI https://doi.org/10.1613/jair.918. Targeted examination of journal text accessible through https://www.jair.org/index.php/jair/article/download/10301/24586#page=10 (extracted §§2.4,3.3,4,5.1–5.2,6.1,7 range-restricted and negative cases, Props.11–12, Thms.12,14–15); arXiv 1106.1800 extraction fragmented, author mirror garbled, web PDF screenshot attempts failed. Previously registered HAL copy not reopened/byte-compared; no visual verification of SG-R07 diagrams in this pass. Text descriptions of figures not substitute for images. Scope limited to readable journal sections. SG-R03 M. Chein, M.-L. Mugnier (2009), *Graph-based Knowledge Representation*, DOI https://doi.org/10.1007/978-1-84800-286-9: supplied book reopened, Ch.10 §10.2.1 Def.10.6 p279, range-restricted rules pp304–305 Props.10.6–10.8, Ch.11 Def.11.1 pp314–315 and §11.4 pp321ff; original SG-R03 three-pass review preserved. After independent arguments and experiments, ScholarGPT exact DOI records W1887871432 (2002, pp425–465, abstract confirms problem), W4250976236 (electronic year 2008 vs 2009 book edition), W4308531516 (SG-R05) checked. LS2/4/5/8/9 applied to actual source text and experiment; metadata not an independent mathematical proof. No added source lineages. SG05 approved no fresh individuals, ≤12 named families, ≤6 rule templates, ≤32 ground atoms. This first reference uses two explicitly fixed named domain elements, 3 unary and 2 binary symbols, 14 atoms, no functions/equality/type hierarchy/negative bodies/novel named constants; not full SG family. Rules with unknown head constants or fresh variables refused. Source range restriction is broader (can introduce previously absent *fixed individual markers*, but not fresh generic nodes). Our stronger fixed inventory is deliberate.

## 2. LS2 critical inquiry

1. Does every successful graph match justify asserting its consequent? No; rule, constraint and evolution use different semantic authority even when colored pattern identical. Inference is conditional deduction, constraint validates a view, evolution is possible state transition. A violation is not a new factual assertion or classical negation.
2. Does termination of productive insertion prove a saturation certificate? No. Need trace reachability AND closure under every admitted grounded substitution. Budget stop ≠ saturation. A closed superset may contain unsupported facts; a sound prefix may omit required consequences.
3. May conjunction in a rule head be split because it preserves ordinary Horn consequence? Not automatically if each atomic state change is subject to constraints. Source §7 explicitly warns of failure with constraints; fixture F12 exhibits it for SEC-style evolution, not ordinary SRC closure. Preserve grouped head as an authorized delta.

## 3. LS4 key concepts and source distinctions

Source colored SG (Def.5): label 0 nodes form valid hypothesis/trigger subgraph, label 1 conclusion/obligation/interdiction; ordered roles and shared frontier. SG = facts, SR = facts/rules without constraints, SGC = facts/constraints, SRC = inference plus constraints and restorability, SEC = evolution plus constraints and admissible path, SREC = inference/evolution/constraints. See SG-R07 §§3.3,5.1,6.1. Figure 8 text illustrates one colored Person–in–Office pattern interpreted as inference (all matching assignments) vs evolution (possible allocation); Figure 11 text illustrates redundant extra trigger and core semantics, not raw occurrence obligations; actual images not inspected. Positive constraint requires EVERY trigger projection to irredundant graph extend to whole pattern; negative forbids ANY complete pattern projection. Source §5.1/Def.10 and SG-R03 Def.11.1. Positive obligations on complete admitted named view used here, not arbitrary core computation. Positive failure may be repairable by facts derived through R; negative forbidden positive pattern persists under additive derivation. SRC allows restorable intermediate violations, SEC requires every visited state consistent including initial, SREC tests R-consistency at evolution boundaries. No assumption all repair operations monotone; no automatic deletion/revision authority. Inconsistent KB deduction guard differs from classical explosion.

## 4. LS5 structural mapping

Facts + typed rule body → ordered pattern matching → one shared substitution → grouped grounded head → exact new-atom delta and derivation witness → productive monotone closure → independent replay + all-ground-rule closure test → positive/negative constraint evaluation under declared view → eligible query or evolution decision. Separate graph operations (incidence, matching, indexing) from logical profile/authority (inference, validation, transition). Evolution selects enabled action under path guards rather than exhaustively asserting all alternatives. Contextual identity and scope constraints inherited as candidate requirements from SG04 MF-A-0130/0131/0134/0135/0136; no direct Alpha/Beta calculus equivalence.

## 5. LS8 mathematical reconstruction (fixed named finite profile)

### A. Grouped substitution and rule step

U finite set of allowed ground atoms, F⊆U, R finite range-restricted templates B→H, vars(H)⊆vars(B), constants in D fixed. One substitution θ:vars(B)→D used consistently across all argument positions and the whole head. Apply iff Bθ⊆F; next state F'=F∪Hθ, exact productive delta Hθ\F. Repeated variables unify; order cannot reverse; empty body with ground head uses valid empty substitution, not failure. F01–05 compare join-based enumeration with direct set oracle and guard malformed templates. Relation multiplicity collapsed in this representation; no claim occurrence equivalence or independent evidence count. Source Def.7 application and SG-R03 Def.10.6 use projection and frontier gluing in graph syntax; our atom profile reconstructs only corresponding positive fixed-inventory case.

### B. Least closure and progress

T(F)=F∪⋃_{r,θ:Bθ⊆F}Hθ monotone/inflationary. Iteration from initial F0 reaches least R-closed superset L because finite, by induction every stage contained in any closed superset of F0. Productive single firing adds ≥1 atom, at most |U\F0| such firings; any exhaustive productive scheduler ends at L (sound prefix contained in L, closed endpoint contains L). No bound on wasted matching/search time, arbitrary rule arity complexity, or infinite fresh witnesses. Source Props.11–12 finite expansion and polynomial derivation length assume bounded arity for complexity; full SG includes normal form and duplicate relation removal. In fixed propositional ground profile L equals intersection of models of F0 and ground Horn rules. F06 checks two opposite firing orders, independent simultaneous grounding oracle and trace, 256 fact sets; F07 enumerates all 64 interpretations of 6 unary atoms for each of 64 initial sets, checks intersection. Reuse MF-A-0002/0039–0043/0117/0123 rather than duplicate generic theorem.

### C. Exact saturation receipt

If target C is reached by a sound derivation from F0 then C⊆L. If F0⊆C and all ground rule instances satisfy Bθ⊆C⇒Hθ⊆C then L⊆C. Together C=L. Both necessary in this chosen exact receipt profile: A(a), A→B, B→C; prefix {A(a),B(a)} has sound receipt but not closed. A closed superset including an unrelated C(b) need not be derivable. Reuse MF-A-0042; P1 F08 rejects wrong grounded witness and wrong target, verifies zero/one step budget UNKNOWN, two steps saturated. Checker uses independently grounded rules but shares instantiation, input validation assumptions and signature; no arbitrary serialized decoder. No claim cryptographic or independent authored receipt.

### D. Constraint semantics and restorability

Fixed complete named view: positive constraint T→O satisfied iff ∀θ matching T ∃η extending θ matching whole T∪O. Negative constraint satisfied iff no match of T∪O. No trigger = vacuous positive satisfaction; empty trigger has exactly one empty match; empty obligation positive satisfied; negative with empty added interdiction forbids trigger itself. This follows directly from SG-R07 Def.10 and §5.1 (same source paper preserves core semantics for positive). In SG-R03 Def.11.1 prose about empty interdiction needs qualification: trigger still forbidden. In fixed named view with no merging, if L satisfies positive constraints, every violation on any derivable prefix has an extension in L, which can be reached from prefix; conversely a violation in L cannot be repaired by further admitted positive firings. Negative violation persists under additions, hence no restoration. Source SRC §6.1 applies with projections into irredundant graph; our fixed-view argument is not proof of full core-restorability theorem. F09/F10 all 256 A/B/R structures compare direct ∀∃ and forbidden pattern oracle; F11 rule vs constraint, empty cases, monotonic negative violation. Do not equate complete model or core with observed repository inventory. Source SGC deduction nonmonotone due validation gate even when fact entailment monotone. Query partial result may itself fail a constraint while KB is consistent (SG-R07 Def.11 note).

### E. Grouped head splitting counterexample (source §7, p452)

Initial F0={C(a)}. Evolution template C(x)→A(x)∧B(x); constraints A(x)⇒B(x), B(x)⇒A(x). F0 satisfies both. Grouped productive action adds A(a),B(a) atomically, reaching valid F1. Split actions C(x)→A(x), C(x)→B(x) have the same unconstrained least closure, by ordinary conjunction-head equivalence, but neither first action alone yields an admissible intermediate state. No consistent split path reaches F1. F12 explicit BFS over state sets checks group reachable states=2, split=1, equal unconstrained closure. This is a concrete witness for evolution/path semantics, not counterexample to positive Horn equivalence or arbitrary inference with restorability. Application to Audit Engine: candidate transaction grouping and validation-boundary obligations; not actual repo defect or design adoption. MF-A-0092/0094/0122/0124/0135 pertinent.

### F. Source complexity and textual qualification

SG-R07 Theorem 12 reports combined complexity with bounded relation arity and range-restricted rules: SR deduction NP-complete; SRC consistency/deduction Π2^P-complete; SEC/SREC deduction Σ3^P-complete. Theorem 14 negative constraints reduces SRC consistency to coNP-complete, deduction DP-complete, SEC/SREC deduction Σ2^P-complete. Subsequent summary prose (p457, after proof of Thm.14, accessible text) appears to say SRC consistency falls to DP, inconsistent with stated theorem (deduction DP). Flag for direct figure/table collation and proof check, not author-confirmed correction. Do not infer polynomial evaluation merely from bounded productive proof length or assign these complexity classes to our fixed 14-atom fixture. General undecidability from paper not independently reconstructed. Finite expansion of inference/evolution separately does not imply arbitrary combined SREC decidability (source §§6–7). No fresh witnesses admitted in current programme; source broader case remains research residual under MRB-001/005.

## 6. LS9 assumptions and limitations

Fixed complete named relational view D={a,b}; distinct domain elements chosen in experiment, not unrestricted unique-name assumption. No generic node core computation, label hierarchy, equality rules, constants introduced from outside D, fresh existential heads, negation-as-failure, functions, modal/province semantics, arbitrary updates/deletions or type refinement. Explicit distinction between input evidence and derived atoms. Rule identifiers, exact substitution, frontier and grouped head must survive mapping to actual carrier. Evaluation under a complete table doesn't establish completeness of extracted graph. Exhaustive finite grounding is only oracle within profile. SG-R07 figures/raw HAL copy not collated, complexity proof and all source variants not independently verified. Prior SG-R05 paper now accessible but full native proof obligations remain separate. No claim actual backend or production implementation.

## 7. Executed experiment

`SG05_P1_discriminators.py`, `SG05_P1_results.json`. Python 3.13.5 standard library. Two executions byte-identical JSON; fixed D=2, 14 possible ground atoms, ≤3 actual rule templates per valid case (invalid 7-template control), 12 named families. Join matcher and independent all-ground-rule simultaneous closure; explicit model intersection, constraint formula oracle, separate replay and saturation checker. Shared instantiation/validator means not independent authorship or mechanized correctness.

| Family | Checks |
|---|---:|
| F01 ordered roles | 256 |
| F02 shared binding | 256 |
| F03 repeated variable | 256 |
| F04 malformed rule rejection | 5 |
| F05 grouped head / empty substitution | 96 |
| F06 closure/schedule/replay | 768 |
| F07 finite least-model intersection | 64 |
| F08 sound prefix vs saturation / cutoff | 7 |
| F09 positive quantified obligation | 256 |
| F10 negative forbidden pattern | 256 |
| F11 validation vs inference and empty cases | 5 |
| F12 grouped vs split action path | 4 |
| Total | 2229 |

Dependent checks and reused finite structures, not independent samples. 64 initial fact sets in F05/F07, 256 in F06, 256 each F01–03/F09–10. F12 only one targeted constraint-path discriminator, not exhaustive state-system test. F04 includes range restriction, unknown constant, wrong arity, empty head and rule-count refusal. Empty head rejected by chosen rule grammar (tautological rule could be admitted in other profiles). No production tests; no new dependencies.

## 8. Provisional MF and OI records

| Local key | Scoped finding | Existing canonical routes |
|---|---|---|
| SG05-P1-MF01 | Grouped substitution and ordered frontier match | 0015,0019,0047,0116,0122,0136 |
| SG05-P1-MF02 | Fixed inventory least closure and productive scheduling | 0002,0039–0043,0123 |
| SG05-P1-MF03 | Derivation plus closure exact receipt | 0041,0042,0135,0025 |
| SG05-P1-MF04 | Quantified constraint satisfaction under declared core/view | 0052,0124,0115 |
| SG05-P1-MF05 | Restoration at closure in fixed named profile, negative persistence | 0123,0124,0042 |
| SG05-P1-MF06 | Same closure but different constrained evolution under head decomposition | 0092,0094,0122,0124,0135 |
| SG05-P1-MF07 | Source complexity/profile and operational authority boundary | 0025,0036,0117,0123,0135 |

Seven local candidates not seven novel canonical theorems; no permanent IDs or status promotion. 136 existing atomic candidates and 452 historical groups unchanged.

OI01 SG-R07 raw/figure collation, source complexity proof/prose discrepancy (MRB-010); OI02 full typed projection and frontier transport, generic core, marker/identity profiles (MRB-010, CRB-002); OI03 independent grounding/replay/closure receipts and serialized malformed data (MRB-010, OI-09/13/14); OI04 exact SRC restoration and constraint core correspondence, negative/positive empty cases (MRB-001/010, OI-15 C7); OI05 grouped evolution admission, transition guard vs inference, exact state paths (MRB-010, CRB-007, OI-05/07/15); OI06 resources, completeness, explicit unknown and general chase limitations (MRB-001/005/010, OI-02/03/06/08/11); OI07 cumulative reconciliation, actual source/consumer and adapter correspondence (MRB-010, CRB-002/004/007). Research groups only, no official OI allocation/closure. SG05 P2 target formal proof of closure and restoration, test exact rule/constraint admission and receipt without silent extension; P3 independent replay and negative/coverage receipts within existing bounds. SG-R05 supplemental source cycle separate; SG03 full proof correspondence not yet closed. Approach B, QF1–QF3 and S00 held; SG06 not initiated.
