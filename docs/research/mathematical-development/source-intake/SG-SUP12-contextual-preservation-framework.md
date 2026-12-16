# SUP12 synthesis A — Contextual preservation and correspondence

2026-12-16. Owner requested reconciliation, formal evaluation contracts and dossier. Supplemental main-only research; no new canonical MF identifiers, official OI disposition, frozen-count changes, production changes, GROOVE restart or M1d-B16 execution. Companion [contracts](SG-SUP12-semantic-evaluation-and-profile-contracts.md) and [dossier](SG-SUP12-mathematical-foundation-dossier.md). See [B-substitution](SG-SUP12-B-substitution.md), [KSTZ review](SG-SUP12-KSTZ-reconciliation.md), [Proposition4](SG-SUP12-Proposition-4-and-constraint-categories.md), [Lauer thesis](SG-SUP12-Lauer-2023-master-thesis.md), [Lauer 2024](SG-SUP12-Lauer-empowering-model-repair.md), [Fritsche 2026](SG-SUP12-Fritsche-2026-weakest-application-conditions.md). Local CP labels below are proposal/obligation labels, not official IDs.

## 1. Restricted working profile and interface

For proofs below fix finite typed directed multigraphs with distinct vertex/edge IDs and injective typed morphisms, finite nested Boolean conditions with base pattern P and existential extension a:P->Q (universal defined by negation or directly). No induced-subgraph assumption. A closed constraint over empty base uses unique empty match. For DPO use monic rule legs, valid match and complement, partial injective track tau. No extension of these arguments to nonmonic, term collapse, recursion, infinite conditions, arbitrary attributes or incomplete extraction without separate qualification. For HP2005 nonempty-base object satisfaction use its explicitly different object semantics (existential object clause quantifies all matches, universal some); preserve each evaluation layer, do not silently modernize. The R6-SG principal A/B/C representations and specialized term/DPO lanes remain separate.

Let evaluation point E=(profile, snapshot G, base P, binding p:P->G, evaluation mode, applicable external assumptions). Let V(E,c) be logical truth of condition c at E on complete admitted structure. Ext_G(p,a)={q:Q->G injective | q a=p}; existential uses any q satisfying body, universal all such q; empty sets give false/true respectively. For source-incomplete evaluation see companion contract. Context is typed one-hole syntax with the evaluation layer and binder tracked, not arbitrary substitution of an object-level sentence for match-level predicate. Graph identity, source occurrence identity, term equality, provenance and other existing identity lanes are not collapsed.

Common framework: specify the operation (formula replacement, context extension, graph rewrite, representation translation, or metric projection), the retained domain/binding, the correspondence and exact observation to preserve. Relations may be partial, many-to-one or one-to-many in other profiles; the ledger theorem uses partial injection only. Preserve/reflect are distinct directions. Equality of observations is not general equality of carriers or evidence. No universal preservation theorem asserted.

## 2. CP1 — Substitution of conditions in fixed context (HP2005 Lemma1)

If c,d have same typed base/mode and truth agrees at every evaluation point reachable at the hole in a fixed context, replacement preserves the context truth. Stronger sufficient hypothesis: agreement for all admitted host/binding pairs at that mode. Proof by induction from hole outward: negation/Boolean aggregation preserves equality, each enclosing quantifier retains identical extension domain and maps identical truth values, including empty domain; at root apply original object aggregation. Capture-avoiding binding transport and actual same scope required. For directional implication, positive contexts preserve implication and negative contexts reverse it; mixed polarity cannot assume a one-way theorem. Conditional simplification must establish its premise at the actual point. Replacement inside a metric/diagnostic observer requires independent observation law.

Counterexample from HP2005 review: two ordered same-type positions u,v; A asks loop at u, B at v. All ordered matches globally satisfy A iff all satisfy B by swapping positions, but exists ordered pair (A AND NOT B) is true in mixed loop host whereas replacing A by B makes it false. Conversely pointwise agreement on injective matches does not imply equality of nonempty-base HP2005 object clauses (A OR B vs identity existential wrapping) because root aggregation differs. Contextual implication/equivalence, not global truth alone, is required. This is a scoped qualification of unrestricted reading, not author-confirmed correction.

## 3. CP2 — Witness transport and substitution across host changes (KSTZ Lemma5/Prop4)

