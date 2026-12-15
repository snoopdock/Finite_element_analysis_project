# SUP12 follow-up — Lauer, Kosiol and Taentzer (2024)

Supplemental research only. Predecessor: [SUP12-B](SG-SUP12-B-substitution.md). Main-only documentation; no production adoption, stage1 write, official OI change, GROOVE or MDP resumption.

Source: Empowering model repair: a rule-based approach to graph repair without side effects—extended version, Innovations in Systems and Software Engineering 20, 597–618. DOI 10.1007/s11334-024-00587-w; supplied PDF SHA256 06d13ff296416266049a414b1fb3eb156b897c6f5271f804da5ac1671f25417a. ScholarGPT OpenAlex lookup confirmed W4404044210, published 2024-11-04, published version. Mathematical review uses supplied PDF, not metadata. Findings below are independent project qualifications, not author corrections.

## Scope and contributions

Definitions 3.1–3.3, 4.1–4.3: finite typed graph repair with injective node and edge morphisms; forbidden patterns and positive universal-existential extensions. Existential root can be encoded using empty P. No arbitrary Boolean/deep alternation guarantee. For positive c, IG(P,Q) comprises proper extensions of P included in Q, including Q. Count missing anchored intermediate patterns over all P matches. This is a combinatorial deficit, not minimum edit distance, probability, cost or semantic severity. Preserve exact pattern inclusions and occurrence multiplicity; do not silently quotient automorphisms. Four distinct optional labelled loops on one fixed node yield 15 missing nonempty subpatterns but four insertions suffice. Equivalent truth does not imply equal graduated score.

Define S_G(p) = {I in IG(P,Q): an injective extension of p to I exists in G}. Proposed normalized reading of Def. 5.5: each new P occurrence must satisfy Q; each surviving p must have S_G(p) subset S_H(tr p). For forbidden patterns no new P occurrence. This is stronger than preserving full satisfaction alone. Witness identity can change, but each replacement must extend the tracked prefix in the actual result. Distinct intermediate patterns may have distinct witnesses; do not assemble them into a full Q witness without checking Q itself. This is the restricted positive counterpart of SUP12-B; it does not prove Kosiol's general nested substitution obligation.

## L01 — Equation (3) literal domain counterexample

Printed p.603 Eq.(3) ranges over IG(P,G), whereas prose, Eq.(6), Def.4.3, Lemma 7.2 and Appendix A.1 use the constraint extension IG(P,Q). Visually checked the supplied page. Under the literal fixed-inclusion reading of Defs.4.1–4.2, Lemma 5.1 fails:

P is node a; Q adds a loop at a. G has nodes a,b with only b looped. H preserves a,b, deletes b's loop, adds fresh c and a loop at c. DPO span preserves a,b; no dangling issue. The only proper intermediate graphs between P and G are the two isolated nodes and those nodes with a loop at b. For p=a both extensions exist before and after. For p=b the isolated-pair extension exists before and after; the loop-on-other-node extension is false before and true after. New c satisfies Q. Thus literal Eq.(2),(3) hold, but nv increases from 1 to 2. Under intended IG(P,Q), b loses its loop extension and is rejected. This counterexample is conditional on the literal inclusion semantics, not an allegation that the intended theorem is false. Use corrected domain explicitly; no silent normalization. Eq.(6) also needs the same intermediate pattern bound across both operands and total tracked prefix.

Proof of corrected Lemma 5.1: injective track maps surviving P occurrences injectively into result occurrences. Their missing sets cannot grow, new occurrences contribute zero, deleted occurrences remove nonnegative terms. Strict improvement follows if a violating occurrence is deleted or one missing intermediate becomes satisfied without any lost satisfaction. This proves the numerical relation independently of Appendix A.1.

## L02 — Static conflict certificate is sufficient, not exact

Defs.7.1–7.7, Lemma 7.2 and Algorithm 1, pp.605–609: distinguish internal circular conflict-freeness, existence of a repair sequence, and directed conflicts between constraints. Edge c->d means a repair for c can compromise d. The check rules for P and the smallest enclosing graphs of I minus P are sufficient independence tests; failure to prove independence does not prove a semantic conflict. Algorithm 1 therefore constructs a conservative potential-conflict graph if all admitted derived rules are covered. An acyclic conservative supergraph suffices; a cycle is inconclusive, not unsatisfiability. Algorithm 1 printed flag conflict has no explicit reset; reset per ordered pair, and avoid treating conservative self-edges as actual internal conflicts. Keep proven conflict, proven absence and unresolved distinct. If a repair-rule family is not exhaustively covered, absent edges are not certificates.

## L03 — Termination requires strict progress at the chosen granularity

