# GROOVE G02.3a — Inductive invariant and finite projected transition relation

2026-12-14 | Separate owner-authorized GROOVE research, main only, MDP-HOLD-001 unchanged. Predecessor [G02.2 hosted result](GROOVE-G02.2-hosted-qualification-result.md) and [receipt](GROOVE-G02.2-hosted-receipt.json). Status: CONDITIONAL_PROJECTED_PROOF_AND_PREDICTIONS; native GTS closure not yet established. No formal candidate qualification, official OI disposition, production integration or stage1 write.

## 1. Evidence and proof scope

Fresh retrieval of the original ZIP via university website repository commit 69cd2db92679c5378eeb5e199372d1e265c1cd95, blob 3c6dc69c8b883643c89b90830a634db3fb40afcd; decoded all entries, verified uncompressed sizes and CRC32; inspected exact GXL edge label and endpoint triples and original properties. Prior independently computed archive SHA-256 a2a1f146c3d689001d96f02acd9fa468658520a2a6ca57e754bd331b3ec5ce71, 8139 bytes, reverified by hosted G02.2. No new SHA computation of archive in this step; CRC checks and immutable blob provenance are fresh. Historical runtime stable 5.7.0 / Java 8, not original 5.7.0+ development build. Receipt run 49197563747, 696 checks including repeats, 65 applications, grammar unchanged, configured DEFAULT algebra, initial GTS census four create-msg matches, no deletion.

Exact grammar resources reread:

| Resource | CRC32 | Relevant source labels |
|---|---|---|
| start-4.gst | 94e560b4 | Counter count=4; Proc nr=1,2,3,4, follower; ring next 1→2→3→4→1 |
| type.gty | aa52c5f0 | Proc, Msg, Counter; int nr/count; flags follower/leader; Proc next Proc, Proc has Msg |
| add-proc.gpr | 8e1c8ec6 | enabled=false; insertion and increment |
| first-proc.gpr | e2cf211b | test:count=0, increment, new Proc |
| del-proc.gpr | 31176487 | erase follower between predecessor/successor; no victim nr |
| create-msg.gpr | 4bd89da9 | creator Proc (NO follower requirement); new Msg nr=int:creator.nr; negative Msg test:nr=int:creator.nr |
| forward.gpr | 5963ebcf | source next target; target follower; test:nr<int:target.nr; delete old has/create new has |
| discard.gpr | 938fcb7d | source next target; erase has and Msg; test:nr>int:target.nr |
| discard2.gpr | 615c2b0f | next target leader; erase has and Msg; no erased nr |
| leader.gpr | 12cb1825 | equality nr=int:target.nr; erase Msg/has/next/follower; create leader |
| hasLeader.gpr | 3ef58801 | Proc with leader flag |
| hasMsg.gpr | ade1b2e5 | Msg |
| twoLeaders.gpr | 1ee58556 | two distinct leader Proc nodes, explicit != |

Properties startGraph=start-4, typeGraph=type, checkDangling=true. G02.2 observed effective injective=false, iso=true, Java algebra, no explicit active control; condition rules classified property. type graph alone does not enforce unique numbers, ownership or mutually exclusive flags. Prove from initialization and transformations instead.

This proof is over a declared projected relation R below, derived from source and bounded native discriminators. Assumptions H1: compiled guards, creation NAC, matching and rewrite effects agree with the source-derived relation for all hosts satisfying invariant, with configured DEFAULT algebra and strict dangling. H2: no other transformer admitted by control, no hidden mutation by property rules, no external oracle/attribute changes. H3 for exact reachability lower bound: every listed legal projected action has a corresponding enabled native transformer in the intended no-explicit-control setting (not just soundness). H1–H3 require native validation; no claim to have verified every compiled match. For finite projected upper bound only soundness/invariant preservation needed, not completeness. For native cardinality and CTL/LTL, additional quotient/control/observation obligations below. Do not equate distinct displayed integer values with algebra-independent semantics (C04).

## 2. Carrier and relation

