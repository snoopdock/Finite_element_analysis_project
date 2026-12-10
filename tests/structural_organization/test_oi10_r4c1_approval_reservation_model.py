"""OI-10 R4c.1: test-only bounded approval/reservation transition model.

No production import, real approval, reservation, verifier or persistence.
Atomic transitions are assumptions to refine and fault-test in R4c.2.
"""
from collections import Counter, deque
from dataclasses import dataclass, replace
from itertools import product
import json

import pytest


@dataclass(frozen=True)
class Operation:
    phase: str = "new"
    approved_epoch: int = -1
    approved_revision: int = -1
    owner: int = -1
    fence: int = 0
    calls: int = 0
    ack: bool = False
    rows: int = 0b111  # symbolic immutable historical responsibilities


@dataclass(frozen=True)
class State:
    cost: int
    runs: int
    revision: int = 0
    epoch: int = 0
    down: bool = False
    crash_left: int = 1
    ops: tuple = (Operation(), Operation())


@dataclass(frozen=True)
class Event:
    kind: str
    op: int = 0
    actor: int = 0
    exact: bool = True


TERMINAL = ("terminal_verified", "terminal_failed")
PENDING = ("reserved", "started")
ACTIONS = (Event("rotate"), Event("crash"), Event("recover")) + tuple(
    Event(kind, i, actor, exact)
    for i in range(2)
    for kind in ("approve", "untrusted_approve", "claim", "start", "invoke",
                 "complete", "complete_failed", "complete_bad", "ack", "revoke", "expire")
    for actor in (range(2) if kind in ("claim", "start", "invoke", "complete",
                                      "complete_failed", "complete_bad", "ack") else (0,))
    for exact in ((True, False) if kind in ("approve", "claim", "start",
                                          "invoke", "complete", "ack") else (True,))
)


def put(s, i, op, **changes):
    return replace(s, ops=tuple(op if j == i else x for j, x in enumerate(s.ops)), **changes)


def invalidated(o, kind):
    if o.phase == "reserved":
        return replace(o, phase="abandoned")
    if o.phase == "started":
        return replace(o, phase="uncertain")
    if o.phase == "approved" and kind != "rotate":
        return replace(o, phase="revoked" if kind == "revoke" else "expired")
    return o


def transition(s, e, costs, mutant=""):
    """Return original immutable state on refusal/duplicate; no implicit retry."""
    k, i, actor, exact = e.kind, e.op, e.actor, e.exact
    if s.down:
        if k != "recover":
            return s
        ops = tuple(replace(o, phase="uncertain") if o.phase in PENDING else o
                    for o in s.ops)
        refund = sum(costs[j] for j, o in enumerate(s.ops) if o.phase in PENDING)
        return replace(s, down=False, ops=ops,
                       cost=s.cost + (refund if mutant == "refund" else 0))
    if k == "recover":
        return s
    if k == "crash":
        return replace(s, down=True, crash_left=0,
                       ops=tuple(replace(o, ack=False) for o in s.ops)) if s.crash_left else s
    if k == "rotate":
        if s.epoch:
            return s
        return replace(s, epoch=1, ops=tuple(invalidated(o, "rotate") for o in s.ops))
    o = s.ops[i]
    if k in ("approve", "untrusted_approve"):
        if (o.phase == "new" and exact
                and (k == "approve" or mutant == "untrusted_approval")):
            return put(s, i, replace(o, phase="approved", approved_epoch=s.epoch,
                                     approved_revision=s.revision))
    elif k == "claim":
        bypass = mutant == "no_approval" and o.phase == "new"
        if ((o.phase == "approved" or bypass)
                and (exact or mutant == "mismatched_claim")
                and (o.approved_epoch == s.epoch or bypass or mutant == "stale_epoch")
                and (o.approved_revision == s.revision or bypass or mutant == "stale_revision")
                and ((s.cost >= costs[i] and s.runs >= 1) or mutant == "overdraw")):
            return put(s, i, replace(o, phase="reserved", owner=actor, fence=s.revision+1,
                                      rows=0 if mutant == "drop_responsibility" else o.rows),
                       revision=s.revision+1, cost=s.cost-costs[i], runs=s.runs-1)
    elif k in ("revoke", "expire"):
        return put(s, i, invalidated(o, k))
    elif k == "start":
        if (o.phase == "reserved" and exact and o.approved_epoch == s.epoch
                and (actor == o.owner or mutant == "wrong_owner")):
            return put(s, i, replace(o, phase="started"))
    elif k == "invoke":
        if (o.phase == "started" and exact and actor == o.owner and o.approved_epoch == s.epoch
                and (o.calls == 0 or mutant == "duplicate_invoke")):
            return put(s, i, replace(o, calls=o.calls+1))
    elif k in ("complete", "complete_failed", "complete_bad"):
        if ((o.phase == "started" or (o.phase == "uncertain" and mutant == "late_completion"))
                and o.calls == 1 and actor == o.owner and o.approved_epoch == s.epoch and exact
                and (k != "complete_bad" or mutant == "unchecked_terminal")):
            return put(s, i, replace(o, phase="terminal_failed" if k == "complete_failed"
                                      else "terminal_verified"))
    elif k == "ack":
        if o.phase in TERMINAL and exact and actor == o.owner and not o.ack:
            return put(s, i, replace(o, ack=True))
    return s


