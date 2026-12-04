"""F2i.3A: reached production leaf, exact inverse, legacy effects and faults."""
import ast
from contextlib import ExitStack
from dataclasses import asdict
import hashlib
import importlib
import inspect
import json
from pathlib import Path
import textwrap
from unittest.mock import patch

import pytest

import test_f2i2_selector_preparation_contract as spec

legacy = spec.old.TRAVERSAL
engine_type = legacy.GraphTraversalEngine
leaf = importlib.import_module("graph_engine.contracts.selector_preparation")
SOURCE = Path(legacy.__file__)
OLD_BLOB = "48e136af7a14f1a3217d4202a6319c4b158912b1"
NEW_BLOB = "76b32561681fbc2d65ede06e3d9a3fab984bda7c"
LEAF_BLOB = "b5235b6a841a3d42788f050227b282c88dc8a481"
IMPORT = "\nfrom graph_engine.contracts.selector_preparation import prepare_relation_types\n"
OLD_BLOCK = """        normalized_relations = None
        if relation_types is not None:
            normalized_relations = {
                str(value).strip()
                for value in relation_types
                if str(value).strip()
            }
"""
NEW_BLOCK = "        normalized_relations = prepare_relation_types(relation_types)\n"


def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def old_source():
    source = SOURCE.read_bytes()
    assert blob(source) == NEW_BLOB
    imp, old, new = (v.encode() for v in (IMPORT, OLD_BLOCK, NEW_BLOCK))
    assert source.count(imp) == source.count(new) == 1
    assert old not in source
    restored = source.replace(imp, b"").replace(new, old)
    assert blob(restored) == OLD_BLOB
    return restored


def historical_walk(source=None):
    """Compile only the exact old method from the reversible source cut.

    Use the original defining globals/classes. No replacement production path,
    no network fetch or reliance on a historical commit in the shallow checkout.
    """
    parsed = ast.parse(old_source() if source is None else source)
    cls = next(n for n in parsed.body if isinstance(n, ast.ClassDef)
               and n.name == engine_type.__name__)
    method = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "walk")
    future = next(n for n in parsed.body if isinstance(n, ast.ImportFrom)
                  and n.module == "__future__")
    namespace = dict(vars(legacy))
    exec(compile(ast.Module(body=[future, method], type_ignores=[]),
                 "<inverse-walk-test>", "exec"), namespace)
    return namespace["walk"]


def test_exact_production_cut_and_neutral_leaf():
    old_source()
    assert legacy.prepare_relation_types is leaf.prepare_relation_types
    raw = Path(leaf.__file__).read_bytes()
    assert blob(raw) == LEAF_BLOB
    syntax = ast.parse(raw)
    assert {n.module for n in ast.walk(syntax) if isinstance(n, ast.ImportFrom)} == {
        "__future__", "typing"}
    assert not any(isinstance(n, ast.Import) for n in ast.walk(syntax))
    fn = next(n for n in syntax.body if isinstance(n, ast.FunctionDef))
    assert fn.name == "prepare_relation_types"
    assert ast.dump(ast.Module(body=fn.body[1:-1], type_ignores=[])) == ast.dump(
        ast.parse(textwrap.dedent(OLD_BLOCK)))
    assert ast.unparse(fn.body[-1]) == "return normalized_relations"
    assert inspect.signature(engine_type.walk) == inspect.signature(historical_walk())
    assert leaf.prepare_relation_types(None) is None


def error_record(exc):
    return (type(exc), str(exc),
            None if exc.__cause__ is None else (type(exc.__cause__), str(exc.__cause__)),
            None if exc.__context__ is None else (type(exc.__context__), str(exc.__context__)))


