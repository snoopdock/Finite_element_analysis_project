"""Opt-in ordered value snapshots, not a default graph route or durable issuer.

The caller must hold a stable, exclusively accessed working graph throughout
encoding. The registry admits only immutable canonical bytes; it cannot prove
the provenance or previous stability of those bytes. Tokens are local objects,
not credentials or globally meaningful revision authorities.
"""
from dataclasses import dataclass, field
import hashlib
import json
import math
from threading import Lock

from graph_engine.model.semantic_graph import SemanticEdge, SemanticGraph, SemanticNode


MAX_DEPTH = 16
MAX_VALUES = 4096
MAX_INTEGER_BITS = 4096
MAX_BYTES = 262144
DIGEST_DOMAIN = b"graph-engine/ordered-snapshot/v1\0"


class SnapshotRefusal(ValueError):
    """The input or transition falls outside the bounded snapshot contract."""


def _scalar_string(value):
    if (type(value) is not str or len(value) > MAX_BYTES
            or any(0xD800 <= ord(c) <= 0xDFFF for c in value)):
        raise SnapshotRefusal("Unicode scalar string required")
    return value


def _identity(value):
    if not _scalar_string(value).strip():
        raise SnapshotRefusal("empty identity field")
    return value


def _integer_text(value):
    # Small chunks avoid dependence on the process-wide int/string digit limit.
    if value.bit_length() > MAX_INTEGER_BITS:
        raise SnapshotRefusal("integer budget")
    sign = "-" if value < 0 else ""
    n = abs(value)
    chunks = []
    while n >= 10**9:
        n, tail = divmod(n, 10**9)
        chunks.append(f"{tail:09d}")
    return sign + str(n) + "".join(reversed(chunks))


def _parse_integer(text):
    if type(text) is not str or len(text) > 1235:
        raise SnapshotRefusal("integer syntax or budget")
    digits = text[1:] if text.startswith("-") else text
    if not digits or any(c not in "0123456789" for c in digits):
        raise SnapshotRefusal("integer syntax")
    n = 0
    for start in range(0, len(digits), 9):
        chunk = digits[start:start + 9]
        n = n * 10**len(chunk) + int(chunk)
    if text.startswith("-"):
        n = -n
    if _integer_text(n) != text:
        raise SnapshotRefusal("noncanonical integer")
    return n


class _Budget:
    def __init__(self):
        self.remaining = MAX_VALUES

    def visit(self, depth):
        self.remaining -= 1
        if self.remaining < 0 or depth > MAX_DEPTH:
            raise SnapshotRefusal("value or depth budget")


def _encode(value):
    budget = _Budget()
    out = bytearray()

    def emit(piece):
        if len(out) + len(piece) > MAX_BYTES:
            raise SnapshotRefusal("encoded byte budget")
        out.extend(piece)

    def quoted(s):
        # The input length is bounded before escaping. Escaped output is
        # checked before it is appended to the bounded aggregate buffer.
        emit(json.dumps(_scalar_string(s), ensure_ascii=True).encode("ascii"))

    def visit(v, depth):
        budget.visit(depth)
        t = type(v)
        if v is None:
            emit(b'["null"]')
        elif t is bool:
            emit(b'["bool",true]' if v else b'["bool",false]')
        elif t is int:
            emit(b'["int",')
            quoted(_integer_text(v))
            emit(b']')
        elif t is float:
            if not math.isfinite(v):
                raise SnapshotRefusal("nonfinite float")
            emit(b'["float",')
            quoted(v.hex())
            emit(b']')
        elif t is str:
            emit(b'["str",')
            quoted(v)
            emit(b']')
        elif t is list:
            emit(b'["list",[')
            for i, item in enumerate(v):
                if i:
                    emit(b',')
                visit(item, depth + 1)
            emit(b']]')
        elif t is dict:
            emit(b'["map",[')
            for i, (key, item) in enumerate(v.items()):
                if type(key) is not str:
                    raise SnapshotRefusal("non-string map key")
                if i:
                    emit(b',')
                emit(b'[')
                visit(key, depth + 1)
                emit(b',')
                visit(item, depth + 1)
                emit(b']')
            emit(b']]')
        else:
            raise SnapshotRefusal("unsupported exact value type")

    visit(value, 0)
    return bytes(out)


