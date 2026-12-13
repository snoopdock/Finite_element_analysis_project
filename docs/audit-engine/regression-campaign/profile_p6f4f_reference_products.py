"""P6f.4f: reference-only result identity attribution; no reuse or authority change."""
from __future__ import annotations

import argparse
import ast
from collections import Counter
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter, process_time

import profile_p6f4d_workload as prior
import profile_p6f3c_workload as monitor

SCRIPT = "docs/audit-engine/regression-campaign/profile_p6f4f_reference_products.py"
HARNESS = {**prior.HARNESS, prior.SCRIPT: "afec3ac170b07d6be7c58a42466f206ee3e81060"}
EXTRA_PINS = {
    "audit_engine/semantic_audit/graph/analysis/traversal.py": "7a78668b4c8e18375448d03381c433e32f91f7fd",
    "audit_engine/semantic_audit/graph/analysis/impact.py": "9a82c241e4dbfa12cd0b06159079e65dbe15cda6",
    "audit_engine/semantic_audit/graph/service.py": "835eb3eaebe64135cc2bd3d9938598241e4e8b33",
    "audit_engine/semantic_audit/graph/analysis/evidence.py": "0f3ad4ed9a9ea29af99c6e71bfa1a36f5bba0ee2",
}
require, git, write, sha = prior.require, prior.git, prior.write, prior.sha
DIGEST = "graph:ff18210362299c45c83aed927b48618e"
SITES = {"traversal:269", "impact:307", "impact:670", "impact:680"}


def verify_source(root):
    prior.verify_source(root)
    for path, oid in EXTRA_PINS.items():
        prior.pin(root, path, oid)


