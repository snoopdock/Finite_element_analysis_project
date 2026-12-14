"""C01: distinguish semantic product edges from observed native append occurrences."""
from collections import Counter, defaultdict


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def verify_expansions(r, P, expected, actual, steps, done):
    """Check every appended edge against the exact product and a per-step ledger.

    STEP: sequence, source graph ID, Buchi ID, closed-before, list-size before,
          list-size after, acceptor-done-after.
    APPEND: sequence, target graph ID, Buchi ID, rule.
    The final product multiset must equal the sum of *all* recorded appends.
    """
    by_source = defaultdict(Counter)
    for (a, b, rule), n in expected.items():
        by_source[a][(a, b, rule)] = n
    rows = r['STEP']
    need(len(rows) == steps and steps > 0, 'expansion step coverage')
    nodes = set(P.values())
    additions = defaultdict(Counter)
    for seq, t, b, rule in r['APPEND']:
        need((t, b) in nodes and seq.isdecimal() and 1 <= int(seq) <= steps
             and seq == str(int(seq)), 'append identity')
        additions[seq][((t, b), rule)] += 1
    cumulative = Counter()
    sizes = Counter()
    visits = Counter()
    repeat_blocks = 0
    for k, row in enumerate(rows, 1):
        seq, s, b, closed, before, after, stop = row
        src = (s, b)
        need(seq == str(k) and src in nodes and closed in ('true', 'false')
             and stop in ('true', 'false'), 'expansion step identity')
        need(stop == ('true' if done and k == steps else 'false'), 'expansion stop chronology')
        need(int(before) == sizes[src] and int(after) >= int(before), 'append size continuity')
        block = Counter({(src, dst, rule): n for (dst, rule), n in additions[seq].items()})
        need(sum(block.values()) == int(after)-int(before), 'append delta census')
        exact = by_source[src]
        if closed == 'true':
            need(not block and visits[src] > 0, 'closed-source append or unseen closed source')
        elif stop == 'true':
            # Native counterexample detection may interrupt the final expansion.
            need(not block-exact, 'terminal expansion exceeds enabled product')
        else:
            need(block == exact, 'nonterminal expansion must equal enabled product')
        if block and visits[src] and closed == 'false':
            repeat_blocks += 1
        visits[src] += 1
        cumulative.update(block)
        sizes[src] = int(after)
    need(cumulative == actual, 'append ledger vs stored product multiplicity')
    need(set(actual) <= set(expected), 'unexpected semantic product edge')
    if not done:
        need(set(visits) == nodes, 'positive product source coverage')
        need(set(actual) == set(expected), 'positive semantic product edge coverage')
    return {'native_append_occurrences': sum(actual.values()),
            'distinct_product_edges': len(actual),
            'excess_over_single_expansion': sum((actual-expected).values()),
            'repeated_nonempty_expansion_blocks': repeat_blocks,
            'observed_expansion_steps': steps}