Defs.7.3–7.5: derived repair span tracks surviving elements across the entire sequence; no original P node deleted. Repair sequence begins at P and ends in a graph satisfying c; derived rule directly maintains c. A repair rule set has a sequence for every constraint. Theorem 8.1 and Corollary 8.1 require circular conflict-freeness, applicable repair sequences and finite graphs/constraint set. For concrete admitted macrosteps, prove that the selected violating P occurrence disappears or becomes fully satisfied and no new violating occurrence appears. Then number of violating P matches strictly decreases. Partial intermediate improvement alone does not establish that claim; use nv as alternate rank for steps with strict nv decrease. A macrostep certificate does not guarantee every intermediate graph preserves prior constraints. Either execute atomically in detached state and verify endpoint, or independently check every exposed step. No claim of automatic repair for arbitrary repository state.

For a topological order c1,...,cn, a lexicographic vector of natural-number deficits is a possible project ranking: earlier coordinates cannot increase and the selected coordinate strictly decreases; later ones may increase. Finite-dimensional lex order is well-founded. This is a proposed extension, not the paper's exact theorem. Unknown applicability, incomplete enumeration, user cancellation or exhausted budget must stop without declaring consistency. Termination does not imply completeness of a bounded planner or minimal repair.

## L04 — Evidence and implementation limits

Sect.9 prototype EMF/Henshin, automatically generated rules; positive constraints restricted to cases where P<-P->Q is a repair rule. Table 1: 100 nodes/90 edges, 56 steps,120 ms; 1000 nodes/917 edges,605 steps,10169 ms. Five reported sizes, no general complexity or repository scalability conclusion. Paper acknowledges possible exponential complexity and future incremental matching. No prototype execution or general proof mechanization performed here. Deleting the offending pattern can satisfy formal constraint while destroying desired content; separate remediation policy, protected elements, user approval, cost and evidence from logical validity.

## Bounded reproduction

Executed in JavaScript V8. The following self-contained script reproduces the literal Eq.(3) case and tests the normalized set-inclusion implication for a fixed anchor and four independent labelled optional loops. This is not a general DPO implementation.

```js
function subsets(a){return Array.from({length:2**a.length},(_,m)=>a.filter((_,i)=>m&(1<<i)))}
const G={v:["a","b"],l:["b"]},H={v:["a","b","c"],l:["c"]};
function ext(I,X,p){function rec(i,used){if(i===I.v.length)return true;let u=I.v[i];return (u==="a"?[p]:X.v).some(v=>!used.includes(v)&&(!I.l.includes(u)||X.l.includes(v))&&rec(i+1,[...used,v]))}return rec(0,[])}
const ig=subsets(G.v).filter(v=>v.includes("a")).flatMap(v=>subsets(G.l.filter(x=>v.includes(x))).map(l=>({v,l}))).filter(I=>I.v.length>1||I.l.length);
const rows=G.v.flatMap(p=>ig.map(I=>({p,I,before:ext(I,G,p),after:ext(I,H,p)})));
const Q={v:["a"],l:["a"]};
const nv=X=>X.v.filter(p=>!ext(Q,X,p)).length;
if(!rows.every(x=>!x.before||x.after)||!ext(Q,H,"c")||nv(G)!==1||nv(H)!==2)throw Error("counterexample failed");
let tests=0,maint=0,strict=0;const patterns=subsets([0,1,2,3]).filter(x=>x.length);const states=subsets([0,1,2,3]);const sat=s=>patterns.map(I=>I.every(x=>s.includes(x)));for(const a of states)for(const b of states){tests++;const A=sat(a),B=sat(b),d=A.filter(x=>!x).length,e=B.filter(x=>!x).length;if(A.every((x,i)=>!x||B[i])){maint++;if(e>d)throw Error("maintenance");if(B.some((x,i)=>x&&!A[i])){strict++;if(e>=d)throw Error("strict")}}}
console.log({rows,nv:[nv(G),nv(H)],tests,maint,strict,emptyMissing:sat([]).filter(x=>!x).length,edits:4})
```

Observed: 4 anchored checks (TT,TT,TT,FT); nv 1->2; 256 ordered pairs, 81 maintaining, 65 strict, zero implication failures; 15 missing patterns vs 4 edits. The tests do not establish completeness of static conflict analysis.

## Provisional architecture and continuation

Retain separate constraint semantics, anchored occurrence/extension evidence, graded deficit, concrete repair verification, static potential-conflict analysis, scheduling and decision policy. A graph library can supply relevant primitives without owning these semantics. Store original and replacement witnesses with tracked bindings, exact profile and snapshot. Do not equate aggregate improvement with local maintenance. Next: Lauer thesis, check intended Eq.(3) domain, rule family enumeration, repair sequence semantics and cyclic cases; then Fritsche et al. weakest application conditions. Keep the existing combined architecture provisional. L01–L04 are supplemental limitations, not official OI identifiers.
