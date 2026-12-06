"""F2k.6B.2d.2d: bounded operational campaign on measured U/T2+.

Exercise the actual materialized wheel, not the historical parallel-list
kernel or a second traversal algorithm. Counts, allocation observations,
injected failures, and OS-limited exhaustion are separate evidence classes.
No production resource policy or performance ranking is introduced.
"""
import json
import sys
import zipfile

import pytest

import test_f1_packaging_baseline as f1
import test_f2k6b2d2c_materialized_candidate as c

BASE = "2b3a0791a8d19494eeaf6bb41914e74541cd6ab8"
REPORT = "c2d4c9a2506a63f0148e60e1fb3272fbc6924cb2c7e4078028db9d43a65928a6"
SOURCE = {
    "audit_engine/semantic_audit/graph/analysis/traversal.py": "0b4c047eca3b230736f498b48f71f605ebd26ae744d869dc0991c40db8a4562f",
    "audit_engine/semantic_audit/graph/backend/adapter_traversal.py": "3211d7c83e0501bbd3aaef69620b0bb4b73de3e1c1fbf2df75ad476f9614761a",
    "audit_engine/semantic_audit/graph/backend/networkx_traversal.py": "4717bc7ec3410aeeb874dd00d6ce7c78818fb6d51daf46ddc531336ae0c5640c",
    "graph_engine/algorithms/bounded_traversal.py": "ca4e006e85222f5174d66ab6d03116b32b42dc7cf73d9d566fac09d48e1b5fbc",
}


def pinned_overlay():
    assert c.mut.blob((c.ROOT / "tests/structural_organization/test_f2k6b2d2c_materialized_candidate.py").read_bytes()) == "8b22f6ac2e47f68a63fc7b0ef1b88c7fbf84eb6e"
    sources = c.overlay()
    assert {p: c.mut.sha(s.encode()) for p, s in sources.items()} == SOURCE
    return sources


def emit(record, label, value):
    record("f2k6b2d2d_" + label, c.spec.wire({
        "baseline": BASE, "baseline_report_sha256": REPORT,
        "source_sha256": SOURCE, **value}))


