# SUP12 follow-up — Lauer (2023) master's thesis

2026-12-16. Supplemental research only; main documentation, no stage1 write, production adoption, official OI disposition, GROOVE or MDP resumption. Predecessor: [SG-SUP12-Lauer-empowering-model-repair.md](SG-SUP12-Lauer-empowering-model-repair.md).

Source: Alexander Lauer, Rule-based Graph Repair using Minimally Restricted Consistency-Improving Transformations, Philipps-Universität Marburg, 19 July 2023, arXiv:2307.09150v1 (posted 18 July), https://arxiv.org/abs/2307.09150v1. Supplied 83-page PDF SHA256 a4c9d0c99b85d1019f954079b093853fba5d5ace61568ecb2bc2954ff3bd4b6e. ScholarGPT native arXiv lookup confirmed author/title/version. Printed pages cited below (PDF page = printed page +1 from p. 31 onward); visually verified pp. 31–32, 69–70. Related source: Kosiol et al., Sustaining and improving graduated graph consistency, Science of Computer Programming 214 (2022), 102729; https://www.danielstrueber.de/publications/KSTZ21.pdf. Next source: Fritsche et al., Using weakest application conditions to rank graph transformations for graph repair, LMCS 22(1:10), 2026, https://doi.org/10.46298/lmcs-22(1:10)2026. Findings are project qualifications, not author corrections.

## Contribution and scope

Defs. 2.8–2.10, 3.2–3.7: finite typed directed multigraphs, injective morphisms, DPO transformations, alternating quantifier chains with terminal true/false and no branching Boolean connectives. An existential-root chain can acquire an identity universal prefix with unchanged truth; this does not canonicalize a graduated score. Truncation at existential layers uses true, at universal layers false. For an inconsistent graph, largest satisfied layer kmax is odd (including -1). Even satisfied truncations imply full satisfaction. This is a syntactic-prefix measure, not distance, probability or semantic importance.

Defs. 3.12–3.17: proper intermediate extensions include the full extension, exclude the base. Count missing anchored intermediate witnesses at the first unsatisfied pair, using zero for earlier and infinity for later layers. Counts intentionally include occurrences irrelevant to the globally chosen witness (discussion after Lemma 3.16, p.29); do not conflate potential progress with relevance to a specific proof. Maintain truth evaluation independently.

Theorem 3.2: if each accepted macrostep satisfies Definition 3.17, strict descent admits the independent ordinal/lexicographic proof: rank (nl(c)-1-kmax, active finite nv), with rank (0,0) on satisfaction. A larger kmax decreases first component; same kmax requires strict decrease of second. Finite chain, finite host and intermediate set. This proves no infinite strictly increasing sequence; finite maximal sequence need not end in a consistent graph unless a progress/applicability premise holds. The theorem's proof phrases eventual satisfaction too strongly absent such a premise. No runtime bound follows from this argument.

Chapter 4: overlap-based application conditions, general and basic rules, derived rules and shifts. Guard generation is a potentially useful sufficient precondition compiler, not an exact semantic oracle or proof of minimum edit cost; derived rules need equivalence of concrete application and match translation. The thesis acknowledges restrictions and potential overlap reductions (pp.78–80). No practical implementation/scalability evidence in the thesis (future work p.79).

## T01 — Eq.(3.1) scope, Theorems 3.3–3.4

Printed p.32 conjunction is not explicitly scoped around the full implication, and C' is used in the consequent. Prose clearly intends pointwise preservation of each intermediate extension. Under weaker reading (all intermediates satisfied implies preservation), counterexample in injective typed DPO: anchor one A node, target adds separately typed loops x,y; host G has x only. IG contains x,y,xy. Delete x with node preserved -> H has no loops. Largest satisfied layer stays -1, deficit 2->3; weak antecedent false, no new anchors, earlier guards vacuous. Swap x for y -> J; deficit 2->2, one missing extension repaired but another lost, hence weak direct increase does not imply strict increase. Both transformations are legitimate DPO loop edits, and each extension has unique typed embedding. Do not allege failure under the intended pointwise binding.

Correct form: for every surviving anchored match p, S_G(p) subset S_H(tr p), where S contains intermediate extensions with an anchored injective witness. New anchors must have complete extension, destroyed anchors remove nonnegative terms. This proves local nonincrease; a strict repair witness proves strict gain provided the earlier satisfied prefix is preserved. This is related to but distinct from the 2024 Eq.(3) domain error. Preserve actual contextual bindings and do not infer a full witness from separate partial ones.

## T02 — Literal bounds in Eqs.(3.3)–(3.4), Lemma 3.19

The prose requires no new universal C_i with i <= kmax and no deleted existential C_i with i <= kmax+1; the printed formulas use i < kmax and i <= kmax respectively (p.32). Universal graph indices are odd; existential graph indices are even (p.20). Earlier proof p.33 reverses these parities. Independent counterexample: C0 empty; C1 one A; C2 adds B and edge x:A->B; C3 adds loop y:A->A. Constraint forall C1 exists C2 forall C3 false. Unique typed A,B, G=C3. All A have an x-linked B, but that witness has y; kmax(G)=1. Delete x (DPO preserves all nodes and y), H lacks C2. kmax(H)=-1. Eq.(3.1) true at terminal false, Eq.(3.2) holds (no new C3), Eq.(3.3) empty, Eq.(3.4) tests only C0. Hence literal definition admits loss of a satisfied layer, contrary to Lemma 3.19 and Theorem 3.3. Correct both bounds to prose (include C1 and C2 for k=1) and audit dependent proofs/compiled conditions. Alternative project admission: explicitly re-evaluate cut_k(c) at endpoint as well as tracked local deficits. For inconsistent source, corrected occurrence restrictions suffice by quantifier induction: no universal occurrence newly enters the prefix, all old existential witness occurrences survive, tracked restrictions commute; transport witnesses recursively. This is sufficient, deliberately conservative, not necessary. No general mechanized proof performed.

