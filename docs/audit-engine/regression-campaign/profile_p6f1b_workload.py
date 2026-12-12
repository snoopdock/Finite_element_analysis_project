"""P6f.1b: detached paired verification and scoped impact diagnostics.

Production files and the M7.4 test are unchanged. Only the impact diagnostic
process temporarily wraps selected methods; it invokes the original once and
propagates its result/exception. No fingerprint/witness bindings are changed.
No global profiling/tracing or periodic faulthandler watchdog is used.
"""
from __future__ import annotations

import argparse
from collections import Counter
import copy
from functools import wraps
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import statistics
import subprocess
import sys
from time import perf_counter, process_time
import xml.etree.ElementTree as ET

SOURCE = "d5e1407a16d95b1dc078e56eafa34f7e8283e65b"
TREE = "09e1532412248dc316ae1b52df6fc495979433fa"
WORKLOAD = "tests/semantic_graph/test_m74_full_repository_task_campaign.py"
WORKLOAD_BLOB = "d5a616f9db751bd7b6221aeed8fdefee670cbafb"
SCRIPT = "docs/audit-engine/regression-campaign/profile_p6f1b_workload.py"
IMPACT = "m74-full-repository-change-impact"
BACKENDS = ("networkx", "scipy", "igraph")
MODES = ("paired", "impact", "control")
PAIRS = 6


def require(condition, reason):
    if not condition:
        raise RuntimeError(reason)


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args]).decode().strip()


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, data):
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def source_check(root):
    require(git(root, "rev-parse", "HEAD") == SOURCE, "source_commit")
    require(git(root, "rev-parse", "HEAD^{tree}") == TREE, "source_tree")
    require(git(root, "rev-parse", "HEAD:" + WORKLOAD) == WORKLOAD_BLOB, "workload_blob")
    require(not git(root, "status", "--porcelain", "--untracked-files=no"), "source_dirty")
    require(not os.getenv("PYTEST_ADDOPTS") and not os.getenv("AE32C_M74_BACKEND"),
            "unexpected_selection_override")


def no_global_observer():
    require(sys.getprofile() is None and sys.gettrace() is None, "global_observer_present")


def timed(function):
    no_global_observer()
    cpu = process_time()
    start = perf_counter()
    value = function()
    return value, {"wall_seconds": perf_counter() - start,
                   "cpu_seconds": process_time() - cpu}


def nodeid(backend):
    return WORKLOAD + "::test_m74_full_repository_source_derived_task_campaign[" + backend + "]"


def base_report(mode, backend):
    return {"schema": "oi10-r4c3-p6f1b-observation/v1", "mode": mode,
            "backend": backend, "source_commit": SOURCE, "source_tree": TREE,
            "workload_blob": WORKLOAD_BLOB, "script_sha256": sha(Path(__file__).resolve()),
            "github_run_id": os.getenv("GITHUB_RUN_ID"),
            "github_run_attempt": os.getenv("GITHUB_RUN_ATTEMPT"),
            "github_workflow_sha": os.getenv("GITHUB_WORKFLOW_SHA"),
            "execution_budget_seconds": 600, "qualification": "diagnostic_only_not_promotion",
            "status": "running"}


