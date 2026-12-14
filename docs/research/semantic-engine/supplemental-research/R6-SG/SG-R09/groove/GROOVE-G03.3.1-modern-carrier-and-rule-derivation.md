# G03.3.1 — Modern leader-election mathematical carrier and rule derivation

2026-12-14 | Separate owner-authorized GROOVE research on main under MDP-HOLD-001. Disposition PASS_CONDITIONAL_FINITE_DOMAIN_DERIVATION_NOT_NATIVE. G03.3.1 completes the source-derived mathematical carrier and finite closure cross-check; G03.3.2 will freeze the independently enumerated reachable transition system; G03.3.3–5 will execute, compare and consolidate native closure. This finer split deliberately separates mathematical reference generation from native exploration. No original grammar, historical result, stage1, production integration or MDP resumption changes.

## 1. Exact input and evidence boundary

Fresh retrieval of original university archive via GitHub fetch_file base64 at nl-utwente-groove/nl-utwente-groove.github.io commit 69cd2db92679c5378eeb5e199372d1e265c1cd95, grammars/leader-election.gps.zip blob 3c6dc69c8b883643c89b90830a634db3fb40afcd. Earlier generic fetch failed UTF-8 admission; base64 fetch succeeded. Decoded 8139 bytes, all 16 ZIP local records decompressed and verified length and CRC32 (15 files plus directory). Fresh structured XML tag extraction of each graph, including every edge source/target/label and graph attribute. Exact blob pin and CRC verified; archive SHA256 a2a1f146c3d689001d96f02acd9fa468658520a2a6ca57e754bd331b3ec5ce71 carried from prior independently hashed G01, not freshly calculated here. No schema validator or native parse rerun in this step. Actual properties startGraph=start-4, typeGraph=type, grammarVersion=3.6, grooveVersion=5.7.0+, checkDangling=true; add-proc has enabled=false; original start-4 has Counter(count=4), distinct Proc nr 1..4, all follower, directed next ring, no Msg.

Reopened G01 report 1120808d68cf67ffc8e5b83dfc731b9994776d59, its earlier conditional reference JS 69a58f0654a8476ad5e050e890e3bf37d6e42fda, G03.2a result ad01f1169b5af7a1153196a58e841a8d2fb52a68 and G03.2b result cd939b170ab5fc79a8d479d7caeecde8f6a7c38a. G03.2a exact original modern native run 49315375706 confirmed SPO-simple, noninjective, strict dangling, configured default algebra, eight initial matches, structural/value dangling distinction and preserved endpoint alias on two-process ring. Its synthetic discard2 fixture does not establish reachability. G03.2b independent synthetic test confirms profile separation but not all alias cases for original grammar.

Source inspected at upstream nl-utwente-groove/code 77cf7e7b46933bba7a14f1ddb00babd8e86df414; paths relative to src/main/java/nl/utwente/groove:
- match/Prover.java 5d7365e7a32682398ddd637c7e7d7d568dee42ee, lines238–273: remaining incidence excludes value-target edges; matched nonvalue incidence removed as a set.
- match/plan/SearchPlan.java 31583a541a4f2ebf44a0e910c1d03f5f46d68bc4, lines56–112: eraser-edge identification conflicts added under DPO, not SPO.
- match/plan/PlanSearchStrategy.java 4f90a5ccec72e3147d56d1bdddae0fbde37ee1f0, lines63–70, 546–576: configured injectivity and edge conflicts.
- grammar/model/RuleCompiler.java 32d8c10c1ea8b02ed758e19386a692893765a2ba, lines220–230 and 310–316: injectivity, creator checks, RHS-as-NAC and dangling configuration.
- transform/RuleEffect.java fc3dfa8c4fef77cead7ec92428d32d85dca73ccf, lines532–546, 674–694: remove incident edges of erased nodes; added-edge filtering excludes erased endpoints, and allows re-adding explicitly erased existing edge.
- transform/BasicEvent.java e0c4cd03431e1f0a69dca1f443576da85986e926, lines367–394, 503–541: native erased and simple created edge sets.
- transform/RuleApplication.java 2a2745d8b8c5992f05614799ca11bf2b87c63601, lines478–566: remove edges/nodes, add nodes/edges, remove orphan value nodes, track value incidence.
These source observations support conditional hypotheses, not a source-to-binary proof or independent native compilation. No new native execution this step.

## 2. State space and inductive invariants

Let I={1,2,3,4}. A candidate attributed graph is represented explicitly as (c,P,F,L,M,N,H), c counter, P live process ID set, F followers, L leaders, M message ID set, N subset P×P next, H subset P×M has. Message identifiers are numeric attributes, not persistent identities of message instances. In the compact state x=(P,b,h), b∈{0,1} is election flag, h:I→P∪{0} is owner (0=absent). Let P={p1<...<pk}. For b=0 and k>0, N contains (pi,p(i+1)) and (pk,p1), with all followers. For b=1, k>0, N contains only consecutive increasing pairs, L={p1}, F=P minus L. For k=0, b=0 and N,F,L,M,H empty. h(m)>0 iff m∈M, H={(h(m),m):h(m)>0}. Initial state I, b=0, all h zero.

