# SG02-LR1 — Conceptual Graphs: formal representation and homomorphism (first pass)

Date: 2026-12-10. PASS 1 COMPLETE_WITHIN_SCOPE; SG02 unit not closed (P2/P3 pending). LS2/4/5/8/9. R6-SG owner-directed three-pass baseline, five provisional named fixture families of the twelve-family unit ceiling. No new core literature, production implementation, independent qualification, S00 or OI modification. GitHub and ScholarGPT returned internal errors in this turn; no fresh remote bibliographic record or repository commit. Reconciliation [SG01](SG01-three-pass-reconciliation.md) is local; last verified SG01 baseline a1163d11170729f24a7fd2a0d7b8052add252480. Current HEAD unknown; no MF IDs allocated. 

## 1. Evidence manifest

SG-R03 Michel Chein and Marie-Laure Mugnier, *Graph-based Knowledge Representation: Computational Foundations of Conceptual Graphs*, Springer ©2009, DOI 10.1007/978-1-84800-286-9. Exact uploaded 427-page PDF, SHA256 498a8fa8050f5e4957d3dd406cad161b9655baefdc9da31226178dd0df3c25f4. Targeted Ch2 §§2.1.1–2.2.3, 2.3.1–2.3.2, 2.5–2.6 (definitions, theorem statements and selected proof passages); Ch3 §§3.2–3.3, 3.5–3.6 (compatibility, coreference, normalization and homomorphism); Ch4 §§4.1–4.3 (model/first-order semantics, selected theorem proofs); Ch5 §§5.3.1–5.3.2 (relation homomorphism, query distinctions); Ch6 §§6.1–6.1.1 (output variants and partial mappings). Extraction covers PDF pp32–178; targeted passages, not complete verification of all pages or chapter proofs. Printed p26 = PDF p37, p31 = PDF p42, p87 = PDF p96, p136 = PDF p144. Rendered and visually inspected PDF p37, Figs2.3–2.4 and Def2.2. Other selected pages extracted, no claim all figures visually checked. Chapter boundaries vary; use printed section/definition as primary locator. 

SG-R02 Sowa, *Conceptual Graphs*, Handbook of Knowledge Representation (2008) Ch5, DOI 10.1016/S1574-6526(07)03005-2, exact supplied PDF SHA256 85c70ecd67109a7b6d4d33bbcad13f6b92af1c1b26d1250c648c2848d39f1fc8; reused pp214,223–226 (PDF243,252–255), Figs5.1,5.9–5.11 discussion; no new visual collation. SG01 source discrepancy City/Boston preserved. SG-R03 is specific BG/SG formalism, not every Sowa CGIF dialect, not complete Common Logic. ScholarGPT exact DOI lookup attempted but failed internally; metadata from actual book and prior intake. No alternative source used. 

## 2. LS2 critical inquiry

1. Does a graph match entail a proposition? Only a mapping satisfying the declared vocabulary, argument position and marker constraints (and relevant coreference conditions) gives the source theorem, in the source's positive existential conjunctive fragment. Arbitrary adjacency, structural subgraph isomorphism, type-label string comparison, or an independently guessed relationship does not. How will the operation contract bind graph, vocabulary, assertion status and exact query? 
2. What does matching two concepts to one target mean? Generic nodes represent existential witnesses, not necessarily distinct referents. Injectivity adds a distinct-node requirement absent from ordinary homomorphism. Neither match nor normalized graph establishes that all source occurrences can be merged in the canonical repository. How will a witness map preserve relation occurrences and source provenance? 
3. Which answer object is required? The authors distinguish yes/no, full mapping, induced image and distinguished-node answers (§2.2.3 pp34–35, Ch6 pp135–136). Multiple mappings can share an image or concept assignment. Which projection is safe for a selected consumer, and which counts/lineage are lost? No absence-as-false or external truth from a complete match search.

## 3. LS4 exact concept inventory

### Basic conceptual graphs (BGs)
Def2.1 pp22–23: vocabulary V=(TC,TR,I). TC finite poset with greatest universal concept type; TR finite poset partitioned by positive arities, different arities incomparable; I individual markers, disjoint symbol sorts; generic marker * is greatest in marker order, distinct individual markers incomparable. Concept label (type,marker) ordered componentwise (Def2.4). Optional individual typing and relation signatures discussed after Def2.1, not universal parts of Def2.2. A generic marker is not a shared variable identifier. BG G=(C,R,E,l), Def2.2 pp26–27, finite undirected bipartite multigraph; concept and relation sets disjoint, one numbered incidence for each argument of relation node, parallel incidences allowed for repeated argument. Source Fig2.3 play3 ternary; Fig2.4 wash has two incidences to same concept. No privileged node/root. Distinct relation nodes may have identical labels and argument lists. Our directed incidence storage convention r→c is a codec convention, not logical direction of the source predicate. General SG01 arity zero permitted abstractly; source BG uses positive arities. Do not change it to fit Alpha.

