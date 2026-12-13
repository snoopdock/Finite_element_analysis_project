"""P6f.4e: bounded, diagnostic-only comparison of two exact representations."""
from __future__ import annotations
import argparse
import copy
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import statistics
import subprocess
import sys
from types import MappingProxyType

import profile_p6f4d_workload as prior
import profile_p6f3c_workload as monitor

SCRIPT = "docs/audit-engine/regression-campaign/profile_p6f4e_representations.py"
PINS = {**prior.HARNESS, prior.SCRIPT: "afec3ac170b07d6be7c58a42466f206ee3e81060"}
require, git, write, sha = prior.require, prior.git, prior.write, prior.sha
MISSING = object()
SCALARS = (str, int, bool, type(None))


def tokens(value):
    kind = type(value)
    if kind is dict:
        yield (dict, len(value))
        for key, child in value.items():
            if type(key) is not str:
                raise ValueError("unsupported key")
            yield (str, key)
            yield from tokens(child)
    elif kind is list:
        yield (list, len(value))
        for child in value:
            yield from tokens(child)
    elif kind is float:
        if not math.isfinite(value):
            raise ValueError("unsupported float")
        yield (float, value.hex())
    elif kind in SCALARS:
        yield (kind, value)
    else:
        raise ValueError("unsupported value")


def flat_freeze(value):
    return tuple(tokens(value))


def flat_equal(value, witness):
    return all(a == b for a, b in itertools.zip_longest(tokens(value), witness, fillvalue=MISSING))


def compact_freeze(value):
    kind = type(value)
    if kind is dict:
        if any(type(key) is not str for key in value):
            raise ValueError("unsupported key")
        # New private backing mapping; no reference to source containers.
        return MappingProxyType({key: compact_freeze(child) for key, child in value.items()})
    if kind is list:
        return tuple(compact_freeze(child) for child in value)
    if kind is float:
        if not math.isfinite(value):
            raise ValueError("unsupported float")
        return value
    if kind in SCALARS:
        return value
    raise ValueError("unsupported value")


def compact_equal(value, witness):
    kind = type(value)
    expected = type(witness)
    if expected is MappingProxyType:
        if kind is not dict or len(value) != len(witness):
            return False
        for (key, child), (old_key, old_child) in zip(value.items(), witness.items()):
            if type(key) is not str or key != old_key or not compact_equal(child, old_child):
                return False
        return True
    if expected is tuple:
        if kind is not list or len(value) != len(witness):
            return False
        for child, old_child in zip(value, witness):
            if not compact_equal(child, old_child):
                return False
        return True
    if kind is not expected:
        return False
    if kind is float:
        return value.hex() == witness.hex()
    return value == witness


def representations(neutral):
    return {"current": (neutral.freeze_ordered, neutral.equal_ordered),
            "flat": (flat_freeze, flat_equal), "compact": (compact_freeze, compact_equal)}