Given valid G->H with partial injective tau, a surviving prefix p has H-binding p'=tau p only if total. For one extension a:P->Q, a replacement q' must satisfy q'a=p' and the FULL suffix in H. It may be a different occurrence; structural compatibility does not entail suffix truth. Directed sufficient clauses: preserving true existential needs at least one valid replacement; preserving false existential needs no valid extension in H; preserving true universal requires all target extensions satisfy body (or coverage by old satisfying extensions with preserved truth); preserving false universal needs a target counterexample. Negation reverses direction. For truth equivalence for all nested conditions in a common syntax, a sufficient structural relation on evaluation points preserves atomic tests and has back-and-forth coverage of quantified extensions by related points recursively (induction on formula depth). This is sufficient, not necessary for a particular formula; no bijection required for Boolean truth. If only truth of one suffix needed, evaluate actual candidate rather than proving stronger structural relation. Deleted prefix is NOT a valid witness; classify outer occurrence removal separately.

KSTZ counterexamples retained: deletion of only unlooped node defeats existential no-loop condition; deleting link to unblocked x leaves linked y but y blocked by host context, whereas minimal overlap alone misses it. Passage of printed Def16 cannot certify Prop4; stronger Def15 is a sufficient route only within its premises. Proposed runtime exact test for universal outer constraint: V_H subset {tau p | p in V_G, tau p total}; verify full suffix and complete occurrence domain. Existential-root case binary. Not a new static guard valid across all hosts. Bounded actual endpoint re-evaluation does not settle general rule validity. Need future corrected static witness construction or proof of narrower sufficient conditions.

## 4. CP3 — Preserving graded satisfaction (Lauer 2023/2024)

Retain truth separately from diagnostics. Fix anchor p and proper intermediate extension set IG(P,Q) including Q. S_G(p)={I in IG: exists valid anchored extension to I}; scope each I and binding. Deficit f_G(p)=|IG minus S_G(p)|. For surviving p, S_G(p) subset S_H(tau p) implies nonincrease of f; strict inclusion decreases deficit. If new anchors all satisfy complete Q, they contribute zero; destroyed anchors remove nonnegative terms; injective track prevents double attribution. A strict removed violating anchor or gained intermediate at surviving anchor yields strict aggregate decrease, provided same active layer or earlier-layer preservation. Separate witnesses for different I cannot be merged without checking Q. Lauer thesis earlier-prefix guards must include universal i<=kmax and existential i<=kmax+1; direct endpoint prefix re-evaluation as fallback; earlier corrected T01 pointwise quantifier, T02 index bounds, T03 repair worklist and termination limitations remain. 2024 printed IG(P,G) vs intended IG(P,Q) (L01) remains qualified; correct domain before adoption. Under exact fixed layer semantics the lexicographic rank (remaining layer count, finite active deficit) provides strict descent only. A stuck state can be inconsistent. Neither score nor strict decrease grants removal authority. Representation-dependent truncation: equivalence of final truth does not imply equivalence of prefixes, score or witness. Coarse diagnostic projection may intentionally drop info; label coverage and no truth authority.

## 5. CP4 — Counting and transformation effects (Fritsche 2026)

For fixed exact occurrence semantics, V_G = failing outer embeddings and V_H likewise. Partition old failures into destroyed D, surviving repaired R_c and surviving still failing T; new failures into newly created I_p, surviving formerly valid I_c and images tau(T). With partial injective tau, nv_H-nv_G=|I_p|+|I_c|-|D|-|R_c|. Proof: disjoint union and bijection T->tau(T). Define positive benefit as repairs minus impairments; signed delta opposite. Direct sustainment iff no impairment (equiv above CP2 subset); direct improvement iff additionally at least one old failure gone. Deleted violations still mathematically removed, not automatic remediation credit. No claim for partial/ambiguous track or changed denominators. Exact ledger compares identity and event class, not only scalar net count.

For representation/condition substitutions, a bijection of admitted premise embeddings commuting with bindings and preserving truth gives count equality; to preserve the ledger across steps need before/after bijections commuting with partial track and preservation of domain (undefined on both sides), event classification and constraint profile. Bijections are sufficient, not necessary for accidental equal cardinality. A Boolean back-and-forth relation may identify many witnesses; it does not yield counts. Outer universal over P vs wrapper forall(empty,c) can preserve truth yet count 2 vs 1. Overlap classes preserve BOTH legs; canonical equivalent formulas cannot silently collapse multiplicities. Use indexed family or explicit multiplicity. For predictor compiler separately prove complete overlap partition, Shift and Left contextual correctness, count-preserving inverse-overlap transport and sound simplification under pinned hard assumptions. F01 printed duplicated disjunct and F02 contradictory source witness must be corrected and tested. F03 counting identity, F04 forbidden-pattern simplification scope, F05 greedy incompleteness remain open as implementation/general proof obligations. Disjoint supports can affect witnesses; never prune by edited intersection alone. Actual endpoint delta is independent of compiler proof.