def observe(name, *, previous=False, depth=1, adjacency_failure=False,
            invalid=False, replacement=None, override_source=None):
    engine = spec.actual_engine()
    trace, selectors, preparations = [], [], []
    real_adj, real_edges = engine._build_adjacency, engine._candidate_edges
    prepare = replacement if replacement is not None else leaf.prepare_relation_types

    def adjacency():
        trace.append("adjacency")
        if adjacency_failure:
            raise spec.ConversionError("adjacency sentinel")
        return real_adj()

    def candidates(*args, **kwargs):
        trace.append("candidates")
        v = kwargs["relation_types"]
        selectors.append((type(v), None if v is None else set(v)))
        return real_edges(*args, **kwargs)

    def preparation(values):
        preparations.append((len(trace), values))
        return prepare(values)

    raw = spec.raw_input(name, trace)
    result = error = None
    with ExitStack() as stack:
        stack.enter_context(patch.object(engine, "_build_adjacency", side_effect=adjacency))
        stack.enter_context(patch.object(engine, "_candidate_edges", side_effect=candidates))
        stack.enter_context(patch.object(legacy, "prepare_relation_types", side_effect=preparation))
        if previous or override_source is not None:
            # historical_walk copies the defining module globals. Compile the
            # deliberate mutant only after the actual helper observer is bound,
            # otherwise the mutant captures the uninstrumented helper.
            method = historical_walk() if previous else historical_walk(override_source)
            stack.enter_context(patch.object(engine_type, "walk", method))
        try:
            result = engine.walk("a", relation_types=raw, max_depth=depth,
                                 max_visited_nodes=True if invalid else None)
        except (spec.ConversionError, legacy.GraphTraversalError) as exc:
            error = error_record(exc)
    assert all(v is raw for _, v in preparations), "raw argument identity"
    return (trace, selectors, result, error, [position for position, _ in preparations])


CASES = [(name, 1, expected, hits, trace, None) for name, expected, hits, trace in spec.CASES]
CASES += [
    ("iterator-failure", 1, None, (), ["iterate", "raise"], "iterator sentinel"),
    ("second-conversion-failure", 1, None, (), ["str:1", "str:2"], "conversion sentinel"),
    ("one-shot", 0, None, (), ["iterate", "exhausted"], None),
]


def assert_reference(obs, depth, expected, hits, effects, failure):
    trace, selectors, result, error, positions = obs
    assert positions == [1], "P3 reached once after adjacency"
    assert trace == ["adjacency"] + effects + (
        ["candidates"] if depth and failure is None else []), "effect trace"
    if failure is not None:
        assert error == (spec.ConversionError, failure, None, None), "exception outcome"
        assert result is None and selectors == [], "no traversal on failure"
        return
    assert error is None and result is not None, "return outcome"
    if depth:
        expected_type = type(None) if expected is None else set
        assert selectors == [(expected_type, expected)], "selector witness"
    else:
        assert selectors == [], "zero depth candidate absence"
    assert result.visited_nodes == hits and result.examined_edges == len(hits), "known answer"
    assert not result.truncated and result.stop_reason is None


@pytest.mark.parametrize("name,depth,expected,hits,effects,failure", CASES,
                         ids=[row[0] if row[1] else "zero-depth" for row in CASES])
def test_actual_reference_matches_inverse(name, depth, expected, hits, effects, failure,
                                          record_testsuite_property):
    before = observe(name, previous=True, depth=depth)
    after = observe(name, depth=depth)
    assert before[:4] == after[:4] and before[4] == []
    assert_reference(after, depth, expected, hits, effects, failure)
    wire = None if after[2] is None else json.dumps(
        asdict(after[2]), sort_keys=True, ensure_ascii=False)
    if wire is not None:
        assert wire == json.dumps(asdict(before[2]), sort_keys=True, ensure_ascii=False)
    record_testsuite_property("f2i3a_reference_" + name + "_" + str(depth), json.dumps({
        "trace": after[0], "helper_positions": after[4],
        "result_sha256": None if wire is None else hashlib.sha256(wire.encode()).hexdigest(),
        "error": failure}, sort_keys=True))


