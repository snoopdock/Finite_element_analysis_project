"""F2i.1: actual shared walk admission/evaluation order; no new runtime seam."""
import ast
from copy import deepcopy
import importlib
import io
import json
from pathlib import Path
import re
import tokenize
from unittest.mock import patch

import pytest

from tools.scan_f1_compatibility import scan, git
import test_f2h1_public_operation_boundary as prior
import test_f2g3_r3_evidence_bundle as recovery

old = prior.old
ROOT = Path(__file__).resolve().parents[2]
BASE = "88790f19f87955b9bf00fee7752b73b63686b121"
BASE_TREE = "19a28c3b15df30dfbfb124b57aec3fc31b50083b"
PREFIX = "audit_engine/semantic_audit/graph/"
KNOWN = {
    PREFIX+"analysis/structural.py": ("audit_one_hop", [32]),
    PREFIX+"analysis/dependency.py": ("audit_dependency", [48]),
    PREFIX+"analysis/path.py": ("audit_path", [38]),
    PREFIX+"analysis/impact.py": ("audit_adaptive_policy", [525,577]),
    PREFIX+"backend/networkx_traversal.py": ("native_and_reference_parity", [370,373]),
    PREFIX+"backend/adapter_traversal.py": ("native_and_reference_parity", [303,306]),
    "tests/semantic_graph/test_traversal.py": ("direct_reference_tests", [11,21,30,40,49,55,59,83]),
    "tests/semantic_graph/test_e82_networkx_traversal_backend.py": ("direct_native_tests", [48,56,89]),
    "tests/semantic_graph/test_e83_multi_backend_traversal.py": ("direct_multi_backend_tests",
        [421,425,429,471,475,479,548,557,658,664,686,697,711]),
    "tools/gb03_native_backend_conformance.py": ("native_conformance_tool", [369,370,377]),
    "tools/gb05_native_backend_performance_benchmark.py": ("historical_measurement_tool", [200,227,232,241,364]),
}


KNOWN_BLOBS = {
    "audit_engine/semantic_audit/graph/analysis/structural.py": "f056140e633d6df41e6fa2f10d18e588e2d3f93f",
    "audit_engine/semantic_audit/graph/analysis/dependency.py": "516f0dc2eaaea40b46573d2df74554a40811df87",
    "audit_engine/semantic_audit/graph/analysis/path.py": "66baeaa9a651c99ccf106de4dd67caef2a364d6a",
    "audit_engine/semantic_audit/graph/analysis/impact.py": "9a82c241e4dbfa12cd0b06159079e65dbe15cda6",
    "audit_engine/semantic_audit/graph/backend/networkx_traversal.py": "4d790feecd44f45d0b12141c02723b4bf030a75d",
    "audit_engine/semantic_audit/graph/backend/adapter_traversal.py": "7abf3a93e397db94ec80ad1024cc28c38566d85a",
    "tests/semantic_graph/test_traversal.py": "901ef478b6c536858492c75029a35fe1b2a76219",
    "tests/semantic_graph/test_e82_networkx_traversal_backend.py": "e499dd49e725b45ecbdf437e1fd4488a20bc1434",
    "tests/semantic_graph/test_e83_multi_backend_traversal.py": "bfe6404e6e17e3bc009486db7435cc3321ba1030",
    "tools/gb03_native_backend_conformance.py": "b21bbf5a5468681577fb9d5e57306291b7e96dd3",
    "tools/gb05_native_backend_performance_benchmark.py": "84bfd42deb8436673a7bd151ea8e481cc854744e"
}


def report(record_testsuite_property, name, value):
    record_testsuite_property("f2i1_"+name,json.dumps(value,sort_keys=True,allow_nan=False))