### Matching and subsumption
Def2.8 pp30–31: mapping π_C:C_G→C_H, π_R:R_G→R_H; each edge (r,i,c) in G maps to (π_R(r),i,π_C(c)) in H, and l_H(π(e))≤l_G(e) for every node e. Target labels may specialize source labels. Def2.9 G subsumes H iff homomorphism G→H. Read G as query and H as knowledge; H entails G under the qualified semantics. Mapping need not be injective, surjective or isomorphism; relation identity is not erased merely because existential logic ignores duplicates. Def2.12 mutual homomorphism gives equivalence, not occurrence equality. Theorem2.1 p38 gives unique up to isomorphism irredundant representative in each hom-equivalence class; source-reported proof, later qualification, no canonical byte serialization or destructive deduplication. Theorem2.5 §2.6 establishes NP-completeness of BG-homomorphism; not claim every restricted task is hard or that backend performance is criterion. 

### Simple conceptual graphs (SGs)
Defs3.8–3.10 pp66–67: compatible concept labels have at most one individual marker and compatible conjunctive types, with greatest lower bound; coref an equivalence relation on concepts, classes compatible and concepts with same individual marker belong to same class. Normalization Def3.20 pp71–72 merges each declared class, preserving relation argument positions and class glb. This is an explicitly declared referential constraint, not a heuristic merge by shared token/type. Conjunctive types and banned-type machinery in §3.2 need exact examination in pass2; no arbitrary GLB completion or unique-name assumption in actual world. Def3.21 pp74–75 defines coref-homomorphism on equivalence classes and relation nodes, retaining indexed incidence up to class. Theorem3.1 relates these mappings to normal-form homomorphism. Source individual-marker syntactic incompatibility must not be overread as universal semantic inequality: Def4.1 maps each marker into D without requiring injectivity. Model assignment may identify concepts absent explicit coref. A semantic normalization view must preserve mapping to original occurrences if audit obligations require it.

## 4. LS5 structure mapping and proof obligations

Vocabulary → validated BG/SG → normal/coreference view where appropriate → homomorphism problem → mapping witness → independent applicability check → scoped logical entailment under declared interpretation → separately bound source evidence and consumer admission. Distinguish record graph, concept/relation occurrence IDs, marker, model referent, and physical key; tagged storage from SG01 P3 is a candidate codec, not a BG proof. Do not reuse source node occurrence identity as denotation equality. A/B/C portfolio: direct edge sufficient for restricted binary record operations; incidence graph preserves n-ary role and distinct relation occurrences; scoped graph needed for negation/binding beyond positive SG. Ordered hypergraph/concept-only map is a further view, not necessarily a new authoritative graph. No performance competition or universal model. 

Model semantics Def4.1–4.4 pp84–86: nonempty domain D, each concept/rel predicate interpreted as set of tuples of declared arity, order means subset inclusion; markers interpreted by elements, conjunctive type by intersection. Assignment alpha maps concepts to D, equal on coref classes, individual concept respects marker, types and ordered relation tuples satisfy predicates. H entails G iff every vocabulary model with satisfying assignment for H admits satisfying assignment for G. 

Logical mapping Def4.6–4.7 pp89–91: type order expressed by universal inclusion axioms Φ(V); one term per coref class (constant if individual marker, fresh variable otherwise), concept unary atoms, relation atoms with indexed arguments, existential closure of conjunction. In particular Phi of original and normalized graphs are equivalent in relevant vocabulary, not source-occurrence equal. Theorem4.3 p92: G→H iff Φ(V),Φ(H) ⊨ Φ(G), H normal, same vocabulary and source SG fragment. Theorem4.2 for coref-homomorphism. Positive fragment only; theorem not authority over source truth, negation, equality extensions or general rules. 

