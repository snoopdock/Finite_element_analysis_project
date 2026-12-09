# S08-B/B2-LR1 — Truth maintenance, grounded support and retraction correspondence

**Date:** 2026-12-09. **Disposition:** ACCEPTED_WITHIN_SCOPE — bounded research-only maintenance reading unit. Owner authorized R5 B2 with LS2/4/5/8/9, small source set, prior PE and B1 reuse, no implementation. Main 6205e7606d3daf736b43d86104ba13ea3c2b1df0; read-only stage1 backlog checkpoint 852c460db181c270e21f7e271c685310ab9de2b9. B3 not started. No production changes, S00, official OI disposition or independent mathematical qualification.

## 1. Selection and evidence manifest
R5 core U27, U29, U30. ScholarGPT OpenAlex queries 2026-12-09: "Jon Doyle A Glimpse of Truth Maintenance 1979" (first 5 of reported 46), "Johan de Kleer An assumption-based TMS 1986" (first 5 of 114), "Stanojevic Vranes Velasevic Using truth maintenance systems a tutorial 1994" (one of 1). No exact source among returned results; exact DOI lookups for U29 W2147096558 and U30 W2060463284 confirmed. U27 official IJCAI record and DBLP corroborate. Counts service-reported, not screened unique studies. No expanded corpus. U28/PE-29 reference only, same lineage as U27, not independent corroboration or new fourth reading. Prior PE-28/30/09 full examinations reused; U21 and AGM reserved B3.

