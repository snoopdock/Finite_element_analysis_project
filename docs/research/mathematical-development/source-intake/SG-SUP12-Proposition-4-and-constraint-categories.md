# Proposition 4 review and provisional constraint architecture

2026-12-15 · Supplemental research on main · [Earlier review and 21-to-8 crosswalk](SG-SUP12-KSTZ-reconciliation.md) at 8eee1cf3b9579f923b0029d8a30cc13f2e81d807

## Decision and scope

Retain the division of responsibilities as a working basis for comparison with subsequent literature. The owner endorsed this direction and asked for better categories. The particular categories, checks and fallback below are research proposals. They can change independently. No production authorization, official OI disposition, backend selection, GROOVE resumption, MDP batch or Stage1 change follows. The existing eight questions remain the index. This note refines B, E, F and G.

**Disposition for E.** Withhold Proposition 4 as a sufficient certificate of direct sustainment in the general nested fragment. Where a proposal relies on it, check the actual candidate and all relevant occurrences or withhold admission. A failed static certificate alone does not establish a bad transformation. Keep the 2022 counting semantics, the independent rationale for Theorems 1–2 and the stricter Definition 15 route separate. This finding is a project analysis of the printed text. It has no claimed external adjudication.

## Source and independent derivation

[Kosiol, Strüber, Taentzer and Zschaler (2022)](https://doi.org/10.1016/j.scico.2021.102729), [public text](https://www.danielstrueber.de/publications/KSTZ21.pdf), supplied main.pdf SHA-256 a9bd2a4c587c5e9a2e5773b63d3bdb7741c4725a9b80518f6078a167ef925110. Compare graph conditions in §3.2, weak critical pairs and sequences in Definitions 8–9, direct sustainment in Definition 13, Definitions 15–16 and Proposition 4 in §5, and Lemmas 3 and 5 in the appendix. Page 24 is decisive.

The [original example](SG-SUP12-KSTZ-reconciliation.md) has an existential root and removes a node. The following independent construction uses a universal root, a nonempty prefix, no loops and edge deletion alone. It also distinguishes a minimal overlap from its host context.

### Typed rule and condition

Use types A, W and Z, with arrows link from A to W and blocked from W to Z. All inclusions below are injective and proper between successive condition patterns.

| Pattern | Contents added to the previous pattern | Quantifier |
|---|---|---|
| C0 | Empty graph | Base |
| C1 | One anchor p of type A | For every |
| C2 | A W node w and a link p→w | There exists |
| C3 | A Z node z and a blocking edge w→z | For every extension require false |

In symbols, c = ∀(C1, ∃(C2, ∀(C3, false))). Every anchor needs at least one linked witness with no blocking edge. The formula is linear and in alternating normal form. Matches are ordinary injective morphisms. Additional incident edges in a host are permitted.

Take L with nodes p, x, y of types A, W, W and links p→x, p→y. K and R retain all nodes and only p→y. Use inclusions and a true application condition. The step removes p→x. Every injective match has a valid double-pushout complement obtained by removing that edge. There is no dangling node or identification issue.

### Why the rule passes Definition 16

1. C2 is the only existential level. A conflicting check of C2 must match its sole edge to p→x since that is the only deleted element. Its endpoints are forced. Joint surjectivity makes the critical host L up to isomorphism. The prefix p survives. The preserved p→y supplies the required extension at p. This exhausts the weak critical pairs relevant to clause 1, including in the ambient multigraph category.
2. C1 and C3 are universal. No element is created, so no plain check of either pattern can depend on a creation. Clause 2 is vacuous.
3. Definition 15 correctly fails its stricter deletion test because the prefix survives. Failure of that test only removes a sufficient reason for approval.

### Why the claimed conclusion fails

Take G = L plus z and y→z. Before deletion x is an unblocked witness. After deletion H retains p→y and y→z. The surviving anchor p has no valid witness. Its violation count changes from zero to one, breaching Definition 13. In contrast, the very same rule on L alone leaves y unblocked. Even a full suffix check performed only in the minimal critical host can therefore miss the regression.

The existential induction on p. 24 applies the backward restriction of Lemma 3 to an extension at the replacement. Restriction gives the earlier match at y. It cannot give the deleted match at x. Agreement on p does not identify those matches. This is the same gap as the earlier two-node example, now inside an outer universal constraint. No conclusion here depends on the earlier conference percentage error.

### Bounded operational alternative

For a fixed finite, fully observed candidate G → H with a verified partial injective track, evaluate the full suffix for each outer occurrence, including alternate witnesses. For a universal root let B(G) and B(H) be the actual failing outer matches. Compute T as the images of members of B(G) whose tracks are total. Direct sustainment holds exactly when B(H) is a subset of T. Indeed any other failing match is new or was previously valid. Conversely, if every failure comes from a surviving failure, neither forbidden case occurs. Injectivity prevents ambiguity. For an existential root test G satisfies c implies H satisfies c. These tests decide one step under the stated assumptions. They do not prove a rule correct on all hosts.

When a replacement is blocked, search for other valid witnesses at the same prefix before rejecting the step. If tracking or absence evidence is incomplete, report unknown. A verified unsupported language or operation yields unsupported. Both withhold automatic approval. No claim is made that a locally strengthened Definition 16 works for arbitrary embeddings.

## Reproducible scope check

Python 3 with assertions enabled. Keep p→x and p→y fixed. Enumerate optional links from anchors p,q and optional blocking edges to one marker, at most one edge per ordered pair. Nodes persist and therefore outer track is identity. The critical-overlap argument above is deductive. This program checks that specific overlap, enumerates host extensions and checks an independently expressed sole-witness criterion. It is not a general critical-pair generator.

```python
from itertools import product

# Types A (anchor), W (witness), Z (marker). Each pair has at most one edge.
# The rule deletes the link to x while retaining the link to y.
def valid(edges, v):
    return any(s == v and (w, "z") not in edges for s, w in edges)

def classify(edges, anchors):
    return {v for v in anchors if not valid(edges, v)}

left = {("p", "x"), ("p", "y")}
removed = {("p", "x")}
right = left - removed
# check(C2) has one link. Its conflicting matches must use a deleted edge.
overlaps = [(s, w) for s, w in left if (s, w) in removed]
assert overlaps == [("p", "x")]
assert all(any(u == s for u, w in right) for s, _ in overlaps)
assert right <= left and valid(right, "p")
for n in (2, 3, 4):
    witnesses = ["x", "y", "u", "v"][:n]
    anchors = ["p", "q"]
    optional = sorted(({(a, w) for a in anchors for w in witnesses} - left)
                      | {(w, "z") for w in witnesses})
    total = regressions = 0
    for bits in product((False, True), repeat=len(optional)):
        before = left | {e for e, keep in zip(optional, bits) if keep}
        after = before - removed
        old, new = (classify(g, anchors) for g in (before, after))
        lost = new - old
        # Independently characterize exactly when x was the sole usable link.
        only_x = ("x", "z") not in before and all(
            ("p", w) not in before or (w, "z") in before for w in witnesses[1:])
        assert lost == ({"p"} if only_x else set())
        assert old <= new
        total += 1
        regressions += bool(lost)
    print(n, total, regressions)
assert valid(left | {("y", "z")}, "p")
assert not valid(right | {("y", "z")}, "p")
assert valid(right | {("y", "z"), ("p", "u")}, "p")
```

| Witness nodes | Host configurations | Fresh failures at p |
|---:|---:|---:|
| 2 | 16 | 4 |
| 3 | 128 | 24 |
| 4 | 1,024 | 144 |
| Total | 1,168 | 172 |

The counts also follow by enumeration. For n witnesses, q has 2^n choices. x must be unblocked and y blocked. Each extra witness allows three combinations of link and block that do not provide an alternative. Thus 2^n × 3^(n−2) hosts regress. These are finite enumerations, with no frequency inference about real repositories. The last three assertions distinguish an initially valid anchor, the failing candidate and a valid alternative witness.

## Provisional architecture and explicit constraint categories

The original three categories remain useful. Protection is independent of strictness. An API may have a gradual ownership target while its existence is protected. The following dimensions allow one property to participate in several decisions without duplicating its mathematical predicate.

| Dimension | Values or required data | Consequence |
|---|---|---|
| Subject and scope | State, individual match, transition or sequence. Pin schema, version, domain, quantifier and occurrence identity | A true final-state predicate alone cannot establish that an edit was authorized |
| Enforcement | Hard invariant, gradual target, advisory preference | Hard failures block publication. Gradual targets have an explicit progress contract. Advisory values only rank eligible choices |
| Protection | Protected identities, relationships or evidence, permitted changes and authorizing scope | Check separately even if all state predicates hold. Record authorized removal apart from repair |
| Progress | Full satisfaction, conditional preservation, no fresh failures, strict count decrease or separately justified nested measure | Specify the baseline and whether progress is required per step or by a checkpoint. Conditional preservation alone is insufficient on broken inputs |
| Evidence | Required coverage, completeness for negation, track and provenance, supported evaluation fragment | Keep satisfaction, violation, unknown and unsupported distinct. Loss of coverage never earns progress |
| Interaction | Priority, group, dependencies, approved exceptions and stopping rule | A lower score cannot override protection or hard obligations. Identify conflicts or return blocked |

For each constraint retain a stable ID and version, owner, predicate, scope, evaluation point, enforcement and protection fields, evidence requirements, progress measure and decision rationale. A hard invariant already broken at entry needs an explicit recovery boundary. Under a hard publication gate, intermediate incomplete states remain isolated. A verified empty domain and an extractor failure must produce different evidence.

### Responsibilities and decision order

| Responsibility | Output or boundary |
|---|---|
| Audit Engine | Pins intent, coverage, constraint classification, comparison baseline and scope of authority |
| Graph Engine | Supplies qualified typed operators, applicability, occurrences and partial tracks with stable identities |
| Constraint evaluation | Returns truth, evidence and witness alternatives in the supported fragment |
| Transformation guards | Record sufficient, necessary or inconclusive evidence with assumptions and rule version. Withhold the disputed shortcut |
| Consistency evaluation | Compares failure identities, authorized removals, new violations, counts and any separately qualified nested measure |
| Independent verification | Rebuilds the isolated result from authoritative facts and evaluates the complete obligations independently of guard predictions |
| Decision authority | Enforces hard gates and protection, then the progress policy. Only eligible candidates may be ranked. Publication remains separately authorized |

These are responsibilities, with deployment and module boundaries open. Keep Habel–Pennemann guards available for hard requirements and Kosiol tracking available for partial repair. Do not silently coerce arbitrary conditions into the journal's linear fragment. Early ranking may guide search only. Conflicting evidence blocks automatic admission.

| Discriminating case | Proposed decision |
|---|---|
| One of two missing owners assigned, no new failures | Eligible under a strict gradual policy. Fails a hard full-satisfaction gate |
| Protected unowned API removed without authority | Reject even if the remaining graph is valid |
| Authorized removal of the last unowned API | Record removal and reassess scope. No automatic repair credit |
| Two old failures removed and one new failure created | Reject under a no-fresh-failures requirement even when count falls |
| Alternate witness survives and satisfies the suffix | Sustainment possible. Neutral steps do not establish strict descent |
| Incomplete blocking-edge extraction | Unknown. Hold admission until coverage is established |
| No admissible move with obligations outstanding | Report blocked with remaining failures. Do not report successful completion |

### Literature that may change this basis

Targeted screening only. No full proof qualification of these additional papers or equivalence claim between public and personal copies. The reviewed passages do not settle the Proposition 4 issue.

1. [A. Lauer, Rule-based Graph Repair using Minimally Restricted Consistency-Improving Transformations](https://arxiv.org/pdf/2307.09150), thesis, abstract and PDF pp. 29–30, 77. Compare progress at the first unsatisfied layer with outer occurrence counts. Demand a precise ordering before accepting it as a termination measure.
2. [A. Lauer, J. Kosiol and G. Taentzer, Empowering model repair](https://doi.org/10.1007/s11334-024-00587-w), extended version, §§7–8. Examine first for interactions among constraints. Check circular conflict-freeness and rule-set assumptions before transferring a repair guarantee. Protect already repaired obligations explicitly.
3. [L. Fritsche et al., Using weakest application conditions to rank graph transformations for graph repair](https://lmcs.episciences.org/17597/pdf), LMCS 22(1), 2026, pp. 10:29–30 and 10:37. Compare predicted impairment and repair counts against independently observed changes. Retain the separation between eligibility and ranking.

Revisit each affected dimension when later evidence changes its assumptions. Record the revised scope, an example distinguishing the old and new decisions, and the remaining uncertainties before promoting a proposal.
