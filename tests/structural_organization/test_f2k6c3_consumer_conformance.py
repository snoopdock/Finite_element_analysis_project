"""F2k.6C.3 — selected historical behavior, live census, consumers and faults.

Do not collect the frozen source-specific procedures as current tests.
Selected original functions execute with their actual historical predicates
and fixtures; wrappers keep marks/signatures and provide current identities.
No runtime overlay, no guarded producer replacement in trusted controls.
"""
import ast
from contextlib import contextmanager, ExitStack
from dataclasses import replace
from functools import wraps
import hashlib
import importlib
from pathlib import Path
import re
from unittest.mock import patch

import pytest

from tools.scan_f1_compatibility import git, scan
import test_f2k6c1_current_conformance as first
import test_f2k6c2_mutation_conformance as prior
import test_f2k6b2e_production_u as production

ROOT, w, k, spec, obs = first.ROOT, first.w, first.k, first.spec, first.obs
BASE = "41022a5e809f790511dc79585285768368143f3f"
REPORT = "0fe6aaf375f32dde52f49236d38314e8ca9df437eeba804d13de647de2296e43"
PARTIAL = [
    [
        "tests/structural_organization/test_f2d1_query_boundary.py",
        "900174347c2e9e9061dbf4c962f7a66701019938",
        14,
        [
            "test_query_intent_and_admission_consumer_census"
        ]
    ],
    [
        "tests/structural_organization/test_f2e1_identity_boundary.py",
        "65f8fc225892c3cf565104076f214cb1bfa11e42",
        11,
        [
            "test_identity_census_and_pinned_source_anchors"
        ]
    ],
    [
        "tests/structural_organization/test_f2e2_identity_contract.py",
        "ee06239038cd242d43cbdcf2e7e995b8239923c2",
        5,
        [
            "test_measured_f2e1_candidate_inventory_and_classification",
            "test_runtime_literal_namespace_sites"
        ]
    ],
    [
        "tests/structural_organization/test_f2f1_witness_boundary.py",
        "199852f77fcb1341f80950b94b6bc3a222db3b69",
        8,
        [
            "test_context_witness_consumer_census"
        ]
    ],
    [
        "tests/structural_organization/test_f2f2_witness_contract.py",
        "842a37287e16a60778d271bd6e021f8515ebf462",
        7,
        [
            "test_measured_f2f1_consumer_ledger"
        ]
    ],
    [
        "tests/structural_organization/test_f2g2_binding_contract.py",
        "7a56a39e582ff0a18b16dde8a4726098f3a5f45d",
        6,
        [
            "test_measured_analyzer_import_ledger_and_patch_candidate_census"
        ]
    ],
    [
        "tests/structural_organization/test_f2i1_shared_walk_admission.py",
        "104f51680a560fdca97d3d1d18f73c78321a13ed",
        26,
        [
            "test_pinned_direct_walk_candidate_ledger"
        ]
    ],
    [
        "tests/structural_organization/test_f2k1_traversal_boundary.py",
        "cd94d74100ddd937689e1f83e53a563a7ab6b670",
        23,
        [
            "test_source_pins_and_shared_native_loop"
        ]
    ]
]
WHOLE = ["tests/structural_organization/test_f2i2_selector_preparation_contract.py",
         "b3ac8385fc9556a15d873ca99333eb8cd4d1dc03",12]
PENDING = [
    "tests/structural_organization/test_f2i3a_selector_extraction.py",
    "tests/structural_organization/test_f2k5a_reference_qualification.py",
    "tests/structural_organization/test_f2k5b_occurrence_observation.py",
    "tests/structural_organization/test_f2k5c_mutation_and_exclusion.py",
    "tests/structural_organization/test_f2k5d_comparative_feasibility.py",
    "tests/structural_organization/test_f2k5e_finite_candidate_qualification.py",
    "tests/structural_organization/test_f2k6_production_traversal.py",
    "tests/structural_organization/test_f2k6b_occurrence_compatibility.py",
    "tests/structural_organization/test_f2k6b2_correction_candidates.py",
    "tests/structural_organization/test_f2k6b2d_p_finite_qualification.py",
    "tests/structural_organization/test_f2k6b2d2a_unified_producer.py",
    "tests/structural_organization/test_f2k6b2d2b_effective_binding.py",
    "tests/structural_organization/test_f2k6b2d2c_materialized_candidate.py",
    "tests/structural_organization/test_f2k6b2d2d_operational_qualification.py"
]
BACKENDS = first.BACKENDS
NATIVE = first.NATIVE