def semantic_gate(neutral):
    class IntSubclass(int):
        pass
    class DictSubclass(dict):
        pass
    class ListSubclass(list):
        pass
    class StrSubclass(str):
        pass
    class NoEquality:
        def __eq__(self, other):
            raise AssertionError("custom equality invoked")
    values = [None, False, True, 0, 1, -1, 2**90, 0.0, -0.0, 1.0, 1.25,
              "", "é", "a\\u0000b", [], {}, [1, True], [True, 1],
              {"a": 1, "b": 2}, {"b": 2, "a": 1},
              {"a": [0.0, {"nested": [-0.0, "é"]}]},
              [{"id": "a", "metadata": {}}, {"id": "a", "metadata": {}}]]
    unsupported = [(1,), {1: "x"}, {StrSubclass("key"): 1}, float("nan"),
                   float("inf"), float("-inf"), IntSubclass(1), DictSubclass(a=1),
                   ListSubclass([1]), StrSubclass("x"), NoEquality(), {"x": (1,)}]
    cycle = []
    cycle.append(cycle)
    unsupported.append(cycle)
    reps = representations(neutral)
    rows = {}
    def decision(equal, value, witness):
        try:
            return equal(value, witness)
        except (AttributeError, TypeError, ValueError, RecursionError):
            return False
    for name, (freeze, equal) in reps.items():
        row = {"comparisons": 0, "unsupported_capture": 0, "detachment": 0}
        for original in values:
            oracle = neutral.freeze_ordered(original)
            w = freeze(original)
            for target in values + unsupported:
                require(decision(equal, target, w) == decision(neutral.equal_ordered, target, oracle),
                        "representation_disagreement:" + name)
                row["comparisons"] += 1
        for value in unsupported:
            try:
                freeze(value)
            except (ValueError, RecursionError):
                row["unsupported_capture"] += 1
            else:
                raise RuntimeError("unsupported_capture_accepted:" + name)
        source = {"x": [{"y": [1, -0.0]}]}
        w = freeze(source)
        source["x"][0]["y"][1] = 0.0
        require(not equal(source, w), "alias_or_signed_zero:" + name)
        source["x"][0]["y"][1] = -0.0
        require(equal(source, w), "restoration:" + name)
        row["detachment"] = 2
        rows[name] = row
    return rows


