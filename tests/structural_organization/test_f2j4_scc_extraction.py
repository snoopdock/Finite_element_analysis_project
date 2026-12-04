"""F2j.4: exact reversible computational relocation, not a new SCC algorithm."""
import ast
from copy import deepcopy
import importlib
import json
from pathlib import Path
import subprocess
import sys
from types import MethodType
from unittest.mock import patch

import pytest

import test_f2j1_scc_boundary as prior

ROOT = prior.ROOT
impact = prior.impact_module
leaf = importlib.import_module("graph_engine.algorithms.strong_components")
kernel = leaf.strongly_connected_components


def emit(record, key, value):
    record("f2j4_" + key, json.dumps(value, ensure_ascii=True, sort_keys=True))


def test_exact_production_cut_and_package_inverse(record_testsuite_property):
    assert prior.blob_id(prior.inverse_source()) == prior.OLD_IMPACT_BLOB
    caller = (ROOT / prior.CALLER_PATH).read_bytes()
    source = (ROOT / prior.LEAF_PATH).read_bytes()
    assert prior.blob_id(caller) == prior.CURRENT_IMPACT_BLOB
    assert prior.blob_id(source) == prior.LEAF_BLOB
    assert prior.git("rev-parse", "HEAD:" + prior.CALLER_PATH).strip() == prior.CURRENT_IMPACT_BLOB
    assert prior.git("rev-parse", "HEAD:" + prior.LEAF_PATH).strip() == prior.LEAF_BLOB
    tree = ast.parse(source)
    assert {(n.module, n.level, tuple(a.name for a in n.names)) for n in ast.walk(tree)
            if isinstance(n, ast.ImportFrom)} == {
                ("__future__", 0, ("annotations",)),
                ("graph_engine.model.semantic_graph", 0, ("SemanticEdge",)),
            }
    assert not any(isinstance(n, ast.Import) for n in ast.walk(tree))
    assert len([n for n in tree.body if isinstance(n, ast.FunctionDef)]) == 1
    assert impact.strongly_connected_components is kernel
    config = (ROOT / "pyproject.toml").read_bytes()
    entry = b'    "graph_engine.algorithms",\n'
    assert config.count(entry) == 1
    assert prior.blob_id(config.replace(entry, b"")) == "602fff2dd7b8162858ec52e8e3a048de85b17620"
    emit(record_testsuite_property, "cut", {"old":prior.OLD_IMPACT_BLOB,
         "caller":prior.CURRENT_IMPACT_BLOB, "leaf":prior.LEAF_BLOB,
         "algorithm_body":"exact inverse, only indentation and parameter name changed"})


def test_actual_consumer_delegates_once_and_uses_return(monkeypatch, record_testsuite_property):
    g = prior.graph(["a","b","z"], [
        ("a","b","IMPORTS"),("a","b","IMPORTS"),("b","a","DEPENDS_ON"),
        ("b","a","CALLS"),("z","a","IMPORTS")])
    analyzer = impact.ImpactAnalyzer(g)
    original, raw = prior.observe(MethodType(prior.original_method(),analyzer), {"a","b"})
    calls = []

    def spy(nodes, edges):
        calls.append((nodes,edges))
        return kernel(nodes,edges)
    monkeypatch.setattr(impact,"strongly_connected_components",spy)
    actual, partition = prior.observe(analyzer._dependency_cycles, {"b","a"})
    assert len(calls) == 1 and calls[0][0] == ["a","b"]
    assert len(calls[0][1]) == 3
    assert all(any(e is original_edge for original_edge in g.edges) for e in calls[0][1])
    assert partition == raw == {
        "components": [["a", "b"]], "relevant_count": 3, "scanned_count": 5,
    }
    assert actual == original
    monkeypatch.setattr(impact,"strongly_connected_components",lambda nodes,edges: [["a"],["b"]])
    changed, p = prior.observe(analyzer._dependency_cycles, {"a","b"})
    assert p == {
        "components": [["a"], ["b"]], "relevant_count": 3, "scanned_count": 5,
    }
    assert changed == ([], "complete", (), (), len(g.edges))
    assert original[0] != changed[0]
    emit(record_testsuite_property,"actual_delegation",{"calls":len(calls),
         "scope":calls[0][0],"eligible_occurrences":len(calls[0][1]),
         "partition":partition,"changed_partition":p})