def test_pinned_direct_walk_candidate_ledger(record_testsuite_property):
    # CI intentionally has a depth-one checkout. Screen the exact tested HEAD;
    # the historical tree is reconstructed independently by the cumulative gate.
    # Pin every reviewed caller blob to the historical source, not a local ref.
    # AST attribute calls are syntax evidence, not resolved call targets.
    symbols=("GraphTraversalEngine","NetworkXGraphTraversalEngine",
             "NativeAdapterGraphTraversalEngine","GraphTraversalError")
    token=re.compile(r"\b(?:walk|"+"|".join(symbols)+r")\b")
    current_commit = git(ROOT, "rev-parse", "--verify", "HEAD^{commit}").decode("ascii").strip()
    current_tree = git(ROOT, "rev-parse", "HEAD^{tree}").decode("ascii").strip()
    result=scan(ROOT,current_commit,symbols=symbols,
                anchors={"audit_engine.semantic_audit.graph.analysis",
                         "audit_engine.semantic_audit.graph.analysis.traversal",
                         "audit_engine.semantic_audit.graph.backend.networkx_traversal",
                         "audit_engine.semantic_audit.graph.backend.adapter_traversal"},
                token=token,dotted=re.compile(r"\b(?:_build_adjacency|_candidate_edges|native_execution_counter_snapshot)\b"),
                extra_signals={"patch_lines":re.compile(r"\b(?:patch|monkeypatch|setattr|getattr)\b")},
                all_regular=True,schema="ae46/f2i1-direct-walk-census/v2")
    assert result["commit"]==current_commit and result["tree"]==current_tree
    assert result["entry_count"]==2560
    assert result["statuses"]=={"excluded_opaque_format":13,"scanned":2547}
    assert set(KNOWN_BLOBS)==set(KNOWN)
    assert not any(r.get("ast_status")=="parse_error" or r.get("unresolved_relative")
                   for r in result["rows"])
    ledger=[]
    selector_review=[]
    seen=set()
    for row in result["rows"]:
        path=row["path"]
        if row["status"]!="scanned" or not path.endswith((".py",".pyi")):
            continue
        if not (row.get("symbol_lines") or row.get("dotted_lines") or row.get("target_imports")):
            continue
        raw=git(ROOT,"cat-file","blob",row["blob"])
        encoding,_=tokenize.detect_encoding(io.BytesIO(raw).readline)
        syntax=ast.parse(raw.decode(encoding),filename=path)
        calls=sorted([n.lineno,ast.unparse(n.func)] for n in ast.walk(syntax)
                     if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)
                     and n.func.attr=="walk")
        if path in KNOWN:
            role,lines=KNOWN[path]
            assert row["blob"]==KNOWN_BLOBS[path],path
            assert [c[0] for c in calls]==lines,path
            seen.add(path)
        else:
            role="unresolved_syntax_candidate"
        # Finite syntax triage of every candidate, including patch/override
        # signals. A dynamically resolved external target is not established.
        patch_signals = []
        explicit_global_patches = []
        for n in ast.walk(syntax):
            if isinstance(n, ast.Call):
                fn = ast.unparse(n.func)
                if fn.split(".")[-1] in {"patch", "object", "setattr", "delattr"}:
                    literals = [v.value for v in ast.walk(n)
                                if isinstance(v, ast.Constant) and isinstance(v.value, str)]
                    if any(v == "str" or v.endswith(".str") for v in literals):
                        patch_signals.append([n.lineno, fn])
                        if any(v == PREFIX.replace("/", ".") + "analysis.traversal.str"
                               for v in literals):
                            explicit_global_patches.append(n.lineno)
                        elif any(v == "str" for v in literals) and n.args and (
                                "traversal" in ast.unparse(n.args[0]).lower()):
                            explicit_global_patches.append(n.lineno)
            if isinstance(n, ast.Attribute) and n.attr == "str" and isinstance(n.ctx, (ast.Store, ast.Del)):
                if "traversal" in ast.unparse(n.value).lower():
                    explicit_global_patches.append(n.lineno)
        assert not explicit_global_patches, (path, explicit_global_patches)
        if calls or row.get("dotted_lines") or row.get("target_imports") or row.get("dynamic_calls"):
            independent_walk = bool(calls) and all(c[1] in {"ast.walk", "os.walk"} for c in calls)
            selector_role = ("reviewed_anchor" if path in KNOWN else
                             "shared_producer" if path == PREFIX + "analysis/traversal.py" else
                             "non_graph_walk_syntax" if independent_walk and not row.get("target_imports")
                             and not row.get("dotted_lines") else
                             "binding_or_dynamic_candidate")
            selector_review.append({"path": path, "blob": row["blob"], "role": selector_role,
                                    "calls": calls, "str_patch_signals": patch_signals,
                                    "override_definitions": sorted([n.lineno, n.name] for n in ast.walk(syntax)
                                        if isinstance(n, ast.FunctionDef) and n.name in
                                        {"walk", "_build_adjacency", "_candidate_edges"})})
            ledger.append({"path":path,"blob":row["blob"],"role":role,"calls":calls,
                           "target_imports":row.get("target_imports",[]),
                           "binding_lines":row.get("dotted_lines",[]),
                           "patch_lines":row.get("patch_lines",[]),
                           "dynamic_calls":row.get("dynamic_calls",[])})
    assert seen==set(KNOWN)
    record_testsuite_property("f2i3a_selector_source_review", json.dumps({
        "commit":current_commit, "tree":current_tree, "entries":selector_review,
        "limitation":"literal patch screening and path roles only; dynamic/external names, reflection and opaque files unresolved"
    },sort_keys=True))
    report(record_testsuite_property,"direct_walk_ledger",{
        "schema":result["schema"],"commit":current_commit,"tree":current_tree,
        "reviewed_baseline_commit":BASE,"reviewed_baseline_tree":BASE_TREE,
        "statuses":result["statuses"],
        "classified_paths":len(seen),"candidate_paths":len(ledger),
        "attribute_calls":sum(len(r["calls"]) for r in ledger),"entries":ledger,
        "limitation":"syntax candidates; aliases, dynamic targets, opaque/external callers unresolved"})