| Source | Bibliography | Actual source scope |
|---|---|---|
| B2-R01 | Jon Doyle (1979), A Glimpse of Truth Maintenance, IJCAI pp232–237, [official record](https://ijcai.org/proceedings/1979/51), [PE-28](primary-examination/PE-28-U27-a-glimpse-of-truth-maintenance.md). | Exact mounted 0051.pdf, 3121032 bytes, six pages, SHA256 94610343fc15ce9f2a33fcbb0c2eb292b2882aed461bf24529bd31c193ab6b86. Layout text extracted and targeted pp232–234,235–237 reopened; p234 rendered and inspected. No new complete visual collation. |
| B2-R02 | Johan de Kleer (1986), An assumption-based TMS, Artificial Intelligence 28(2),127–162, [DOI](https://doi.org/10.1016/0004-3702(86)90080-9), [PE-30](primary-examination/PE-30-U29-an-assumption-based-tms.md). | Exact mounted An assumption-based TMS -- Johan de Kleer;.pdf, 1814182 bytes, 36 pages, SHA256 5f6ace7fea314f990a195dfca057f90e183721f8d6d65eb445ef05cc0b05a9aa. Layout extracted, §§4.2–4.3,4.7–4.9 targeted, p145 rendered and inspected. No external byte collation or original LISP execution. |
| B2-R03 | Mladen Stanojević, Sanja Vraneš, Dušan Velašević (1994), Using Truth Maintenance Systems: A Tutorial, IEEE Expert 9(6),46–56, [DOI](https://doi.org/10.1109/64.363270), [PE-09](primary-examination/PE-09-U30-using-truth-maintenance-systems.md). | Exact Library file Using truth maintenance systems_ A tutorial.pdf, reported 1272207 bytes. Direct indexed excerpts pp46–47,50–52,55; images pp46,47,51,52,55 inspected. No newly materialized bytes/hash; prior PE-09 full examination and hash retained. Extraction imperfect, no new full-page collation. |

## 2. B2-R01 — LS2/4/5/8/9
**LS5:** limited information → recorded reasons and noncircular proofs → SL/CP justifications → default choices → dependency-directed backtracking/nogoods → scheduling example.
**LS4:** node IN/OUT describes availability of valid reasons, not truth/falsity (p233); SL includes inlist and outlist, empty lists premise, empty outlist ordinary monotonic deduction (p234). Different justifications are alternatives, each full inlist conjunctive. CP records hypothetical dependency discharge. Assumption in Doyle means selected well-founded nonmonotone reason; not identical to de Kleer's decision token. DDB traces selected support to assumptions and adds reason to invalidate one justification.
**LS2:** (1) Does OUT prove explicit negation? No. (2) Does cyclic support justify belief? Not without grounded reason. (3) Does revoking one selected justification remove a conclusion? Not if another valid grounded reason remains; need reconsideration. 
**LS8:** p234 visual confirms SL/CP structure and conditional in/out hypotheses; pp235–237 describe maximal selected assumptions, nogood and culprit mechanism. Source says contradiction marking by problem solver; no universal optimal repair, general convergence or automatic truth test. PE-28/29 recorded boundary and default limitations, retained; no additional signed-default model sweep. Our positive frontier theorem is narrower than source's signed system. CP/default and source meeting example not executed anew.
**LS9:** external solver supplies semantically licensed reasons and contradiction detection, current context/selected proof fixed; outlist means lack of acceptance, not classical negative. Reconsider alternative reasons and preserve residual authority. General signed cycles may have no or multiple founded states. 
**Extraction:** MF-A-0066/68/70; earlier MF-A-0041 and MF-A-0061 retained.

## 3. B2-R02 — LS2/4/5/8/9
**LS5:** context definitions and labels (§4.2–3) → environments and lattice → update algorithms (§4.7) → complexity (§4.8) → defeasibility and destructive retraction (§4.9). 
**LS4:** assumption token versus datum; environment subset of assumption tokens, consistent context closure; label consists of minimal consistent supporting environments; nogood is forbidden assumption combination. AND = unions of one support per premise, OR = alternative support union, minimize and remove nogood supersets. Different from chosen current-context proof. 
**LS2:** (1) Is an empty label evidence of falsehood? No, it lacks consistent support relative to current inventory. (2) Can destructive retraction be computed solely from pruned labels/nogoods? No, §4.9 explicitly warns previously subsumed nogoods and labels must be restored. (3) Does a finite assumption set guarantee practical efficiency? No; possible environment count exponential, output antichains can be exponential. 
**LS8:** §4.3 sound/complete/consistent/minimal invariants checked. p145 rendered text states unrestricted membership equivalence; qualify to consistent E, since pruned labels cannot describe arbitrary inconsistent derivability. Same p145 sole-consequent absence inference qualified in PE-30 MF-30-04: alternative justification can still support datum; not automatic negative. §4.7 intersection of antecedent contexts gives a single justification's contribution, not necessarily equality with total head contexts when other reasons exist. Source explicitly warns consistency/completeness may fail until update terminates. §4.9 distinguishes guarding by extra assumption and marking it contradictory from deletion as if justification never existed. Removing a nogood can restore more-specific ones and globally change filtered labels. Our raw retention/positive reset reconstruction addresses a restricted exact fragment, not author's optimized implementation or proof of efficiency. Prior scheduling example source discrepancies and companion papers not reexamined. 
**LS9:** fixed complete admitted positive rule and assumption inventory, explicit bottom rules, finite token universe, productive fair propagation, separate context/authority. Source broader calculus, defeasible guards, lazy contradiction propagation and direct retraction not all transferred. 
**Extraction:** MF-A-0063..0067/0069; MF-A-0003 selected and developed, no duplicate membership theorem.

## 4. B2-R03 — LS2/4/5/8/9
**LS5:** search and architecture (pp46–47 Figs1–2) → CSP/planning examples → JTMS, ATMS, LTMS mechanics (pp49–53) → tool comparison (p55 and prior PE-09).
**LS4:** inference engine explores alternatives, supplies conclusions/contradictions; TMS manages dependencies and contexts; knowledge base vs working memory. JTMS labels one current context; ATMS alternative assumption environments; LTMS uses signed literals/clause constraints (two label components). Distinguish rules given by solver from maintenance computations.
**LS2:** (1) Does TMS solve problems without effective decision procedure? No such general guarantee; finite CSP enumeration is effective though expensive. (2) Does ATMS find all possible solutions automatically? Only relative to supplied justification inventory and adequate solver search; not from labels alone. (3) Does an out-assumption mean absence of ordinary assumption? Not in partial environment without completion policy; explicit opposite token requires stated exclusivity/exhaustiveness.
**LS8:** Fig2 p47 separates solver/TMS/KB/working memory. pp51–52 describe four label invariants, nogood supersets, multiple contexts and signed LTMS labels. Tutorial claim that derived facts are never rederived and ATMS finds all solutions needs fixed inventory and complete solver/coverage conditions; de Kleer §4.9 is explicit limitation for deletion. Out-assumption completion in scheduler not adopted: PE-09 records directional gap in LTMS translation; retain no general clause equivalence or current-state inference from absent assumption. Historical tool comparisons not present-day benchmarks, no broad efficiency claim. 
**LS9:** static vs dynamic means fixed relative to run; admissible context and solver rule licensing fixed, no mixing incompatible contexts; explicit negative distinct from absence, no probabilistic independence from separate tokens. 
**Extraction:** MF-A-0068/0070 and existing MF-A-0030/0061, no new planning solver.

## 5. Bounded selected candidate and mathematical arguments
Choose ATMS-inspired raw positive-ground antichains with explicit signed literals and separately projected consistency, plus JTMS-style current-context query. No actual JTMS/ATMS/LTMS implementation or new graph store. Assumption tokens are explicit choices/eligible roots; not automatic domain truth, not probabilities. Rule records retain premise grouping, identity, version and external licensing. Given finite A,V,R,P0, for each E⊆A define least ground closure C_R(P0∪E); in the executed profile P0=∅. Define raw U_x=min{E:x∈C_R(E)}, N=U_bottom, G={E:no n∈N⊆E}, L_x={u∈U_x:no n∈N⊆u}. For good E, membership iff some L_x member subset E. Distinguish ∅ label from {∅} unconditional support, empty nogood excludes all contexts. Raw U includes inconsistent derivations; never factual admission. B1 signed evidence and disposition separate; if conflict rule removed, B1 still quarantines BOTH. 
**MF-A-0063:** antichain representation of upward-closed families; alternative union then min; conjunctive product of unions then min. Evaluating membership at a fixed E commutes with these operations. Start seed labels, monotonically add raw memberships; finite bound |V|2^|A| strict membership additions, fair productive scheduling, leastness per environment. No claim bound on arbitrary idle work or wall time. 
**MF-A-0064:** good contexts downward closed. If good E supports x, a minimal supporting subset of E is good, hence in L_x. Reverse by monotonicity. Exact raw N determines all forbidden supersets. 
**MF-A-0065/66:** add-only reuse valid from complete raw U under fixed A,V,P0. For deletion, F=removed heads plus transitive descendants using complete rule premise-to-head projection. No outside head can depend on F or a removed rule; outside raw labels unchanged by per-environment induction. Reset F to seed labels and saturate; retained outside labels sound under new inventory, so result contained in new least closure and contains all new seed consequences. Reproject consistency globally, even for nodes outside F, if N changes. Cannot maintain only selected proof dependencies; if incomplete, fall back to clean rebuild. Scope/identity/authority changes not covered by this reuse theorem. 
**MF-A-0067:** pruned label cache alone cannot restore eliminated supports or subsumed nogoods. Need complete rule inventory and recoverable raw supports or recompute. 
**MF-A-0068/69:** separate explicit signs, scope, complete nogoods, checked support and factual authority. Partial sound raw witnesses can be retained as conditional evidence, but admissibility unresolved until appropriate nogood and authority checks. No false from omitted label. Model of completion certification proposed using lifted universe (node,environment) and MF-A-0042, not verified here. 
**MF-A-0070:** feasibility/maintenance distinct from selection. B2 computes G and support; B3 decides authorized policies. At initial N={ra,rbc}, inclusion-maximal good environments abc, rb, rc (analytic); none selected. No automatic repair. 
**Bound:** |A|=4, |V|=8 including four assumptions, h,+p,-p,bottom; 7 rules. 16 distinct environments per snapshot, same one sequence of four rule edits, five versions; no extra fixtures or expanded corpus. Sperner bound max 6 per antichain for four tokens, earlier MF-09-12/30-12 pending; raw propagation upper bound 128 strict node/environment membership gains per clean saturation, not resource guarantee. 
**Repository checkpoint:** read-only pinned stage1 AE-46 backlog blob 9e874b744461a4510f8755811a14ca9474d1c5cc, R4.07 specifies proof lineage, alternatives, clean-rebuild equivalence, conservative recomputation and no self-support. GLB-OI-61/62/66 and C3 retain grouped proof, Boolean lineage and invalidation/currentness. M7.5.3 scope completeness and M7.5.5 claims/defeaters are reuse obligations (documented references), not freshly inspected implementation or qualified actual consumers. No new ledger, graph engine, official OI or S00. B3 policy remains gated.

## 6. Executed finite reference — one sequence
A={r,a,b,c}. RA:r AND a→h; RB:r AND b→h; HP:h→+p; PH:+p→h; AN:a→-p; CN:c→-p; X:+p AND -p→bottom. The cycle HP/PH cannot seed itself. One sequence removes X, removes RA, restores X, restores RA. Each edit increments version; different context and old version query refused at each snapshot, no extra update sequence. Removal reset uses descendants of removed head; addition reuses raw labels. Compare complete raw and filtered antichains, nogoods and every node membership in each of 16 environments against independent direct synchronous subset closure (no antichain product). Also compare with clean raw rebuild, same algorithm as incremental path but fresh seeds. 16 distinct environments, 80 version-environment comparisons, not 80 independent fixtures. All pass. Each snapshot uses all eight tokens, at most seven rules. Scans for updates shown, initial scan count not retained. Scope/cutoff guards stipulated, not actual receipt verifier. 
| Version | Operation | Reset frontier | Raw h supports | Consistent h label | Minimal nogoods | Good environments | Oracle comparisons |
|---|---|---|---|---|---|---:|---:|
| v0 | INITIAL | — | {r,a} / {r,b} | {r,b} | {r,a} / {r,b,c} | 11/16 | 16/16 |
| v1 | RESET_FRONTIER | bottom | {r,a} / {r,b} | {r,a} / {r,b} | ∅ | 16/16 | 16/16 |
| v2 | RESET_FRONTIER | +p, h | {r,b} | {r,b} | ∅ | 16/16 | 16/16 |
| v3 | ADD_RAW | — | {r,b} | {r,b} | {r,a,b} / {r,b,c} | 13/16 | 16/16 |
| v4 | ADD_RAW | — | {r,a} / {r,b} | {r,b} | {r,a} / {r,b,c} | 11/16 | 16/16 |
Changes v1 remove X, v2 remove RA, v3 restore X, v4 restore RA. v4 mathematical state equals v0, not same version. Context switch between E=rb and E=a gives positive/negative p separately, union may be nogood; no global negative from unsupported h. v1 removes contradiction rule only for mathematical sensitivity experiment, not permission to accept conflicts. Reuse existing eight B1 lineage deletions (report S08-LR1 §6, MF-A-0030); v1 restriction c absent gives same h=r AND(a OR b) membership for all eight root subsets. They are nested comparisons within 16 v1 environments, not new cases and not a rerun of 16 B1 status fixtures. S07 MF-A-0061 provenance withdrawal remains prior evidence. No new case sweep. 
**Review limitations:** Independent subset oracle is structurally separate but authored in same task; exact finite comparisons, not independent third-party formal proof, performance benchmark or production tests. Raw supports retained but no individual proof trace certificates generated by this script; current receipt guards use stipulated version/profile. Same origin labels not probabilistic independence. Full reason maintenance, historical replay and receipt validation remain unverified. 
Replay exact reference:
```javascript
// B2 bounded research reference. No repository imports or production API.
const ok=(b,m)=>{if(!b)throw Error(m)};
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const A=["r","a","b","c"],V=[...A,"h","+p","-p","bottom"];
const masks=Array.from({length:16},(_,i)=>i),sub=(a,b)=>(a&b)===a;
const min=S=>[...new Set(S)].filter(x=>!S.some(y=>y!==x&&sub(y,x))).sort((a,b)=>a-b);
const root=n=>A.includes(n)?[1<<A.indexOf(n)]:[];
const rule=(id,body,head)=>({id,body,head});
const base=[rule("RA",["r","a"],"h"),rule("RB",["r","b"],"h"),rule("HP",["h"],"+p"),rule("PH",["+p"],"h"),rule("AN",["a"],"-p"),rule("CN",["c"],"-p"),rule("X",["+p","-p"],"bottom")];
const rawSeed=()=>Object.fromEntries(V.map(n=>[n,root(n)]));
const clone=x=>JSON.parse(JSON.stringify(x));
const product=(ls)=>ls.reduce((acc,L)=>min(acc.flatMap(x=>L.map(y=>x|y))),[0]);
// Monotone raw-label propagation, with minimal supports but no consistency pruning.
const saturate=(R,initial)=>{
 const L=clone(initial);let scans=0;
 for(;scans<=V.length*16;){
  scans++;let change=false;
  for(const r of R){const next=min([...L[r.head],...product(r.body.map(n=>L[n]))]);if(!eq(next,L[r.head])){L[r.head]=next;change=true}}
  if(!change)return {L,scans};
 }
 throw Error("bound exceeded");
};
const affected=(oldR,newR,id)=>{
 const changed=[...oldR,...newR].filter(r=>r.id===id);
 const F=new Set(changed.map(r=>r.head));
 let size=-1;
 while(size!==F.size){size=F.size;for(const r of [...oldR,...newR])if(r.body.some(n=>F.has(n)))F.add(r.head)}
 return [...F].sort();
};
const remove=(oldR,newR,id,L)=>{
 const F=affected(oldR,newR,id),initial=clone(L);
 F.forEach(n=>initial[n]=root(n));
 const s=saturate(newR,initial);
 return {...s,F};
};
const project=L=>{const N=L.bottom;return {N,labels:Object.fromEntries(V.map(n=>[n,L[n].filter(m=>!N.some(z=>sub(z,m)))]))}};
const holds=(L,n,e)=>L[n].some(m=>sub(m,e));
// Independent subset oracle: direct per-environment synchronous set closure.
// No antichain products or cached labels; derive minimal masks from full truth table.
const oracle=R=>{
 const C=masks.map(e=>{
  let S=V.filter(n=>A.includes(n)&&!!(e&(1<<A.indexOf(n))));
  for(let i=0;i<=V.length;i++){
   const T=V.filter(n=>S.includes(n)||R.some(r=>r.head===n&&r.body.every(p=>S.includes(p))));
   if(eq(S,T))return T;S=T;
  }throw Error("oracle bound");
 });
 const minima=F=>masks.filter(e=>F(e)&&!masks.some(d=>d!==e&&sub(d,e)&&F(d)));
 const raw=Object.fromEntries(V.map(n=>[n,minima(e=>C[e].includes(n))]));
 const N=minima(e=>C[e].includes("bottom"));
 const labels=Object.fromEntries(V.map(n=>[n,minima(e=>!C[e].includes("bottom")&&C[e].includes(n))]));
 return {C,raw,N,labels};
};
const key=(scope,version)=>({scope,version,profile:"positive-signed-v1"});
const query=(snap,q,n,e)=>{
 if(!eq(snap.key,q)||snap.stop!=="COMPLETE")return "HOLD";
 if(snap.N.some(z=>sub(z,e)))return "QUARANTINE";
 return holds(snap.labels,n,e)?"SUPPORTED":"UNSUPPORTED";
};
// One inventory, four changes: remove X, remove RA, restore X, restore RA.
// Context selection queries are projections, not extra rule changes.
let R=base,L=saturate(R,rawSeed()).L;
const snapshots=[],changes=[["remove","X"],["remove","RA"],["add","X"],["add","RA"]];
for(let i=0;i<=changes.length;i++){
 let F=[],scans=0,mode="INITIAL";
 if(i){const [op,id]=changes[i-1],prev=R;
  R=op==="remove"?R.filter(r=>r.id!==id):[...R,base.find(r=>r.id===id)];
  const s=op==="remove"?remove(prev,R,id,L):saturate(R,L);
  L=s.L;F=s.F??[];scans=s.scans;mode=op==="remove"?"RESET_FRONTIER":"ADD_RAW";
 }
 const P=project(L),O=oracle(R),clean=saturate(R,rawSeed()).L;
 const k=key("c1","v"+i),snap={key:k,stop:"COMPLETE",...P};
 const checks=masks.map(e=>{
  const bad=O.C[e].includes("bottom");
  return {e,pass:V.every(n=>holds(L,n,e)===O.C[e].includes(n))&&P.N.some(z=>sub(z,e))===bad&&V.every(n=>query(snap,k,n,e)===(bad?"QUARANTINE":O.C[e].includes(n)?"SUPPORTED":"UNSUPPORTED"))};
 });
 ok(eq(L,O.raw)&&eq(L,clean)&&eq(P.N,O.N)&&eq(P.labels,O.labels)&&checks.every(x=>x.pass),"oracle mismatch");
 ok(query(snap,key("other","v"+i),"h",3)==="HOLD"&&query(snap,key("c1","old"),"h",3)==="HOLD"&&query({...snap,stop:"CUTOFF"},k,"h",3)==="HOLD","scope/cutoff");
 snapshots.push({i,mode,F,scans,raw:clone(L),N:P.N,labels:P.labels,good:16-O.C.filter(c=>c.includes("bottom")).length,checks});
}
// Discriminators in the SAME snapshot sequence; not additional rule inventories.
const [s0,s1,s2,s3,s4]=snapshots;
ok(eq(s0.raw.h,[3,5])&&eq(s0.labels.h,[5])&&eq(s0.N,[3,13]),"initial AND/OR and contradiction");
ok(eq(s1.labels.h,[3,5])&&eq(s1.N,[]),"restore previously filtered support");
ok(eq(s2.raw.h,[5])&&eq(s2.raw["+p"],[5]),"retract cyclic support without losing alternative");
ok(eq(s3.N,[7,13])&&eq(s3.labels.h,[5]),"restore more-specific nogood");
ok(eq(s4.raw,s0.raw)&&eq(s4.N,s0.N)&&eq(s4.labels,s0.labels),"restore original mathematical state, not identity");
ok(!holds(s0.raw,"h",0)&&!holds(s0.raw,"+p",0),"unseeded cycle");
ok(!s0.N.some(z=>sub(z,5))&&!s0.N.some(z=>sub(z,2))&&s0.N.some(z=>sub(z,7)),"cross-context signs not automatic conflict");
ok(s1.good===16&&masks.filter(e=>e<8).every(e=>holds(s1.labels,"h",e)===((e&1)!==0&&((e&2)!==0||(e&4)!==0))),"B1 lineage correspondence");
// Partial label list is a valid lower witness only; no completeness from omission.
ok(s1.labels.h.includes(3)&&!holds({h:[3]},"h",5)&&holds(s1.labels,"h",5),"partial label omission");

console.log(snapshots);
```

## 7. MF delta, deferrals and terminal disposition
[Active candidate register](primary-examination/MF-formal-candidates.md) revision 9 adds MF-A-0063..0070, 70 total all PENDING; 452 grouped historical records and prior 62 atomics unchanged. MF-A-0002/0003/0030/0042/0061 reused, no duplication of PE-30 broad proof sweep. MRB-006 retains full nonmonotone SL/CP, out-assumptions, guard-vs-delete generalization, alternative provenance algebra and exponential label/optimization work; MRB-010 retains comprehensive dependency/serialization/consumer correspondence; CRB-004 if later selected belief policy requires richer semantics (see existing package boundaries; no automatic activation). Necessary scoped clean-rebuild equivalence, nogood restoration and authority remain pending qualification, not waived. 
**ACCEPTED_WITHIN_SCOPE:** three source examinations with five modes, one selected bounded candidate, one four-change sequence with 16 environments per version (80 comparisons), shared eight B1 lineage cases reconciled, eight mathematical candidates with proof sketches/witnesses and qualification limits. Tutorial no new raw hash, no external byte collation, no original systems executed. B3 next on owner continuation, then S05. No production implementation or broader policy. Stop here.