def test_helper_fault_identity_and_refusals(monkeypatch, record_testsuite_property):
    analyzer = impact.ImpactAnalyzer(prior.graph(["a","b"], [("a","b","IMPORTS")]))
    error = RuntimeError("neutral SCC fault")
    calls = []
    def fail(nodes, edges):
        calls.append(nodes)
        raise error
    monkeypatch.setattr(impact,"strongly_connected_components",fail)
    monkeypatch.setattr(analyzer,"MAX_CYCLE_NODES",1)
    monkeypatch.setattr(analyzer,"MAX_CYCLE_SCAN_EDGES",0)
    old = MethodType(prior.original_method(), analyzer)
    for scope in ({"a","b"},set(),{"a"}):
        assert analyzer._dependency_cycles(scope) == old(scope)
    assert calls == []
    monkeypatch.setattr(analyzer,"MAX_CYCLE_SCAN_EDGES",1)
    with pytest.raises(RuntimeError) as caught:
        analyzer._dependency_cycles({"a"})
    assert caught.value is error and calls == [["a"]]
    emit(record_testsuite_property,"fault",{"refusals_before_leaf":3,"calls":calls,
         "same_exception":True})


def test_fresh_neutral_source_without_domain_imports(tmp_path, record_testsuite_property):
    probe = r"""
import json, sys
from pathlib import Path
root = Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root))
forbidden = {"audit_engine","core","formal","providers","decision_memory",
             "networkx","scipy","igraph","graph_tool","snap","rdflib","requests","yaml","cryptography"}
class Guard:
    def find_spec(self, fullname, path=None, target=None):
        if fullname.split(".")[0] in forbidden:
            raise AssertionError("forbidden neutral import: "+fullname)
        return None
sys.meta_path.insert(0,Guard())
from graph_engine.algorithms.strong_components import strongly_connected_components as scc
from graph_engine.model.semantic_graph import SemanticEdge
import graph_engine.algorithms.strong_components as module
assert Path(module.__file__).resolve().is_relative_to(root)
assert scc([],[]) == []
assert scc(["a","b"],[]) == [["b"],["a"]]
edges = [SemanticEdge("a","b","R"),SemanticEdge("b","a","R"),SemanticEdge("b","c","R")]
a = scc(["a","b","c"],edges)
assert a == [["a","b"],["c"]]
b = scc(["a","b","c"],edges)
assert a is not b and a[0] is not b[0]
a[0].append("foreign")
assert b == [["a","b"],["c"]]
assert not ({n.split(".")[0] for n in sys.modules} & forbidden)
print(json.dumps({"partition":b,"source":str(Path(module.__file__).relative_to(root))}))
"""
    result = subprocess.run([sys.executable,"-I","-S","-B","-c",probe,str(ROOT)],
                            cwd=tmp_path,capture_output=True,text=True,timeout=60)
    assert result.returncode == 0, result.stderr
    emit(record_testsuite_property,"fresh_source",json.loads(result.stdout))


@pytest.mark.parametrize("backend", ["reference","networkx"])
def test_public_impact_matches_inverse_and_reaches_leaf(backend, record_testsuite_property):
    nodes = ["a","b","c"]
    edges = [("a","b","IMPORTS"),("b","a","DEPENDS_ON"),("c","a","IMPORTS")]
    q = prior.queries.GraphQuery("f2j4-public",prior.queries.QueryType.IMPACT,("a",),
         {"max_depth":3,"max_visited_nodes":100,"max_traversal_steps":200})
    first = prior.service_module.SemanticGraphAnalysisService(prior.graph(nodes,edges),traversal_backend=backend)
    with patch.object(impact.ImpactAnalyzer,"_dependency_cycles",prior.original_method()):
        old = first.analyze(q)
    second = prior.service_module.SemanticGraphAnalysisService(prior.graph(nodes,edges),traversal_backend=backend)
    with patch.object(impact,"strongly_connected_components",wraps=kernel) as reached:
        new = second.analyze(q)
    assert reached.call_count == 1
    assert new.to_dict() == old.to_dict()
    assert new.metadata["dependency_cycles"][0]["node_ids"] == ["a","b"]
    execution = new.metadata.get("backend_analysis_execution")
    if backend == "networkx":
        assert execution["native_adjacency_lookups"] > 0
        assert execution["canonical_cycle_scan"]["computation_backend"] == "python_canonical"
    else:
        assert execution is None
    emit(record_testsuite_property,"public_"+backend,{"helper_calls":reached.call_count,
         "rows":new.metadata["dependency_cycles"],"native_execution":execution,
         "old_new_report_equal":True})