def violation(before, e, after, initial, costs):
    """Independent trace/state safety predicate, not a call to transition()."""
    k, i = e.kind, e.op
    old, new = before.ops[i], after.ops[i]
    if after == before:
        return None
    if before.down and k != "recover":
        return "down_fence"
    if k in ("approve", "untrusted_approve"):
        if k != "approve" or not e.exact or old.phase != "new":
            return "approval_authority"
        if (new.approved_epoch, new.approved_revision) != (before.epoch, before.revision):
            return "approval_snapshot"
    if k == "claim":
        if old.phase != "approved":
            return "approval_before_claim"
        if not e.exact:
            return "request_binding"
        if old.approved_epoch != before.epoch:
            return "policy_epoch"
        if old.approved_revision != before.revision:
            return "budget_revision"
        if before.cost < costs[i] or before.runs < 1:
            return "credit"
        if (new.phase, new.owner, new.fence) != ("reserved", e.actor, before.revision+1):
            return "atomic_claim"
        if (before.cost-after.cost, before.runs-after.runs, after.revision-before.revision) != (costs[i], 1, 1):
            return "atomic_debit"
    elif (after.cost, after.runs, after.revision) != (before.cost, before.runs, before.revision):
        return "nonrenewable_budget"
    if k == "start" and (old.phase != "reserved" or e.actor != old.owner
                         or old.approved_epoch != before.epoch or not e.exact):
        return "start_fence"
    if k == "invoke":
        if old.calls:
            return "single_invocation"
        if old.phase != "started" or e.actor != old.owner or old.approved_epoch != before.epoch or not e.exact:
            return "invocation_fence"
    if k.startswith("complete"):
        if old.phase != "started" or e.actor != old.owner or old.approved_epoch != before.epoch or old.calls != 1:
            return "terminal_fence"
        if k == "complete_bad" or not e.exact:
            return "terminal_evidence"
        if new.phase != ("terminal_failed" if k == "complete_failed" else "terminal_verified"):
            return "terminal_outcome"
    claimed = [j for j, o in enumerate(after.ops) if o.fence]
    if after.cost != initial.cost-sum(costs[j] for j in claimed) or after.runs != initial.runs-len(claimed):
        return "credit_conservation"
    if min(after.cost, after.runs) < 0 or after.revision != len(claimed):
        return "credit_conservation"
    if sorted(after.ops[j].fence for j in claimed) != list(range(1, after.revision+1)):
        return "unique_fence"
    if not before.epoch <= after.epoch <= 1:
        return "epoch_monotonicity"
    for a, b in zip(before.ops, after.ops):
        if b.rows != a.rows or b.rows != 0b111:
            return "responsibility_conservation"
        if not 0 <= a.calls <= b.calls <= int(bool(b.fence)):
            return "single_invocation"
        if b.calls != a.calls and k != "invoke":
            return "unexpected_invocation"
        if a.fence and (b.fence, b.owner, b.approved_epoch, b.approved_revision) != (
                a.fence, a.owner, a.approved_epoch, a.approved_revision):
            return "immutable_reservation"
        if a.phase in (*TERMINAL, "uncertain", "abandoned", "revoked", "expired") and b.phase != a.phase:
            return "absorbing_disposition"
        if b.phase in (*PENDING, *TERMINAL, "uncertain", "abandoned") and not b.fence:
            return "missing_reservation"
        if b.phase in TERMINAL and b.calls != 1:
            return "missing_invocation"
    return None