Let I={1,2,3,4}; succ(i)=i+1 for i<4 and succ(4)=1. Domain state is (L,E,o), with leader set L subset I, E subset I representing original outgoing ring edges i→succ(i), and o=(o_1,o_2,o_3,o_4), each o_j in {0,1,2,3,4}; zero denotes message j absent, nonzero its unique process owner. Exactly four Proc nodes with fixed distinct nr attributes; one Counter with count=4; each process has exactly one of follower or leader; every present Msg has exactly one nr in I and exactly one incoming has from its owner. No extraneous object types or relation edges. Value nodes and provenance identity are not included in this projection.

Initial L=empty, E=I, o=(0,0,0,0). Rules of R:
- create(j): o_j=0, set o_j=j. No follower guard on creator; elected leader may create.
- forward(j): o_j=i≠0, i∈E, k=succ(i) not in L, j<k, replace o_j by k.
- discard(j): o_j=i≠0, i∈E, j>succ(i), set o_j=0.
- elect(j): o_j=i≠0, i∈E, succ(i)=j not in L, set o_j=0, add j to L, remove i from E.
- All other transformers have no transition in this invariant domain. Property rules yield observations hasLeader iff L≠empty, hasMsg iff exists nonzero o, twoLeaders iff |L|≥2, but whether native GTS records labelled loops, condition multiplicities or control steps is not specified by R.

## 3. Inductive proof of baseline invariants

Base: start-4 exact source and native projection establish all stated conditions. Simultaneous inductive step assume conditions before each action, not separate circular reachability assumptions.

Counter and Proc set: add-proc disabled; first-proc requires count=0 and thus cannot change count or create first Proc; none of remaining rules modifies count. del-proc has no victim nr edge in LHS. Every Proc carries nr; native strict dangling criterion rejects each candidate independently of aliasing and whether it holds messages. Thus no Proc deletion, insertion or nr update under H1–H2. discard2 similarly cannot erase Msg because its nr remains unmatched; confirmed synthetically, not asserted reachable fixture. All other rules preserve process identities. Positive guards only use values from these sets, no arithmetic increment on reachable path.

Message invariant: create-msg requires nonexistence of any Msg with equal creator nr under DEFAULT, and adds one fresh object with that nr and exactly one owner edge. Native tests verified absence exclusion at original and forwarded ownership, not every number/context. Forward moves sole owner edge, preserves message object and nr. Discard and leader erase whole message and has, with nr included via normalized numerical guard. Since sole ownership and one nr are preserved, no extra incident message edges arise. No other admitted transformation creates or updates messages. Hence at most four, all in I, uniqueness global; no illicit conflation by integer value alone.

Flags and ring: only leader replaces follower by leader and removes matched incoming next. No other admitted action changes either. Therefore each process has exactly one flag, E subset I. Stronger invariant for every k: k in L iff its unique original predecessor edge has been removed. Initially both false; election changes both at same k; no other update. This reduces coarse 160000 bound to 16*625=10000 even before numeric monotonicity.

## 4. Stronger numerical invariant and unique leader

For each present message j, o_j≥j. Base vacuous; creation sets o_j=j; forward to k requires j<k, so preserved independent of owner direction; removal makes condition vacuous. In particular no message can forward from P4 to P1 because j≥1 makes j<1 false. Ownership may be any integer j..4, not necessarily every one reachable unless H3.

For elect(j) to occur the owner must be predecessor of j in original ring. If j>1, predecessor j−1 violates o_j≥j. Therefore only j=1 can be elected, with message 1 held by P4. This yields L∈{empty,{1}} and E either I or I\{4}; flags and ring determined by a single bit b (0=no leader, 1=P1 leader). No second leader possible in projected relation. This is a mathematical consequence of the strict-dangling profile, not a native AG result or a general leader-election theorem.

Thus for each j exactly (6−j) possible owner choices including absence: 5,4,3,2. Number of projected configurations satisfying strengthened invariant ≤2*(5*4*3*2)=240. Compare earlier 160000 bound, which allowed independent flags and edge subsets plus owners less than message numbers. Refined factorization is 240, not a new experimental count.

## 5. Exact reachability and transition-count predictions in R