class MarkerError(RuntimeError):
    pass


@pytest.mark.parametrize("name,source,options,adjacency_fault,reason,expected",[
    ("direction","missing",{"direction":"bad","max_depth":-1,"max_visited_nodes":0},
     False,"direction must be outgoing, incoming, or both.",[]),
    ("membership","missing",{"max_depth":-1,"max_visited_nodes":0},
     False,"Traversal start node is absent from graph: 'missing'",["membership"]),
    ("depth","a",{"max_depth":-1,"max_visited_nodes":0,"max_steps":False},
     False,"max_depth must be non-negative or None.",["membership"]),
    ("visited","a",{"max_visited_nodes":True,"max_steps":False},
     False,"max_visited_nodes must be a positive integer or None.",["membership"]),
    ("steps","a",{"max_steps":False},False,
     "max_steps must be a positive integer or None.",["membership"]),
    ("adjacency","a",{},True,"adjacency sentinel",["membership","adjacency"]),
    ("iterable","a",{},False,"selector sentinel",["membership","adjacency","selector"]),
],ids=["direction","membership","depth","visited","steps","adjacency","iterable"])
def test_reference_competing_fault_precedence(name,source,options,adjacency_fault,reason,expected,
                                               record_testsuite_property):
    g=prior.graph()
    engine=old.TRAVERSAL.GraphTraversalEngine(g)
    events=[]
    real_member=g.has_node
    real_adjacency=engine._build_adjacency

    def membership(node):
        events.append("membership")
        return real_member(node)

    def adjacency():
        events.append("adjacency")
        if adjacency_fault:
            raise MarkerError("adjacency sentinel")
        return real_adjacency()

    def selector():
        events.append("selector")
        raise MarkerError("selector sentinel")
        yield "IMPORTS"

    error=MarkerError if name in ("adjacency","iterable") else old.TRAVERSAL.GraphTraversalError
    with patch.object(g,"has_node",side_effect=membership), \
         patch.object(engine,"_build_adjacency",side_effect=adjacency):
        with pytest.raises(error) as failure:
            engine.walk(source,relation_types=selector(),**options)
    assert type(failure.value) is error and str(failure.value)==reason
    assert events==expected
    report(record_testsuite_property,"precedence_"+name,
           {"trace":events,"exception":error.__name__,"message":reason})


@pytest.mark.parametrize("label,value,discovered,examined",[
    ("bool-true",True,("b","d"),2),
    ("bool-false",False,(),0),
    ("fractional",1.5,("b","d","c"),3),
    ("nan",float("nan"),("b","d","c"),3),
],ids=["bool-true","bool-false","fractional","nan"])
def test_direct_legacy_depth_domain(label,value,discovered,examined,record_testsuite_property):
    # Runtime observations outside the advertised int | None annotation.
    result=old.TRAVERSAL.GraphTraversalEngine(prior.graph()).walk("a",max_depth=value)
    assert result.visited_nodes==discovered
    assert result.examined_edges==examined and not result.truncated
    report(record_testsuite_property,"depth_"+label,{"discovered":discovered,"examined":examined})


@pytest.mark.parametrize("label,relations,discovered",[
    ("all",None,("b","d")),("empty",(),()),("tuple",("IMPORTS",),("b",)),
    ("bare-string","IMPORTS",()),
],ids=["all","empty","tuple","bare-string"])
def test_direct_selector_domain(label,relations,discovered,record_testsuite_property):
    result=old.TRAVERSAL.GraphTraversalEngine(prior.graph()).walk("a",relation_types=relations)
    assert result.visited_nodes==discovered and result.examined_edges==len(discovered)
    report(record_testsuite_property,"selector_"+label,{"discovered":discovered,
                                                        "examined":result.examined_edges})


def test_selector_consumption_and_string_conversion_order(record_testsuite_property):
    engine=old.TRAVERSAL.GraphTraversalEngine(prior.graph())
    trace=[]
    real=engine._build_adjacency

    def adjacency():
        trace.append("adjacency")
        return real()

    class ChangingLabel:
        def __str__(self):
            trace.append("str")
            return "IMPORTS" if trace.count("str")==1 else "CALLS"

    def labels():
        trace.append("iterate")
        yield ChangingLabel()
        trace.append("exhausted")

    with patch.object(engine,"_build_adjacency",side_effect=adjacency):
        result=engine.walk("a",relation_types=labels())
    assert trace==["adjacency","iterate","str","str","exhausted"]
    assert result.visited_nodes==("d",)
    report(record_testsuite_property,"selector_evaluation",{"trace":trace,"discovered":result.visited_nodes})


