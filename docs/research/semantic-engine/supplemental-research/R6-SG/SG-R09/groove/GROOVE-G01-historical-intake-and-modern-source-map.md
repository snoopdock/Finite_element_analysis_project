# GROOVE G01 — historical intake, conditional reference execution, modern source map

2026-12-14 | Separate owner-authorized GROOVE research track under MDP-HOLD-001. Main research-only; no production adapter, workflow, dependency installation, canonical candidate qualification, or frozen source change. MDP remains suspended at M1d-B16 / SG-P08. This is the first investigation stage, not completion of either track.

## 1. Historical provenance — fresh archive verification

Primary experiment: König, Nolte, Padberg, Rensink, A Tutorial on Graph Transformation (2018), pp96–98, DOI https://doi.org/10.1007/978-3-319-75396-6_5, SG-R09. Paper footnote 4 originally uses http://groove.cs.utwente.nl/wp-content/uploads/leader-electiongps.zip. Current official [publications page](https://groove.cs.utwente.nl/publications.html) links [leader-election.gps.zip](https://groove.cs.utwente.nl/grammars/leader-election.gps.zip), warns older grammars may require conversion.

Direct local curl and archive download failed (DNS resolution/timeout). Recovered exact bytes via university-maintained website repository, [pinned archive](https://github.com/nl-utwente-groove/nl-utwente-groove.github.io/blob/69cd2db92679c5378eeb5e199372d1e265c1cd95/grammars/leader-election.gps.zip), blob 3c6dc69c8b883643c89b90830a634db3fb40afcd; GitHub content API base64 retrieval succeeded. Decoded 8139 bytes, SHA-256 a2a1f146c3d689001d96f02acd9fa468658520a2a6ca57e754bd331b3ec5ce71 (fresh SHA-256 calculation; checked against standard abc vector). EXACT match to owner-supplied archive fingerprint carried forward in MDP-HOLD-001. ZIP central directory read, all 16 entries decompressed using stored/raw-DEFLATE decoder, verified size and CRC32; 15 files plus one directory. GXL extracted through structured tag inspection of original textual XML (not schema validation, not native import). Archive bytes not committed or materialized as local binary.

| Entry (leader-election.gps/) | Uncompressed bytes | CRC32 |
|---|---:|---|
| directory | 0 | 00000000 |
| add-proc.gpr | 2661 | 8e1c8ec6 |
| create-msg.gpr | 3163 | 4bd89da9 |
| del-proc.gpr | 1837 | 31176487 |
| discard.gpr | 1853 | 938fcb7d |
| discard2.gpr | 1696 | 615c2b0f |
| first-proc.gpr | 1850 | e2cf211b |
| forward.gpr | 2003 | 5963ebcf |
| hasLeader.gpr | 712 | 3ef58801 |
| hasMsg.gpr | 560 | ade1b2e5 |
| leader.gpr | 2266 | 12cb1825 |
| start-4.gst | 3604 | 94e560b4 |
| start.gst | 713 | 8a85e922 |
| system.properties | 173 | 3d110d4a |
| twoLeaders.gpr | 1276 | 1ee58556 |
| type.gty | 2240 | aa52c5f0 |

Properties: saved timestamp Sun Jun 04 22:25:52 CEST 2017, startGraph=start-4, checkDangling=true, grammarVersion=3.6, grooveVersion=5.7.0+, typeGraph=type. Historical creator filesystem location is irrelevant to semantics. GXL header version curly, edgeids=false, directed. Raw XML graph identifiers and layout numbers are not persistent semantic provenance identifiers.

## 2. Historical executable and build provenance

[SourceForge 5.7.0 release listing](https://sourceforge.net/projects/groove/files/groove/5.7.0/) confirms release binaries/source May 19 2017, binary named groove-5_7_0-bin.zip. [Historical source tag](https://github.com/nl-utwente-groove/code/tree/ef6db92181efb45a4a482c78668d147cf62fc002), tag release-5_7_0 at commit ef6db92181efb45a4a482c78668d147cf62fc002 freshly verified. Source src/groove/util/Version.java blob 20d3e35a6ac66919e4d43ef468436ade79e1b5dc lines 79–110: plus denotes development build, min Java 1.8, grammar 3.6, but checked-in NUMBER literal is **5.6.0+**, not 5.7.0. This is a material provenance mismatch to resolve (release build may substitute version metadata; not established). The grammar June 4 timestamp postdates May 19 stable release and predates June 26 5.7.1 release. Neither tag nor timestamp proves the exact development build. Test stable 5.7.0 as historical compatibility baseline, never describe it as an identical historical executable without further evidence. Source tree includes legacy jars args4j 2.0.26, ANTLR 3.4, Groovy 2.4.10, ltl2buchi-2010-12 and others; full dependency lock/build recreation not yet done.

Historical Generator src/groove/explore/Generator.java blob 3e3e3f9b60f082c1bca27d1a98561e8dcf850724, options lines135–276 include strategy/acceptor/result bound, property overrides, graph output, spanning/trace outputs; static execute line412. ModelChecker src/groove/ModelChecker.java blob 4011903c2c83efcd4925b8c0263c3ce04d269d7a wrapper. CLI syntax must be verified against actual executable help, not modern examples. Local Java 21.0.12.1 available, Java 8 not installed. SourceForge binary download failed local DNS; no native binary SHA, manifest, Java invocation or native result. Do not equate compatible grammar version with semantic identity.

## 3. Actual grammar structural examination

Typed representation: Counter(count:int), Proc(nr:int, follower/leader flags), Msg(nr:int), Proc→Proc next, Proc→Msg has. Four distinct process IDs 1,2,3,4 in directed ring in start-4, all followers, no messages, counter=4. Alternate start only Counter(count=0), so not same verification problem.

| Rule | Static XML observation | Admission/proof issue |
|---|---|---|
| add-proc | enabled=false explicitly; increments counter and inserts follower in next edge | enabling changes state bound |
| first-proc | count=0 guard, new Proc self-next, counter increment; raw file lacks follower flag | disabled by count guard at start-4 if count unchanged; alternate start requires separate review |
| create-msg | creator Proc, new Msg with creator.nr, has edge; standalone negative Msg with same nr test | global same-number NAC interpretation, including negative variable and alias policy |
| del-proc | delete follower between predecessor/successor and create bypass next | dangling check must reject unmatched incident has edges; predecessor/successor alias vs deleted/preserved identity requires native check |
| forward | move has from source to next follower when msg.nr < target.nr | preserve message identity and value |
| discard | delete message and has when msg.nr > target.nr | ensure actual match and dangling condition |
| discard2 | delete message when next target is leader | no numeric inequality |
| leader | equal msg.nr and target.nr; erase msg, incoming next and follower flag; create leader flag | not merely mark leader; ring broken into path |
| hasLeader, hasMsg, twoLeaders | read-only pattern rules; twoLeaders uses explicit != | property observation vs transition/self-loop semantics must be checked |

Actual grammar distinguishes structural counts from original paper's edge-attribute multigraph: node-attribute encoding and global same-nr NAC, no add-proc. Under intended matching semantics, at most four Proc IDs, at most four Msg nodes (one per number), counter fixed and no unbounded numeric operations; bounded edges/flags if simple graph or separately established incidence invariants. This directly addresses earlier fixed-vertex-only bound flaw, but does not prove arbitrary attributed multigraph finite. Keep predecessor/successor aliasing and deletion policy explicit, and distinguish node identities from values. The finite-state argument is conditional on actual native match/attribute/edge semantics and initialization; not a new unconditional proof. The 2008 Augur 2 paper SUP13 verifies different wrong-leader exclusion using abstraction, not these three temporal results.

## 4. Executed independent finite reference model

[Source](historical-leader-election-reference.js), blob 69a58f0654a8476ad5e050e890e3bf37d6e42fda; [results](historical-leader-election-reference-results.json), blob 6a68b13f04573bf06e1446111cf0ae191a3644f0. Executed in JS runtime before serialization, state keys contain process presence/flag array, unique next destination per process and unique message owner per number, counter fixed at 4. Scope start-4, no add/first rule, observations derived from leader flags; no transition generated for pure proposition rules. Assumptions of node types distinct, message uniqueness, one ownership edge and at most one next edge, exact equality of ID-indexed state, dangling checks on modeled edges, no deletion/preservation overlap. Model variation: all distinct match nodes (injective), versus predecessor=successor allowed for deletion and source=target for self-next while retaining deleted/preserved distinction. These are **two conditional reference profiles**, not claims about exact GROOVE defaults. All successor generation from encoded rules; finite BFS, no partial frontier, closure check and reverse reachability, explicit raw cycle replay; cap 50,000 states and 500,000 transition instances. No graph parser or independent transition oracle in this model; exact native isomorphism quotient and transition multiplicity not established. Results not compared by graph-library performance.

| Profile | Reachable states | Rule-match transitions | Raw deadlocks | Leader states | States reaching leader | AG !twoLeaders | AG EF hasLeader | universal GF hasLeader |
|---|---:|---:|---:|---:|---:|---|---|---|
| injective | 1020 | 3643 | 17 | 510 | 1020 | true | true | false |
| preserved-endpoint-alias | 1080 | 3812 | 32 | 540 | 1080 | true | true | false |

Both max Proc and Msg counts 4. All reachable states closed under the model, no budget exceeded. AG safety by all states <=1 leader; AG EF by reverse reachability from leader-labelled states; universal GF disproved by explicit cycle without a leader, not by treating a deadlock or pure observation as stuttering. Lasso: create-msg at Proc2, forward message2 from Proc2 to Proc3, forward from Proc3 to Proc4, discard at Proc4 with next Proc1 (2>1). Returns exactly to initial reference state; raw rule sequence may be repeated without election, no fairness assumption. Native replay must establish same matches and witness, not merely compare truth vectors. This computation advances the former static S08 obstruction without changing its historical PASS_SCOPED_NATIVE_BLOCKED receipt or claiming native correspondence.

## 5. Contemporary GROOVE source examination (Track B begun)

Official [upstream repository](https://github.com/nl-utwente-groove/code), latest release confirmed API 8.0.0, published 2026-11-24 10:39:02Z. Pin source commit 77cf7e7b46933bba7a14f1ddb00babd8e86df414 (tree 43a13e9dcae06048e6e12904f60e579ef59dc725). [Binary](https://github.com/nl-utwente-groove/code/releases/download/release-8_0_0/groove-8_0_0-bin.zip) publisher API metadata 40844507 bytes SHA-256 faf6e67488dacb7b553c7b2ea49a4d3f02d5cba3617d78de90bd66a9c940b152. Metadata not local verification. pom.xml blob 8b1eb736761a5931861452023213535bcb9d0149 line117 compiler release21. Native modern binary download failed DNS, no build or execution.

Below pinned Java prefix src/main/java/nl/utwente/groove/. Actual selected class bodies and interfaces read through GitHub, not only name search.

| File | Blob | Source observation |
|---|---|---|
| grammar/model/GrammarModel.java | 9df005d741e25274e8cddf9e0dbeb21e3cc00245 | toGrammar lines492,518, algebra-family override, resource models; admission/errors separate from execution |
| grammar/host/HostGraph.java | 82bb3cb9f14da8c68a617887136dc9ebf0766b18 | GGraph and DeltaTarget interface; isSimple line70 |
| match/SearchEngine.java | 6f4d23ae328ce80bf80ab3822e936656fb1af690 | factory seam for graph-condition matcher with seed Anchor; source explicitly says only PlanSearchEngine current implementation |
| match/MatcherFactory.java | bc396cc51f446f6a6d2d67aaaafca2872dc68cd0 | lines36–64 default PlanSearchEngine.instance(simple), setEngine/createMatcher; do not infer active RETE from older publications |
| transform/RuleEvent.java | 03955a4f1aff5e818e7e8d4721c563aff42488bf | getMatch(HostGraph) line69, event-specific proof |
| transform/RuleApplication.java | 2a2745d8b8c5992f05614799ca11bf2b87c63601 | getSource181, getTarget246, getMatch288, getMorphism314, getComatch724; morphism computation uses merge map and target containment, only surviving images entered, non-simple redirected edges special handling; comatch selected RHS elements mapped to HostNodeSet, not generic total bijection |
| lts/GraphState.java | 983c828fde143e7da8eb6b5d6d1e70741b688508 | transitions, closed/full/error/final/public/transient/absent flags; not simply a host graph |
| lts/GTS.java | 9ba2b7c865ae90d543b4b465506518b8136464f0 | addState256, per-GTS collapse override before exploration 517–529; StateSet1103–1195 compares prime control frame, bound call stack and graph; equality or isomorphism, certificate hash only part of key |
| graph/iso/IsoChecker.java | 63b83f69646fed2961c22f2265dfa7b3ee5df016 | lines65–120 true intended to imply actual isomorphism; weak method can false-negative; handles corresponding node values and parallel bundles, exact mapping checks |
| explore/ExploreType.java | 129b2be27d836de249056d0ebd5d2148058e543a | configurable exploration and grammar/algebra conversion |
| cli/Generator.java | 66ad8fb0ab98f85af945a4e73ba36b403140765e | lines508–530 -x configuration of next/successor/frontier/goal/outcome/shape/count/bound/persistence/collapse/algebra/seed; exploration policy is part of claimed scope |
| cli/CTLModelChecker.java | 750b6b9b9d2839314c8de93116f3398c6d0bff32 | lines95–180 directory input forces full exploration, comment explains incomplete exploration would corrupt answer; validates formulas and reports initial-state outcome; -g custom args must still be audited for completeness |
| verify/CTLMarker.java | 2ffc282c87359c2389bd0757068cf7a50ed98e5f | CTL state marking implementation |
| explore/verify/LTLStrategy.java | 7cf7910178a808209f396723e02738d6a37cde40 | product state/Büchi cycle exploration; lines276–330 lasso construction, not just Boolean result |

GTS CollapseMode lines1195–1255 distinguishes no collapse, equality, weak isomorphism (false negatives allowed), strong isomorphism. The CLI has a 'hash' option: its exact configuration-to-mode mapping remains to inspect; do NOT describe it as accepting raw hash equality. Source comments are claims needing behavior tests. Modern non-simple support evidenced by HostGraph.isSimple and RuleApplication morphism handling, unlike blanket simple-graph assumptions from older papers; actual grammar mode and edge multiplicity tests remain. Program control affects state equivalence; merging equal graphs at different control locations/stack bindings can be invalid. A state reduction should preserve only declared observable properties; a provenance identity graph is not erased by observational isomorphism. Exact native witness export required for any integration.

## 6. Next research gates and acceptance criteria

A1 acquisition done for grammar (same SHA as checkpoint); historical build exact identity pending. Obtain verified historical stable binary and Java 8-compatible runtime; record hashes of ZIP/JARs, manifest, version output and dependency inventory; try stable release against read-only grammar copy, preserve any conversion diff. 5.7.0+ build exact commit remains unresolved even if 5.7.0 reproduces results. Modern 8.0.0 binary verify publisher SHA above; record Java and dependencies. Current container lacks outbound DNS and cannot run either binary yet. User can supply archive bytes or authorize dedicated research-only manual CI acquisition; no workflow added in this step.
A2 native grammar admission: capture parser errors, grammar default/effective properties, actual active rules, start-4, type graph, algebra, property rule role, dangling policy, alias and state-collapse settings. Test negative-message global scope, distinct leaders, deleted follower with held message, two-node alias case, self-next, first-proc alternate start, parallel edges, leader cuts next; exact source/target graphs and trace.
A3 bounded native replay: exhaustive closed reachable state-space for safety and reachability (no proof by timeout, deadlock totalization explicit), LTL raw lasso for GF failure; all three claims scoped to start-4 and admitted grammar. Compare complete transitions after common observable normalization, not just state counts; distinguish rule matches from deduplicated state edges. Replay the reference cycle in native engine. Publish logs/version receipts, budgets, missing frontier and actual counterexample.
B1 source mapping started, source-level evidence only. B2 verify modern grammar conversion and native CLI/Java behavior, compare with A3 and independent model under actual policy. B3 operation contract for typed attributed rewriting, nested predicates, observable equivalence, state-space verification, witnesses and unsupported hypergraph/term-DAG/scope profiles. Explore adapter or external solver relevance based on semantics, not performance ranking. No assumption GROOVE implements all mathematical profiles or verifies arbitrary unbounded GTS.
Status: HISTORICAL_GRAMMAR_VERIFIED, CONDITIONAL_REFERENCE_EXECUTED, MODERN_SOURCE_MAP_STARTED, NATIVE_EXECUTION_BLOCKED. Prior historical ledgers and canonical candidates unchanged. Live stage1 observed d1c02306802ff9e5dd2f32dd60256459fccabf88 differs from checkpoint's 625a337dc45d156b7dc0940ef226efe06cf4ed60; no stage1 write performed in this investigation. Do not conflate live branch movement with frozen source manifest; not investigated here.