def ownership_probes():
    """Finite positive evidence of existing mutation pathways, not a census."""
    from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
    from audit_engine.semantic_audit.graph.analysis.identity import graph_fingerprint
    from audit_engine.semantic_audit.graph.backend import networkx_traversal as nx

    def fixture():
        attrs = {"nested": [1, {"value": "original"}]}
        node = SemanticNode("a", "module", attrs, {"tag": ["old"]})
        edge = SemanticEdge("a", "b", "IMPORTS", {"weight": 1}, {"origin": ["old"]})
        nodes = [node, SemanticNode("b", "module")]
        edges = [edge]
        return SemanticGraph(nodes, edges), nodes, edges, node, edge, attrs

    actions = {
        "constructor_list_alias": lambda g, ns, es, n, e, a: ns.append(SemanticNode("c", "module")),
        "constructor_edge_list_alias": lambda g, ns, es, n, e, a: es.append(copy.deepcopy(e)),
        "direct_nodes_replacement": lambda g, ns, es, n, e, a: setattr(g, "nodes", ns + [SemanticNode("c", "module")]),
        "record_identity_write": lambda g, ns, es, n, e, a: setattr(n, "entity_type", "changed"),
        "get_node_return_alias": lambda g, ns, es, n, e, a: g.get_node("a").attributes["nested"][1].update(value="changed"),
        "constructor_attribute_alias": lambda g, ns, es, n, e, a: a["nested"].append(False),
        "to_dict_attribute_alias": lambda g, ns, es, n, e, a: g.to_dict()["nodes"][0]["attributes"]["nested"].append(False),
        "to_dict_metadata_alias": lambda g, ns, es, n, e, a: g.to_dict()["edges"][0]["metadata"]["origin"].append("new"),
        "direct_edge_payload_write": lambda g, ns, es, n, e, a: e.attributes.update(weight=True),
        "node_metadata_nested_write": lambda g, ns, es, n, e, a: n.metadata["tag"].append("new"),
        "record_field_replacement": lambda g, ns, es, n, e, a: setattr(e, "relation_type", "CALLS"),
        "admitted_node_alias": lambda g, ns, es, n, e, a: g.add_node(SemanticNode("c", "module")),
        "admitted_edge_occurrence": lambda g, ns, es, n, e, a: g.add_edge(copy.deepcopy(e)),
    }
    rows = []
    for label, action in actions.items():
        args = fixture()
        graph = args[0]
        digest = graph_fingerprint(graph)
        witness = nx._p6e_capture(graph, digest)
        require(witness is not None, "finite_fixture_witness")
        action(*args)
        match = nx._p6e_matches(graph, witness, digest)
        changed = graph_fingerprint(graph) != digest
        require(changed and not match, "finite_mutation_not_detected:" + label)
        rows.append({"path": label, "digest_changed": changed, "witness_match": match})
    graph, *_ = fixture()
    clone = nx._clone_validated_graph(graph)
    digest = graph_fingerprint(graph)
    require(graph_fingerprint(clone) == digest, "clone_digest")
    clone.nodes[0].attributes["nested"][1]["value"] = "clone_only"
    require(graph_fingerprint(graph) == digest and graph_fingerprint(clone) != digest,
            "clone_alias_leak")
    rows.append({"path": "validated_clone_nested_isolation", "isolated": True})
    graph, *_ = fixture()
    digest = graph_fingerprint(graph)
    witness = nx._p6e_capture(graph, digest)
    graph.edges.reverse()
    graph.nodes.reverse()
    require(not nx._p6e_matches(graph, witness, digest) and graph_fingerprint(graph) == digest,
            "order_equivalence")
    rows.append({"path": "record_reorder", "digest_changed": False, "witness_match": False})
    return rows


