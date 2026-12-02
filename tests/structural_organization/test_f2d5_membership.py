"""F2d.5 membership extraction: independently specified behavior and wiring."""
from pathlib import Path
from types import SimpleNamespace
import ast
import itertools
import subprocess
import sys

import pytest

from graph_engine.queries.membership import missing_node_ids
from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode
from audit_engine.semantic_audit.graph.queries import (
    GraphQuery, QueryType, GraphQueryValidationError, validate_query,
)
from audit_engine.semantic_audit.graph.analysis.models import AnalysisType
from audit_engine.semantic_audit.evolution.replay import ReplayStatus, replay_analysis

ROOT = Path(__file__).resolve().parents[2]


def test_finite_membership_oracle():
    alphabet = ("a", " a ", "é", "e\u0301")
    count = 0
    for flags in itertools.product((False, True), repeat=len(alphabet)):
        present = {n for n, flag in zip(alphabet, flags) if flag}
        graph = SemanticGraph(nodes=[SemanticNode(n, "T") for n in present])
        for length in range(4):
            for ids in itertools.product(alphabet, repeat=length):
                expected = [n for n in ids if n not in present]
                assert missing_node_ids(graph, iter(ids)) == expected
                count += 1
    assert count == 1360


def test_membership_calls_preserve_occurrences_and_exception_identity():
    error = RuntimeError("lookup failed")
    calls = []
    def lookup(n):
        calls.append(n)
        if n == "fail":
            raise error
        return n == "yes"
    graph = SimpleNamespace(has_node=lookup)
    assert missing_node_ids(graph, [" no ", "yes", " no "]) == [" no ", " no "]
    assert calls == [" no ", "yes", " no "]
    calls.clear()
    with pytest.raises(RuntimeError) as caught:
        missing_node_ids(graph, iter(["no", "fail", "unreached"]))
    assert caught.value is error and calls == ["no", "fail"]


@pytest.mark.parametrize("kind", list(QueryType))
def test_live_missing_source_message_precedes_consumer_policy(kind):
    calls = []
    graph = SimpleNamespace(has_node=lambda n: calls.append(n) or n == "present")
    query = GraphQuery("q", kind, ["z", "present", "a", "z"])
    with pytest.raises(GraphQueryValidationError) as caught:
        validate_query(query, graph)
    assert str(caught.value) == "Query references semantic node(s) absent from the graph: 'z', 'a', 'z'"
    assert calls == ["z", "present", "a", "z"]


def test_live_empty_and_impact_and_path_policies_are_unchanged():
    calls = []
    graph = SimpleNamespace(has_node=lambda n: calls.append(n) or n == "a")
    for kind, sources, constraints, message, expected in [
        (QueryType.PATH, [], {}, "A semantic graph query requires at least one source entity.", []),
        (QueryType.IMPACT, ["a"] * 26, {}, "IMPACT change sets are limited to 25 source entities.", ["a"] * 26),
        (QueryType.IMPACT, ["a", "a"], {}, "IMPACT change sets must not contain duplicate source entities.", ["a", "a"]),
        (QueryType.PATH, ["a"], {}, "PATH queries require constraints['target_entity'].", ["a"]),
        (QueryType.PATH, ["a"], {"target_entity": " z "}, "PATH target is absent from the graph: 'z'", ["a", "z"]),
    ]:
        calls.clear()
        with pytest.raises(GraphQueryValidationError) as caught:
            validate_query(GraphQuery("q", kind, sources, constraints), graph)
        assert str(caught.value) == message
        assert calls == expected


def test_replay_preserves_sorted_reason_duplicates_and_raw_target():
    calls = []
    graph = SimpleNamespace(has_node=lambda n: calls.append(n) or n == "a")
    predecessor = SimpleNamespace(source_entities=("z", "a", " z ", "z"),
        analysis_id="previous", analysis_type=AnalysisType.PATH,
        parameters={"target_entity": "missing-target"})
    result = replay_analysis(predecessor, graph=graph, semantic_context=None)
    assert result.to_dict() == {"status": "source_no_longer_present",
        "predecessor_analysis_id": "previous", "successor_analysis_id": None,
        "reason": "source_entities_absent: z ,z,z"}
    assert calls == ["z", "a", " z ", "z"]
    predecessor.source_entities = ("a",)
    predecessor.parameters = {"target_entity": " a "}
    calls.clear()
    result = replay_analysis(predecessor, graph=graph, semantic_context=None)
    assert result.status is ReplayStatus.TARGET_NO_LONGER_PRESENT
    assert result.reason == "path_target_absent: a "
    assert calls == ["a", " a "]


def test_both_consumers_bind_and_call_neutral_leaf():
    from audit_engine.semantic_audit.graph.queries import validation
    from audit_engine.semantic_audit.evolution import replay
    for module, name in [(validation, "validate_query"), (replay, "replay_analysis")]:
        assert module.missing_node_ids is missing_node_ids
        tree = ast.parse(Path(module.__file__).read_text(encoding="utf-8"))
        func = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name)
        calls = [n for n in ast.walk(func) if isinstance(n, ast.Call)
                 and isinstance(n.func, ast.Name) and n.func.id == "missing_node_ids"]
        assert len(calls) == 1
        assert ast.unparse(calls[0]) in {
            "missing_node_ids(graph, query.source_entities)",
            "missing_node_ids(graph, predecessor.source_entities)"}


def test_neutral_leaf_cold_import(tmp_path):
    probe = """
import sys
sys.path.insert(0, sys.argv[1])
class Guard:
    def find_spec(self, fullname, path=None, target=None):
        if fullname.split('.')[0] in {'audit_engine', 'networkx', 'scipy', 'igraph', 'graph_tool', 'snap', 'rdflib', 'core', 'formal', 'providers'}:
            raise AssertionError(fullname)
        return None
sys.meta_path.insert(0, Guard())
from graph_engine.queries.membership import missing_node_ids
class Graph:
    def has_node(self, n):
        return n == 'a'
assert missing_node_ids(Graph(), ['a', ' a ', ' a ']) == [' a ', ' a ']
"""
    result = subprocess.run([sys.executable, "-I", "-S", "-B", "-c", probe, str(ROOT)],
                            cwd=tmp_path, capture_output=True, timeout=60)
    assert result.returncode == 0, result.stderr.decode("utf-8", "replace")