def _decode(raw):
    if type(raw) is not bytes or len(raw) > MAX_BYTES:
        raise SnapshotRefusal("immutable byte domain or byte budget")

    def refuse_number(_):
        raise SnapshotRefusal("untagged JSON number")

    try:
        tree = json.loads(raw.decode("ascii"), parse_int=refuse_number,
                          parse_float=refuse_number, parse_constant=refuse_number)
    except (ValueError, RecursionError, OverflowError) as exc:
        raise SnapshotRefusal("invalid wire syntax") from exc
    budget = _Budget()

    def visit(row, depth):
        budget.visit(depth)
        if type(row) is not list or not row or type(row[0]) is not str:
            raise SnapshotRefusal("invalid tag")
        tag = row[0]
        if tag == "null" and len(row) == 1:
            return None
        if len(row) != 2:
            raise SnapshotRefusal("invalid tag arity")
        x = row[1]
        if tag == "bool" and type(x) is bool:
            return x
        if tag == "str":
            return _scalar_string(x)
        if tag == "int":
            return _parse_integer(x)
        if tag == "float" and type(x) is str:
            try:
                value = float.fromhex(x)
            except (ValueError, OverflowError) as exc:
                raise SnapshotRefusal("invalid float") from exc
            if math.isfinite(value) and value.hex() == x:
                return value
        if tag == "list" and type(x) is list:
            return [visit(item, depth + 1) for item in x]
        if tag == "map" and type(x) is list:
            result = {}
            for pair in x:
                if type(pair) is not list or len(pair) != 2:
                    raise SnapshotRefusal("invalid map pair")
                key = visit(pair[0], depth + 1)
                if type(key) is not str or key in result:
                    raise SnapshotRefusal("invalid or duplicate map key")
                result[key] = visit(pair[1], depth + 1)
            return result
        raise SnapshotRefusal("invalid tagged value")

    value = visit(tree, 0)
    if _encode(value) != raw:
        raise SnapshotRefusal("noncanonical wire syntax")
    return value


def _payload(value):
    if type(value) is not dict:
        raise SnapshotRefusal("record payload must be a plain map")
    return value


def _validate_rows(rows):
    if (type(rows) is not list or len(rows) != 2
            or any(type(group) is not list for group in rows)):
        raise SnapshotRefusal("invalid graph rows")
    nodes, edges = rows
    seen = set()
    for row in nodes:
        if type(row) is not list or len(row) != 4:
            raise SnapshotRefusal("invalid node record")
        key = _identity(row[0])
        _identity(row[1])
        _payload(row[2])
        _payload(row[3])
        if key in seen:
            raise SnapshotRefusal("duplicate node")
        seen.add(key)
    for row in edges:
        if type(row) is not list or len(row) != 5:
            raise SnapshotRefusal("invalid edge record")
        source, target = _identity(row[0]), _identity(row[1])
        _identity(row[2])
        _payload(row[3])
        _payload(row[4])
        if source not in seen or target not in seen:
            raise SnapshotRefusal("dangling edge")
    return nodes, edges


def encode_working_graph(graph):
    """Encode a stable caller-owned working graph; no stability is inferred."""
    try:
        return _encode_working_graph(graph)
    except AttributeError as exc:
        raise SnapshotRefusal("missing graph record field") from exc


def _encode_working_graph(graph):
    if (type(graph) is not SemanticGraph or type(graph.nodes) is not list
            or type(graph.edges) is not list):
        raise SnapshotRefusal("plain SemanticGraph required")
    # Every record costs at least its list tag and all mandatory fields.
    if 3 + 5 * len(graph.nodes) + 6 * len(graph.edges) > MAX_VALUES:
        raise SnapshotRefusal("graph record budget")
    nodes, edges = [], []
    for node in graph.nodes:
        if type(node) is not SemanticNode:
            raise SnapshotRefusal("plain SemanticNode required")
        nodes.append([node.node_id, node.entity_type, node.attributes, node.metadata])
    for edge in graph.edges:
        if type(edge) is not SemanticEdge:
            raise SnapshotRefusal("plain SemanticEdge required")
        edges.append([edge.source_id, edge.target_id, edge.relation_type,
                      edge.attributes, edge.metadata])
    rows = [nodes, edges]
    _validate_rows(rows)
    return _encode(rows)


