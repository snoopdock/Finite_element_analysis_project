# SUP12 and graduated graph consistency — research reconciliation

2026-12-15 · Supplemental source examination on main · Baseline 3def0e1ff096253b0648042f1221c69a8d3e5b77

The owner resumed this specific literature comparison and requested issue reconciliation and a combined architectural proposal. [GROOVE-HOLD-001](../../semantic-engine/supplemental-research/R6-SG/SG-R09/groove/GROOVE-HOLD-001-decision-rationale-and-literature-pause.md) and [MDP-HOLD-001](../MDP-M1d-B15-suspension-and-resumption.md) remain in effect for GROOVE and M1d-B16. OI-10 authority remains on hold. Stage1 was read only. No official OI disposition, production adoption, new core lineage or change to frozen counts. The local questions below are inputs for later M1e review.

## Sources and decision

Retain the guard construction and the assessment of individual transformations as separate contributions. Keep both versions of the latter for traceability. The supplied main.pdf is the 2022 journal paper. Its 2021 DOI registration string and the request's 2002 date do not identify separate versions of this attachment.

| Source | Supplied bytes | SHA-256 |
|---|---:|---|
| [SUP12 intake §4](SG-SUP-2026-12-14-graph-conditions-and-verification.md), Habel & Pennemann, Nested Constraints and Application Conditions for High-Level Structures (2005), pp. 293–308 | 288607 | cb71aa4eadccacc9705125ba2e5a1ca1b6e4c4b66b5a1b8a688cec0bed73ea2c |
| [Kosiol et al., ICGT 2020](https://doi.org/10.1007/978-3-030-51372-6_14), pp. 239–256 | 708449 | 7bdb8f1ef45be0e6efbef61e2a632bbcd2c47849fae1a0ddd5d0142c83a9f288 |
| [Kosiol, Strüber, Taentzer & Zschaler, Science of Computer Programming 214 (2022), 102729](https://doi.org/10.1016/j.scico.2021.102729), pp. 1–26 | 1142514 | a9bd2a4c587c5e9a2e5773b63d3bdb7741c4725a9b80518f6078a167ef925110 |

### What each result supports

- SUP12 §§2–6 assumes adhesive HLR structure, the specified morphism class, binary coproducts and epi–M factorization. Theorems 1–2 transfer a result constraint to a comatch and then a match for valid double-pushout (DPO) derivations. Theorem 3 distinguishes guaranteeing the result from preserving a constraint conditional on a valid input. A preservation guard is vacuous on invalid input. Check actual applicability separately. For nonempty bases, Definition 2 distinguishes object and match satisfaction. Translate explicitly to closed conditions over the empty graph before comparison.
- Journal §§3–4 uses finite graphs over a fixed type graph, injective occurrences and matches, DPO steps and linear conditions in alternating quantifier normal form of positive nesting depth. Its static criteria cover arbitrary depth within that fragment. General Boolean trees, incomplete repository facts and portfolios of constraints need separate treatment. Count injective maps consistently, including edge identity. A backend deduplicating by image can change the count.
- Definitions 10–12, pp. 8–10. Write N for violations and R for relevant occurrences of one fixed constraint. A universal constraint counts failed outer matches. An existential uses R=1 and N in {0,1}. The index 1−N/R uses zero for the fraction when R=0. Distinguish a verified empty domain from failed extraction. Keep the index for descriptive reporting. Sustainment requires N_after ≤ N_before and improvement requires strict decrease. A rule called improving can have neutral applications. Strong improvement requires progress on every applicable inconsistent input.
- Journal p. 9 footnote 1 acknowledges the conference error. Its wording names sustainment implying preservation. That implication still follows from index 1 characterizing satisfaction. The failing link in conference Theorem 2 is direct sustainment implying index sustainment. Delete the only owned API of two, retaining the unowned one. No fresh violation appears, yet the index drops from 1/2 to 0. For conference Theorem 3, delete two owned and one of two unowned APIs. One violation disappears yet the index falls from 1/2 to 0. Include incident edges in deletion rules. The count revision resolves both examples.
- Journal Definitions 13–14 and Theorems 1–2, pp. 11–12, proofs p. 21. For universal constraints, every post-violation must come from an old occurrence, and that occurrence must already have violated the constraint. The partial injective track makes this an injection into old violations. Repair or loss of one old violation makes the image proper. Finiteness yields strict decrease. For existential constraints use the binary case. Guarantee gives direct improvement only starting inconsistent. At rule level require an actual applicable improving instance. A structural match alone may fail gluing or its guard.
- Proposition 2, pp. 10 and 20. A fixed finite initial N bounds a sequence of strict decreases by N steps. A stuck state can still violate the constraint. Switching targets, changing extraction coverage or permitting neutral steps breaks this argument.
- §§5–6 and Appendix. Definition 15 and Theorem 3 give a sufficient test through Lemma 4. Proposition 3 constructs restrictive negative application conditions for plain rules. Theorem 4 via Lemma 6 supplies a necessary interaction for direct improvement. Its absence can rule direct improvement out when analysis is complete. Its presence does not certify progress. Table 3 reports 16 sustaining classifications and 7 negative improvement classifications across 21 rule–constraint pairs on separate tasks. Positive application conditions were incorporated into left sides for the study. These are reported results, not a replication or a backend qualification.

## Independent review flag for Definition 16, Lemma 5 and Proposition 4

This is a project counterexample under the printed definitions (pp. 15, 23–24), separate from the acknowledged conference correction. Seek independent adjudication before relying on Proposition 4.

Take one node type and one loop-capable edge type. C0 is empty, C1 is a single node, C2 extends it by one self-loop. Use the inclusions and the linear constraint ∃(C1, ∀(C2, false)). It asks for a node without a self-loop. A C1 match can land on a looped node because a graph monomorphism need not be induced.

Let L = G contain isolated a and looped b. Let K = R = H contain b with its loop. Use an unconditional rule, inclusion legs and the identity match. Deleting a is a valid DPO step with context K, no dangling edge and no identifications. G satisfies the constraint via a. H fails it. The existential violation count rises from 0 to 1.

1. For check(C1) the only conflicting overlap up to isomorphism maps its node to a. Joint surjectivity leaves no extra context. Its empty prefix survives. Definition 16(1) accepts b as an extension of that prefix.
2. The rule creates nothing, so check(C2) has no new occurrence and Definition 16(2) is vacuous. These exhaust the quantified levels. The stricter Definition 15 rejects the deletion.
3. In the existential induction step on p. 24, a preserved extension at b restricts backwards to b. It cannot restrict to the original satisfying witness a, which has no track. Lemma 3 needs a tracked occurrence. A replacement agreeing only on the prefix need not satisfy the remaining formula.

For this case, require evaluation of the full suffix at the replacement in the actual result. A test in a minimal overlap alone may miss host context. This is a conservative runtime check, with no general replacement static theorem claimed. The issue does not invalidate the count argument in Theorems 1–2.

## Reconciliation of 21 proposals

S denotes SUP12-OI and K denotes KSTZ. Each original proposal has one primary home. The eight rows are local review questions. References use the [semantic crosswalk](../../semantic-engine/OI-crosswalk.md) and [AE-46](https://github.com/snoopdock/Finite_element_analysis_project/blob/stage1/section-uuids/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md) as routing context only. Each row inherits the highest proposed priority among its members.

| Local question | Inputs | Related OI | Disposition and discriminating check |
|---|---|---|---|
| A. What counts as progress? | S01 K01 K02 | 05, 09 | Version decision resolved for research. Keep invalid-to-worse, denominator dilution and shrinking-domain fixtures. Policy remains open. |
| B. Which substitutions are sound? | S02 K10 | 13, 14 | Critical. Swapping the two positions of an ordered pair preserves a whole-graph all-pairs ownership test but changes a fixed match. Require pointwise equivalence at nested positions. SUP12 Lemma 1 remains under review. Reject unsupported translations. |
| C. Does a derivation exist? | S03 S08 | 11, 13 | Critical. Qualify typed morphisms, gluing and complements. A dangling deletion must fail even with a true guard. Distinguish impossibility from an unavailable algorithm. |
| D. Is evidence comparable? | S04 K05 K12 | 05, 10 | Critical. Delete an ownership edge, then simulate losing the extractor. Only a complete snapshot can establish absence. Reconcile incremental results to independent rebuilds. |
| E. Can we trust the guard? | S05 S06 S07 K09 | 02, 06, 11, 14 | Critical. Require complete overlaps, resource bounds, independent post-evaluation and the loop example above. A timeout yields unknown. Keep necessary and sufficient evidence separate. |
| F. Which findings survived? | S09 K03 K04 K11 | 09, 10, 14 | Critical. Distinguish repaired, still failing, newly failing, structurally removed and untraceable. Test parallel edges, renaming, deletion and recreation with the same label. Require separate authority to remove protected content. |
| G. Which trade-offs are admissible? | K06 K08 | 05, 09, 13 | Critical. Counts alone can hide a fresh severe regression. Test two resolved minor findings plus one new critical finding. Keep priority policy explicit. |
| H. Why must the process stop? | K07 | 02, 03, 10 | High. Separate a strict descent bound from resource exhaustion, lack of an applicable rule and full satisfaction. Test neutral cycles and alternating repairs. |

## Candidate architecture under existing authority

1. **Audit Engine intent and evidence.** Pin graph, schema, extractor, rule and constraint versions, coverage, identity policy and authorized scope. Declare hard invariants, gradual targets and permitted removals. Return unknown on missing evidence and unsupported on an unqualified fragment.
2. **Graph Engine semantics.** Supply typed matching, DPO applicability, occurrence evidence and partial track maps through qualified operations. Check translation on a common fragment. For each API, require an ownership extension at that very API. Test the empty population and a mixed pair. Keep policy outside the backend.
3. **Guard evaluation.** Apply SUP12 guarantee guards to hard result requirements. Use preservation only with an established valid baseline or an explicit conditional objective. A guarantee guard for an entire broken target could block every partial repair. For gradual targets retain the 2022 interaction tests as evidence with their logical direction. Withhold the disputed shortcut.
4. **Isolated candidate and independent checker.** Compute the proposed result without publishing it. Rebuild occurrences independently, reconcile tracks, verify hard postconditions and evaluate the full nested formula. Withhold a decision on guard disagreement, incomplete coverage or ambiguous identity. Persist counterexamples with the match and rule context.
5. **Decision evidence.** Report counts, index, fresh violations, changed witnesses, authorized removals, coverage and stopping reason. Candidate strict policy for a fixed finite target set requires no new violations, no unauthorized losses, componentwise nonincrease and at least one strict decrease. Then the sum of counts descends. This project extension can block trade-offs and needs separate validation. Existing authority retains publication control.

Example with two unowned APIs and a protected third owned API. Assigning the first an owner yields 2→1 and leaves the target unsatisfied. Reassigning the third API's owner to both others can also yield 2→1 but breaks the third obligation. Deleting the first API yields 2→1 through removal. The proposed decision distinguishes all three.

## Reproducible bounded checks

Python 3, assertions enabled. The first fixture checks satisfaction and deletion for the specific graph. The overlap argument above is manual. The second enumerates 81² abstract pairs with persistent position identity. It assumes complete coverage and does not enumerate DPO rules. Expected output lists declining index under direct sustainment, declining index under direct improvement, nondecreasing index with more failures, fewer failures with fresh ones and total direct improvements.

```python
from itertools import product
from fractions import Fraction

# A single node type and one loop type. Tuples encode source and target.
G, E = {'a', 'b'}, {('b', 'b')}
H = G - {'a'}
assert all('a' not in e for e in E)  # DPO dangling check
def witnesses(vertices):
    return {x for x in vertices if (x, x) not in E}
assert witnesses(G) == {'a'} and witnesses(H) == set()
assert H and all((v, v) in E for v in H)
assert {(v, v) for v in H} & E == {(v, v) for v in G} & E

# 0 absent, 1 unowned, 2 owned. Identity is stable at each position.
def metrics(state):
    bad = {i for i, x in enumerate(state) if x == 1}
    n = sum(x != 0 for x in state)
    return bad, 1 - Fraction(len(bad), n or 1)
states = list(map(metrics, product(range(3), repeat=4)))
totals = [0] * 5
for (a, x), (b, y) in product(states, repeat=2):
    assert not (b <= a) or len(b) <= len(a)
    assert not (b < a) or len(b) < len(a)
    assert not (not a and y >= x) or not b
    tests = [b <= a and y < x, b < a and y < x,
             y >= x and len(b) > len(a), len(b) < len(a) and bool(b-a),
             b <= a and b != a]
    totals = [m + int(t) for m, t in zip(totals, tests)]
assert totals == [182, 60, 262, 544, 1776]
print(len(states)**2, totals)
```

Observed output on 2026-12-15 was `6561 [182, 60, 262, 544, 1776]`. This scoped review does not certify every appendix proof, reproduce the Henshin evaluation or authorize execution.