def emit(record,label,value):
    record("f2k6c3_"+label,spec.wire({"baseline":BASE,
        "baseline_report_sha256":REPORT,"production_source_sha256":production.SOURCE,**value}))


def selected_procedures():
    """Enumerate top-level historical test functions by original source AST.

    Every excluded procedure is explicit, rather than a catch-all skip.
    Collection wrappers are distinct current test identities.
    """
    for path,sha,count,excluded in PARTIAL:
        first.verify_retention_migration(path, sha)
        module = importlib.import_module(Path(path).stem)
        names = [node.name for node in ast.parse((ROOT/path).read_bytes()).body
                 if isinstance(node,ast.FunctionDef) and node.name.startswith("test_")]
        assert len(names) == len(set(names)) and set(excluded) <= set(names)
        for name in names:
            if name not in excluded:
                yield path,name,getattr(module,name)


def expose(function):
    @wraps(function)
    def migrated(**kwargs):
        return function(**kwargs)
    # Keep __wrapped__ and copied pytest marks (including parameter ids).
    # Make the collector see an actual local callable, even with imported-test
    # collection disabled in a future pytest configuration.
    migrated.__module__ = __name__
    return migrated


SELECTED = tuple(selected_procedures())
for _path,_name,_procedure in SELECTED:
    assert _name not in globals(), _name
    globals()[_name] = expose(_procedure)


def test_current_migration_inventory(record_testsuite_property):
    production.pin()
    from test_oi10_r4c3p6e_migration_and_guards import verify_migration
    verify_migration("tests/structural_organization/test_f2k6c2_mutation_conformance.py",
                     "faf255f72cd388d47f6d01ee2a8f01e2d5af5022")
    assert first.blob(WHOLE[0]) == WHOLE[1]
    paths = [r[0] for r in PARTIAL]
    assert len(paths) == len(set(paths)) == 8
    assert len(PENDING) == len(set(PENDING)) == 14
    assert set(paths+[WHOLE[0]]) .isdisjoint(PENDING)
    assert set(paths+[WHOLE[0]])|set(PENDING) == set(prior.PENDING)
    assert sum(r[2]-len(r[3]) for r in PARTIAL) == 91
    assert sum(len(r[3]) for r in PARTIAL) == 9
    assert first.targets("G3.0.58") == first.targets("G3.0.57")+[WHOLE[0],
        "tests/structural_organization/test_f2k6c3_consumer_conformance.py"]
    assert all((ROOT/path).is_file() for path in PENDING)
    assert all(getattr(globals()[name],"__wrapped__",None) is procedure
               for _,name,procedure in SELECTED)
    emit(record_testsuite_property,"migration",{"whole":WHOLE,"partial":PARTIAL,
        "selected_procedures":[[path,name] for path,name,_ in SELECTED],
        "historical_selected_cases":91,"historical_whole_cases":12,
        "frozen_procedures":9,"untouched_pending_modules":PENDING,
        "historical_xml_sha256":"f06c9761e10f13a010e4d40b688b52192970a54af0af9bf2400d00da6aabe728",
        "scope":"original predicates, remapped current node ids for partial modules"})


CENSUS_MODULES = {
    "query":"test_f2d1_query_boundary",
    "identity":"test_f2e1_identity_boundary",
    "witness":"test_f2f1_witness_boundary",
    "binding":"test_f2g2_binding_contract",
}
DOTTED = {
    "query":r"audit_engine[./]semantic_audit[./]graph[./]queries|graph_engine[./]queries",
    "identity":r"audit_engine[./]semantic_audit[./]graph[./]analysis[./]identity",
    "witness":r"audit_engine[./]semantic_audit[./]graph[./]analysis[./](?:context|observations|evidence|traversal|results|serialization|models|helpers)\b",
    "binding":r"audit_engine[./]semantic_audit[./]graph[./](?:service|analysis(?:[./](?:engine|structural|dependency|path|impact))?)\b",
}


