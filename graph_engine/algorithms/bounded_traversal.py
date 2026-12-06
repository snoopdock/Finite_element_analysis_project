"""Bounded deterministic traversal computation (Alternative B).

Own the admitted traversal schedule and neutral state transitions. Providers
supply ordered incidences and a synchronous consumer effect supplies opaque
values. Admission, evidence semantics and publication stay with the consumer.
The occurrence lane is private; untagged legacy rows have unknown identity.
"""
from collections import deque
from dataclasses import dataclass


@dataclass(frozen=True)
class OccurrenceRow:
    value: object
    token: object


@dataclass(frozen=True)
class SealedRows:
    """Immutable association/order, not a deep freeze of consumer payloads."""
    records: tuple

    def __iter__(self):
        return (record.value for record in self.records)

    def __len__(self):
        return len(self.records)

    def __getitem__(self, index):
        if isinstance(index, slice):
            # An ordinary list crosses into the untagged compatibility domain.
            return [record.value for record in self.records[index]]
        return self.records[index].value


class PairBuilder:
    """Only trusted construction; its mutable buffer never escapes as rows."""
    def __init__(self):
        self._records = []

    def append_indexed(self, value, token):
        self._records.append(OccurrenceRow(value, token))

    def sort(self, *, key=None, reverse=False):
        self._records.sort(key=(lambda item: key(item.value)) if key is not None
                           else (lambda item: item.value), reverse=reverse)

    def finish(self):
        return SealedRows(tuple(self._records))


class LegacyBuilder:
    """Construction policy only; publish the actual ordinary list."""
    def __init__(self):
        self._rows=[]

    def append_indexed(self,value,token):
        self._rows.append(value)

    def sort(self,*,key=None,reverse=False):
        self._rows.sort(key=key,reverse=reverse)

    def finish(self):
        return self._rows


def paired_token(rows, index):
    if type(rows) is SealedRows:
        return rows.records[index].token
    return None


def finish(rows):
    return rows.finish()


def finish_map(mapping):
    return {node: rows.finish() for node, rows in mapping.items()}


def token_at(rows,index):
    return paired_token(rows,index)


@dataclass(frozen=True)
class Pending:
    token: object
    current: object
    neighbor: object
    depth: int


@dataclass(frozen=True)
class Examination:
    incidence: Pending
    value: object


@dataclass(frozen=True)
class Hit:
    node: object
    depth: int
    path: tuple


class State:
    """Single authoritative queue, discovery, bound and examination reducer.

    Values returned by a synchronous effect are opaque consumer projections;
    neutral path/examination identity is represented by Pending, not value.
    State is task-local, synchronous, not a public admission or resource policy.
    """
    def __init__(self,root,depth_limit,step_limit,visited_limit):
        self.queue = deque([(root,0,())])
        self.visited = {root}
        self.hits = []
        self.steps = []
        self.examined = 0
        self.stop_reason = None
        self.depth_limit = depth_limit
        self.step_limit = step_limit
        self.visited_limit = visited_limit
        self.current = None
        self.pending = None
        self.expansions = 0

    @property
    def stopped(self):
        return self.stop_reason is not None

    def next_expansion(self):
        assert self.pending is None
        while self.queue and not self.stopped:
            current, depth, path = self.queue.popleft()
            if self.depth_limit is not None and depth >= self.depth_limit:
                continue
            self.current = (current,depth,path)
            self.expansions += 1
            return current,depth
        return None

    def begin(self, token, neighbor):
        assert self.current is not None and self.pending is None and not self.stopped
        current,depth,_ = self.current
        if self.step_limit is not None and self.examined >= self.step_limit:
            self.stop_reason = "max_traversal_steps"
            return None
        self.examined += 1
        self.pending = Pending(token,current,neighbor,depth+1)
        return self.pending

    def commit(self,value):
        assert self.pending is not None
        pending = self.pending
        self.pending = None
        examination = Examination(pending,value)
        self.steps.append(examination)
        neighbor = pending.neighbor
        if neighbor in self.visited:
            return
        if self.visited_limit is not None and len(self.visited) >= self.visited_limit:
            self.stop_reason = "max_visited_nodes"
            return
        self.visited.add(neighbor)
        path = self.current[2] + (examination,)
        self.hits.append(Hit(neighbor,pending.depth,path))
        self.queue.append((neighbor,pending.depth,path))

    def finish(self):
        assert self.pending is None
        self.hits.sort(key=lambda hit:(hit.depth,hit.node))
        return self


def drive(root,depth_limit,step_limit,visited_limit,provider,effect):
    """B: own all driving of the admitted sequence and synchronous effect."""
    state = State(root,depth_limit,step_limit,visited_limit)
    while (expansion := state.next_expansion()) is not None:
        current,_ = expansion
        rows = provider(current)
        for index,(edge,neighbor) in enumerate(rows):
            pending = state.begin(token_at(rows,index),neighbor)
            if pending is None:
                break
            state.commit(effect(pending,edge))
            if state.stopped:
                break
    return state.finish()