Under R, every configuration of the 240 is reachable. Constructive lower bound: pre-election choose desired owner for each present j. Create it at j then forward along successive original edges to desired owner ≥j; stop before wrapping. Other messages do not prevent those steps, provided creation is of absent j; no rule requires message-free owners. Do not apply discard or election. Absent messages never created. This constructs all 120 pre-election states, including all messages held at P4. To construct any post-election state, start with no messages, create 1, forward to2,3,4, elect1 (message consumed, incoming next cut), then independently create/forward desired messages as before. Source create rule accepts leader as creator; G02.2 observed four creation matches after election, but individual post-election paths remain to verify exhaustively. No forward to P1 required. Thus exact |Reach_R|=240 conditional on this definition of R. H3 is needed to lift this constructive argument to native paths.

Count DISTINCT labelled projected transformer arcs (source, action label, selected message number, target) in R, not raw match proofs or GTS edges:
For each phase, number of states per fixed o_j is 120/(6−j), giving [24,30,40,60].
- create: one absent value per j, sum=154 per phase.
- forward: positions j through 3, 4−j choices, 3*24+2*30+1*40=172 per phase.
- discard: pre-election only at P4 with j>1, 30+40+60=130. Post-election no outgoing next at P4; remaining next have target>owner≥j.
- leader: pre-election only j=1 at P4, 24. Post-election none.
Pre-election total 154+172+130+24=480, post-election 154+172=326, total 806. Exactly one projected transformer-deadlock: post-election all four messages held at P4; no creation or forwarding or consumption enabled. Pre-election always create or forward or discard/elect; post-election any absent message allows create, any present at owner<4 allows forward. Do NOT equate this with native deadlock because property loops/controls may differ. No temporal verification performed. These combinatorial predictions are derived independently of native exhaustive counts; G02.3b shall enumerate and verify them, not fit model to observed native totals.

## 6. Native GTS mapping obligations

Historical [GTS.java lines 135–145](https://github.com/nl-utwente-groove/code/blob/ef6db92181efb45a4a482c78668d147cf62fc002/src/groove/lts/GTS.java#L135-L145) clone with configured algebra. [StateSet lines 883–913](https://github.com/nl-utwente-groove/code/blob/ef6db92181efb45a4a482c78668d147cf62fc002/src/groove/lts/GTS.java#L883-L913) compares control location and prime values as well as equality/isomorphism of host graphs. A graph-only projection is not a native state key. Even with finite projected carrier, raw object IDs, isolated algebra values, control and stack can distinguish states; no proof of native finiteness from projection alone. Need record actual control frames and bound values and status, native IDs, full typed raw graph, all outgoing action/match/transition identities, property observations and any property transitions separately. Verify whether each native state maps to an R state, every R state has native representative, whether projection fibres contain >1 native state, and equality of transformer-labelled successor sets per native state and per projected state, with rule match multiplicities separately. Never silently collapse unobserved values or extra graph edges. Native state isomorphism receipts and possible aliasing, property-match multiplicities and self-loop treatment are open. Check native closure by enumerating full match frontier and applying matches with declared bounds and preserving discovered/expanded counts; explicit unknown if cap, timeout, errors or unclosed frontier. GraphState.java lines 156–166 exposes getMatches/applyMatch, and close semantics distinguish incomplete exploration (do not mark closed prematurely). Do not rely on native state count alone, or call a frontier complete merely because one API stops.

G02.3b: executable independent projected model with immutable input state, strict type/invariant tests, all 240 constructive witnesses, independent counts and transition checks, mutation tests for symbolic algebra, implicit deletion, incorrect NAC locality and forbidden wrap. G02.3c: bounded native exploration under actual original runtime and grammar, then compare full relation, not simply 240/806. G02.3d/e: reconciliation, explicit discrepancies and native closure. G02.4 temporal verification only after this gate. No workflow in G02.3a; no new native run, reference execution or independently checked machine proof in this step. Earlier 1020/1080 reference models retained unchanged and not native predictions.

## 7. Disposition

G02.3a mathematical analysis complete within conditional R scope. Stronger finite bound and exact projected predictions are independent reasoning from source-derived relation, not theorem established about all native GTS states. Remaining blockers are full native guard/control correspondence, exact observation semantics and closure. No change to source grammar, binaries, earlier records or frozen MDP. Main research-only.