@pytest.mark.parametrize("domain",tuple(CENSUS_MODULES))
def test_current_consumer_census(domain,record_testsuite_property):
    module = importlib.import_module(CENSUS_MODULES[domain])
    token = re.compile(r"\b(?:"+"|".join(module.SYMBOLS)+r")\b",re.ASCII)
    dotted = re.compile(DOTTED[domain],re.ASCII)
    extra = {}
    if domain == "witness":
        extra["witness_fields"] = re.compile(r"\b(?:observation_id|evidence_ids|verification_summary|semantic_context_fingerprint|traversed_from|traversed_to|occurrence_index)\b",re.ASCII)
    if domain == "binding":
        extra["binding_lines"] = re.compile(r"\b(?:_analyzers|_create_traversal_engine|_assert_snapshot_unchanged|_analysis_execution_metadata|native_execution_counter_snapshot)\b",re.ASCII)
        extra["patch_lines"] = re.compile(r"\b(?:monkeypatch|patch|setattr|patch\.object)\b",re.ASCII)
    report = scan(ROOT,symbols=module.SYMBOLS,anchors=module.ANCHORS,
                  token=token,dotted=dotted,extra_signals=extra,all_regular=True,
                  schema="ae46/f2k6c3-current-"+domain+"/v1")
    rows = {r["path"]:r for r in report["rows"]}
    # The cumulative gate independently pins HEAD's exact leaf count and
    # reconstructs the measured G3.0.58 tree; the current census grows with HEAD.
    from test_f2b6_cumulative_extraction_gate import EXPECTED_ENTRY_COUNT, p9_2a_check_consumer_opaque_rows
    assert len(rows) == report["entry_count"] == EXPECTED_ENTRY_COUNT
    p9_2a_check_consumer_opaque_rows(rows,report["statuses"])
    assert report["commit"] == git(ROOT,"rev-parse","HEAD").decode().strip()
    assert report["tree"] == git(ROOT,"rev-parse","HEAD^{tree}").decode().strip()
    assert not any(r.get("ast_status") == "parse_error" or r.get("unresolved_relative") for r in rows.values())
    for path,expected in production.SOURCE.items():
        raw = git(ROOT,"show","HEAD:"+path)
        assert hashlib.sha256(raw).hexdigest() == expected
        assert rows[path]["blob"] == first.blob(path)
    direct = {p:sorted({i["symbol"] for i in r.get("target_imports",[])
                        if i["module"] in module.ANCHORS}) for p,r in rows.items()}
    direct = {p:values for p,values in direct.items() if values}
    if domain == "query":
        session = "audit_engine/semantic_audit/evolution/reconciliation.py"
        assert direct[session] == ["GraphQuery", "QueryType"]
        assert {i["module"] for i in rows[session]["target_imports"]} == {module.PREFIX}
        assert {p for p,r in rows.items() if r.get("target_imports") and not p.startswith("tests/")} == module.EXPECTED_RUNTIME|module.EXPECTED_TOOLS|{session,"audit_engine/semantic_audit/graph/analysis/intent_capture.py","audit_engine/semantic_audit/evolution/legacy_intent.py","tools/qualify_oi09_r4_1_installed.py"}
        definitions = {(p,d["name"]) for p,r in rows.items() if not p.startswith("tests/")
                       for d in r.get("symbol_definitions",[])}
        prefix = module.PREFIX.replace(".","/")+"/"
        assert definitions == {(prefix+"models.py","GraphQuery"),(prefix+"models.py","QueryType"),
            (prefix+"validation.py","GraphQueryValidationError"),(prefix+"validation.py","validate_query")}
    elif domain == "identity":
        assert {d["name"] for d in rows[module.IDENTITY_PATH]["symbol_definitions"]} == set(module.SYMBOLS)
        identity_contract = importlib.import_module("test_f2e2_identity_contract")
        # Preserve the frozen F2e.2 namespace predicate and verify the
        # explicitly authorized additional runtime consumer, without hiding
        # any unexpected import or rewriting the historical test.
        prefix = identity_contract.RUNTIME
        added = "evolution/envelope_admission.py"
        path = prefix + added
        old_expected = set(identity_contract.NAMESPACE_SITES) - {"graph/analysis/identity.py"}
        selected = {p.removeprefix(prefix) for p, names in direct.items()
                    if p.startswith(prefix) and "deterministic_id" in names}
        assert added not in old_expected
        assert selected == old_expected | {added}
        assert direct[path] == ["deterministic_id"]
        identity_contract.test_runtime_literal_namespace_sites(
            (report, {p: names for p, names in direct.items() if p != path}, {}),
            record_testsuite_property)
        raw = git(ROOT, "show", "HEAD:" + path)
        assert rows[path]["blob"] == first.blob(path) == "914f9a4d764a37a497ddadb2443e12bbb65114b1"
        syntax = ast.parse(raw)
        sites = []
        for call in ast.walk(syntax):
            if not isinstance(call, ast.Call) or not isinstance(call.func, ast.Name):
                continue
            if call.func.id != "deterministic_id":
                continue
            assert len(call.args) == 2 and isinstance(call.args[0], ast.Constant)
            width = [k.value for k in call.keywords if k.arg == "length"]
            assert len(width) == 1 and isinstance(width[0], ast.Constant)
            assert type(width[0].value) is int
            sites.append((call.args[0].value, width[0].value, call.lineno))
        assert [(n, w) for n, w, _ in sites] == [("finding", 24)]
        original = [tuple(site) for entries in identity_contract.NAMESPACE_SITES.values()
                    for site in entries]
        current = original + [(n, w) for n, w, _ in sites]
        assert len(original) == 41 and len(current) == 42
        assert len({n for n, _ in current}) == 36
        assert {w for _, w in current} == {24, 28, 32}
        emit(record_testsuite_property, "identity_namespace_extension", {
            "consumer": path, "blob": rows[path]["blob"],
            "sites": sites, "historical_sites": len(original),
            "current_sites": len(current), "distinct_namespaces": 36,
            "direct_importers": len(selected), "role": "historical_finding_identity_check",
            "identity_algorithm_changed": False,
        })
    elif domain == "witness":
        prefix = module.PREFIX.replace(".","/")+"/"
        for leaf,symbol in (("context","SemanticContext"),("observations","SemanticObservation"),
                ("evidence","EvidenceRecord"),("traversal","TraversalResult"),
                ("results","GraphAnalysisResult"),("serialization","AnalysisArtifactSerializer")):
            assert symbol in {d["name"] for d in rows[prefix+leaf+".py"]["symbol_definitions"]}
        assert {"SemanticObservation","TraversalResult"} <= set(direct[prefix+"helpers.py"])
        assert {"SemanticContext","GraphAnalysisResult"} <= set(direct[prefix+"engine.py"])
    keys = ("symbol_lines","dotted_lines","target_imports","witness_fields","binding_lines")
    candidates = [{key:r[key] for key in ("path","blob","status",*keys,
                "raw_ascii_signals","dynamic_calls","patch_lines","symbol_definitions") if key in r}
        for r in rows.values() if any(r.get(key) or r.get("raw_ascii_signals",{}).get(key) for key in keys)]
    emit(record_testsuite_property,"census_"+domain,{"commit":report["commit"],"tree":report["tree"],
        "statuses":report["statuses"],"ast_statuses":report["ast_statuses"],
        "direct":direct,"candidates":candidates,"opaque":[p for p,r in rows.items() if r["status"]!="scanned"],
        "scope":"current static acquisition; not reconstruction of old candidate ledger or resolved call graph"})