Invariant obligations and inductive reasoning:
1. c=4: add-proc disabled; first-proc requires c=0. No other rule changes counter or creates Proc. Thus P⊆I, distinct Proc IDs remain unique.
2. Message uniqueness: create-msg requires a Proc with nr=m and global absence of Msg with same nr (NAC), creates one has and Msg. Forward changes only holder. Erasing Msg removes its unique has and value attribute. No rule creates additional ownership for an existing Msg. Strict dangling forbids deleting a holder with any unmatched has. Thus each live Msg has exactly one live holder, at most four messages. A Msg can outlive its origin.
3. Monotonic numeric holder: h(m)=0 or h(m)≥m. Creation sets h(m)=m; forward requires m<target.nr; all other operations preserve or remove. Origin survival is not required.
4. Before election, next is the ascending cyclic successor relation. Deletion requires matched predecessor/successor and follower, no unmatched structural incidence, and does not erase held messages; rewiring preserves cyclic order. For a two-node cycle the surviving endpoints alias and new self-loop results, as natively observed in G03.2a. For singleton all three images alias; predicted erasure suppresses bypass with erased endpoint (see L01 below). Empty carrier permitted under that prediction.
5. Election requires source u holds m, u→v, v follower, m=v. Since u≥m=v, in an ascending cyclic ring only wrap-around or singleton edge can satisfy. v=min P, election deletes incoming edge and message, changes v follower to leader, hence ascending path. After election all next edges strictly increase, so no further election: u≥m=v contradicts u<v. The leader is not deletable (follower guard); path endpoint has no successor and cannot be deleted by del-proc. Interior deletion maintains increasing path and same minimum. No next edge targets leader, so discard2 cannot match anywhere in this invariant carrier. This does not deny the native synthetic discard2 test outside the carrier.
6. Labels/attributes not mentioned in an effect persist. Under configured default algebra and source cleanup of isolated value nodes, projection to unique typed nr/count attributes and simple labelled relations is a candidate complete host-graph isomorphism key. It is not proof of GTS state identity: must check value algebra, absence of unprojected values, control frame/stack, actual collapse settings, all native retained states, and no projection collisions. Distinct proofs and native transition occurrences may have different quotient behavior. Raw property bindings are not automatically property-transition multiplicities.

These proofs are mathematical under the explicit source-derived rule semantics. Full native validity remains contingent on exhaustive comparison. No blanket theorem for arbitrary GROOVE attributed grammars.

## 3. Rule-by-rule exact relation

Use u predecessor/holder, v target/deleted follower, w successor, m message identifier, succ(x,u) from N. Rule names in original archive; all matched process variables may identify if typed pattern and guards allow. Reader conditions separate from modifying rules.
| Rule | Original decisive pattern / guard | Derived target effect |
|---|---|---|
| add-proc | enabled=false | no transition in admitted profile |
| first-proc | Counter count=0 | no transition from carrier c=4 |
| create-msg | Proc creator, standalone negative Msg with same nr, no follower guard | h(u):=u if h(u)=0; leader creation allowed |
| del-proc | u next v, v follower erased, v next w, creator u next w; strict structural dangling | remove v and all its incidence iff no Msg held by v; add bypass only if both endpoints survive |
| forward | u has m, u next v, v follower, m<v | h(m):=v, retain next and message; if u=v this is predicted graph self-transition |
| discard | u has m, u next v, m>v, erase Msg and has; no follower condition | h(m):=0 |
| discard2 | u has m, u next v, v leader, erase Msg and has | h(m):=0 if matched; none on invariant carrier |
| leader | u has m, u next v, v follower, m=v; erase message and next, replace follower with leader | h(m):=0; b:=1; path topology |
| hasLeader | read Proc leader | b=1 |
| hasMsg | read Msg | exists m with h(m)>0 |
| twoLeaders | two distinct leader Proc via != | false on derived carrier |

One candidate action binding per actual typed assignment above; preserve rule labels and bindings even if target projection equal. Proof count and native GTS event/transition count are separate. No implicit totalization, no property arcs added to transformer relation in this step.

## 4. Degenerate cases and new research-local findings

G03.3-L01 SOURCE_DERIVED_SINGLETON_ERASURE: G01 conditional models explicitly excluded k===j and i===j for del-proc (historical JS line around 31); no evidence that those restrictions apply to native modern SPO-simple. In a one-follower self-loop with no held message, u=v=w, both next requirements map to one edge. Strict structural dangling has only that next and follower flag matched, attribute nr excluded. Source deletes victim and filters any creator edge incident to it. Predict one admitted deletion to Counter(count=4) alone. Mathematical replay: del-proc(3,4,1), (2,3,1), (1,2,1), (1,1,1). Last step not yet natively verified; must test direct raw candidate, admission, actual effect, full target and GTS occurrence. If confirmed, no-leader empty deadlock and no path to election; do not state historical AG EF result for modern without native closure. This gives a new reference case rather than silently importing earlier 1080 model.