def explore(initial, costs, mutant=""):
    """Exhaust reachable nonstuttering states, or return shortest bad edge trace."""
    parents = {initial: None}
    todo = deque([initial])
    transitions = Counter()
    refused = Counter()
    while todo:
        s = todo.popleft()
        for e in ACTIONS:
            t = transition(s, e, costs, mutant)
            if t == s:
                refused[e.kind] += 1
                continue
            transitions[e.kind] += 1
            bad = violation(s, e, t, initial, costs)
            if bad:
                path = [e]
                cursor = s
                while parents[cursor] is not None:
                    cursor, event = parents[cursor]
                    path.append(event)
                return {"violation": bad, "trace": [vars(x) for x in reversed(path)],
                        "states_discovered": len(parents), "edges_examined": sum(transitions.values())}
            if t not in parents:
                parents[t] = (s, e)
                todo.append(t)
    return {"violation": None, "states": len(parents), "edges": sum(transitions.values()),
            "enabled": dict(transitions), "refused": dict(refused),
            "max_observed_calls": max(sum(o.calls for o in s.ops) for s in parents),
            "max_reserved": max(s.revision for s in parents)}


def emit(record, key, value):
    record("oi10_r4c1_"+key, json.dumps(value, sort_keys=True))


@pytest.mark.parametrize("cost,runs", list(product(range(3), repeat=2)))
@pytest.mark.parametrize("costs", list(product((1, 2), repeat=2)))
def test_exhaustive_safety(cost, runs, costs, record_testsuite_property):
    initial = State(cost, runs)
    result = explore(initial, costs)
    assert result["violation"] is None, result
    expected_max = min(runs, 2 if sum(costs) <= cost else int(min(costs) <= cost))
    assert result["max_reserved"] == result["max_observed_calls"] == expected_max
    assert all(result["enabled"].get(k, 0) > 0 for k in ("approve", "rotate", "crash", "recover"))
    if expected_max:
        assert all(result["enabled"].get(k, 0) > 0 for k in
                   ("claim", "start", "invoke", "complete", "complete_failed", "ack"))
    assert not any(result["enabled"].get(k, 0) for k in ("untrusted_approve", "complete_bad"))
    emit(record_testsuite_property, "model_%s_%s_%s_%s" % (cost, runs, *costs),
         {"initial_cost": cost, "initial_runs": runs, "costs": costs, **result})


MUTATIONS = (
    ("untrusted_approval", "approval_authority"),
    ("no_approval", "approval_before_claim"),
    ("overdraw", "credit"),
    ("mismatched_claim", "request_binding"),
    ("stale_revision", "budget_revision"),
    ("stale_epoch", "policy_epoch"),
    ("wrong_owner", "start_fence"),
    ("duplicate_invoke", "single_invocation"),
    ("late_completion", "terminal_fence"),
    ("unchecked_terminal", "terminal_evidence"),
    ("drop_responsibility", "responsibility_conservation"),
    ("refund", "nonrenewable_budget"),
)