def paired(root, out):
    """Same actual payload, alternating order, no runtime method wrappers."""
    from audit_engine.semantic_audit.ae32b.evidence_tools import RepositoryEvidenceTools
    from audit_engine.semantic_audit.graph.analysis.identity import graph_fingerprint
    from audit_engine.semantic_audit.graph.backend import networkx_traversal as nx
    no_global_observer()
    report = base_report("paired", "none")
    report.update(pairs_per_role=PAIRS, observations=[], warmup=[], ownership_probes=[],
                  timing_semantics="wall_and_process_cpu_unprofiled_not_controlled_benchmark")
    path = out / "observation.json"
    write(path, report)
    tools = None
    try:
        report["ownership_probes"] = ownership_probes()
        write(path, report)
        tools = RepositoryEvidenceTools(root, graph_backend="reference")
        caller = tools.graph
        owned = nx._clone_validated_graph(caller)
        digest = graph_fingerprint(caller)
        require(graph_fingerprint(owned) == digest, "owned_digest_mismatch")
        witness, capture = timed(lambda: nx._p6e_capture(caller, digest))
        report.update(graph_nodes=len(caller.nodes), edge_occurrences=len(caller.edges),
                      repository_files=len(tools.file_nodes), graph_fingerprint=digest,
                      capture=capture, witness_available=witness is not None)
        write(path, report)
        require(witness is not None, "actual_witness_unavailable")
        for role, graph in (("caller", caller), ("owned", owned)):
            operations = {
                "fingerprint": lambda: graph_fingerprint(graph) == digest,
                "witness": lambda: nx._p6e_matches(graph, witness, digest),
            }
            for operation in ("fingerprint", "witness"):
                accepted, measurement = timed(operations[operation])
                require(accepted is True, "warmup_not_equivalent:" + role + ":" + operation)
                report["warmup"].append({"role": role, "operation": operation, **measurement})
            for index in range(PAIRS):
                order = ("fingerprint", "witness") if index % 2 == 0 else ("witness", "fingerprint")
                row = {"role": role, "pair": index, "order": list(order), "measurements": {}}
                for operation in order:
                    accepted, measurement = timed(operations[operation])
                    require(accepted is True, "paired_not_equivalent:" + role + ":" + operation)
                    row["measurements"][operation] = {"accepted": accepted, **measurement}
                report["observations"].append(row)
                write(path, report)
        report["summaries"] = {}
        for role in ("caller", "owned"):
            for op in ("fingerprint", "witness"):
                rows = [r["measurements"][op] for r in report["observations"] if r["role"] == role]
                report["summaries"][role + ":" + op] = {
                    "n": len(rows),
                    "median_wall_seconds": statistics.median(r["wall_seconds"] for r in rows),
                    "median_cpu_seconds": statistics.median(r["cpu_seconds"] for r in rows),
                    "min_wall_seconds": min(r["wall_seconds"] for r in rows),
                    "max_wall_seconds": max(r["wall_seconds"] for r in rows)}
        require(graph_fingerprint(caller) == graph_fingerprint(owned) == digest, "payload_changed")
        require(len(report["observations"]) == PAIRS * 2, "pair_count")
        report["status"] = "completed"
        return 0
    except BaseException as exc:
        report.update(status="error", error=type(exc).__name__ + ": " + str(exc))
        raise
    finally:
        if tools is not None:
            tools.close()
        write(path, report)