def native(backend, parity=True):
    return prior.service_module.SemanticGraphAnalysisService(
        prior.graph(),traversal_backend=backend,verify_backend_parity=parity).engine.traversal_engine


def delta(engine,before):
    after=engine.native_execution_counter_snapshot()
    return {key:after[key]-before[key] for key in before}


@pytest.mark.parametrize("backend",["networkx","scipy"])
@pytest.mark.parametrize("mode",["reiterable","one-shot-parity","one-shot-no-parity"])
def test_native_selector_reuse_across_actual_parity(backend,mode,record_testsuite_property):
    engine=native(backend,parity=mode!="one-shot-no-parity")
    before=engine.native_execution_counter_snapshot()
    consumed=[]
    def labels():
        consumed.append("yield")
        yield "IMPORTS"
        consumed.append("exhausted")
    relations=("IMPORTS",) if mode=="reiterable" else labels()
    if mode=="one-shot-parity":
        prefix="audit_engine.semantic_audit.graph.backend."
        mod=importlib.import_module(prefix+("networkx_traversal" if backend=="networkx" else "adapter_traversal"))
        error=mod.BackendParityError if backend=="networkx" else mod.NativeAdapterParityError
        reason=("networkx_reference_traversal_parity_mismatch" if backend=="networkx"
                else "scipy_reference_traversal_parity_mismatch")
        with pytest.raises(error) as failure:
            engine.walk("a",relation_types=relations,max_depth=1)
        assert type(failure.value) is error and str(failure.value)==reason
        disposition="parity_refusal"
    else:
        result=engine.walk("a",relation_types=relations,max_depth=1)
        assert result.visited_nodes==("b",) and result.examined_edges==1
        disposition="returned"
    facts=delta(engine,before)
    assert facts["queries_attempted"]==1
    assert facts["queries_succeeded"]==int(mode!="one-shot-parity")
    assert facts["queries_failed"]==facts["parity_failures"]==int(mode=="one-shot-parity")
    assert facts["parity_verified_queries"]==int(mode=="reiterable")
    assert facts["native_adjacency_lookups"]>0 and facts["native_edge_occurrences_read"]>0
    assert consumed==([] if mode=="reiterable" else ["yield","exhausted"])
    report(record_testsuite_property,"native_"+backend+"_"+mode,
           {"disposition":disposition,"consumed":consumed,"counter_delta":facts})


@pytest.mark.parametrize("backend",["networkx","scipy"])
def test_invalid_native_attempt_does_not_consume_selector_or_build_adjacency(backend,record_testsuite_property):
    engine=native(backend)
    before=engine.native_execution_counter_snapshot()
    consumed=[]
    def labels():
        consumed.append(True)
        yield "IMPORTS"
    with patch.object(engine,"_build_adjacency",wraps=engine._build_adjacency) as adjacency:
        with pytest.raises(old.TRAVERSAL.GraphTraversalError) as failure:
            engine.walk("a",max_visited_nodes=True,max_steps=False,relation_types=labels())
    assert str(failure.value)=="max_visited_nodes must be a positive integer or None."
    assert adjacency.call_count==0 and consumed==[]
    facts=delta(engine,before)
    assert facts["queries_attempted"]==facts["queries_failed"]==1
    assert all(v==0 for k,v in facts.items() if k not in ("queries_attempted","queries_failed"))
    report(record_testsuite_property,"native_invalid_"+backend,{"counter_delta":facts,"consumed":consumed})


def test_r3_publication_fixture_ownership_requalification(record_testsuite_property):
    # R3 positives used to mutate baseline.CASES dictionaries in-place. Check
    # pristine global state, fresh owned fixture, nonempty events, repeatability.
    before=deepcopy(recovery.baseline.CASES)
    assert before[0][1]==recovery.old.plan(direction="both")
    _,first,_,p,_,_=recovery.published()
    assert p is not recovery.baseline.CASES[0][1]
    events=recovery.w.opened(first.parts[3])["events"]
    assert events
    p["relations"]={"tag":"SET","values":[]}
    _,second,_,second_plan,_,_=recovery.published()
    assert recovery.baseline.CASES==before
    assert second_plan==before[0][1] and second_plan is not p
    assert first==second
    report(record_testsuite_property,"r3_fixture_ownership",{
        "events":len(events),"repeatable_bundle":recovery.bundle_id(first),"global_cases_unchanged":True})