def exact_bytes(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def result_sha(result):
    return hashlib.sha256(exact_bytes(result.to_dict())).hexdigest()


def workload_queries(root, graph):
    # Read only the exact pinned test's query construction block. No test
    # assertions, native adapter construction or workload dispatch is invoked.
    file = root / prior.WORKLOAD
    spec = importlib.util.spec_from_file_location("p6f4f_pinned_workload", file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    tree = ast.parse(file.read_text(encoding="utf-8"), filename=str(file))
    function = next(n for n in tree.body if isinstance(n, ast.FunctionDef)
                    and n.name == "test_m74_full_repository_source_derived_task_campaign")
    block = next(n for n in function.body if isinstance(n, ast.Try)).body
    def assigns(node, name):
        return isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name
                                                    for t in node.targets)
    first = next(i for i, n in enumerate(block) if assigns(n, "structural_edges"))
    last = next(i for i, n in enumerate(block) if assigns(n, "queries"))
    require(first < last and block[first].lineno == 154 and block[last].lineno == 171,
            "query_construction_boundary")
    env = {**vars(module), "graph": graph}
    exec(compile(ast.Module(body=block[first:last+1], type_ignores=[]), str(file), "exec"), env)
    queries = env["queries"]
    require([q.query_type.value for q in queries] ==
            ["structural", "dependency", "path", "impact"], "query_types")
    return queries


def child(root, out):
    sys.path.insert(0, str(root))
    from audit_engine.semantic_audit.ae32b.evidence_tools import RepositoryEvidenceTools
    from audit_engine.semantic_audit.graph.analysis import traversal, impact, identity, engine
    from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService
    from audit_engine.semantic_audit.graph.backend import adapter_traversal, networkx_traversal
    from graph_engine.model import snapshot_integrity

    for module in (engine, identity, adapter_traversal, networkx_traversal, snapshot_integrity):
        prior.checked_import(module, root)
    for module in (traversal, impact):
        rel = Path(module.__file__).resolve().relative_to(root).as_posix()
        prior.pin(root, rel, EXTRA_PINS[rel])
    prior.prior.no_global_observer()
    original = identity.graph_fingerprint
    require(traversal.graph_fingerprint is impact.graph_fingerprint is original,
            "original_result_aliases")
    path = out / "reference_products.json"
    report = {"schema": "oi10-p6f4f-reference-products/v1", "status": "running",
              "source_commit": prior.SOURCE, "source_tree": prior.TREE,
              "global_profile": False, "method_wrappers": False,
              "scoped_aliases": ["traversal.graph_fingerprint", "impact.graph_fingerprint"],
              "queries": [], "adjacency_probes": [], "memory_before": prior.prior.memory_context()}
    write(path, report)
    tools = baseline = scoped = None
    try:
        tools = RepositoryEvidenceTools(root, graph_backend="reference")
        caller = tools.graph
        require(original(caller) == DIGEST, "qualified_graph_digest")
        report.update(graph_fingerprint=DIGEST, graph_nodes=len(caller.nodes),
                      edge_occurrences=len(caller.edges), repository_files=len(tools.file_nodes))
        queries = workload_queries(root, caller)
        baseline = SemanticGraphAnalysisService(caller, traversal_backend="reference", verify_backend_parity=True)
        expected = []
        for query in queries:
            result, timing = prior.prior.timed(lambda: baseline.analyze(query))
            value = exact_bytes(result.to_dict())
            expected.append(value)
            report["queries"].append({"query_id": query.query_id, "query_type": query.query_type.value,
                                      "baseline": timing, "baseline_sha256": hashlib.sha256(value).hexdigest(),
                                      "result_status": result.status.value,
                                      "result_fingerprint": result.graph_fingerprint,
                                      "discovered": len(result.discovered_entities),
                                      "impact_candidates": result.metadata.get("impact_candidate_count"),
                                      "cycle_analysis_status": result.metadata.get("cycle_analysis_status"),
                                      "cycle_scan_edge_count": result.metadata.get("cycle_scan_edge_count"),
                                      "calls": []})
            require(result.graph_fingerprint == DIGEST, "baseline_digest")
            write(path, report)
        baseline.engine.close()
        baseline = None
        scoped = SemanticGraphAnalysisService(caller, traversal_backend="reference", verify_backend_parity=True)
        owned = scoped.engine.graph
        require(owned is not caller and original(owned) == DIGEST, "owned_snapshot")
        require(engine._p6f4b_bindings_current() and networkx_traversal._p6e_original_bindings()
                and adapter_traversal._p6f4c_bindings_current(), "binding_before")
        require(traversal._binding_policy(scoped.engine.traversal_engine), "reference_class_binding")
        active = None
        def wrap(label):
            def observed(graph):
                site = label + ":" + str(sys._getframe(1).f_lineno)
                require(active is not None and site in SITES and graph is owned, "unexpected_call:" + site)
                start, cpu = perf_counter(), process_time()
                try:
                    value = original(graph)
                except BaseException as exc:
                    active["calls"].append({"site": site, "status": "raised",
                                            "error": type(exc).__name__,
                                            "wall_seconds": perf_counter() - start,
                                            "cpu_seconds": process_time() - cpu})
                    raise
                wall, elapsed_cpu = perf_counter() - start, process_time() - cpu
                active["calls"].append({"site": site, "status": "returned", "digest": value,
                                        "wall_seconds": wall, "cpu_seconds": elapsed_cpu})
                return value
            return observed

        traversal.graph_fingerprint = wrap("traversal")
        impact.graph_fingerprint = wrap("impact")
        try:
            require(engine._p6f4b_bindings_current() and networkx_traversal._p6e_original_bindings()
                    and adapter_traversal._p6f4c_bindings_current()
                    and traversal._binding_policy(scoped.engine.traversal_engine), "binding_during")
            for index, query in enumerate(queries):
                active = report["queries"][index]
                result, timing = prior.prior.timed(lambda: scoped.analyze(query))
                value = exact_bytes(result.to_dict())
                require(value == expected[index], "scoped_result_disagreement:" + query.query_id)
                active.update(scoped=timing, scoped_sha256=hashlib.sha256(value).hexdigest(),
                              exact_result_equal=True, call_counts=dict(Counter(c["site"] for c in active["calls"])),
                              result_identity_cpu_seconds=sum(c["cpu_seconds"] for c in active["calls"]))
                require(active["calls"] and all(c["status"] == "returned" and c["digest"] == DIGEST
                                               for c in active["calls"]), "result_identity_calls")
                active = None
                write(path, report)
        finally:
            traversal.graph_fingerprint = original
            impact.graph_fingerprint = original
        require(traversal.graph_fingerprint is impact.graph_fingerprint is identity.graph_fingerprint
                is original, "restoration")
        require(engine._p6f4b_bindings_current() and networkx_traversal._p6e_original_bindings()
                and adapter_traversal._p6f4c_bindings_current(), "binding_after")
        report["bindings_preserved"] = True
        # Direct measurement, not a patched production method. Check that the
        # three independent builds preserve occurrence references and order.
        ref = scoped.engine.traversal_engine
        require(type(ref) is traversal.GraphTraversalEngine and traversal._binding_policy(ref), "reference_receiver")
        previous = None
        for index in range(3):
            (outgoing, incoming), timing = prior.prior.timed(ref._build_adjacency)
            signature = tuple(tuple((k, tuple(id(edge) for edge in rows))
                                    for k, rows in sorted(mapping.items()))
                              for mapping in (outgoing, incoming))
            counts = [sum(len(rows) for rows in mapping.values()) for mapping in (outgoing, incoming)]
            require(counts == [len(owned.edges), len(owned.edges)], "adjacency_occurrences")
            if previous is not None:
                require(signature == previous, "adjacency_order")
            previous = signature
            report["adjacency_probes"].append({"index": index, "counts": counts, **timing,
                                              "same_ordered_references": True})
            del outgoing, incoming
            write(path, report)
        require(original(caller) == original(owned) == DIGEST
                and engine._p6f4b_matches(caller, scoped.engine._p6f4b_witness, DIGEST)
                and engine._p6f4b_matches(owned, scoped.engine._p6f4b_witness, DIGEST),
                "source_payload_restoration")
        prior.prior.no_global_observer()
        report.update(status="completed", memory_after=prior.prior.memory_context())
    except BaseException as exc:
        report.update(status="error", error=type(exc).__name__ + ": " + str(exc))
        raise
    finally:
        traversal.graph_fingerprint = original
        impact.graph_fingerprint = original
        for service in (baseline, scoped):
            if service is not None:
                service.engine.close()
        if tools is not None:
            tools.close()
        write(path, report)
    return 0


def verify(report):
    require(report["status"] == "completed" and report["source_commit"] == prior.SOURCE
            and report["source_tree"] == prior.TREE and report["graph_fingerprint"] == DIGEST
            and report["bindings_preserved"], "report_identity")
    require([q["query_type"] for q in report["queries"]] ==
            ["structural", "dependency", "path", "impact"], "query_coverage")
    for q in report["queries"]:
        require(q["exact_result_equal"] and q["baseline_sha256"] == q["scoped_sha256"]
                and q["result_fingerprint"] == DIGEST, "result_equivalence")
        require(q["call_counts"] == dict(Counter(c["site"] for c in q["calls"]))
                and all(c["site"] in SITES and c["status"] == "returned" and c["digest"] == DIGEST
                        and c["cpu_seconds"] >= 0 and c["wall_seconds"] >= 0 for c in q["calls"]),
                "call_evidence")
        require(q["call_counts"].get("traversal:269", 0) > 0, "walk_identity")
        if q["query_type"] == "impact":
            require(all(q["call_counts"].get(site) == 1 for site in ("impact:307","impact:670","impact:680")),
                    "single_source_identity_counts")
        else:
            require(q["call_counts"] == {"traversal:269": 1}, "nonimpact_counts")
    require([x["index"] for x in report["adjacency_probes"]] == [0,1,2]
            and all(x["counts"] == [report["edge_occurrences"]]*2 and x["same_ordered_references"]
                    for x in report["adjacency_probes"]), "adjacency_coverage")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("source","diagnostic","output"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--child", action="store_true")
    a = p.parse_args()
    root, diagnostic, out = a.source.resolve(), a.diagnostic.resolve(), a.output.resolve()
    require(not out.is_relative_to(root) and not out.is_relative_to(diagnostic), "output_inside_checkout")
    out.mkdir(parents=True, exist_ok=True)
    verify_source(root)
    prior.clean(diagnostic)
    for path, oid in HARNESS.items():
        prior.pin(diagnostic, path, oid)
    prior.pin(diagnostic, SCRIPT, git(diagnostic, "rev-parse", "HEAD:" + SCRIPT))
    if a.child:
        return child(root, out)
    report = {"schema": "oi10-p6f4f-envelope/v1", "status": "error",
              "source_commit": prior.SOURCE, "source_tree": prior.TREE,
              "diagnostic_commit": git(diagnostic,"rev-parse","HEAD"),
              "diagnostic_tree": git(diagnostic,"rev-parse","HEAD^{tree}"),
              "diagnostic_blob": git(diagnostic,"hash-object",SCRIPT), "script_sha256": sha(Path(__file__)),
              "harness_pins": HARNESS, "source_extra_pins": EXTRA_PINS,
              "github_run_id": os.getenv("GITHUB_RUN_ID"), "github_run_attempt": os.getenv("GITHUB_RUN_ATTEMPT"),
              "github_workflow_sha": os.getenv("GITHUB_WORKFLOW_SHA"), "python": sys.version,
              "budget_seconds": 600, "production_changes": False,
              "runner_context": {"cpuinfo": monitor.read("/proc/cpuinfo"), "affinity": sorted(os.sched_getaffinity(0)),
                                 "meminfo": monitor.read("/proc/meminfo"), "kernel": os.uname().release}}
    try:
        with (out / "dependencies.txt").open("wb") as stream:
            subprocess.run([sys.executable,"-m","pip","freeze","--all"], stdout=stream, check=True, timeout=60)
        monitor.self_test(out)
        argv = [sys.executable,"-B","-u",str(Path(__file__).resolve()),"--source",str(root),
                "--diagnostic",str(diagnostic),"--output",str(out),"--child"]
        execution = monitor.monitored(argv,root,out/"execution.log",out/"resource_samples.jsonl",budget=600)
        report.update(status=execution["status"],execution=execution)
        samples = [json.loads(l) for l in (out/"resource_samples.jsonl").read_text().splitlines()]
        require(samples and len(samples)==execution["resource_samples"],"samples")
        require(all(a["elapsed_seconds"]<=b["elapsed_seconds"] for a,b in zip(samples,samples[1:])), "sample_order")
        ids = {(s["process"]["pid"],s["process"]["start_ticks"]) for s in samples if s.get("process")}
        require(len(ids)==1,"process_identity")
        if execution["status"]=="passed":
            verify(prior.load(out/"reference_products.json"))
            report["finite_reference_comparison_verified"]=True
        verify_source(root)
        prior.clean(diagnostic)
    except Exception as exc:
        report.update(status="error",error=type(exc).__name__+": "+str(exc))
    finally:
        report["files"]={p.name:{"sha256":sha(p),"size_bytes":p.stat().st_size}
                         for p in sorted(out.iterdir()) if p.is_file()
                         and p.name not in ("batch_report.json","batch_report.sha256")}
        write(out/"batch_report.json",report)
        (out/"batch_report.sha256").write_text(sha(out/"batch_report.json")+"  batch_report.json\n")
        print(json.dumps({k:v for k,v in report.items() if k!="runner_context"},sort_keys=True))
    return 0 if report["status"]=="passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
