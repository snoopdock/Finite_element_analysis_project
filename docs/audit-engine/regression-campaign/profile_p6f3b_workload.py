"""P6f.3b: paired neutral witness verification and uninstrumented workload qualification.

Derived from the qualified P6f.1b paired/control harness. No method wrappers,
global profiling or tracing. Original production source and test are immutable.
The original process-group supervisor enforces 600 seconds per execution.
"""
from __future__ import annotations

import argparse
import ast
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import statistics
import resource
import subprocess
import sys
from time import perf_counter, process_time
import xml.etree.ElementTree as ET

SOURCE = "4b7b81c4093331a630534c19f2c4c40d20a1c050"
TREE = "06baf8be11b6b319d71112afc9dfea05b34c61e4"
WORKLOAD = "tests/semantic_graph/test_m74_full_repository_task_campaign.py"
WORKLOAD_BLOB = "d5a616f9db751bd7b6221aeed8fdefee670cbafb"
SCRIPT = "docs/audit-engine/regression-campaign/profile_p6f3b_workload.py"
NEUTRAL = "graph_engine/model/snapshot_integrity.py"
NEUTRAL_BLOB = "c2ce596f2b3c5cfe38a82df91fbab98576946506"
NEUTRAL_SHA256 = "8413251cb74b3b585d7282ae15637ad73c38d06df214e296acbf575344a126e3"
NETWORKX = "audit_engine/semantic_audit/graph/backend/networkx_traversal.py"
NETWORKX_BLOB = "0756c30e62bc05a600f4fc5d467885975e457dc2"
BACKENDS = ("networkx", "scipy", "igraph")
MODES = ("paired", "control")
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
    require(git(root, "rev-parse", "HEAD:" + NEUTRAL) == NEUTRAL_BLOB
            and sha(root / NEUTRAL) == NEUTRAL_SHA256, "neutral_source_identity")
    require(git(root, "rev-parse", "HEAD:" + NETWORKX) == NETWORKX_BLOB, "facade_source_identity")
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
    return {"schema": "oi10-r4c3-p6f3b-observation/v1", "mode": mode,
            "backend": backend, "source_commit": SOURCE, "source_tree": TREE,
            "workload_blob": WORKLOAD_BLOB, "neutral_blob": NEUTRAL_BLOB,
            "neutral_sha256": NEUTRAL_SHA256, "networkx_blob": NETWORKX_BLOB,
            "script_sha256": sha(Path(__file__).resolve()),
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


def memory_context():
    # Linux process high-water RSS (KiB), not allocation by an individual operation.
    current = None
    try:
        for line in Path("/proc/self/status").read_text().splitlines():
            if line.startswith("VmRSS:"):
                current = int(line.split()[1])
    except OSError:
        pass
    return {"current_rss_kib": current,
            "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}


def paired(root, out):
    """Same actual payload, alternating order, no runtime method wrappers."""
    from audit_engine.semantic_audit.ae32b.evidence_tools import RepositoryEvidenceTools
    from audit_engine.semantic_audit.graph.analysis.identity import graph_fingerprint
    from audit_engine.semantic_audit.graph.backend import networkx_traversal as nx
    from graph_engine.model import snapshot_integrity as neutral
    no_global_observer()
    require(Path(neutral.__file__).resolve() == (root / NEUTRAL).resolve()
            and sha(Path(neutral.__file__)) == NEUTRAL_SHA256
            and Path(nx.__file__).resolve() == (root / NETWORKX).resolve(),
            "actual_import_identity")
    require(nx._p6e_freeze is neutral.freeze_ordered
            and nx._p6e_equal is neutral.equal_ordered
            and nx._P6E_UNSUPPORTED is neutral.UNSUPPORTED, "extracted_primitive_not_bound")
    report = base_report("paired", "none")
    report.update(pairs_per_role=PAIRS, observations=[], warmup=[], ownership_probes=[],
                  timing_semantics="wall_and_process_cpu_unprofiled_not_controlled_benchmark",
                  extracted_primitive_bound=True,
                  memory_context={"before_construction": memory_context()})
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
        report["memory_context"]["before_capture"] = memory_context()
        witness, capture = timed(lambda: nx._p6e_capture(caller, digest))
        report["memory_context"]["after_capture"] = memory_context()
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
        no_global_observer()
        report["memory_context"]["after_pairs"] = memory_context()
        report["status"] = "completed"
        return 0
    except BaseException as exc:
        report.update(status="error", error=type(exc).__name__ + ": " + str(exc))
        raise
    finally:
        if tools is not None:
            tools.close()
        write(path, report)


def verify_observation(report, mode, backend):
    require(report["schema"] == "oi10-r4c3-p6f3b-observation/v1"
            and report["mode"] == mode and report["backend"] == backend
            and report["source_commit"] == SOURCE and report["source_tree"] == TREE
            and report["workload_blob"] == WORKLOAD_BLOB
            and report["neutral_blob"] == NEUTRAL_BLOB
            and report["neutral_sha256"] == NEUTRAL_SHA256
            and report["networkx_blob"] == NETWORKX_BLOB
            and report["script_sha256"] == sha(Path(__file__).resolve())
            and report["execution_budget_seconds"] == 600, "observation_identity")
    for key in ("github_run_id", "github_run_attempt", "github_workflow_sha"):
        require(report[key] == os.getenv(key.upper()), "observation_run_identity")
    require(mode == "paired", "unexpected_observation_mode")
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

    if report["status"] == "completed":
        require(keys == {(role, index) for role in ("caller", "owned") for index in range(PAIRS)},
                "paired_coverage")
        require(report["extracted_primitive_bound"] is True and report["witness_available"] is True
                and len(report["warmup"]) == 4 and len(report["ownership_probes"]) == 15,
                "completed_pair_prerequisites")
        for role in ("caller", "owned"):
            for op in ("fingerprint", "witness"):
                data = [r["measurements"][op] for r in pairs if r["role"] == role]
                summary = report["summaries"][role + ":" + op]
                require(summary["n"] == PAIRS
                        and summary["median_wall_seconds"] == statistics.median(r["wall_seconds"] for r in data)
                        and summary["median_cpu_seconds"] == statistics.median(r["cpu_seconds"] for r in data)
                        and summary["min_wall_seconds"] == min(r["wall_seconds"] for r in data)
                        and summary["max_wall_seconds"] == max(r["wall_seconds"] for r in data),
                        "summary_reconciliation")


def workload_summary(log, backend):
    matches = []
    for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
        # Pytest may prefix the printed dictionary with the selected node ID.
        pos = line.find("{'backend':")
        if pos < 0:
            continue
        try:
            row = ast.literal_eval(line[pos:].strip())
        except (ValueError, SyntaxError):
            continue
        if isinstance(row, dict) and row.get("backend") == backend and "native_queries_attempted" in row:
            matches.append(row)
    require(len(matches) == 1, "unique_workload_summary")
    row = matches[0]
    for key in ("repository_files", "graph_nodes", "graph_edge_occurrences",
                "impact_candidates", "native_queries_attempted"):
        require(type(row[key]) is int and row[key] > 0, "workload_summary:" + key)
    require(row["impact_status"] in ("completed", "incomplete"), "impact_status")
    return row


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
    report["schema"] = "oi10-r4c3-p6f3b-envelope/v1"
    report.update(status="error", diagnostic_commit=git(diagnostic, "rev-parse", "HEAD"),
                  diagnostic_tree=git(diagnostic, "rev-parse", "HEAD^{tree}"),
                  diagnostic_blob=git(diagnostic, "hash-object", SCRIPT),
                  runner_sha256=sha(harness_path), python=sys.version,
                  requirements_sha256=sha(root / "requirements.txt"),
                  pyproject_sha256=sha(root / "pyproject.toml"),
                  global_profile=False, method_wrappers=False, periodic_faulthandler_timeout=0)
    try:
        source_check(root)
        require(not git(diagnostic, "status", "--porcelain", "--untracked-files=no"),
                "diagnostic_dirty")
        with (out / "dependencies.txt").open("wb") as stream:
            subprocess.run([sys.executable, "-m", "pip", "freeze", "--all"],
                           stdout=stream, stderr=subprocess.STDOUT, check=True, timeout=60)
        common = [sys.executable, "-B", "-X", "faulthandler", "-u", str(script)]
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
                    require(len(observed["observations"]) == 2 * PAIRS
                            and len(observed["ownership_probes"]) == 15, "incomplete_pairs_or_probes")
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
            report["workload_summary"] = workload_summary(out / "execution.log", backend)
            report["original_parity_assertions_passed"] = True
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
        for name in ("collection.log", "execution.log"):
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
    parser.add_argument("--action", choices=("supervise", "child"), required=True)
    parser.add_argument("--source", type=Path)
    parser.add_argument("--diagnostic", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--mode", choices=MODES)
    parser.add_argument("--backend", choices=(*BACKENDS, "none"))
    args = parser.parse_args()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    require(args.source is not None and args.mode is not None and args.backend is not None,
            "missing_arguments")
    require((args.mode == "paired" and args.backend == "none") or
            (args.mode == "control" and args.backend in BACKENDS), "mode_backend")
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
        require(args.mode == "paired", "control_requires_supervisor")
        return paired(root, out)
    finally:
        source_check(root)


if __name__ == "__main__":
    raise SystemExit(main())