## 6. Composition, evidence and boundaries

Preservation certificates are typed by observation and direction. Composition valid only where intermediate result, profile, context map and assumptions agree, and all required component guarantees compose. Truth relations (equal truth here or implication in declared direction) compose; count bijections compose if occurrence universe and bindings align; track-commuting maps compose if domains align. No claim that these compose across arbitrary category/profile changes. A certificate cannot elevate a weaker observation to a stronger one. Term graph substitution/narrowing challenge S02-C01 retained separately: noninjective collapse/GC, exact substitution vs unfolded equivalence; no transfer of monic ledger. Rensink noninjective FOL profile not interchangeable with monic matching. NAC context extension requires guard admissibility in addition to surviving boundary. Abstract overapprox state safety vs concrete violation requires separate witness/replay; no temporal theorem from local condition preservation.

Proof status: CP1 congruence, CP2 directional/recursive sufficient conditions, CP3 set-inclusion rank, CP4 ledger and commuting-bijection sufficiency are elementary project derivations within stated complete finite profile (not independently peer reviewed/mechanized). Counterexamples refute wider claims under specific readings. Open: general static witness certificate, HP source-version/mode transport, all dependent printed proofs, compiled AC exactness including count transport, any cross-representation operational equivalence, incremental coverage, repair-set/termination for cycles, term exact lifting, arbitrary attributes/recursive/infinite logic. No automatic qualification.

## 7. Executed finite sanity checks

See companion dossier for immutable scope; no production tests or generic DPO engine. Python 3, 2026-12-16. Script below deliberately checks small Boolean/finite occurrence models against independent completion or partition conditions. Context aggregation checks same tuple twice as a simple congruence sanity check, not an independent evaluator.

```python
from itertools import product, permutations
contexts=0
for n in range(5):
    for vals in product((False,True),repeat=n):
        for fixed in product((False,True),repeat=n):
            for op in (lambda x,y:x and y,lambda x,y:x or y,lambda x,y:not x,lambda x,y:(not x) or y):
                body1=tuple(op(x,y) for x,y in zip(vals,fixed))
                body2=tuple(op(x,y) for x,y in zip(tuple(vals),fixed))
                assert all(body1)==all(body2) and any(body1)==any(body2)
                contexts+=2
hosts=counter=0
for n in range(5):
    for loop in product((False,True),repeat=n):
        pairs=list(permutations(range(n),2))
        A=[loop[a] for a,b in pairs]; B=[loop[b] for a,b in pairs]
        assert all(A)==all(B)
        assert not any(b and not b for b in B)
        counter+=any(a and not b for a,b in zip(A,B))
        hosts+=1
valid=losses=0
for bx,by in product((False,True),repeat=2):
    before=not bx or not by; after=not by
    valid+=after; losses+=before and not after
assert losses==1
subsets=[frozenset(i for i in range(3) if n&(1<<i)) for n in range(8)]
IG=[s for s in subsets if s]; S=lambda g:{i for i in IG if i<=g}
maint=strict=0
for g,h in product(subsets,repeat=2):
    if S(g)<=S(h):
        assert len(IG)-len(S(h))<=len(IG)-len(S(g))
        maint+=1
        if S(g)<S(h):
            assert len(S(h))>len(S(g)); strict+=1
states=list(product((None,0,1,2,3),repeat=2))
V=lambda s:{i for i,x in enumerate(s) if x==0}
churn=0
for g,h in product(states,repeat=2):
    old,new=V(g),V(h); rp,ip=old-new,new-old
    assert len(new)-len(old)==len(ip)-len(rp)
    assert (not ip)==(new<=old)
    churn+=bool(rp and ip and len(rp)==len(ip))
assert (contexts,hosts,counter,valid,losses,maint,strict,churn)==(2728,31,22,2,1,27,19,32)
```

Observed: 2728 context aggregations, 31 hosts with 22 invalid global substitutions, 4 blocked-witness configurations with 2 valid replacements and 1 lost prior satisfaction, 64 intermediate host pairs (27 maintaining,19 strict), 625 ledger pairs (32 net-zero churn). Zero failures for stipulated corrected identities; no count of independent theorems or general proof. Partial-completion checks in companion contracts.
