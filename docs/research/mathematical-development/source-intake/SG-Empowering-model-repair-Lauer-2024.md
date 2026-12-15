# Empowering model repair — scope, ordering and evidence

2026-12-15 · Supplemental research on main after 29cee46e52d9ccc3d5e4a73f3402258e6f219c41. [Substitution review](SG-SUP12-B-substitution.md) · [Provisional architecture](SG-SUP12-Proposition-4-and-constraint-categories.md) · [Issue crosswalk](SG-SUP12-KSTZ-reconciliation.md)

## Decision

Retain a candidate planning step for a qualified subset of constraints and a fixed repair catalogue. Protect completed phases at repair-sequence boundaries. Separately enforce obligations that must hold throughout or at publication. Keep the existing admission authority, independent checker and provisional responsibility split. No production implementation, new OI allocation, formal qualification, GROOVE restart, Stage1 change or MDP resumption.

## Source and limits

Alexander Lauer, Jens Kosiol and Gabriele Taentzer, [Empowering model repair — extended version](https://doi.org/10.1007/s11334-024-00587-w), Innovations in Systems and Software Engineering 20 (2024), 597–618. Uploaded s11334-024-00587-w.pdf, 22 pages, 1,698,822 bytes, SHA-256 106d13ff296416266049a414b1fb3eb156b897c6f5271f804da5ac1671f25417a. Physical page i corresponds to 596+i. ScholarGPT matched OpenAlex W4404044210. Publisher HTML was compared to the rendered formulas. This is a targeted proof review with bounded models. No formal certification or replication of Henshin.

Definitions 2.1–3.3, pp. 598–600, use finite typed graphs, injective occurrences and finite constraint sets. The admitted roots prohibit a pattern P or require that each P extend along a fixed inclusion to Q. Existence uses the empty premise. Arbitrary Boolean bodies and deeper alternation require separate support.

- SUP12-B's mixed pair uses a positive and a negative condition at the same binding. Its unrestricted syntax is outside Definition 3.1. Preserve the binding when testing extensions. A compilation into several constraints would need proof of equivalence and preserved repair effects.
- Kosiol's loop example needs a witness with a negative suffix. The anchor example uses universal, existential and universal levels. Neither is directly admitted. Testing a fixed positive Q at a prefix cannot establish absence of blocking edges. The Proposition 4 restriction stands. Treat an unsupported translation as unsupported.
- Positive control. If every anchor merely needs any linked witness, deletion of one link is harmless at that anchor when a second link survives. Requiring an unblocked witness changes the predicate. Collapsing those two requirements would accept the earlier failing host.

## Three measures of progress

Definitions 4.2–4.3 and 5.3–5.5, pp. 600–603, compared with §10 and Appendix A.3. Keep truth, the Kosiol count of failing premise matches M, and Lauer's sum V of failed intermediate extension tests separate. For prohibition, each occurrence counts once. For positive extension, for every injective p count each intermediate I with P strictly contained in I and I contained in or equal to Q for which p has no compatible extension. Q is included when P is proper. This counts missing pattern extensions, not edit distance. For a finite host and fixed family, V=0 iff M=0. Count maps consistently under symmetries.

| Ownership state | M | V | Interpretation |
|---|---:|---:|---|
| Two APIs and no owners | 2 | 4 | Each lacks both extensions |
| One unlinked owner created | 2 | 2 | An owner can be matched at either API |
| One API linked | 1 | 1 | One complete obligation discharged |
| Both linked | 0 | 0 | Constraint holds |

The first gain can occur by introducing an unrelated owner. Never equate V with the number of repaired APIs. An intermediate pattern can be disconnected and depend on evidence beyond the changed neighborhood. Invalidate those matches on first insertion or last deletion of a witness type. Recheck actual authorized ownership before crediting a completed repair.

**Figure 16 audit.** For G2 → H2 the two unserved clients become three while an unlinked account appears. The figure and prose give M from 2 to 3 and V from 4 to 3. The displayed cardinalities in Appendix A.3 item 2 on p. 617 reverse M. Read the non-implication in Lemma 10.3(2) using the figure. The reverse transition illustrates item 4. Item 3 distinguishes partial from complete progress. Item 1 follows because a direct check preserves Q among the intermediate extensions and requires each new premise to be served.

## Formula qualification

Definition 5.5 equation (3), p. 603, prints IG(P,G) in both PDF and [publisher HTML](https://link.springer.com/article/10.1007/s11334-024-00587-w). The surrounding discussion, metric and proof of Lemma 5.1 use IG(P,Q). The choice matters. Let G contain one API with a linked owner and an isolated unrelated log node. Delete only the log. Both ownership extensions survive. With the evident inclusion P into G, the literal family includes G itself. The original match extends to G by identity and cannot extend to G inside the smaller result. Thus the literal test can reject an unrelated deletion. An arbitrary host also lacks a canonical single inclusion of P across all matches.

Use IG(P,Q) as an explicit **project interpretation**, pending clarification. Under this reading new matches contribute zero, surviving matches lose no supported intermediate extension, and deleted matches remove nonnegative contributions. Hence V cannot rise. A removed violating match or a surviving match gaining a missing extension forces a strict decrease. This proves the numerical implication used here. It does not assert an author-issued correction.

## What the ordering guarantee needs

1. Check each constraint under Definitions 7.1–7.2. For positive extensions at least one of the two internal conflict directions must be absent. Prohibition is individually circular conflict-free. This does not supply a repair.
2. Definitions 7.3–7.5 require an available sequence starting at P, satisfying its target at the end, preserving the original P nodes and having a directly maintaining derived rule. Preserving nodes supports embedding without external dangling edges. For example, an edgeless forbidden node cannot be eliminated by this scheme. Record the actual allowed sequences and their derived rules. Arbitrary user edits are outside the claim.
3. Definitions 7.6–7.8 give an edge A → B if some allowed derived repair for A can fail direct maintenance of B. This is a possible effect, including partial loss. Repair A before B. Bind the graph to rule versions, constraint versions and coverage of the sequence catalogue. A newly authorized sequence can invalidate the order.
4. Lemma 7.2 and Algorithm 1 provide sufficient independence tests. Failure to prove independence leaves a possible edge. Track confirmed edges separately from conservative edges. Reset the conflict flag for each comparison and accumulate edges by union. An acyclic sound overapproximation suffices. A cycle there may be spurious. Even a genuine cycle does not prove unsatisfiability. Re-examine the rules or withhold the one-pass plan.
5. Algorithms 2–3 and Theorem 8.1, pp. 609–611. Recompute violating matches and choose an actual violation. Strict progress uses both direct maintenance and the fact that the selected occurrence is destroyed or extended to a full Q by the embedded repair. Maintenance alone admits identity. Each phase has at most its entry M completed repairs. A later phase cannot invalidate a completed earlier one, otherwise a backward edge would exist. Induct over the finite order. This does not bound total repairs by the initial sum of M because earlier repairs may increase later counts. Corollary 8.2 is sufficient only.
6. Apply the guarantee at completed sequence boundaries. A derived span records net effects. For example, a sequence may insert then remove a temporary marker en route to establishing an owner link. Its net effect hides the marker. If markers are forbidden throughout, inspect each elementary transition. No claim of minimum edits, unique outcome, unconditional termination of plan discovery or preservation of application behavior follows.

## Bounded ordering test

Two APIs, zero to two initial owners, arbitrary ownership links, and one optional tag loop per owner. A requires every API to have an owner. Its repair creates a fresh owner and link. B requires every owner to have a tag. Its repair adds a tag loop. Types are distinct. Neither repair creates a new premise of its own type. A can add an untagged owner. B cannot affect A. Compare A then B with the reverse, one pass each, recalculating after each repair.

| Initial owners | Starting hosts | A then B failures | Reverse failures |
|---:|---:|---:|---:|
| 0 | 1 | 0 | 1 |
| 1 | 8 | 0 | 6 |
| 2 | 64 | 0 | 28 |
| Total | 73 | 0 | 35 |

For n owners, there are 2^(3n) hosts. Reverse failures number 2^n times (2^(2n) − (2^n−1)^2). In 11 hosts B starts true and A temporarily breaks it. A policy that protects every initially valid constraint at every step needs a different repair, such as creating an already tagged owner, or a separately authorized isolated transaction where only publication requires validity. Never silently weaken a hard invariant. These counts describe the finite fixtures only.

## Integration and remaining questions

| Existing review questions | Proposed evidence |
|---|---|
| A, F — progress and identity | Store failing outer bindings, missing intermediate extensions, newly broken and restored obligations and authorized removals separately |
| B, C — translation and applicability | Pin the P inclusion, check rule applicability and node survival, test a surviving alternate match and an unsupported negative suffix |
| D, E — coverage and guards | Rebuild global intermediate witnesses independently, preserve the formula interpretation and provenance for each edge, and withhold admission on missing evidence |
| G, H — interaction and stopping | Add enforcement times of every step, sequence boundary, completed phase and publication. Record catalogue coverage, topological order, phase entry counts, protected prefix and stopping reason |

The Audit Engine owns obligations and enforcement times. The Graph Engine supplies occurrences, tracks and dependency evidence. A planning function proposes sequences and order. The independent checker validates commitments. Existing decision authority retains approval. This is a change to the working design, with no new mandatory module or frozen schema.

Section 9 reports five synthetic sizes, 100–1,000 nodes, 56–605 steps and 120–10,169 ms in a restricted EMF/Henshin prototype with generated rules. These observations establish no asymptotic complexity or backend preference. Future comparisons should vary match overlap, intermediate pattern count, cyclicity and sequence length.

Next targeted source is Lauer's [thesis](https://arxiv.org/abs/2307.09150), cited as [23] by this paper, for deeper conditions. Compare [Fritsche et al.](https://doi.org/10.46298/lmcs-22(1:10)2026) later for ranking. Neither receives full qualification here.

## Executable fixtures

Python 3 with assertions enabled. The metric comparison considers arbitrary snapshot pairs. Only the ordering test executes the two specified repairs. The last assertion group uses distinct typed elements to check the equation-domain example. No general graph rewriting runtime is implied.

```python
from itertools import product

# Fixed API nodes 0,1. Distinct types for APIs and owners.
# owner IDs are 0..n-1. A bit in a row denotes an ownership edge.
def counts(s):
    n, rows = s
    missing = sum(row == 0 for row in rows)
    # P = one API. The intermediate graphs add an owner, then the edge.
    return missing, missing + (len(rows) if n == 0 else 0)

states = [(n, rows) for n in range(3)
          for rows in product(range(1 << n), repeat=2)]
pairs = list(product(states, repeat=2))
def fine_only(s, t):
    m, v = counts(s)
    k, w = counts(t)
    return w < v and k == m
assert counts((0,(0,0))) == (2,4)
assert counts((1,(0,0))) == (2,2)
assert counts((1,(1,0))) == (1,1)
print("metric", len(states), len(pairs), sum(fine_only(s,t) for s,t in pairs))
# Independent reproduction of the direction of Fig. 16, G2 to H2.
assert counts((0,(0,0))) == (2,4) and counts((1,(0,0,0))) == (3,3)

def failures(n, rows, tags):
    return ({i for i, row in enumerate(rows) if not row},
            {i for i in range(n) if not tags & (1 << i)})

def schedule(n, rows, tags, order):
    for phase in order:
        while True:
            pre = failures(n, rows, tags)
            if not pre[phase]:
                break
            i = min(pre[phase])
            if phase == 0:
                rows = tuple(1 << n if j == i else r for j,r in enumerate(rows))
                n += 1
            else:
                tags |= 1 << i
            post = failures(n, rows, tags)
            assert post[phase] == pre[phase] - {i}
            if phase == 1:
                assert pre[0] == post[0]
    return failures(n, rows, tags)

runs = reverse_bad = initially_clean_broken = 0
for n, rows in states:
    for tags in range(1 << n):
        pre = failures(n, rows, tags)
        ordered = schedule(n, rows, tags, (0,1))
        reverse = schedule(n, rows, tags, (1,0))
        assert ordered == (set(), set())
        assert reverse == (set(), set(range(n, n + len(pre[0]))))
        runs += 1
        reverse_bad += bool(reverse[1])
        initially_clean_broken += bool(pre[0]) and not pre[1]
print("order", runs, reverse_bad, initially_clean_broken)

# Eq. (3). One API, one linked owner and an unrelated isolated log node.
# For the fixed API binding, the host G itself extends P but cannot fit H.
G = {"api", "owner", "edge", "log"}
H = G - {"log"}
assert all(I <= H for I in ({"api","owner"}, {"api","owner","edge"}))
assert not G <= H
```

Expected output is `metric 21 441 2` and `order 73 35 11`.