G03.3-L02 SOURCE_DERIVED_MODIFYING_SELF_TRANSITION: create-msg(1), forward(1,1,2), del-proc(4,1,2), del-proc(3,4,2), del-proc(2,3,2) leaves singleton follower 2 with orphan M1, self-loop next. forward(2,1,2) deletes/recreates same has edge, source RuleEffect allows re-add when explicitly erased, so projected source equals target. This is a modifying-rule event, not a property observation or artificial deadlock stutter; must retain as a raw transformer self-transition if native admits it, inspect event and GTS policy. Same trace create-msg(2), leader(2,2,2) predicts singleton leader without next, orphan M1 remains; create-msg(2) produces a transformer deadlock with both messages. Exact replay and endpoint cases retained in JSON. Self-election and self-forward are predictions, not G03.2a observations.

G03.3-L03 MODEL_CARRIER_VS_REACHABILITY_AND_EVENT_QUOTIENT: compact state is a projection of typed host graph, not native control-state identity; separate full host graph, direct proof, event, GTS arc and property observation obligations. Preserve graph-local IDs and edge incidence/morphism as per G03.2-L05; no unqualified equality of all raw witnesses. G03.2-L04 exploration fallback still open; later native run must reject silent fallback and record closure, not just success.

## 5. Executed finite-domain verification

For each P, possible holders of m are 0 and {p∈P:p≥m}. Number of admissible carrier states is
D(P)=(2 if P nonempty else 1) × product over m=1..4 of (1+|{p∈P:p≥m}|).
Sum across 16 subsets: 1081. Independently calculated with Python itertools.combinations and math.prod (not using transition implementation), confirming population partition 1/60/300/480/240. This is an upper bound on reachable projected states **under the derived carrier**; not proof all are reachable, and not a native state count. Coincidence with earlier conditional 1080 plus empty is not sufficient to import earlier reachability or arc counts.

[modern-domain-derivation.js](modern-domain-derivation.js) blob 4f45adac51ec8ad5bb40256bcc80f4dc4e5263b3. Two algorithms: compact arithmetic successor operations; independently enumerate typed relational bindings in explicit graph and execute set transformations with endpoint-survival filtering. They share the carrier constructor/decoder and source-derived interpretation, not a general graph interpreter or independently sourced specification. Enumerated complete invariant domain, not BFS. For all 1081 states: graph encoding/decoding roundtrip, no projection collisions, exact action occurrence multiset equality (rule,binding,target), no duplicate binding, all successors in domain, twoLeaders false. Reexecuted exact repository-readback JS with output entrypoint replaced by return, full JSON equality to stored receipt. Eight deliberate graph corruptions rejected (counter, duplicate Proc, extra next, wrong leader, lower holder, duplicate holder, orphan Msg node, missing next). Two selected traces replayed from initial state. [Results JSON](modern-domain-derivation-results.json) blob 92b39996c38fb1eaae464acb5349c6f85a02ddaf.

| Live processes | Domain states |
|---:|---:|
| 0 | 1 |
| 1 | 60 |
| 2 | 300 |
| 3 | 480 |
| 4 | 240 |
| Total | 1081 |

| Rule | Domain action occurrences |
|---|---:|
| create-msg | 1108 |
| del-proc | 850 |
| forward | 1208 |
| discard | 501 |
| leader | 149 |
| discard2/first-proc/add-proc | 0 |
| Total | 3816 |

34 projected transformer self-loops (all forward), 33 domain deadlocks, 4 singleton deletion bindings and 15 self-election bindings. These counts are over all invariant-carrier states, not established reachable closure or native counts. No new temporal verdict. The initial eight actions agree with prior native admission. Independent full reachable BFS and frozen canonical sorted arc/valuation receipt are next, then native discriminators and complete closure compare.

## 6. Gate, limitations, disposition

G03.3.1 source-derived representation and closure checked, exact rule mapping and hypotheses recorded. Scope remains original grammar modern SPO-simple; no historical-preservation adaptation or change to runtime. G01 earlier conditional models and historical 240-state/806-arc result remain unchanged. No new native workflow required solely for this mathematical gate. G03.3.2: separately implement reachable BFS from x0, freeze exact state/arc/support/occurrence and property denominators (including distinct transformer self-loops and deadlock policy), prove each visited state reachable and no unexplored successors. G03.3.3 native discriminator replay and exhaustive GTS; if any predicted alias or multiplicity fails, preserve discrepancy and investigate, not force counts. Full proof/morphism and control-state correspondence remains open. Research-local IDs only, no official MDP OI allocation, no MDP resumption.