class ImpactObserver:
    """Scoped method wrappers, not a global event hook or a production patch."""
    def __init__(self, report, path):
        self.report = report
        self.path = path
        self.stack = []
        self.query = None
        self.rows = {}
        self.installed = []
        self.last = self.started = perf_counter()
        self.report.update(methods=[], in_flight=[], query_progress=[], direct_impact_walks=[],
                           checkpoint_sequence=0, timing_semantics="inclusive_with_wrapper_overhead_not_additive")

    def checkpoint(self):
        now = perf_counter()
        self.report.update(methods=sorted(self.rows.values(), key=lambda r: (r["backend"], r["method"], r["parent"], r["boundary"])),
                           in_flight=[{"backend": row["backend"], "method": row["method"],
                                       "parent": row["parent"], "boundary": row["boundary"],
                                       "elapsed_seconds": now - start} for row, start in self.stack],
                           elapsed_seconds=now - self.started,
                           checkpoint_sequence=self.report["checkpoint_sequence"] + 1)
        write(self.path, self.report)
        self.last = now

    def install(self, cls, method, *, query_entry=False):
        original = cls.__dict__.get(method)
        require(callable(original), "missing_original:" + cls.__name__ + "." + method)
        label = cls.__module__ + "." + cls.__name__ + "." + method
        observer = self

        @wraps(original)
        def wrapper(instance, *args, **kwargs):
            if query_entry:
                require(observer.query is None, "unexpected_nested_query")
                query = args[0] if args else kwargs.get("query")
                query_id = query.query_id
                backend = instance.traversal_backend
                record = {"query_id": query_id, "backend": backend,
                          "started_seconds": perf_counter() - observer.started,
                          "status": "in_flight"}
                observer.report["query_progress"].append(record)
                observer.query = record
                observer.checkpoint()
                try:
                    value = original(instance, *args, **kwargs)
                except BaseException as exc:
                    record.update(status="raised", exception_type=type(exc).__name__)
                    raise
                else:
                    record["status"] = "returned"
                    return value
                finally:
                    record["ended_seconds"] = perf_counter() - observer.started
                    observer.query = None
                    observer.checkpoint()
            # Narrow scope: only the unchanged M7.4 change-impact query.
            if observer.query is None or observer.query["query_id"] != IMPACT:
                return original(instance, *args, **kwargs)
            backend = observer.query["backend"]
            parent = observer.stack[-1][0]["method"] if observer.stack else "<query>"
            boundary = "-"
            if method in ("_assert_source_unchanged", "_assert_snapshot_unchanged"):
                value = args[0] if args else kwargs.get("boundary", kwargs.get("error_code", "-"))
                boundary = value if type(value) is str else "-"
            key = (backend, label, parent, boundary)
            row = observer.rows.setdefault(key, {"backend": backend, "method": label,
                "parent": parent, "boundary": boundary, "calls": 0, "returns": 0, "raises": 0,
                "inclusive_seconds": 0.0})
            row["calls"] += 1
            start = perf_counter()
            observer.stack.append((row, start))
            direct = None
            if method == "walk" and parent.endswith("ImpactAnalyzer._analyze_single"):
                source = args[0] if args else kwargs.get("start_node")
                direction = kwargs.get("direction")
                direct = {"backend": backend, "source": source, "direction": getattr(direction, "value", direction),
                          "max_depth": kwargs.get("max_depth"), "max_steps": kwargs.get("max_steps"),
                          "max_visited_nodes": kwargs.get("max_visited_nodes"), "status": "in_flight"}
                observer.report["direct_impact_walks"].append(direct)
            if perf_counter() - observer.last >= 10:
                observer.checkpoint()
            try:
                result = original(instance, *args, **kwargs)
            except BaseException as exc:
                row["raises"] += 1
                if direct is not None:
                    direct.update(status="raised", exception_type=type(exc).__name__)
                raise
            else:
                row["returns"] += 1
                if direct is not None:
                    direct.update(status="returned", examined_edges=result.examined_edges,
                                  visited_nodes=len(result.visited_nodes), truncated=result.truncated)
                return result
            finally:
                row["inclusive_seconds"] += perf_counter() - start
                observer.stack.pop()
                if perf_counter() - observer.last >= 10 or direct is not None:
                    observer.checkpoint()
        setattr(cls, method, wrapper)
        self.installed.append((cls, method, original, wrapper))

    def restore(self):
        while self.installed:
            cls, method, original, wrapper = self.installed.pop()
            require(cls.__dict__[method] is wrapper, "wrapped_binding_replaced")
            setattr(cls, method, original)

    def reconcile(self):
        counts = Counter(id(row) for row, _ in self.stack)
        for row in self.rows.values():
            require(row["calls"] == row["returns"] + row["raises"] + counts[id(row)],
                    "impact_counter_balance")


def self_test(out):
    """Exercise forwarding, exception preservation, scope, and restoration."""
    from types import SimpleNamespace
    class Trial:
        traversal_backend = "synthetic"
        def execute(self, query):
            return self.operation(query.query_id, query.fail)
        def operation(self, value, fail):
            if fail:
                raise marker
            return value
    marker = ValueError("synthetic original")
    execute, operation = Trial.execute, Trial.operation
    observer = ImpactObserver({"status": "self_test"}, out / "observer_self_test.json")
    observer.install(Trial, "execute", query_entry=True)
    observer.install(Trial, "operation")
    try:
        require(Trial().execute(SimpleNamespace(query_id="other", fail=False)) == "other", "forward_result")
        require(Trial().execute(SimpleNamespace(query_id=IMPACT, fail=False)) == IMPACT,
                "scoped_forward_result")
        try:
            Trial().execute(SimpleNamespace(query_id=IMPACT, fail=True))
        except ValueError as exc:
            require(exc is marker, "exception_identity")
        else:
            raise RuntimeError("exception_suppressed")
        observer.reconcile()
        rows = list(observer.rows.values())
        require(len(rows) == 1 and rows[0]["calls"] == 2 and rows[0]["raises"] == 1
                and rows[0]["returns"] == 1, "scope_or_count")
    finally:
        observer.restore()
    require(Trial.execute is execute and Trial.operation is operation, "restore")
    require(not observer.stack and observer.query is None, "observer_not_balanced")
    observer.report["status"] = "passed"
    observer.checkpoint()