def decode_graph(raw):
    """Return a fresh mutable graph; repeated values do not restore aliases."""
    nodes, edges = _validate_rows(_decode(raw))
    return SemanticGraph([SemanticNode(*row) for row in nodes],
                         [SemanticEdge(*row) for row in edges])


def _revision(value):
    if type(value) is not int or value < 0:
        raise SnapshotRefusal("invalid revision")
    return value


def _digest(raw):
    return hashlib.sha256(DIGEST_DOMAIN + raw).hexdigest()


@dataclass(frozen=True, slots=True)
class SnapshotVersion:
    lineage: str
    revision: int
    digest: str

    def __post_init__(self):
        _identity(self.lineage)
        _revision(self.revision)
        if (type(self.digest) is not str or len(self.digest) != 64
                or any(c not in "0123456789abcdef" for c in self.digest)):
            raise SnapshotRefusal("invalid digest")


@dataclass(frozen=True, slots=True)
class VersionedSnapshot:
    version: SnapshotVersion
    raw: bytes
    _edge_count: int = field(init=False, repr=False)

    def __post_init__(self):
        if type(self.version) is not SnapshotVersion:
            raise SnapshotRefusal("invalid version")
        _, edges = _validate_rows(_decode(self.raw))
        if self.version.digest != _digest(self.raw):
            raise SnapshotRefusal("snapshot digest mismatch")
        object.__setattr__(self, "_edge_count", len(edges))

    @property
    def occurrences(self):
        return tuple((self.version, ordinal) for ordinal in range(self._edge_count))


def _snapshot(lineage, revision, raw):
    if type(raw) is not bytes or len(raw) > MAX_BYTES:
        raise SnapshotRefusal("immutable byte domain or byte budget")
    return VersionedSnapshot(SnapshotVersion(lineage, revision, _digest(raw)), raw)


class SnapshotOwner:
    """Process-local owned state; obtain through SnapshotRegistry.open.

    Use the actual version object returned by capture/checkout as CAS token.
    Equal reconstructed versions, even from another registry, are not tokens.
    This is trusted in-process object identity, not a security boundary.
    """

    def __init__(self, lineage, raw):
        self._lock = Lock()
        self._current = _snapshot(lineage, 0, raw)
        self._lineage = lineage
        self._last_parent = None

    def capture(self):
        with self._lock:
            return self._current

    def checkout(self):
        snapshot = self.capture()
        return snapshot.version, decode_graph(snapshot.raw)

    def commit(self, expected, revision, raw):
        if type(expected) is not SnapshotVersion:
            raise SnapshotRefusal("invalid expected version")
        _revision(revision)
        candidate = _snapshot(self._lineage, revision, raw)
        with self._lock:
            current = self._current
            if revision == current.version.revision and expected is self._last_parent:
                if raw != current.raw:
                    raise SnapshotRefusal("conflicting retry")
                return current
            if expected is not current.version:
                raise SnapshotRefusal("stale or foreign expected token")
            if revision != current.version.revision + 1:
                raise SnapshotRefusal("revision must be next")
            self._last_parent = current.version
            self._current = candidate
            return candidate


class SnapshotRegistry:
    """One owner per lineage per registry; no durable or global authority."""

    def __init__(self):
        self._lock = Lock()
        self._owners = {}

    def open(self, lineage, raw):
        _identity(lineage)
        candidate = SnapshotOwner(lineage, raw)
        with self._lock:
            if lineage in self._owners:
                raise SnapshotRefusal("lineage already issued")
            self._owners[lineage] = candidate
            return candidate