def child(root, out):
    sys.path.insert(0, str(root))
    from audit_engine.semantic_audit.ae32b.evidence_tools import RepositoryEvidenceTools
    from audit_engine.semantic_audit.graph.analysis import engine as outer, identity
    from audit_engine.semantic_audit.graph.backend import adapter_traversal as native, networkx_traversal as nx
    from graph_engine.model import snapshot_integrity as neutral
    for module in (outer, identity, native, nx, neutral):
        prior.checked_import(module, root)
    prior.prior.no_global_observer()
    timed = prior.prior.timed
    mem = prior.prior.memory_context
    reps = representations(neutral)
    orders = list(itertools.permutations(reps))
    path = out / "representations.json"
    report = {"schema": "oi10-p6f4e-representations/v1", "status": "running",
              "source_commit": prior.SOURCE, "source_tree": prior.TREE,
              "semantic_gate": {}, "consumers": [], "memory_before": mem()}
    write(path, report)
    tools = None
    try:
        report["semantic_gate"] = semantic_gate(neutral)
        write(path, report)
        tools = RepositoryEvidenceTools(root, graph_backend="reference")
        caller = tools.graph
        digest = identity.graph_fingerprint(caller)
        require(digest == "graph:ff18210362299c45c83aed927b48618e", "p6f4d_graph_digest")
        report.update(graph_fingerprint=digest, graph_nodes=len(caller.nodes),
                      edge_occurrences=len(caller.edges), repository_files=len(tools.file_nodes))
        consumers = [
            ("outer", outer, outer._p6f4b_bindings_current, outer._p6f4b_payload,
             outer._p6f4b_capture, outer._p6f4b_matches, copy.deepcopy),
            ("networkx", nx, nx._p6e_original_bindings, nx._p6e_plain_payload,
             nx._p6e_capture, nx._p6e_matches, nx._clone_validated_graph),
            ("general_native", native, native._p6f4c_bindings_current, native._p6f4c_payload,
             native._p6f4c_capture, native._p6f4c_matches, native._clone_validated_graph),
        ]
        for label, module, bindings, payload, actual_capture, actual_match, clone in consumers:
            owned = clone(caller)
            require(module.graph_fingerprint(owned) == digest, "clone_digest")
            row = {"consumer": label, "captures": {}, "roles": []}
            report["consumers"].append(row)
            witnesses = {}
            def capture(name):
                freeze, equal = reps[name]
                return neutral.capture_witness(caller, digest, bindings_current=bindings,
                    payload_of=payload, freeze=freeze, equal=equal, fingerprint=module.graph_fingerprint)
            def matches(name, graph):
                return neutral.matches_witness(graph, witnesses[name], digest,
                    bindings_current=bindings, payload_of=payload, equal=reps[name][1])
            # Rotate capture order between consumers; all captures are retained
            # during matched hit timings. RSS is contextual, not isolated size.
            for name in orders[2 * len(report["consumers"]) - 2]:
                before = mem()
                witnesses[name], timing = timed(lambda: capture(name))
                require(witnesses[name] is not None, "capture_unavailable:" + name)
                row["captures"][name] = {**timing, "rss_before": before, "rss_after": mem()}
                write(path, report)
            # Confirm the current neutral-callback baseline agrees with its
            # production consumer, not a replacement of that consumer.
            original = actual_capture(caller, digest)
            require(original is not None, "production_capture")
            require(original == witnesses["current"], "production_witness")
            for role, graph in (("caller", caller), ("owned", owned)):
                require(actual_match(graph, original, digest), "production_match")
                rr = {"role": role, "triplets": [], "fallbacks": [], "mutation": [], "warmup": []}
                row["roles"].append(rr)
                for name in reps:
                    ok, timing = timed(lambda: matches(name, graph))
                    require(ok is True, "warmup")
                    rr["warmup"].append({"name": name, **timing})
                for index, order in enumerate(orders):
                    triplet = {"index": index, "order": list(order), "measurements": {}}
                    for name in order:
                        ok, timing = timed(lambda: matches(name, graph))
                        require(ok is True, "hit:" + name)
                        triplet["measurements"][name] = {"accepted": ok, **timing}
                    rr["triplets"].append(triplet)
                    write(path, report)
                graph.nodes.reverse()
                try:
                    require(module.graph_fingerprint(graph) == digest, "reorder_identity")
                    for name in reps:
                        def miss_live():
                            require(matches(name, graph) is False, "reorder_hit:" + name)
                            return module.graph_fingerprint(graph) == digest
                        ok, timing = timed(miss_live)
                        require(ok is True, "reorder_fallback")
                        rr["fallbacks"].append({"name": name, "accepted": ok, "fallback_calls": 1, **timing})
                finally:
                    graph.nodes.reverse()
                node = graph.nodes[-1]
                old = node.metadata
                require("__p6f4e_probe__" not in old, "mutation_key_collision")
                node.metadata = {**old, "__p6f4e_probe__": "changed"}
                try:
                    for name in reps:
                        hit, timing = timed(lambda: matches(name, graph))
                        ok, fallback = timed(lambda: module.graph_fingerprint(graph) == digest)
                        require(hit is False and ok is False, "mutation_accepted:" + name)
                        rr["mutation"].append({"name": name, "hit": hit, "accepted": ok,
                                               "match": timing, "live": fallback, "fallback_calls": 1})
                finally:
                    node.metadata = old
                require(all(matches(name, graph) for name in reps), "restoration")
                rr["median_cpu"] = {name: statistics.median(t["measurements"][name]["cpu_seconds"]
                                      for t in rr["triplets"]) for name in reps}
                write(path, report)
            del original, owned
            witnesses.clear()
        require(identity.graph_fingerprint(caller) == digest, "final_digest")
        prior.prior.no_global_observer()
        report.update(status="completed", memory_after=mem())
    except BaseException as exc:
        report.update(status="error", error=type(exc).__name__ + ": " + str(exc))
        raise
    finally:
        if tools is not None:
            tools.close()
        write(path, report)
    return 0