def impact(root, out, backend):
    from audit_engine.semantic_audit.graph.analysis.engine import GraphAnalysisEngine
    from audit_engine.semantic_audit.graph.analysis.impact import ImpactAnalyzer
    from audit_engine.semantic_audit.graph.analysis.traversal import GraphTraversalEngine
    from audit_engine.semantic_audit.graph.backend import networkx_traversal as nx
    from audit_engine.semantic_audit.graph.backend import adapter_traversal as native
    import pytest
    no_global_observer()
    report = base_report("impact", backend)
    report["nodeid"] = nodeid(backend)
    observer = ImpactObserver(report, out / "observation.json")
    observer.checkpoint()
    bindings = (nx.graph_fingerprint, nx._p6e_matches, nx._p6e_capture, nx._p6e_equal)
    try:
        observer.install(GraphAnalysisEngine, "execute", query_entry=True)
        observer.install(GraphAnalysisEngine, "_assert_snapshot_unchanged")
        for name in ("analyze", "_analyze_change_set", "_analyze_single", "_dependency_cycles"):
            observer.install(ImpactAnalyzer, name)
        for cls, names in (
            (GraphTraversalEngine, ("walk", "_build_adjacency", "_candidate_edges")),
            (nx.NetworkXGraphTraversalEngine, ("walk", "_build_adjacency", "_candidate_edges",
                                              "_assert_source_unchanged", "_verify_projection")),
            (native.NativeAdapterGraphTraversalEngine, ("walk", "_build_adjacency",
                                                        "_candidate_edges", "_assert_source_unchanged")),
        ):
            for name in names:
                observer.install(cls, name)
        report["wrapped_methods"] = [c.__module__ + "." + c.__name__ + "." + m
                                     for c, m, _, _ in observer.installed]
        observer.checkpoint()
        code = int(pytest.main([nodeid(backend), "-s", "-vv", "-ra", "--tb=short",
                                "-o", "faulthandler_timeout=0", "-o", "junit_family=xunit1",
                                "--junitxml", str(out / "results.xml")]))
        no_global_observer()
        require(bindings == (nx.graph_fingerprint, nx._p6e_matches, nx._p6e_capture, nx._p6e_equal),
                "verification_bindings_changed")
        observer.reconcile()
        require(not observer.stack and observer.query is None, "active_scope")
        if code == 0:
            progress = Counter((q["backend"], q["status"]) for q in report["query_progress"])
            require(progress[(backend, "returned")] == 4 and progress[("reference", "returned")] == 4,
                    "query_progress_missing")
            require(any(r["backend"] == backend and r["method"].endswith("._assert_source_unchanged")
                        and r["returns"] > 0 for r in observer.rows.values()), "native_guard_not_observed")
        report.update(status="completed" if code == 0 else "failed", pytest_exit_code=code)
        return code
    except BaseException as exc:
        report.update(status="error", error=type(exc).__name__ + ": " + str(exc))
        raise
    finally:
        observer.restore()
        observer.checkpoint()


def verify_observation(report, mode, backend):
    require(report["schema"] == "oi10-r4c3-p6f1b-observation/v1"
            and report["mode"] == mode and report["backend"] == backend
            and report["source_commit"] == SOURCE and report["source_tree"] == TREE
            and report["workload_blob"] == WORKLOAD_BLOB
            and report["script_sha256"] == sha(Path(__file__).resolve())
            and report["execution_budget_seconds"] == 600, "observation_identity")
    for key in ("github_run_id", "github_run_attempt", "github_workflow_sha"):
        require(report[key] == os.getenv(key.upper()), "observation_run_identity")
    if mode == "impact":
        def key(row):
            return tuple(row[k] for k in ("backend", "method", "parent", "boundary"))
        pending = Counter(key(row) for row in report["in_flight"])
        known = {key(row) for row in report["methods"]}
        require(len(known) == len(report["methods"]) and set(pending) <= known, "row_identity")
        for row in report["methods"]:
            require(row["calls"] == row["returns"] + row["raises"] + pending[key(row)]
                    and row["inclusive_seconds"] >= 0, "counter_reconciliation")
    else:
        pairs = report["observations"]
        keys = {(p["role"], p["pair"]) for p in pairs}
        require(len(keys) == len(pairs) <= 2 * PAIRS, "paired_identity")
        for row in pairs:
            require(row["role"] in ("caller", "owned") and 0 <= row["pair"] < PAIRS
                    and row["order"] == (["fingerprint", "witness"] if row["pair"] % 2 == 0
                                         else ["witness", "fingerprint"])
                    and set(row["measurements"]) == {"fingerprint", "witness"}
                    and all(m["accepted"] is True and m["wall_seconds"] >= 0 and m["cpu_seconds"] >= 0
                            for m in row["measurements"].values()), "paired_measurement")