@contextmanager
def observe_drives():
    """Observe actual provider admission and synchronous projection per drive.

    Separate actual native and parity-reference executions by receiver.
    Retain the returned State, not a reconstructed substitute.
    """
    calls,active = [],[]
    original_drive,original_admit = k.drive,w._binding_admit
    def admit(receiver,node,rows):
        assert active and w._binding_policy(receiver)
        row = active[-1]
        if row["receiver"] is None:
            row["receiver"] = receiver
        assert row["receiver"] is receiver
        result = original_admit(receiver,node,rows)
        assert result is rows and type(result) is k.SealedRows
        tokens = tuple((k.token_at(rows,i),n) for i,(edge,n) in enumerate(rows))
        assert all(type(t) is int and receiver.graph.edges[t] is edge
                   for (t,_),(edge,_) in zip(tokens,rows))
        row["events"].append(("candidates",node,tokens))
        return result
    def drive(root,depth_limit,step_limit,visited_limit,provider,effect):
        row = {"root":root,"bounds":(depth_limit,step_limit,visited_limit),
               "receiver":None,"events":[],"state":None}
        calls.append(row)
        active.append(row)
        def project(pending,edge):
            receiver = row["receiver"]
            assert receiver is not None and w._binding_policy(receiver)
            assert type(pending.token) is int and receiver.graph.edges[pending.token] is edge
            value = effect(pending,edge)
            row["events"].append(("effect",pending.token,value.evidence_id))
            return value
        try:
            state = original_drive(root,depth_limit,step_limit,visited_limit,provider,project)
            row["state"] = state
            assert tuple((e.incidence.token,e.value.evidence_id) for e in state.steps) == tuple(
                (event[1],event[2]) for event in row["events"] if event[0]=="effect")
            return state
        finally:
            assert active.pop() is row
    with patch.object(w,"_binding_admit",admit),patch.object(k,"drive",drive):
        yield calls
    assert not active