@pytest.mark.parametrize("mode", ["adjacency", "visited"])
def test_failed_prior_phase_never_prepares(mode):
    opts = {"adjacency_failure": mode == "adjacency", "invalid": mode == "visited"}
    before = observe("one-shot", previous=True, **opts)
    after = observe("one-shot", **opts)
    assert before == after
    assert after[4] == [] and after[1] == [] and after[2] is None
    assert after[0] == (["adjacency"] if mode == "adjacency" else [])
    assert after[3][0] is (spec.ConversionError if mode == "adjacency" else legacy.GraphTraversalError)


def test_fresh_mutable_set_and_original_exception_identity():
    first = leaf.prepare_relation_types(())
    second = leaf.prepare_relation_types(())
    assert type(first) is type(second) is set and first is not second
    first.add("IMPORTS")
    assert second == set()
    marker = spec.ConversionError("original object")
    def bad():
        raise marker
        yield "IMPORTS"
    with pytest.raises(spec.ConversionError) as failure:
        spec.actual_engine().walk("a", relation_types=bad())
    assert failure.value is marker


def single(values):
    return {s for v in values if (s := str(v).strip())}


def swallowed(values):
    try:
        return leaf.prepare_relation_types(values)
    except spec.ConversionError:
        return set()


@pytest.mark.parametrize("name,mutation,discriminator", [
    ("all", lambda v: set(), "selector witness"),
    ("bare-string", lambda v: {v}, "selector witness"),
    ("changing-label", single, "effect trace"),
    ("second-blank", lambda v: leaf.prepare_relation_types(v) - {""}, "selector witness"),
    ("empty", lambda v: frozenset(), "selector witness"),
    ("iterator-failure", swallowed, "effect trace"),
], ids=["collapse-all", "whole-string", "single-conversion", "drop-second-blank",
        "immutable-set", "swallowed-exception"])
def test_reached_fault_discriminator(name, mutation, discriminator, record_testsuite_property):
    case = next(row for row in CASES if row[0] == name)
    _, depth, expected, hits, effects, failure = case
    assert_reference(observe(name), depth, expected, hits, effects, failure)
    mutated = observe(name, replacement=mutation)
    assert mutated[4] == [1]  # actual production call reached
    with pytest.raises(AssertionError, match=discriminator):
        assert_reference(mutated, depth, expected, hits, effects, failure)
    record_testsuite_property("f2i3a_fault_" + name, discriminator)


def test_moved_before_adjacency_fault(record_testsuite_property):
    source = SOURCE.read_text(encoding="utf-8")
    preceding = "        outgoing, incoming = self._build_adjacency()\n\n"
    assert source.count(preceding + NEW_BLOCK) == 1
    moved = source.replace(preceding + NEW_BLOCK, NEW_BLOCK + "\n" + preceding)
    normal = observe("one-shot", adjacency_failure=True)
    mutant = observe("one-shot", adjacency_failure=True,
                     override_source=moved)
    assert normal[0] == ["adjacency"] and normal[4] == []
    assert mutant[0] == ["iterate", "exhausted", "adjacency"] and mutant[4] == [0]
    assert mutant[3] == normal[3] and mutant[1] == []
    record_testsuite_property("f2i3a_fault_reordered_adjacency", json.dumps({
        "normal_trace": normal[0], "normal_helper_positions": normal[4],
        "mutant_trace": mutant[0], "mutant_helper_positions": mutant[4],
        "exception": mutant[3][1], "candidate_calls": len(mutant[1])}, sort_keys=True))