def resource_snapshot():
    # Context only: cgroup counters may include other processes in the job.
    base = Path("/sys/fs/cgroup")
    result = {}
    for name in ("memory.current", "memory.peak", "memory.max", "memory.events"):
        try:
            result[name] = (base / name).read_text(encoding="ascii").strip()
        except OSError:
            result[name] = None
    return result


def supervisor(root, diagnostic, out, mode, backend):
    """Re-use the historical process-group timeout and retain immutable evidence."""
    harness_path = root / "docs/audit-engine/regression-campaign/run_p6_batch.py"
    spec = importlib.util.spec_from_file_location("p6_harness", harness_path)
    harness = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(harness)
    script = Path(__file__).resolve()
    report = base_report(mode, backend)
    report["schema"] = "oi10-r4c3-p6f1b-envelope/v1"
    report.update(status="error", diagnostic_commit=git(diagnostic, "rev-parse", "HEAD"),
                  diagnostic_tree=git(diagnostic, "rev-parse", "HEAD^{tree}"),
                  diagnostic_blob=git(diagnostic, "hash-object", SCRIPT),
                  runner_sha256=sha(harness_path), python=sys.version,
                  requirements_sha256=sha(root / "requirements.txt"),
                  pyproject_sha256=sha(root / "pyproject.toml"),
                  global_profile=False, periodic_faulthandler_timeout=0)
    try:
        source_check(root)
        require(not git(diagnostic, "status", "--porcelain", "--untracked-files=no"),
                "diagnostic_dirty")
        with (out / "dependencies.txt").open("wb") as stream:
            subprocess.run([sys.executable, "-m", "pip", "freeze", "--all"],
                           stdout=stream, stderr=subprocess.STDOUT, check=True, timeout=60)
        common = [sys.executable, "-B", "-X", "faulthandler", "-u", str(script)]
        selftest = harness.run_command(common + ["--action", "self-test", "--output", str(out)],
                                       root, out / "observer_self_test.log", 30)
        report["observer_self_test"] = selftest
        require(selftest["status"] == "passed"
                and load(out / "observer_self_test.json")["status"] == "passed", "observer_self_test")
        if mode != "paired":
            node = nodeid(backend)
            report["nodeid"] = node
            collect = harness.run_command([sys.executable, "-m", "pytest", node, "--collect-only", "-q"],
                                          root, out / "collection.log", 180)
            report["collection"] = collect
            nodes = [line for line in (out / "collection.log").read_text(
                encoding="utf-8", errors="replace").splitlines() if line.startswith("tests/") and "::" in line]
            write(out / "collected_nodeids.json", nodes)
            require(collect["status"] == "passed" and nodes == [node], "exact_collection")
        if mode == "control":
            argv = [sys.executable, "-B", "-X", "faulthandler", "-m", "pytest", nodeid(backend),
                    "-s", "-vv", "-ra", "--tb=short", "-o", "faulthandler_timeout=0",
                    "-o", "junit_family=xunit1", "--junitxml", str(out / "results.xml")]
        else:
            argv = common + ["--action", "child", "--source", str(root),
                             "--mode", mode, "--backend", backend, "--output", str(out)]
        report["resource_context_before"] = resource_snapshot()
        execution = harness.run_command(argv, root, out / "execution.log", 600)
        report.update(execution=execution, status=execution["status"],
                      resource_context_after=resource_snapshot())
        if mode != "control":
            path = out / "observation.json"
            if path.is_file():
                observed = load(path)
                verify_observation(observed, mode, backend)
                report["observation_status"] = observed["status"]
                report["observation_reconciled"] = True
                if execution["status"] == "passed":
                    require(observed["status"] == "completed", "incomplete_observation")
                    if mode == "paired":
                        require(len(observed["observations"]) == 2 * PAIRS
                                and len(observed["ownership_probes"]) == 15, "incomplete_pairs_or_probes")
                    else:
                        require(not observed["in_flight"], "unfinished_scoped_calls")
            else:
                report["observation_status"] = "absent"
                require(execution["status"] != "passed", "missing_observation")
        xml = out / "results.xml"
        report["junit_counts"] = None
        if mode != "paired" and xml.is_file():
            cases = list(ET.parse(xml).iter("testcase"))
            report["junit_counts"] = {"testcase_elements": len(cases),
                "failures": sum(c.find("failure") is not None for c in cases),
                "errors": sum(c.find("error") is not None for c in cases),
                "skipped": sum(c.find("skipped") is not None for c in cases)}
            require(len(cases) == 1 and cases[0].get("file") == WORKLOAD
                    and cases[0].get("name") == nodeid(backend).split("::")[1], "junit_identity")
        if mode != "paired" and execution["status"] == "passed":
            require(report["junit_counts"] == {"testcase_elements": 1, "failures": 0,
                                             "errors": 0, "skipped": 0}, "workload_junit")
        source_check(root)
        require(not git(diagnostic, "status", "--porcelain", "--untracked-files=no"),
                "diagnostic_changed")
        report["tracked_source_clean_after"] = True
    except Exception as exc:
        report.update(status="error", error=type(exc).__name__ + ": " + str(exc))
    finally:
        report["files"] = {p.name: {"sha256": sha(p), "size_bytes": p.stat().st_size}
                           for p in sorted(out.iterdir()) if p.is_file()
                           and p.name not in ("batch_report.json", "batch_report.sha256")}
        write(out / "batch_report.json", report)
        (out / "batch_report.sha256").write_text(sha(out / "batch_report.json") +
                                                "  batch_report.json\n", encoding="ascii")
        print(json.dumps(report, sort_keys=True), flush=True)
        for name in ("observer_self_test.log", "collection.log", "execution.log"):
            path = out / name
            if path.is_file():
                with path.open("rb") as stream:
                    stream.seek(max(0, path.stat().st_size - 24000))
                    print(name + " tail:\n" + stream.read().decode("utf-8", errors="replace"), flush=True)
        if (out / "observation.json").is_file():
            print("Observation:\n" + (out / "observation.json").read_text(), flush=True)
    return 0 if report["status"] == "passed" else 1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--action", choices=("supervise", "child", "self-test"), required=True)
    parser.add_argument("--source", type=Path)
    parser.add_argument("--diagnostic", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--mode", choices=MODES)
    parser.add_argument("--backend", choices=(*BACKENDS, "none"))
    args = parser.parse_args()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    if args.action == "self-test":
        self_test(out)
        return 0
    require(args.source is not None and args.mode is not None and args.backend is not None,
            "missing_arguments")
    require((args.mode == "paired" and args.backend == "none") or
            (args.mode in ("impact", "control") and args.backend in BACKENDS), "mode_backend")
    root = args.source.resolve()
    require(not out.is_relative_to(root), "output_inside_source")
    source_check(root)
    if args.action == "supervise":
        require(args.diagnostic is not None, "diagnostic_required")
        diagnostic = args.diagnostic.resolve()
        require(not out.is_relative_to(diagnostic), "output_inside_diagnostic")
        return supervisor(root, diagnostic, out, args.mode, args.backend)
    no_global_observer()
    os.chdir(root)
    sys.path.insert(0, str(root))
    try:
        if args.mode == "paired":
            return paired(root, out)
        require(args.mode == "impact", "control_requires_supervisor")
        return impact(root, out, args.backend)
    finally:
        source_check(root)


if __name__ == "__main__":
    raise SystemExit(main())