Proof skeleton (source Lemmas4.1–4.2): soundness compose satisfying assignment of H with π_C; marker compatibility, ordered incidence and subtype inclusion ensure each query atom; coref preserved. Completeness via canonical model of normal H (Def4.5 p86), domain C_H plus fresh element z, absent markers interpreted at z, predicate interpretations generated by label upward closure of graph facts. An entailment requires a satisfying assignment in this model, which identifies permissible concept images and matching relation occurrences. Source domain convention important: z not in concept predicate extensions, so missing named individual is not automatically witnessed. Def4.5 explicitly includes z, whereas illustrative example p87 lists only a,b,c,d,e; record discrepancy in exposition, not silently remove extra domain element in general construction. The selected algorithmic profile will need to test absent marker, empty graph and exact type convention in P2. This is a source-guided proof sketch, not independent qualification of all assumptions (including conjunctive/banned types). 

Ch5 §5.3.1 pp119–120: relation-homomorphism and BH-homomorphism correspond under stated flat vocabulary/no isolated node restrictions for reverse reduction; isolated entities and twin relations matter. Ch6 §6.1 pp135–136: full BG mapping, relation-only mapping (isolated concepts need separate treatment), concept-only hypergraph view. Def6.1 pp136–137: partial homomorphism satisfies induced relations whose arguments all assigned. Proposed later reference: enumerate label-compatible target candidates; depth-first assign concept nodes, preserve repeated arguments; prune only when fully instantiated ordered relation has no compatible witness; independently verify total map and exact relation occurrence witness; distinguish full mapping enumeration from distinct concept projections. Finite bound at most |CH|^|CG| concept assignments and at most |RH|^|RG| relation assignments per concept assignment (zero cases explicitly handled in P2). Actual time/step bound and cutoff need predeclared in P3. At most six query vertices and twelve graph vertices, max twelve named fixture families. No solver framework selected. 

## 5. LS8 fact check / preliminary finite discriminators

- Source Def2.8 target ≤ source, not reverse; F01. Generic source maps to individual target; fixed individual source marker cannot map to arbitrary generic target. 
- Noninjective homomorphism can be valid when two existential variables have same value; F02. Does not prove source IDs equal or guarantee target entity count. 
- Positional incidence matters; F03. Relation argument permutation valid only under separately justified symmetry. 
- Witness multiplicity and projection differ; F04 has two full relation occurrence choices and one concept assignment. Counts not independent evidence. Reuse MF-A-0021 and MF-A-0009. 
- Sowa §5.3 p226 join of distinct mouse witnesses specializes; F05 uses disjoint predicate extensions. Same as LR2/LR3 and existing MF-A-0049; no new source theorem. Detach weakening may be logical consequence; a candidate join alone is not. 
- Irredundant representative uniqueness is up to isomorphism, not source identity. Full equivalence proof and core construction deferred to SG02 P2 if needed, not assumed by matcher. 

Five provisional fixture groups of twelve cap; executed simple Python standard-library enumeration, not full validated BG/SG implementation or independent relational oracle across all cases. F05 a direct set-theoretic oracle; F01–F04 manual expected results. Type order only explicit two concept subtype pairs and one relation subtype pair; no transitive hierarchy, top, coref normalization, full schema validation or adversarial input handling. All inputs stipulated finite. No model/repository invocation. Fixture IDs reused in later passes, not counted as fresh corpus. 

```python
from itertools import product
# Five provisional discriminator families, reusable in SG02 P2/P3 (not a complete matcher).
# Source graph maps to target; tuple order, type order and marker constraints explicit.
le=lambda a,b:a==b or (a,b) in {('Child','Person'),('Car','Object')}
rel_le=lambda a,b:a==b or (a,b)==('owns','relates')
def maps(q,h):
    qc,qr=q; hc,hr=h
    assert len(qc)+len(qr)<=6 and len(hc)+len(hr)<=12
    ans=[]
    for vals in product(hc,repeat=len(qc)):
        m=dict(zip(qc,vals))
        if not all(le(hc[m[x]][0],t) and (mark=='*' or mark==hc[m[x]][1]) for x,(t,mark) in qc.items()):continue
        opts=[[j for j,(s,b) in enumerate(hr) if rel_le(s,r) and tuple(m[x] for x in a)==b] for r,a in qr]
        for rr in product(*opts):ans.append((m,rr))
    return ans
Q=({'x':('Person','*'),'y':('Object','*')},[('relates',('x','y'))])
H=({'a':('Child','Paul'),'b':('Car','*')},[('owns',('a','b'))])
assert len(maps(Q,H))==1 and not maps(H,Q)
print('F01 type direction and marker: PASS',maps(Q,H))
Q2=({'x':('Person','*'),'y':('Person','*')},[('knows',('x','y'))])
H2=({'a':('Person','*')},[('knows',('a','a'))])
assert len(maps(Q2,H2))==1 and len(set(maps(Q2,H2)[0][0].values()))==1
print('F02 non-injective homomorphism: PASS',maps(Q2,H2))
Q3=({'x':('Person','Paul'),'y':('Person','Mary')},[('knows',('x','y'))])
H3=({'a':('Person','Paul'),'b':('Person','Mary')},[('knows',('b','a'))])
assert not maps(Q3,H3)
print('F03 role order: PASS')
H4=(H[0],H[1]*2); ws=maps(Q,H4)
assert len(ws)==2 and len({tuple(m.items()) for m,r in ws})==1
print('F04 witness count versus projected assignment: PASS',len(ws),1)
# independent finite predicate oracle: shared vs separate existential requirements
D={0,1}; P={0}; R={1}
assert bool(P) and bool(R) and not bool(P&R)
print('F05 separate witnesses do not justify join: PASS')

```