@pytest.fixture(scope="module")
def installed(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("u-operational")
    source = tmp / "source"
    archive = tmp / "source.tar"
    archive.write_bytes(f1.git("archive", "--format=tar", "HEAD"))
    f1.unpack_tar(archive, source)
    changes = pinned_overlay()
    for path, content in changes.items():
        (source / path).write_text(content, encoding="utf-8")
    wheel = f1.build(source, tmp / "wheel", "build_wheel")
    with zipfile.ZipFile(wheel) as z:
        assert z.testzip() is None
        for path, content in changes.items():
            assert z.read(path) == content.encode()
        assert not any(path.startswith("tests/") for path in z.namelist())
    target = tmp / "installed"
    outside = tmp / "outside"
    outside.mkdir()
    f1.command([sys.executable, "-I", "-m", "pip", "--isolated", "install",
                "--no-index", "--no-deps", "--target", target, wheel], outside, timeout=240)
    for path, content in changes.items():
        assert (target / path).read_bytes() == content.encode()
    return target, outside, f1.digest(wheel)


def test_measured_source_identity(installed, record_testsuite_property):
    emit(record_testsuite_property, "material", {"wheel_sha256": installed[2],
        "four_measured_overlay_members_equal": True, "production_changed": False})


NEUTRAL = r"""
import gc
import json
import sys
import tracemalloc
import weakref
from pathlib import Path
from unittest.mock import patch
root = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root))
class Guard:
    def find_spec(self, fullname, path=None, target=None):
        if fullname.split(".")[0] in {"audit_engine", "networkx", "scipy", "igraph", "graph_tool", "snap", "core", "providers"}:
            raise AssertionError(fullname)
        return None
sys.meta_path.insert(0, Guard())
from graph_engine.algorithms import bounded_traversal as k
assert Path(k.__file__).resolve().is_relative_to(root)

def batch(pairs):
    b = k.PairBuilder()
    for token, neighbor in pairs:
        b.append_indexed((token, neighbor), token)
    return b.finish()

def workload(family, n, depth, step=None, visited=None):
    counts = dict(providers=0, rows=0, effects=0)
    def provider(node):
        counts["providers"] += 1
        if family == "chain":
            pairs = [(node, node+1)] if node < n else []
        elif family == "star":
            pairs = [(i, i+1) for i in range(n)] if node == 0 else []
        else:
            assert family == "parallel"
            pairs = [(i, 1) for i in range(n)] if node == 0 else []
        rows = batch(pairs)
        counts["rows"] += len(rows)
        return rows
    def effect(pending, payload):
        assert pending.token == payload
        counts["effects"] += 1
        return payload
    state = k.drive(0, depth, step, visited, provider, effect)
    assert counts["effects"] == state.examined == len(state.steps)
    assert counts["providers"] == state.expansions
    return state, counts

mode = sys.argv[2]
if mode == "growth":
    family, n = sys.argv[3], int(sys.argv[4])
    gc.collect()
    tracemalloc.start(1)
    state, counts = workload(family, n, None if family == "chain" else 1)
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    assert 0 < current <= peak < 16 * 1024**2
    assert state.examined == n and not state.stopped
    assert [s.incidence.token for s in state.steps] == list(range(n))
    if family == "chain":
        assert counts == dict(providers=n+1, rows=n, effects=n)
        assert [(h.node,h.depth) for h in state.hits] == [(i,i) for i in range(1,n+1)]
        path_entries = n*(n+1)//2
    elif family == "star":
        assert counts == dict(providers=1, rows=n, effects=n)
        assert [(h.node,h.depth) for h in state.hits] == [(i,1) for i in range(1,n+1)]
        path_entries = n
    else:
        assert counts == dict(providers=1, rows=n, effects=n)
        assert [(h.node,h.depth) for h in state.hits] == [(1,1)]
        path_entries = 1
    assert sum(len(h.path) for h in state.hits) == path_entries
    for hit in state.hits:
        # Path elements reference the actual examinations, not copied effects.
        assert all(state.steps[e.incidence.token] is e for e in hit.path)
    result = {"family":family, "n":n, **counts, "hits":len(state.hits),
        "retained_hit_path_entries":path_entries, "traced_current_bytes":current,
        "traced_peak_bytes":peak, "campaign_peak_guard_bytes":16*1024**2}

elif mode == "bounds":
    name = sys.argv[3]
    n = 128
    cases = {
        "depth_zero": (0, None, None, 0, 0, 0, 0, None),
        "step_one": (1, 1, None, 1, n, 1, 1, "max_traversal_steps"),
        "visited_one": (1, None, 1, 1, n, 1, 0, "max_visited_nodes"),
        "exact_steps": (1, n, None, 1, n, n, n, None),
    }
    depth, step, visited, providers, rows, effects, hits, reason = cases[name]
    state, counts = workload("star", n, depth, step, visited)
    assert counts == dict(providers=providers, rows=rows, effects=effects)
    assert len(state.hits) == hits and state.stop_reason == reason
    assert state.stopped is (reason is not None)
    assert [s.incidence.token for s in state.steps] == list(range(effects))
    result = {"case":name, "width":n, **counts, "hits":hits, "reason":reason}

elif mode == "fault":
    name = sys.argv[3]
    marker = MemoryError("injected "+name)
    states, providers, effects = [], [], []
    original_init = k.State.__init__
    def capture(self, *args, **kwargs):
        original_init(self, *args, **kwargs)
        states.append(self)
    def fail(*args, **kwargs):
        raise marker
    def provider(node):
        providers.append(node)
        if name == "provider":
            fail()
        b = k.PairBuilder()
        for i in range(3):
            b.append_indexed((i, i+1), i)
        if name == "sort":
            b.sort(key=fail)
        return b.finish()
    def effect(pending, payload):
        effects.append(payload)
        if name == "effect" and payload == 1:
            fail()
        return payload
    from contextlib import ExitStack
    with ExitStack() as stack:
        stack.enter_context(patch.object(k.State, "__init__", capture))
        if name == "seal":
            stack.enter_context(patch.object(k.PairBuilder, "finish", fail))
        if name == "finish":
            stack.enter_context(patch.object(k.State, "finish", fail))
        try:
            k.drive(0, 1, None, None, provider, effect)
        except MemoryError as exc:
            assert exc is marker
        else:
            raise AssertionError("partial result returned")
    assert len(states) == 1 and providers == [0]
    state = states[0]
    expected = {"provider":(0,0,False), "sort":(0,0,False),
                "seal":(0,0,False), "effect":(2,1,True), "finish":(3,3,False)}
    attempted, committed, pending = expected[name]
    assert len(effects) == attempted == state.examined
    assert len(state.steps) == committed and (state.pending is not None) == pending
    assert len(state.hits) == committed and not state.stopped
    assert effects == list(range(attempted))
    restored, counts = workload("star", 3, 1)
    assert restored.examined == 3 and not restored.stopped
    result = {"phase":name,"injected":True,"exception_identity":True,
        "examined":attempted,"committed":committed,"pending":pending,
        "no_partial_return":True,"fresh_query_restored":True}

elif mode == "retention":
    refs = []
    for _ in range(64):
        state, counts = workload("chain", 16, None)
        assert counts == dict(providers=17, rows=16, effects=16)
        refs.extend([weakref.ref(state), weakref.ref(state.steps[0]), weakref.ref(state.steps[-1])])
        del state
    gc.collect()
    assert all(r() is None for r in refs)
    result = {"walks":64, "weakrefs":len(refs), "surviving_selected_objects":0}

elif mode == "exhaustion":
    # Deliberately isolated Linux process, no native libraries, no global
    # runner memory limit. Not an injected exception or giant external input.
    import resource
    assert sys.platform.startswith("linux") and sys.maxsize > 2**32
    n = 8192
    cap = 64 * 1024**2
    soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    assert hard == resource.RLIM_INFINITY or hard >= cap
    resource.setrlimit(resource.RLIMIT_AS, (cap, hard))
    counts = [0,0]
    def provider(node):
        counts[0] += 1
        return batch([(node,node+1)] if node < n else [])
    def effect(pending, payload):
        counts[1] += 1
        return payload
    try:
        k.drive(0, None, None, None, provider, effect)
    except MemoryError:
        pass
    else:
        raise AssertionError("expected actual allocation exhaustion")
    assert 0 < counts[1] < n and counts[1] <= counts[0] <= counts[1]+1
    gc.collect()
    # Do not lift the limit for recovery.
    assert resource.getrlimit(resource.RLIMIT_AS)[0] == cap
    recovered, observed = workload("chain", 16, None)
    assert recovered.examined == 16 and not recovered.stopped
    result = {"address_space_limit_bytes":cap,"planned_chain_edges":n,
        "provider_attempts":counts[0],"effect_attempts":counts[1],
        "allocation_exhaustion":"MemoryError","no_partial_return":True,
        "fresh_query_under_same_limit":True,
        "linux_peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
else:
    raise AssertionError(mode)
assert not any(n.split(".")[0] in {"audit_engine", "networkx", "scipy", "igraph"} for n in sys.modules)
print(json.dumps(result, sort_keys=True))
"""


AUDIT = r"""
import json
import sys
from pathlib import Path
from unittest.mock import patch
root = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root))
from audit_engine.semantic_audit.graph.analysis import traversal as w
from audit_engine.semantic_audit.graph.backend.networkx_traversal import NetworkXGraphTraversalEngine
from audit_engine.semantic_audit.graph.backend.adapter_traversal import NativeAdapterGraphTraversalEngine
from audit_engine.semantic_audit.core.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
from graph_engine.algorithms import bounded_traversal as k
name = sys.argv[2]
n = 64
nodes = ["v%04d" % i for i in range(n)]
g = SemanticGraph(nodes=[SemanticNode(x,"N") for x in ["a"]+nodes],
    edges=[SemanticEdge("a",v,r) for v in nodes for r in ("R","X")])
if name == "reference":
    engine = w.GraphTraversalEngine(g)
elif name == "networkx":
    engine = NetworkXGraphTraversalEngine(g,verify_parity=True)
else:
    engine = NativeAdapterGraphTraversalEngine(g,name,verify_parity=True)
assert w._binding_policy(engine)
native = name != "reference"
assert (engine.native_execution_counter_snapshot() is not None) is native
def delta(before, after):
    return {key:after[key]-before[key] for key in before} if before is not None else None
original_admit = w._binding_admit
cases = []
for label, opts, eligible, examined, hits, reason in (
        ("depth_zero",dict(max_depth=0),0,0,0,None),
        ("step_one",dict(max_depth=1,max_steps=1),n,1,1,"max_traversal_steps"),
        ("visited_one",dict(max_depth=1,max_visited_nodes=1),n,1,0,"max_visited_nodes"),
        ("exact_steps",dict(max_depth=1,max_steps=n),n,n,n,None)):
    observed = []
    def admit(receiver,node,rows):
        result = original_admit(receiver,node,rows)
        if receiver is engine:
            assert result is rows and type(rows) is k.SealedRows
            assert node == "a"
            assert [k.token_at(rows,i) for i in range(len(rows))] == list(range(0,2*n,2))
            observed.append(len(rows))
        return result
    before = engine.native_execution_counter_snapshot()
    with patch.object(w,"_binding_admit",admit):
        answer = engine.walk("a",relation_types=("R",),**opts)
    expected = w.GraphTraversalEngine(g).walk("a",relation_types=("R",),**opts)
    assert answer == expected
    assert observed == ([eligible] if eligible else [])
    assert answer.examined_edges == examined and len(answer.hits) == hits
    assert answer.stop_reason == reason and answer.truncated is (reason is not None)
    counts = delta(before,engine.native_execution_counter_snapshot())
    if native:
        assert counts["native_adjacency_lookups"] == int(bool(eligible))
        assert counts["native_edge_occurrences_read"] == (2*n if eligible else 0)
        assert counts["queries_attempted"] == counts["queries_succeeded"] == counts["parity_verified_queries"] == 1
        assert counts["queries_failed"] == counts["parity_failures"] == 0
    cases.append({"case":label,"eligible_rows":eligible,"examined":examined,
                  "hits":hits,"reason":reason,"native_delta":counts})
faults = []
for exc_type in (MemoryError, KeyboardInterrupt):
    # A successful zero-depth warm-up makes stale last-query gauges visible.
    engine.walk("a",max_depth=0)
    marker = exc_type("injected synchronous effect fault")
    reached = []
    def fail(cls,edge):
        reached.append(edge)
        raise marker
    before = engine.native_execution_counter_snapshot()
    with patch.object(w.EvidenceRecord,"from_edge",classmethod(fail)):
        try:
            engine.walk("a",max_depth=1,relation_types=("R",),max_steps=1)
        except exc_type as exc:
            assert exc is marker
        else:
            raise AssertionError("fault returned success")
    assert len(reached) == 1 and reached[0] is engine.graph.edges[0]
    counts = delta(before,engine.native_execution_counter_snapshot())
    gauge = None
    if native:
        assert counts["queries_attempted"] == 1
        assert counts["queries_succeeded"] == counts["parity_verified_queries"] == counts["parity_failures"] == 0
        assert counts["queries_failed"] == int(exc_type is MemoryError)
        assert counts["native_adjacency_lookups"] == 1 and counts["native_edge_occurrences_read"] == 2*n
        gauge = engine.result_metadata()["backend_native_query_metrics"]
        expected_read = 2*n if name == "networkx" and exc_type is MemoryError else 0
        assert gauge["native_edge_occurrences_read"] == expected_read
    answer = engine.walk("a",max_depth=1,relation_types=("R",),max_steps=1)
    assert answer == w.GraphTraversalEngine(g).walk("a",max_depth=1,relation_types=("R",),max_steps=1)
    assert w._binding_policy(engine)
    faults.append({"exception":exc_type.__name__,"injected":True,"native_delta":counts,
        "last_query_gauge":gauge,"no_partial_return":True,"restored":True})
for modname,module in list(sys.modules.items()):
    if modname.split(".")[0] in {"graph_engine","audit_engine"} and getattr(module,"__file__",None):
        assert Path(module.__file__).resolve().is_relative_to(root), (modname,module.__file__)
print(json.dumps({"backend":name,"raw_root_occurrences":2*n,
    "cases":cases,"faults":faults},sort_keys=True))
"""


def probe(installed, code, args, neutral=True, timeout=60):
    target, outside, _ = installed
    flags = ["-I", "-S"] if neutral else ["-I"]
    data = f1.command([sys.executable, *flags, "-c", code, target, *args],
                      outside, timeout=timeout)
    return json.loads(data)


@pytest.mark.parametrize("family", ("chain", "star", "parallel"))
@pytest.mark.parametrize("n", (64,128,256))
def test_growth(installed, family, n, record_testsuite_property):
    value = probe(installed, NEUTRAL, ("growth",family,str(n)))
    emit(record_testsuite_property, f"growth_{family}_{n}", value)


@pytest.mark.parametrize("name", ("depth_zero","step_one","visited_one","exact_steps"))
def test_algorithm_limits(installed, name, record_testsuite_property):
    emit(record_testsuite_property, "bound_"+name,
         probe(installed, NEUTRAL, ("bounds",name)))


@pytest.mark.parametrize("name", ("provider","sort","seal","effect","finish"))
def test_injected_memory_fault(installed, name, record_testsuite_property):
    emit(record_testsuite_property, "fault_"+name,
         probe(installed, NEUTRAL, ("fault",name)))


def test_selected_object_lifetime(installed, record_testsuite_property):
    emit(record_testsuite_property, "retention",
         probe(installed, NEUTRAL, ("retention",)))


def test_actual_address_space_exhaustion(installed, record_testsuite_property):
    emit(record_testsuite_property, "exhaustion",
         probe(installed, NEUTRAL, ("exhaustion",), timeout=40))


@pytest.mark.parametrize("name", ("reference","networkx","scipy","igraph"))
def test_audit_operational_boundary(installed, name, record_testsuite_property):
    emit(record_testsuite_property, "audit_"+name,
         probe(installed, AUDIT, (name,), neutral=False, timeout=120))