def describe(row):
    state = row["state"]
    return {"receiver":None if row["receiver"] is None else type(row["receiver"]).__name__,
        "root":row["root"],"bounds":row["bounds"],"events":row["events"],
        "examined":None if state is None else state.examined,
        "stop":None if state is None else state.stop_reason,
        "hits":None if state is None else [(h.node,h.depth) for h in state.hits]}


@pytest.mark.parametrize("backend",BACKENDS)
@pytest.mark.parametrize("kind",("STRUCTURAL","DEPENDENCY","PATH","IMPACT"))
def test_trusted_actual_service_consumers(backend,kind,record_testsuite_property):
    case = spec.Case("P6","service",("a","b","c","d"),
                    (("a","b","IMPORTS",0),("b","a","IMPORTS",0)),"a")
    def service():
        return obs.service_module.SemanticGraphAnalysisService(spec.build_graph(case),
            traversal_backend=backend)
    qtype = getattr(obs.queries.QueryType,kind)
    query = obs.queries.GraphQuery("f2k6c3-"+kind,qtype,("a",),
                    {"target_entity":"b"} if kind=="PATH" else {})
    expected = service().analyze(query)
    actual_service = service()
    engine = actual_service.engine.traversal_engine
    assert actual_service.engine._analyzers[qtype].traversal is engine
    assert w._binding_policy(engine)
    with observe_drives() as calls:
        report = actual_service.analyze(query)
    selected = [r for r in calls if r["receiver"] is engine]
    parity = [r for r in calls if r["receiver"] is not engine]
    expected_walks = 2 if kind=="IMPACT" else 1
    assert len(selected) == expected_walks
    assert len(parity) == expected_walks*int(backend!="reference")
    assert all(r["root"]=="a" and r["state"] is not None for r in calls)
    if backend != "reference":
        assert all(type(r["receiver"]) is w.GraphTraversalEngine for r in parity)
        for native,reference in zip(selected,parity):
            assert native["events"] == reference["events"]
            assert native["bounds"] == reference["bounds"]
            assert native["state"].examined == reference["state"].examined
    assert report.to_dict() == expected.to_dict()
    assert report.analysis_type.value == kind.lower() and report.evidence
    assert actual_service.memory.get(report.analysis_id) == report
    if kind=="PATH":
        assert report.discovered_entities == ("b",) and report.metadata["path_length"] == 1
    emit(record_testsuite_property,"service_"+backend+"_"+kind,{
        "selected":[describe(r) for r in selected],"parity":[describe(r) for r in parity],
        "report_sha256":hashlib.sha256(spec.wire(report.to_dict()).encode()).hexdigest(),
        "unobserved_serialized_equal":True,"published":True})


@pytest.mark.parametrize("kind",("DEPENDENCY","PATH"))
def test_trusted_replay_successor(kind,record_testsuite_property):
    replay = importlib.import_module("audit_engine.semantic_audit.evolution.replay")
    case = spec.Case("P6","replay",("a","b","c"),
        (("a","b","IMPORTS",0),("b","c","IMPORTS",0)),"a")
    query = obs.queries.GraphQuery("f2k6c3-replay-"+kind,getattr(obs.queries.QueryType,kind),("a",),
        {"target_entity":"b","relation_types":["IMPORTS"]} if kind=="PATH" else
        {"relation_types":["IMPORTS"],"max_depth":2})
    predecessor = obs.service_module.SemanticGraphAnalysisService(spec.build_graph(case)).analyze(query)
    after = spec.build_graph(replace(case,edges=case.edges+(("a","c","IMPORTS",1),)))
    expected = replay.replay_analysis(predecessor,graph=after,semantic_context=predecessor.semantic_context)
    with observe_drives() as calls:
        actual = replay.replay_analysis(predecessor,graph=after,semantic_context=predecessor.semantic_context)
    assert actual.status is replay.ReplayStatus.REPLAYED and actual.analysis is not None
    assert actual.to_dict() == expected.to_dict() and actual.analysis.to_dict() == expected.analysis.to_dict()
    assert len(calls) == 1 and type(calls[0]["receiver"]) is w.GraphTraversalEngine
    assert calls[0]["state"] is not None and calls[0]["state"].examined == 3
    emit(record_testsuite_property,"replay_"+kind,{"successor":actual.to_dict(),
        "analysis":actual.analysis.to_dict(),"actual_drive":describe(calls[0]),
        "unobserved_serialized_equal":True})