@pytest.mark.parametrize("backend", ["networkx", "scipy"])
@pytest.mark.parametrize("mode", ["reiterable", "one-shot-parity", "one-shot-no-parity", "invalid"])
def test_native_attempt_parity_and_effects(backend, mode, record_testsuite_property):
    def run(previous):
        engine = spec.characterized.native(backend, parity=mode != "one-shot-no-parity")
        counters = engine.native_execution_counter_snapshot()
        trace, prepared = [], []
        def values():
            trace.append("yield")
            yield "IMPORTS"
            trace.append("exhausted")
        raw = ("IMPORTS",) if mode == "reiterable" else values()
        def preparation(v):
            assert v is raw
            result = leaf.prepare_relation_types(v)
            prepared.append(None if result is None else sorted(result))
            return result
        result = error = None
        with ExitStack() as stack:
            stack.enter_context(patch.object(legacy, "prepare_relation_types", side_effect=preparation))
            if previous:
                stack.enter_context(patch.object(engine_type, "walk", historical_walk()))
            try:
                result = engine.walk("a", relation_types=raw, max_depth=1,
                                     max_visited_nodes=True if mode == "invalid" else None)
            except Exception as exc:
                error = error_record(exc)
        return result, error, trace, spec.characterized.delta(engine, counters), prepared
    before, after = run(True), run(False)
    assert before[:4] == after[:4] and before[4] == []
    result, error, trace, counters, prepared = after
    assert counters["queries_attempted"] == 1
    if mode == "invalid":
        assert error[0] is legacy.GraphTraversalError
        assert error[1] == "max_visited_nodes must be a positive integer or None."
        assert trace == prepared == [] and result is None
        assert counters["queries_failed"] == 1
        assert all(v == 0 for k, v in counters.items()
                   if k not in ("queries_attempted", "queries_failed"))
    else:
        assert trace == ([] if mode == "reiterable" else ["yield", "exhausted"])
        assert prepared == {
            "reiterable": [["IMPORTS"], ["IMPORTS"]],
            "one-shot-parity": [["IMPORTS"], []],
            "one-shot-no-parity": [["IMPORTS"]],
        }[mode]
        assert counters["native_adjacency_lookups"] > 0
        assert counters["native_edge_occurrences_read"] > 0
        if mode == "one-shot-parity":
            prefix = "audit_engine.semantic_audit.graph.backend."
            module = importlib.import_module(prefix + (
                "networkx_traversal" if backend == "networkx" else "adapter_traversal"))
            expected_error = module.BackendParityError if backend == "networkx" else module.NativeAdapterParityError
            assert error[0] is expected_error
            assert error[1] == backend + "_reference_traversal_parity_mismatch"
            assert result is None
        else:
            assert error is None and result.visited_nodes == ("b",) and result.examined_edges == 1
        assert counters["queries_failed"] == counters["parity_failures"] == int(mode == "one-shot-parity")
        assert counters["queries_succeeded"] == int(mode != "one-shot-parity")
        assert counters["parity_verified_queries"] == int(mode == "reiterable")
    record_testsuite_property("f2i3a_native_" + backend + "_" + mode, json.dumps({
        "effective_members_per_walk": prepared, "trace": trace, "counters": counters,
        "error": None if error is None else error[1]}, sort_keys=True))


@pytest.mark.parametrize("kind,constraints", [
    ("structural", {}), ("dependency", {"relation_types": ["IMPORTS"]}),
    ("path", {"target_entity": "c", "max_depth": 2}), ("impact", {}),
])
def test_public_v1_artifact_bytes(kind, constraints, tmp_path):
    prior = spec.characterized.prior
    def write(previous):
        with ExitStack() as stack:
            if previous:
                stack.enter_context(patch.object(engine_type, "walk", historical_walk()))
            service = prior.service_module.SemanticGraphAnalysisService(
                prior.graph(), traversal_backend="reference")
            result = service.analyze(prior.public("selector-extraction", kind, constraints, ("a",)))
            assert len(service.memory) == 1
            path = tmp_path / ("before.json" if previous else "after.json")
            spec.old.WRITER.AnalysisArtifactSerializer.write_bundle([result], path)
            return path.read_bytes()
    assert write(True) == write(False)