@pytest.mark.parametrize("mutant,expected", MUTATIONS)
def test_mutant_counterexample(mutant, expected, record_testsuite_property):
    initial = State(0, 0) if mutant == "overdraw" else State(2, 2)
    result = explore(initial, (1, 1), mutant)
    assert result["violation"] == expected and result["trace"], result
    s = initial
    for j, item in enumerate(result["trace"]):
        e = Event(**item)
        t = transition(s, e, (1, 1), mutant)
        assert t != s
        assert violation(s, e, t, initial, (1, 1)) == (
            expected if j == len(result["trace"])-1 else None)
        if j == len(result["trace"])-1:
            assert transition(s, e, (1, 1)) == s or mutant in ("drop_responsibility", "refund")
        s = t
    emit(record_testsuite_property, "mutant_"+mutant, result)


def advance(s, *events):
    for e in events:
        t = transition(s, e, (1, 1))
        assert t != s, e
        s = t
    return s


def refuse(s, *events):
    for e in events:
        assert transition(s, e, (1, 1)) == s, e


def test_competing_claimants_and_lost_ack():
    s = advance(State(2, 2), Event("approve"), Event("claim", actor=1))
    refuse(s, Event("claim"), Event("claim", actor=1), Event("start"))
    s = advance(s, Event("approve", 1), Event("claim", 1), Event("start", actor=1),
                Event("invoke", actor=1), Event("complete", actor=1), Event("ack", actor=1))
    assert (s.cost, s.runs, s.revision) == (0, 0, 2)
    assert s.ops[0].phase == "terminal_verified"
    s = advance(s, Event("crash"), Event("recover"))
    assert s.ops[0].phase == "terminal_verified" and not s.ops[0].ack
    assert s.ops[1].phase == "uncertain"
    refuse(s, Event("claim", actor=1), Event("invoke", actor=1), Event("start", 1),
           Event("claim", 1))
    assert advance(s, Event("ack", actor=1)).ops[0].ack


def test_stale_epoch_revision_and_mismatched_binding():
    s = advance(State(2, 2), Event("approve"), Event("approve", 1))
    refuse(s, Event("claim", exact=False))
    s = advance(s, Event("claim"))
    refuse(s, Event("claim", 1))
    s = advance(s, Event("rotate"))
    assert s.ops[0].phase == "abandoned"
    refuse(s, Event("claim", 1), Event("start"), Event("approve", 1))
    t = advance(State(2, 2), Event("approve"), Event("rotate"))
    refuse(t, Event("claim"))
    t = advance(t, Event("approve", 1), Event("claim", 1))
    assert t.ops[1].approved_epoch == 1 and t.cost == 1


def test_interruption_and_revocation_preserve_debit_and_rows():
    prefix = (Event("approve"), Event("claim"), Event("start"), Event("invoke"))
    for cut in (2, 3, 4):
        s = advance(State(2, 2), *prefix[:cut])
        down = advance(s, Event("crash"))
        refuse(down, Event("start"), Event("invoke"), Event("complete"), Event("claim", 1))
        s = advance(down, Event("recover"))
        assert s.ops[0].phase == "uncertain" and s.ops[0].calls == int(cut == 4)
        assert (s.cost, s.runs, s.revision, s.ops[0].rows) == (1, 1, 1, 0b111)
        refuse(s, Event("claim"), Event("start"), Event("invoke"), Event("complete"), Event("recover"))
    for event in ("revoke", "expire"):
        s = advance(State(2, 2), Event("approve"), Event(event))
        refuse(s, Event("claim"), Event("approve"))
        assert (s.cost, s.runs) == (2, 2)
        s = advance(State(2, 2), *prefix, Event(event))
        assert s.ops[0].phase == "uncertain"
        assert (s.cost, s.runs, s.ops[0].rows) == (1, 1, 0b111)
        refuse(s, Event("complete"), Event("claim"))