@pytest.mark.parametrize("missing",("source","target"))
def test_replay_refusal_precedes_drive(missing,record_testsuite_property):
    replay = importlib.import_module("audit_engine.semantic_audit.evolution.replay")
    case = spec.Case("P6","replay-refusal",("a","b","c"),(("a","b","IMPORTS",0),),"a")
    query = obs.queries.GraphQuery("f2k6c3-refusal",obs.queries.QueryType.PATH,("a",),{"target_entity":"b"})
    predecessor = obs.service_module.SemanticGraphAnalysisService(spec.build_graph(case)).analyze(query)
    after = spec.build_graph(replace(case,vertices=("b","c") if missing=="source" else ("a","c"),edges=()))
    with observe_drives() as calls:
        result = replay.replay_analysis(predecessor,graph=after,semantic_context=predecessor.semantic_context)
    assert not calls and result.analysis is None
    assert result.status is (replay.ReplayStatus.SOURCE_NO_LONGER_PRESENT if missing=="source" else replay.ReplayStatus.TARGET_NO_LONGER_PRESENT)
    assert result.reason == ("source_entities_absent:a" if missing=="source" else "path_target_absent:b")
    emit(record_testsuite_property,"replay_missing_"+missing,{"result":result.to_dict(),"drives":0})


@pytest.mark.parametrize("fault",(False,True),ids=("positive","missing"))
def test_current_context_legacy_consumer(fault,record_testsuite_property):
    # The original context experiment forwards materialized records and
    # checks occurrence order, parity refusal and independent telemetry.
    # It does not replace a guarded producer or install a candidate.
    obs.test_p6_networkx_context_seam(fault,record_testsuite_property)


@pytest.mark.parametrize("backend",NATIVE)
@pytest.mark.parametrize("fault",("duplicate","missing"))
def test_trusted_native_occurrence_fault(backend,fault,record_testsuite_property):
    case = spec.motif("M3",selector=() if fault=="duplicate" else None)
    engine = first.engine_for(backend,case,parity=True)
    actual = engine.adapter.iter_adjacent_edge_occurrences
    before = first.snapshot(engine)
    reached = []
    def changed(node,direction):
        assert w._binding_policy(engine)
        records = list(actual(node,direction))
        if node=="a":
            reached.append(tuple(r.occurrence_id for r in records))
            records = records+records[:1] if fault=="duplicate" else records[:-1]
        return iter(records) if backend=="networkx" else tuple(records)
    with patch.object(engine.adapter,"iter_adjacent_edge_occurrences",changed),observe_drives() as calls:
        with pytest.raises(obs.projection_error(backend) if fault=="duplicate" else obs.parity_error(backend)):
            obs.call(engine,case)
    counts = first.delta(before,first.snapshot(engine))
    assert reached == [(0,1,2)]
    assert counts["queries_attempted"] == counts["queries_failed"] == 1
    assert counts["queries_succeeded"] == counts["parity_verified_queries"] == 0
    if fault=="duplicate":
        assert len(calls)==1 and calls[0]["state"] is None and not calls[0]["events"]
        assert counts["parity_failures"] == 0
    else:
        assert len(calls)==2 and all(r["state"] is not None for r in calls)
        assert calls[0]["receiver"] is engine and type(calls[1]["receiver"]) is w.GraphTraversalEngine
        assert calls[0]["events"] != calls[1]["events"] and counts["parity_failures"]==1
    assert w._binding_policy(engine)
    recovered = obs.call(engine,case)
    spec.check_math(case,recovered)
    emit(record_testsuite_property,"native_fault_"+backend+"_"+fault,{"reached":reached,
        "drives":[describe(r) for r in calls],"delta":counts,"outer_returned":False,"recovered":True})
