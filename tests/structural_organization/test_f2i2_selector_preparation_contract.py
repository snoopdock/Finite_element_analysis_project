"""F2i.2 finite selector-preparation contract, not production admission.

Compare an explicit test-only candidate leaf with actual shared walk input
at the existing candidate-edge seam. No replacement walker, no native
repair, no new public API or pre-call normalization.
"""
import json
from unittest.mock import patch

import pytest

import test_f2i1_shared_walk_admission as characterized

old = characterized.old


def prepare_example(values):
    """Preserve the measured legacy evaluation semantics, including effects."""
    if values is None:
        return None
    prepared = set()
    for value in values:
        if str(value).strip():
            prepared.add(str(value).strip())
    return prepared


class ConversionError(RuntimeError):
    pass


class StatefulLabel:
    def __init__(self, trace, answers):
        self.trace = trace
        self.answers = iter(answers)
        self.calls = 0

    def __str__(self):
        self.calls += 1
        self.trace.append("str:" + str(self.calls))
        answer = next(self.answers)
        if isinstance(answer, Exception):
            raise answer
        return answer


def raw_input(name, trace):
    if name == "all":
        return None
    if name == "empty":
        return ()
    if name == "whitespace-duplicates":
        return [" IMPORTS ", "", "CALLS", "IMPORTS", "  "]
    if name == "bare-string":
        return "IMPORTS"
    if name in ("one-shot", "iterator-failure"):
        def values():
            trace.append("iterate")
            yield "IMPORTS"
            if name == "iterator-failure":
                trace.append("raise")
                raise ConversionError("iterator sentinel")
            trace.append("exhausted")
        return values()
    if name == "numeric-label":
        return (7,)
    answers = {
        "changing-label": ("IMPORTS", "CALLS"),
        "first-blank": (" ",),
        "second-blank": ("IMPORTS", " "),
        "second-conversion-failure": ("IMPORTS", ConversionError("conversion sentinel")),
    }
    return (StatefulLabel(trace, answers[name]),)


def actual_engine():
    return old.TRAVERSAL.GraphTraversalEngine(characterized.prior.graph())


def actual_observation(engine, trace, captured):
    # The returned set's concrete type is part of the current override seam.
    real_adj = engine._build_adjacency
    real_edges = engine._candidate_edges

    def adjacency():
        trace.append("adjacency")
        return real_adj()

    def candidates(*args, **kwargs):
        trace.append("candidates")
        v = kwargs["relation_types"]
        assert v is None or type(v) is set
        captured.append(None if v is None else set(v))
        return real_edges(*args, **kwargs)

    return patch.object(engine, "_build_adjacency", side_effect=adjacency), \
        patch.object(engine, "_candidate_edges", side_effect=candidates)


CASES = [
    ("all", None, ("b","d"), []),
    ("empty", set(), (), []),
    ("whitespace-duplicates", {"IMPORTS","CALLS"}, ("b","d"), []),
    ("bare-string", {"I","M","P","O","R","T","S"}, (), []),
    ("one-shot", {"IMPORTS"}, ("b",), ["iterate","exhausted"]),
    ("changing-label", {"CALLS"}, ("d",), ["str:1","str:2"]),
    ("first-blank", set(), (), ["str:1"]),
    ("second-blank", {""}, (), ["str:1","str:2"]),
    ("numeric-label", {"7"}, (), []),
]


@pytest.mark.parametrize("name,expected,hits,trace_expected", CASES,
                         ids=[row[0] for row in CASES])
def test_preparation_example_matches_actual_selector_at_computation_boundary(
        name,expected,hits,trace_expected,record_testsuite_property):
    example_trace=[]
    prepared=prepare_example(raw_input(name,example_trace))
    assert prepared==expected
    assert prepared is None or type(prepared) is set
    assert example_trace==trace_expected

    actual_trace=[]
    received=[]
    engine=actual_engine()
    first,second=actual_observation(engine,actual_trace,received)
    with first,second:
        result=engine.walk("a",relation_types=raw_input(name,actual_trace),max_depth=1)
    assert received==[expected]
    assert actual_trace==["adjacency"]+trace_expected+["candidates"]
    assert result.visited_nodes==hits and result.examined_edges==len(hits)
    assert not result.truncated and result.stop_reason is None
    record_testsuite_property("f2i2_selector_"+name,json.dumps({
        "selector":"ALL" if prepared is None else "SET",
        "members":None if prepared is None else sorted(prepared),
        "trace":actual_trace,"hits":hits,"examined":result.examined_edges},sort_keys=True))


@pytest.mark.parametrize("name,trace_expected,message", [
    ("iterator-failure",["iterate","raise"],"iterator sentinel"),
    ("second-conversion-failure",["str:1","str:2"],"conversion sentinel"),
],ids=["iterator-failure","second-conversion-failure"])
def test_failed_preparation_propagates_original_exception_before_traversal(
        name,trace_expected,message,record_testsuite_property):
    example_trace=[]
    with pytest.raises(ConversionError) as first_error:
        prepare_example(raw_input(name,example_trace))
    assert type(first_error.value) is ConversionError and str(first_error.value)==message
    assert example_trace==trace_expected
    actual_trace=[]
    received=[]
    engine=actual_engine()
    first,second=actual_observation(engine,actual_trace,received)
    with first,second:
        with pytest.raises(ConversionError) as second_error:
            engine.walk("a",relation_types=raw_input(name,actual_trace))
    assert type(second_error.value) is ConversionError and str(second_error.value)==message
    assert actual_trace==["adjacency"]+trace_expected and received==[]
    record_testsuite_property("f2i2_failure_"+name,json.dumps({
        "trace":actual_trace,"error":message,"candidate_calls":0},sort_keys=True))


def test_depth_zero_still_consumes_selector_after_adjacency(record_testsuite_property):
    actual_trace=[]
    received=[]
    engine=actual_engine()
    first,second=actual_observation(engine,actual_trace,received)
    with first,second:
        result=engine.walk("a",relation_types=raw_input("one-shot",actual_trace),max_depth=0)
    assert actual_trace==["adjacency","iterate","exhausted"]
    assert received==[] and result.visited_nodes==() and result.examined_edges==0
    assert not result.truncated and result.stop_reason is None
    record_testsuite_property("f2i2_zero_depth_preparation",json.dumps({
        "trace":actual_trace,"candidate_calls":0,"examined":0},sort_keys=True))