Actual output:
```text
F01 type direction and marker: PASS [({'x': 'a', 'y': 'b'}, (0,))]
F02 non-injective homomorphism: PASS [({'x': 'a', 'y': 'a'}, (0,))]
F03 role order: PASS
F04 witness count versus projected assignment: PASS 2 1
F05 separate witnesses do not justify join: PASS
```

## 6. LS9 assumptions and research boundaries

Fixed vocabulary and order, exact arity/roles, no function terms, positive existential conjunction, compatible declared coref, normal target where theorem requires, finite graph inventories, nonempty semantic domain. No unique name or different generic witness assumption; no unauthorized coref inference or destructive deduplication. Logical theorem requires admitted interpretation and premise, not merely a graph with matching label. An unmatched query can establish failure of matching in a fully examined declared finite graph, or non-entailment in the qualified canonical-model profile, not false in actual world. Timeout/cutoff remains unknown. Distinguish assertion content from source fact, and actual typed physical graph relation from abstract BG. 

## 7. Candidate and backlog routing (local, no numeric allocation)

- SG02-P1-C1: full occurrence BG homomorphism versus concept-only projection. Existence equivalence for fixed normal typed incidence profile when relation witness choices exist independently; mapping count is sum over concept maps of product of compatible relation occurrence counts. Need precise profile, empty product convention, isolated concepts, repeated arguments, duplicate relations, independent oracle and proof. Compare MF-A-0015/0017/0020/0021, MF-A-0009 before allocating. 
- SG02-P1-C2: coref normalization and class homomorphism correspondence with explicit label GLB compatibility; distinguish model equivalence from occurrence recoverability. Source Thm3.1/Property4.1; prove selected fragment in P2, compare MF-A-0004/0055/0056/0060/0062. 
- SG02-P1-C3: soundness/completeness on selected finite positive conjunctive existential profile via assignment composition and canonical countermodel. Refine MF-A-0001/0008/0013/0020/0049, not claim all first-order logic or new theorem. Exact vocabulary axioms and empty/absent-marker cases P2. 
- SG02-P1-C4: bounded matcher proof, pruning preserves solution space, independent witness checking and exhaustive/cutoff distinction. Reuse MF-A-0025/0043, possible new operation-specific formalization only after P2/P3 and live register. 

MRB-010 selected actual carrier/codec/query/witness correspondence mandatory; MRB-001 richer quantified, negated and equality logic outside selected scope; MRB-005 fresh existential heads/full saturation beyond SG05 limits; CRB-002 referent resolution/ontology alignment, CRB-004 general scientific/program meaning, CRB-007 migration held. Full irredundant core algorithm, general hom-equivalence complexity and optimization, full CSP arc-consistency/forward-checking, full conjunctive query containment and arbitrary typed ontology not necessary for first selected reference; narrow if needed, route existing backlog. No capability admitted with essential proof deferred. 

## 8. Stop and handoff

Pass 1 conceptual source examination complete within scope; SG02 remains OPEN. Pass 2 to examine exact label order and type hierarchy including banned types/GLB, coref quotient and canonical model proof hypotheses, marker absence and noninjectivity, hom-equivalence versus isomorphism, formal witness count/projection theorem and selected match contract. Pass 3 to implement one independently checked bounded search and relational oracle, with malformed/unsupported inputs, repeat slots, absent marker, isolated node, duplicate occurrences, coref/normalization and cutoff controls using at most twelve named families total. Additional pass only for specific unresolved required question. No SG03 before appropriate closure; no migration/QF/S00. GitHub reconciliation and ScholarGPT bibliographic confirmation pending access; preserve exact LR1–3 and local supplements. Do not claim committed or independently qualified.