## T03 — Algorithm 2, negative-terminal handling and worklist

Printed p.70 line 3 uses H before initialization; the body operates on G at start. Even after normalizing H=G and giving terminal false its natural semantics, lines 5–10 sample binary r before checking available alternatives. For a single forbidden typed A->B edge, nl=1, kmax=-1, sole repair sequence deletes that edge, conflict graph one node and no inter-layer cycle. If r=1, code attempts nonexistent C2 (kmax+3), despite eligible deletion C1. Def.5.5 also uses satisfaction at index k for terminal C_k beyond the cut domain; normalize to the intended terminal condition before asserting repair-set membership. Thus the literal pseudocode is not an executable total algorithm, even for this elementary intended supported case. Select only from applicable certified alternatives, handle absent alternatives explicitly, and define terminal case without accessing nonexistent subconditions.

Lines 8/11 and 18/21 appear reversed relative to surrounding prose (pp.68–69): deletion repair needs lost existential witnesses of surviving anchors; insertion repair needs newly created universal anchors. A sequence may combine edit types, so calculate both kinds of actual deltas, not an assumed branch signature. Revalidate tracked worklist items, recompute if empty while prefix is false, and log explicit no-progress/unknown status. Theorem 5.5's intended argument uses finite acyclic conflict propagation. A finite set at each iteration does not by itself prove termination. Candidate proof: use a finite-dimensional lexicographic vector of outstanding certified obligations ordered by conflict DAG, each replacement consumes a valid obligation and creates only finitely many strictly downstream ones (or decreases the global active rank). Need prove coverage, absence of stale obligations, no recreated same-rank obligations and endpoint prefix restoration. Do not certify theorem for repaired algorithm until obligations discharged. Theorem 5.6 depends on 5.5. Do not conclude that cyclic dependencies imply nontermination or unsatisfiability; they only defeat this sufficient proof scheme.

## T04 — Architecture / policy

Retain previous provisional combined architecture. Add representation profile, full truth + anchored quantifier proof tree, layer and intermediate deficit profile, repair macros and track evidence, application-condition compiler, conflict graph with proven absence / potential / witnessed edge distinction, scheduling with verified rank and stop statuses. Keep remediation selection, protected evidence, scientific correctness and cost external to logical repair. Check macro endpoint and each externally visible step if intermediate states are published. Constraints: hard scientific/dependency/provenance invariants; structural well-formedness; positive existence/cardinality; forbidden patterns; nested alternating conditions; arbitrary Boolean combinations (general evaluator, not certified by this algorithm); soft preferences/decision costs. Scope unsupported attributes, arithmetic, semantic entailment and numerical checks to their own solvers; no automatic conversion to graph truth. No single library or final architecture chosen. Conflict DAG for ordering distinct from actual dependency graph and execution state graph.

## Bounded checks (executed Python 3; no DPO library or prototype run)

```python
from itertools import combinations, product
def powers(s):
    return [frozenset(c) for n in range(len(s)+1) for c in combinations(s,n)]
P=frozenset({'A'})
Q=P|{'x','y'}
IG=[i for i in powers(tuple(Q)) if P<i<=Q]
def sat(h): return {i for i in IG if i<=h}
def nv(h): return len(IG)-len(sat(h))
assert [nv(P|{'x'}),nv(P),nv(P|{'y'})]==[2,3,2]
counts=[0,0,0,0,0]
for g,h in product([P|s for s in powers(('x','y'))],repeat=2):
    if Q<=g: continue
    counts[0]+=1
    old,new=sat(g),sat(h)
    weak=old!=set(IG) or old<=new
    if weak and nv(h)>nv(g): counts[1]+=1
    if weak and new-old and nv(h)>=nv(g): counts[2]+=1
    if old<=new:
        counts[3]+=1
        assert nv(h)<=nv(g)
        if new-old:
            counts[4]+=1
            assert nv(h)<nv(g)
assert counts==[12,2,2,8,5]
C1=P; C2=P|{'B','x'}; C3=C2|{'y'}
g=C3; h=g-{'x'}
def trunc(s):
    return [True,not C1<=s,not C1<=s or C2<=s,
            not C1<=s or (C2<=s and not C3<=s)]
def kmax(s): return max(i-1 for i,v in enumerate(trunc(s)) if v)
assert [kmax(g),kmax(h)]==[1,-1]
assert not(C3<=h and not C3<=g)
assert C2<=g and not C2<=h
assert {r:('delete C1' if r==0 else 'undefined C2') for r in (0,1)}[1]=='undefined C2'
```
Observed 12 ordered inconsistent-source pairs, 2 weak maintenance failures, 2 weak strict failures; 8 corrected maintenance, 5 corrected strict, zero failures under corrected subset condition. Prefix truncations [true,false,true,false] -> [true,false,false,false]. Branch 0 deletion, branch 1 undefined successor. This is finite fixed-type pattern evidence, not a general DPO implementation or proof of complete repairing-set synthesis.

## Disposition and next step

Accept the ideas of layer-specific graded progress, partial witness evidence, rule-specific conservative guards, internal and inter-constraint conflict analysis. Qualify formulas and algorithm as above. T01–T04 proposed research limitations, not official OI identifiers or final architecture. Next examine Fritsche et al. (2026) for weakest application conditions and predicted repair gain, then reconcile the substitution obligations and mathematical foundation; no expansion into GROOVE.