def verify(report):
    names = {"current", "flat", "compact"}
    require(report["status"] == "completed" and report["source_commit"] == prior.SOURCE
            and report["source_tree"] == prior.TREE, "report_identity")
    require(set(report["semantic_gate"]) == names, "semantic_gate")
    require(all(x == {"comparisons": 770, "unsupported_capture": 13, "detachment": 2}
                for x in report["semantic_gate"].values()), "semantic_counts")
    require([c["consumer"] for c in report["consumers"]] == ["outer", "networkx", "general_native"], "consumers")
    orders = list(itertools.permutations(("current", "flat", "compact")))
    for row in report["consumers"]:
        require(set(row["captures"]) == names and [r["role"] for r in row["roles"]] == ["caller", "owned"], "coverage")
        for rr in row["roles"]:
            require([t["order"] for t in rr["triplets"]] == [list(x) for x in orders], "triplets")
            for t in rr["triplets"]:
                require(set(t["measurements"]) == names and all(m["accepted"] is True and m["cpu_seconds"] >= 0
                    and m["wall_seconds"] >= 0 for m in t["measurements"].values()), "timing")
            require({x["name"] for x in rr["fallbacks"]} == names and all(x["accepted"] and x["fallback_calls"] == 1
                    for x in rr["fallbacks"]), "fallbacks")
            require({x["name"] for x in rr["mutation"]} == names and all(x["hit"] is False and x["accepted"] is False
                    and x["fallback_calls"] == 1 for x in rr["mutation"]), "mutations")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--diagnostic", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--child", action="store_true")
    args = parser.parse_args()
    root, diagnostic, out = args.source.resolve(), args.diagnostic.resolve(), args.output.resolve()
    require(not out.is_relative_to(root) and not out.is_relative_to(diagnostic), "output_inside_checkout")
    out.mkdir(parents=True, exist_ok=True)
    prior.verify_source(root)
    prior.clean(diagnostic)
    for p, oid in PINS.items():
        prior.pin(diagnostic, p, oid)
    prior.pin(diagnostic, SCRIPT, git(diagnostic, "rev-parse", "HEAD:" + SCRIPT))
    if args.child:
        return child(root, out)
    report = {"schema": "oi10-p6f4e-envelope/v1", "status": "error",
              "source_commit": prior.SOURCE, "source_tree": prior.TREE,
              "diagnostic_commit": git(diagnostic, "rev-parse", "HEAD"),
              "diagnostic_tree": git(diagnostic, "rev-parse", "HEAD^{tree}"),
              "diagnostic_blob": git(diagnostic, "hash-object", SCRIPT),
              "script_sha256": sha(Path(__file__)), "harness_pins": PINS,
              "github_run_id": os.getenv("GITHUB_RUN_ID"), "github_run_attempt": os.getenv("GITHUB_RUN_ATTEMPT"),
              "github_workflow_sha": os.getenv("GITHUB_WORKFLOW_SHA"),
              "python": sys.version, "budget_seconds": 600, "production_changes": False,
              "runner_context": {"cpuinfo": monitor.read("/proc/cpuinfo"), "affinity": sorted(os.sched_getaffinity(0)),
                                 "meminfo": monitor.read("/proc/meminfo"), "kernel": os.uname().release}}
    try:
        with (out / "dependencies.txt").open("wb") as stream:
            subprocess.run([sys.executable, "-m", "pip", "freeze", "--all"], stdout=stream, check=True, timeout=60)
        monitor.self_test(out)
        argv = [sys.executable, "-B", "-u", str(Path(__file__).resolve()), "--source", str(root),
                "--diagnostic", str(diagnostic), "--output", str(out), "--child"]
        execution = monitor.monitored(argv, root, out / "execution.log", out / "resource_samples.jsonl", budget=600)
        report.update(status=execution["status"], execution=execution)
        samples = [json.loads(line) for line in (out / "resource_samples.jsonl").read_text().splitlines()]
        require(len(samples) == execution["resource_samples"] and samples, "samples")
        if execution["status"] == "passed":
            verify(prior.load(out / "representations.json"))
            report["finite_comparison_verified"] = True
        prior.verify_source(root)
        prior.clean(diagnostic)
    except Exception as exc:
        report.update(status="error", error=type(exc).__name__ + ": " + str(exc))
    finally:
        report["files"] = {p.name: {"sha256": sha(p), "size_bytes": p.stat().st_size}
                           for p in sorted(out.iterdir()) if p.is_file()
                           and p.name not in ("batch_report.json", "batch_report.sha256")}
        write(out / "batch_report.json", report)
        (out / "batch_report.sha256").write_text(sha(out / "batch_report.json") + "  batch_report.json\n")
        print(json.dumps({k: v for k, v in report.items() if k != "runner_context"}, sort_keys=True))
    return 0 if report["status"] == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
