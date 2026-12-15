# SUP12-B — When does substitution preserve satisfaction?

2026-12-15 · Supplemental research · [Earlier review](SG-SUP12-KSTZ-reconciliation.md) · [Proposition 4 and provisional architecture](SG-SUP12-Proposition-4-and-constraint-categories.md)

This note refines questions B and E. It leaves the eight review questions, architecture status, official backlog, production authority, GROOVE hold and MDP hold unchanged. The examples and qualifications below are independent project analysis, with no claim of an author correction.

## Habel and Pennemann (2005)

Source: Nested Constraints and Application Conditions for High-Level Structures, Definition 2 pp. 295–296, implication definitions, Fact 7 and Lemma 1 p. 298. Supplied PDF SHA-256 cb71aa4eadccacc9705125ba2e5a1ca1b6e4c4b66b5a1b8a688cec0bed73ea2c.

**Finding.** Lemma 1(1) fails under an unrestricted reading of equivalent as object-equivalent throughout a nested formula. A context-sensitive reading is sound. Part (2) explicitly distinguishes outer implication from morphism implication. Keep this distinction for substitution too.

### A closed formula that changes truth

Use directed graphs with injective morphisms as M. Let P consist of two distinct labelled positions 1 and 2, with no edges. The numbers are bookkeeping positions only. Both nodes have the same type and can be swapped. Let A and B be basic existential extensions adding a self-loop to position 1 and position 2 respectively.

At a fixed injective match p=(u,v), A asks for a loop at u and B for one at v. As whole-object constraints, each basic existential has to hold at every M-match of P by Definition 2. Swapping the two positions bijects these matches in every graph, including the empty match set. Thus A and B are object-equivalent.

Let o be the unique map from the empty graph to P. Consider the one-hole context

    F[X] = ∃(o, X ∧ ¬B).

Its outer base has exactly one empty match. The existential extension selects one ordered pair and both inner operands use that same pair. In the graph with looped u and unlooped v, F[A] holds via (u,v). F[B] is false in every graph since it requires B and its negation at one match. Only the hole was changed. Swapping the match everywhere would also change the fixed reference B.

This completes the argument beyond merely observing a local disagreement. A single substitution changes a closed sentence.

### Why the evaluation level must be explicit in both directions

Compare D = A ∨ B with E = ∃(id_P, A ∨ B). At every injective match the identity forces the unique extension to be that match. They agree pointwise on M. At object level D means (all A) or (all B), whereas E means all pairs satisfy (A or B). The same two-node host makes D false and E true. This example only claims pointwise agreement on M. It does not assert agreement on arbitrary non-injective morphisms.

### Sufficient substitution rule and proof

1. Preserve the domain and binding of the replaced condition. At an object-level Boolean position require object equivalence.
2. Within a quantified body require equal truth at every reachable extension with the very same assignment and host. Mutual morphism implication on the full domain is a sufficient stronger certificate. For rule conditions include every actual match or comatch allowed by the profile.
3. Proof by induction from the hole outwards. Negation and Boolean combinations preserve equal truth at the current evaluation level. At a quantifier the extension set is unchanged, and the two bodies select identical truth values for each extension. Both existential and universal aggregation therefore agree, including empty extension sets. At the root apply the same object aggregation on both sides. Do not silently change root evaluation mode.
4. For condensation, if X implies Y at the required level, remove Y from a conjunction or X from a disjunction, retaining the supporting operand. Revalidate successive eliminations. This finding does not challenge the separate inner/outer distinction in Lemma 1(2).

## Connection to Kosiol et al. (2022)

See the linked Proposition 4 note for Definitions 15–16 and the existential induction in Lemma 5, p. 24. The operations differ.

| Operation | Held fixed | Required evidence |
|---|---|---|
| Replace a predicate | Same host and binding | Same truth at each relevant evaluation point |
| Replace an existential witness after a rewrite | Surviving prefix in the result | At least one extension satisfying the full remaining formula in the actual result |

For witness replacement the original and new witnesses may differ. Equality of their entire neighborhoods is unnecessary. A surviving prefix alone does not establish satisfaction. For a universal body all admissible extensions must pass. These are semantic checks for concrete evaluation. A static rule certificate must establish the obligations across all admitted hosts.

The common requirement is to preserve the truth needed by the enclosing expression with its bindings intact. The proof obligations are distinct. A whole-graph score cannot discharge either. Retain the conservative policy for Proposition 4 and keep the combined architecture provisional.

## Bounded reproduction

Python 3 with assertions enabled. Nodes have optional self-loops only. No off-diagonal edges are needed. The swap argument above covers arbitrary hosts. The position pair is ordered and injective.

```python
from itertools import permutations, product
counts = [0]*5
for n in range(5):
    pairs = list(permutations(range(n), 2))
    for loops in product((False, True), repeat=n):
        a = [loops[i] for i,j in pairs]
        b = [loops[j] for i,j in pairs]
        assert all(a) == all(b)
        nested = any(x and not y for x,y in zip(a,b))
        replaced = any(y and not z for y,z in zip(b,b))
        assert not replaced
        assert nested == (any(loops) and not all(loops))
        outer = all(a) or all(b)
        wrapped = all(x or y for x,y in zip(a,b))
        for k, value in enumerate((1, len(a), sum(x != y for x,y in zip(a,b)),
                                   nested != replaced, outer != wrapped)):
            counts[k] += value
print(counts)
```

Observed [31, 248, 124, 22, 9] for hosts, ordered matches, local disagreements, changes to F and changes between D and E. The 22 mixed hosts have both kinds of node. The nine reverse examples have at least two nodes and exactly one unlooped node. Empty and one-node hosts exercise vacuous outer truth.

For subsequent repair literature, identify the binding retained by each proposed simplification, the host where a replacement is checked, and whether the result concerns a concrete step or all applications. Route unsupported substitutions to unsimplified evaluation when feasible. Otherwise withhold automatic approval.
