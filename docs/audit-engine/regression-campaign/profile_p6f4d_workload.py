"""P6f.4d: source-pinned paired diagnostic and exactly one unwrapped M7.4 control per job."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import statistics
import subprocess
import sys
import xml.etree.ElementTree as ET

import profile_p6f3b_workload as prior
import profile_p6f3c_workload as monitor

SOURCE = "59d2cb29f0bed1f3e071cf6f33e10b5aae96e90c"
TREE = "324a97b60c67530726ce1522bb41d4de071cbd42"
SCRIPT = "docs/audit-engine/regression-campaign/profile_p6f4d_workload.py"
WORKLOAD = prior.WORKLOAD
PINS = {
    WORKLOAD: "d5a616f9db751bd7b6221aeed8fdefee670cbafb",
    "graph_engine/model/snapshot_integrity.py": "c2ce596f2b3c5cfe38a82df91fbab98576946506",
    "audit_engine/semantic_audit/graph/analysis/engine.py": "8f45666ca9423bc621026a464022da0d3e4ce636",
    "audit_engine/semantic_audit/graph/backend/adapter_traversal.py": "b004a3671501be2e4a8a39841a22eea3588e5fc9",
    "audit_engine/semantic_audit/graph/backend/networkx_traversal.py": "0756c30e62bc05a600f4fc5d467885975e457dc2",
    "audit_engine/semantic_audit/graph/analysis/identity.py": "d98d7c832a49bd1f1fe0f172186d448c796244be",
    "validation/profiles/G3.0.114.yaml": "37dbaf7ada0b0e22bf60a4317c2173e16f84b168",
    "requirements.txt": "82e2799728b207e57320e408b50d4ea257d29f35",
}
HARNESS = {
    prior.SCRIPT: "b316ffd4eaeb8f899413f0cc5075df2ee71b08e4",
    monitor.SCRIPT: "17136272997fdf80eebdfc9356faddfc0cc08956",
}
BACKENDS = ("networkx", "scipy", "igraph", "graph-tool", "snap")
require, git, sha, write, load = prior.require, prior.git, prior.sha, prior.write, prior.load


def clean(root):
    require(not git(root, "status", "--porcelain", "--untracked-files=no"), "tracked_source_dirty")


def pin(root, path, oid):
    require(git(root, "rev-parse", "HEAD:" + path) == oid
            and git(root, "hash-object", path) == oid, "pin:" + path)


def verify_source(root):
    require(git(root, "rev-parse", "HEAD") == SOURCE
            and git(root, "rev-parse", "HEAD^{tree}") == TREE, "source_identity")
    for path, oid in PINS.items():
        pin(root, path, oid)
    clean(root)
    require(not os.getenv("PYTEST_ADDOPTS") and not os.getenv("AE32C_M74_BACKEND"),
            "unexpected_selection_override")


def checked_import(module, root):
    file = Path(module.__file__).resolve()
    relative = file.relative_to(root).as_posix()
    require(relative in PINS, "unbound_import:" + relative)
    pin(root, relative, PINS[relative])


def paired(root, out):
    # This child imports the qualified source, not the diagnostic checkout.
    sys.path.insert(0, str(root))
    from audit_engine.semantic_audit.ae32b.evidence_tools import RepositoryEvidenceTools
    from audit_engine.semantic_audit.graph.analysis import engine as outer, identity
    from audit_engine.semantic_audit.graph.backend import adapter_traversal as native, networkx_traversal as nx
    from graph_engine.model import snapshot_integrity as neutral

    for module in (outer, identity, native, nx, neutral):
        checked_import(module, root)
    prior.no_global_observer()
    report = {"schema": "oi10-p6f4d-paired/v1", "status": "running",
              "source_commit": SOURCE, "source_tree": TREE, "pairs_per_role": 6,
              "consumers": [], "memory_before": prior.memory_context(),
              "timing_scope": "process_wall_cpu; RSS context, not per-operation allocation"}
    path = out / "paired.json"
    write(path, report)
    tools = None
    try:
        tools = RepositoryEvidenceTools(root, graph_backend="reference")
        caller = tools.graph
        digest = identity.graph_fingerprint(caller)
        report.update(graph_fingerprint=digest, graph_nodes=len(caller.nodes),
                      edge_occurrences=len(caller.edges), repository_files=len(tools.file_nodes))
        consumers = [
            ("outer", outer, outer._p6f4b_capture, outer._p6f4b_matches, copy.deepcopy),
            ("networkx", nx, nx._p6e_capture, nx._p6e_matches, nx._clone_validated_graph),
            ("general_native", native, native._p6f4c_capture, native._p6f4c_matches, native._clone_validated_graph),
        ]
        for label, module, capture, matches, clone in consumers:
            owned = clone(caller)
            require(module.graph_fingerprint(owned) == digest, "owned_identity:" + label)
            row = {"consumer": label, "memory_before_capture": prior.memory_context(),
                   "roles": [], "capture": None}
            report["consumers"].append(row)
            witness, timing = prior.timed(lambda: capture(caller, digest))
            row.update(capture=timing, witness_available=witness is not None,
                       memory_after_capture=prior.memory_context())
            write(path, report)
            require(witness is not None, "witness_unavailable:" + label)
            for role, graph in (("caller", caller), ("owned", owned)):
                data = {"role": role, "pairs": [], "warmup": [], "fallbacks": []}
                row["roles"].append(data)
                operations = {
                    "live": lambda: module.graph_fingerprint(graph) == digest,
                    "hit": lambda: matches(graph, witness, digest),
                }
                for name, operation in operations.items():
                    result, timing = prior.timed(operation)
                    require(result is True, "warmup:" + label + ":" + role + ":" + name)
                    data["warmup"].append({"operation": name, **timing})
                for index in range(6):
                    order = ("live", "hit") if index % 2 == 0 else ("hit", "live")
                    pair = {"index": index, "order": order, "measurements": {}}
                    for name in order:
                        result, timing = prior.timed(operations[name])
                        require(result is True, "paired_disagreement")
                        pair["measurements"][name] = {"accepted": result, **timing}
                    data["pairs"].append(pair)
                    write(path, report)
                # Same exact object, reversible order change; compare legacy
                # identity and the complete miss-plus-live decision separately.
                graph.nodes.reverse()
                try:
                    def miss_and_live():
                        hit = matches(graph, witness, digest)
                        require(hit is False, "reorder_unexpected_hit")
                        return module.graph_fingerprint(graph) == digest
                    for name, operation in (("live_reordered", operations["live"]),
                                            ("miss_plus_live", miss_and_live)):
                        result, timing = prior.timed(operation)
                        require(result is True, "reorder_disagreement")
                        data["fallbacks"].append({"operation": name, **timing,
                                                   "accepted": result,
                                                   "fallback_calls": int(name == "miss_plus_live")})
                finally:
                    graph.nodes.reverse()
                # A changed last-node value must miss and fail the live check;
                # no patched verifier, recapture or persistent source alteration.
                node = graph.nodes[-1]
                old = node.metadata
                node.metadata = {**old, "__p6f4d_diagnostic__": "changed"}
                try:
                    hit, timing = prior.timed(lambda: matches(graph, witness, digest))
                    accepted, fallback = prior.timed(operations["live"])
                    require(hit is False and accepted is False, "changed_payload_accepted")
                    data["mutation"] = {"hit": hit, "accepted": accepted,
                                        "match": timing, "live": fallback, "fallback_calls": 1}
                finally:
                    node.metadata = old
                require(module.graph_fingerprint(graph) == digest and matches(graph, witness, digest),
                        "restoration")
                data["summaries"] = {
                    name: {key: statistics.median(p["measurements"][name][key] for p in data["pairs"])
                           for key in ("wall_seconds", "cpu_seconds")}
                    for name in operations}
                write(path, report)
            del witness, owned
        require(identity.graph_fingerprint(caller) == digest, "final_payload_changed")
        prior.no_global_observer()
        report.update(status="completed", memory_after=prior.memory_context())
        return 0
    except BaseException as exc:
        report.update(status="error", error=type(exc).__name__ + ": " + str(exc))
        raise
    finally:
        if tools is not None:
            tools.close()
        write(path, report)


def verify_pairs(report):
    require(report["status"] == "completed" and report["source_commit"] == SOURCE
            and report["source_tree"] == TREE, "paired_identity")
    require([c["consumer"] for c in report["consumers"]] ==
            ["outer", "networkx", "general_native"], "consumer_coverage")
    for consumer in report["consumers"]:
        require(consumer["witness_available"] is True, "capture")
        require([r["role"] for r in consumer["roles"]] == ["caller", "owned"], "roles")
        for role in consumer["roles"]:
            require([p["index"] for p in role["pairs"]] == list(range(6)), "pair_count")
            for p in role["pairs"]:
                require(p["order"] == (["live", "hit"] if p["index"] % 2 == 0
                                       else ["hit", "live"]), "pair_order")
                require(set(p["measurements"]) == {"live", "hit"}, "pair_methods")
                require(all(x["accepted"] is True and x["cpu_seconds"] >= 0 and
                            x["wall_seconds"] >= 0 for x in p["measurements"].values()), "pair_values")
            require([r["fallback_calls"] for r in role["fallbacks"]] == [0, 1]
                    and all(r["accepted"] is True for r in role["fallbacks"])
                    and role["mutation"]["hit"] is False
                    and role["mutation"]["accepted"] is False, "fallback_disposition")


def supervise(root, diagnostic, out, mode, backend):
    verify_source(root)
    clean(diagnostic)
    for path, oid in HARNESS.items():
        pin(diagnostic, path, oid)
    require(Path(__file__).resolve() == (diagnostic / SCRIPT).resolve(), "diagnostic_path")
    pin(diagnostic, SCRIPT, git(diagnostic, "rev-parse", "HEAD:" + SCRIPT))
    report = {"schema": "oi10-p6f4d-envelope/v1", "status": "error",
              "qualification": "finite_computational_only_not_promotion",
              "mode": mode, "backend": backend, "source_commit": SOURCE, "source_tree": TREE,
              "source_pins": PINS, "diagnostic_commit": git(diagnostic, "rev-parse", "HEAD"),
              "diagnostic_tree": git(diagnostic, "rev-parse", "HEAD^{tree}"),
              "diagnostic_blob": git(diagnostic, "hash-object", SCRIPT),
              "script_sha256": sha(Path(__file__)), "harness_pins": HARNESS,
              "github_run_id": os.getenv("GITHUB_RUN_ID"),
              "github_run_attempt": os.getenv("GITHUB_RUN_ATTEMPT"),
              "github_workflow_sha": os.getenv("GITHUB_WORKFLOW_SHA"),
              "python": sys.version, "execution_budget_seconds": 600,
              "margin_objective_seconds": 480, "global_profile": False, "method_wrappers": False,
              "runner_context": {"cpu_count": os.cpu_count(), "affinity": sorted(os.sched_getaffinity(0)),
                  "cpuinfo": monitor.read("/proc/cpuinfo"), "meminfo": monitor.read("/proc/meminfo"),
                  "cgroup_membership": monitor.read("/proc/self/cgroup"), "kernel": os.uname().release,
                  "snap_image_id": os.getenv("AE32C_SNAP_WORKER_IMAGE_ID")}}
    try:
        with (out / "dependencies.txt").open("wb") as stream:
            subprocess.run([sys.executable, "-m", "pip", "freeze", "--all"], stdout=stream,
                           stderr=subprocess.STDOUT, check=True, timeout=60)
        monitor.self_test(out)
        common = [sys.executable, "-B", "-X", "faulthandler"]
        if mode == "control":
            node = prior.nodeid(backend)
            report["nodeid"] = node
            collect = monitor.monitored(common + ["-m", "pytest", node, "--collect-only", "-q"],
                                        root, out / "collection.log", out / "collection_samples.jsonl",
                                        budget=180)
            nodes = [line for line in (out / "collection.log").read_text().splitlines()
                     if line.startswith("tests/") and "::" in line]
            report["collection"] = collect
            write(out / "collected_nodeids.json", nodes)
            require(collect["status"] == "passed" and nodes == [node], "exact_collection")
            argv = common + ["-m", "pytest"] + monitor.pytest_args(backend, out)
        else:
            argv = common + ["-u", str(Path(__file__).resolve()), "--action", "paired-child",
                             "--source", str(root), "--diagnostic", str(diagnostic),
                             "--output", str(out), "--mode", mode, "--backend", backend]
        execution = monitor.monitored(argv, root, out / "execution.log", out / "resource_samples.jsonl",
                                      budget=600)
        report.update(execution=execution, status=execution["status"])
        rows = [json.loads(line) for line in (out / "resource_samples.jsonl").read_text().splitlines()]
        require(len(rows) == execution["resource_samples"] and rows, "sample_count")
        require(all(a["elapsed_seconds"] <= b["elapsed_seconds"] for a, b in zip(rows, rows[1:])),
                "sample_order")
        sampled = [r["process"] for r in rows if r.get("process") is not None]
        require(sampled and len({(r["pid"], r["start_ticks"]) for r in sampled}) == 1, "process_identity")
        report["process_samples_available"] = len(sampled)
        if mode == "control":
            xml = out / "results.xml"
            report["junit_counts"] = None
            if xml.is_file():
                cases = list(ET.parse(xml).iter("testcase"))
                require(len(cases) == 1 and cases[0].get("file") == WORKLOAD
                        and cases[0].get("name") == report["nodeid"].split("::")[1], "junit_identity")
                report["junit_counts"] = {"tests": 1, "failures": sum(c.find("failure") is not None for c in cases),
                                          "errors": sum(c.find("error") is not None for c in cases),
                                          "skipped": sum(c.find("skipped") is not None for c in cases)}
            if execution["status"] == "passed":
                require(report["junit_counts"] == {"tests": 1, "failures": 0, "errors": 0, "skipped": 0},
                        "actual_workload_not_passed")
                report["workload_summary"] = prior.workload_summary(out / "execution.log", backend)
                report["original_parity_assertions_passed"] = True
                report["margin_objective_met"] = execution["elapsed_seconds"] <= 480
        elif execution["status"] == "passed":
            verify_pairs(load(out / "paired.json"))
            report["paired_coverage_verified"] = True
        verify_source(root)
        clean(diagnostic)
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
        print(json.dumps({k: v for k, v in report.items() if k != "runner_context"}, sort_keys=True))
    return 0 if report["status"] == "passed" else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--action", choices=("supervise", "paired-child"), default="supervise")
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--diagnostic", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--mode", choices=("paired", "control"), required=True)
    parser.add_argument("--backend", choices=(*BACKENDS, "none"), required=True)
    a = parser.parse_args()
    root, diagnostic, out = a.source.resolve(), a.diagnostic.resolve(), a.output.resolve()
    require(not out.is_relative_to(root) and not out.is_relative_to(diagnostic), "output_inside_checkout")
    require((a.mode == "paired") == (a.backend == "none"), "mode_backend")
    out.mkdir(parents=True, exist_ok=True)
    if a.action == "paired-child":
        require(a.mode == "paired", "invalid_child")
        verify_source(root)
        return paired(root, out)
    return supervise(root, diagnostic, out, a.mode, a.backend)


if __name__ == "__main__":
    raise SystemExit(main())
