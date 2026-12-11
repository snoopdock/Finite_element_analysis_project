"""P6 source-pinned diagnostic batch runner; never promotes a validation result.

Run from the control checkout against an untouched, separate historical source.
Only the standard library is needed by this harness. Pytest and dependencies
are installed in the job. No network calls, credentials or repository writes.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import xml.etree.ElementTree as ET


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def write_json(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n", encoding="utf-8")


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args])


def tracked_modules(root):
    modules = {}
    for entry in git(root, "ls-tree", "-r", "-z", "--full-tree", "HEAD").split(b"\0"):
        if not entry:
            continue
        meta, rawpath = entry.split(b"\t", 1)
        mode, kind, oid = meta.decode().split()
        path = rawpath.decode()
        name = Path(path).name
        if kind == "blob" and path.startswith("tests/") and path.endswith(".py") and (
                name.startswith("test_") or name.endswith("_test.py")):
            modules[path] = oid
    return modules


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def run_command(argv, root, log, timeout):
    start = time.monotonic()
    with log.open("wb") as stream:
        process = subprocess.Popen(argv, cwd=root, stdout=stream, stderr=subprocess.STDOUT,
                                   start_new_session=True)
        try:
            rc = process.wait(timeout=timeout)
            status = "passed" if rc == 0 else "failed"
        except subprocess.TimeoutExpired:
            status = "timeout"
            try:
                os.killpg(process.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                pass
            # Kill remaining descendants even if the group leader exited.
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            process.wait()
            rc = None
            stream.write(b"\nBATCH TIMEOUT: process group terminated\n")
    return {"argv": argv, "status": status, "exit_code": rc,
            "elapsed_seconds": round(time.monotonic() - start, 3)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--variant", choices=("baseline", "candidate"), required=True)
    parser.add_argument("--batch", required=True)
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--graph2-split", type=Path, help="Pinned P6b graph-2 sub-batch manifest")
    args = parser.parse_args()
    root = args.source.resolve()
    out = args.evidence.resolve()
    out.mkdir(parents=True, exist_ok=True)
    require(not out.is_relative_to(root), "evidence_inside_source")
    report = {"schema": "oi10-r4c3-p6-batch-result/v1", "status": "error",
              "qualification": "diagnostic_only_not_promotion",
              "variant": args.variant, "batch": args.batch,
              "github_run_id": os.getenv("GITHUB_RUN_ID"),
              "github_run_attempt": os.getenv("GITHUB_RUN_ATTEMPT"),
              "github_workflow_sha": os.getenv("GITHUB_WORKFLOW_SHA"),
              "python": sys.version, "plan_sha256": sha(args.plan),
              "runner_sha256": sha(Path(__file__)),
              "source_commit": git(root, "rev-parse", "HEAD").decode().strip(),
              "source_tree": git(root, "rev-parse", "HEAD^{tree}").decode().strip()}
    try:
        plan = json.loads(args.plan.read_bytes())
        require(plan["schema"] == "oi10-r4c3-p6-paired/v1", "plan_schema")
        source = plan["sources"][args.variant]
        require(report["source_commit"] == source["commit"] and
                report["source_tree"] == source["tree"], "source_identity")
        require(not git(root, "status", "--porcelain", "--untracked-files=no"),
                "source_not_clean")
        modules = tracked_modules(root)
        require(modules == source["modules"], "module_blob_inventory")
        targets = source["targets"]
        batches = plan["deferred_batches"]
        deferred = [p for paths in batches.values() for p in paths]
        require(len(targets) == len(set(targets)) and len(deferred) == len(set(deferred))
                and not (set(targets) & set(deferred))
                and set(targets) | set(deferred) == set(modules), "partition")
        graph2 = None
        nodeid = None
        extra = []
        timeout = plan["execution_timeout_seconds"]
        if args.graph2_split is not None:
            graph2 = json.loads(args.graph2_split.read_bytes())
            require(graph2["schema"] == "oi10-r4c3-p6b-graph2/v1"
                    and graph2["original_plan_sha256"] == report["plan_sha256"],
                    "graph2_manifest_binding")
            require(not os.getenv("PYTEST_ADDOPTS") and not os.getenv("AE32C_M74_BACKEND"),
                    "unexpected_selection_override")
            parts = graph2["batches"]
            workload = graph2["workload_module"]
            backends = ("networkx", "scipy", "igraph", "graph-tool", "snap")
            require(set(parts) == {"before", "after", *backends}
                    and parts["before"]["paths"] + [workload] + parts["after"]["paths"]
                    == batches["graph-2"]
                    and modules[workload] == graph2["workload_blob"],
                    "graph2_partition")
            require(all(parts[b]["paths"] == [workload] and parts[b]["nodeid"] ==
                    workload + "::test_m74_full_repository_source_derived_task_campaign[" + b + "]"
                    and parts[b]["expected_count"] == 1 for b in backends)
                    and all(parts[b]["nodeid"] is None for b in ("before", "after"))
                    and sum(p["expected_count"] for p in parts.values())
                    == graph2["original_collection_count"] == 729, "graph2_node_partition")
            part = parts[args.batch]
            selected = part["paths"]
            nodeid = part["nodeid"]
            timeout = part["timeout_seconds"]
            require(timeout == (600 if nodeid else 1500)
                    and graph2["faulthandler_timeout_seconds"] == 60, "graph2_limits")
            extra = ["-o", "faulthandler_timeout=60"]
            if nodeid:
                extra += ["-s"]
            report["graph2_split"] = {"manifest_sha256": sha(args.graph2_split),
                "expected_count": part["expected_count"],
                "expected_nodeids_sha256": part["nodeids_sha256"],
                "nodeid": nodeid, "execution_timeout_seconds": timeout,
                "pytest_extra_args": extra}
        else:
            selected = targets if args.batch == "targeted" else batches[args.batch]
        require(bool(selected) and all((root / p).is_file() for p in selected),
                "batch_paths")
        report["selected_paths"] = selected
        report["selected_blob_sha1"] = {p: modules[p] for p in selected}
        report["tracked_named_modules"] = len(modules)
        report["requirements_sha256"] = sha(root / "requirements.txt")
        report["pyproject_sha256"] = sha(root / "pyproject.toml")
        # No source overlays or profile injection; record actual dependencies.
        with (out / "dependencies.txt").open("wb") as f:
            subprocess.run([sys.executable, "-m", "pip", "freeze", "--all"],
                           stdout=f, stderr=subprocess.STDOUT, check=True, timeout=60)
        argv = [sys.executable, "-m", "pytest", *(selected if nodeid is None else [nodeid])]
        collect = run_command(argv + ["--collect-only", "-q"], root,
                              out / "collection.log", plan["collection_timeout_seconds"])
        report["collection"] = collect
        lines = (out / "collection.log").read_text(encoding="utf-8", errors="replace").splitlines()
        nodes = [line for line in lines if line.startswith("tests/") and "::" in line
                 and line.split("::", 1)[0] in selected]
        write_json(out / "collected_nodeids.json", nodes)
        report["collected_nodeids"] = len(nodes)
        report["collected_modules"] = sorted({n.split("::", 1)[0] for n in nodes})
        report["modules_without_reported_nodeids"] = sorted(set(selected) - set(report["collected_modules"]))
        if collect["status"] != "passed":
            report["status"] = "collection_" + collect["status"]
            return 1
        require(bool(nodes) and len(nodes) == len(set(nodes)), "nodeid_inventory")
        if graph2 is not None:
            digest = hashlib.sha256(("\n".join(sorted(nodes)) + "\n").encode("utf-8")).hexdigest()
            report["graph2_split"]["actual_nodeids_sha256"] = digest
            require(len(nodes) == part["expected_count"] and digest == part["nodeids_sha256"],
                    "graph2_collected_identity_mismatch")
            if nodeid:
                require(nodes == [nodeid], "graph2_exact_nodeid")
        # Verbose per-item progress is useful even if the job is terminated
        # before pytest can finalize JUnit. No fail-fast or skip filtering.
        run = run_command(argv + extra + ["-vv", "-ra", "--tb=short", "--durations=20",
            "-o", "junit_family=xunit1", "--junitxml", str(out / "results.xml")],
            root, out / "execution.log", timeout)
        report["execution"] = run
        xml = out / "results.xml"
        if xml.is_file():
            tree = ET.parse(xml)
            cases = list(tree.iter("testcase"))
            report["junit_counts"] = {
                "testcase_elements": len(cases),
                "failures": sum(c.find("failure") is not None for c in cases),
                "errors": sum(c.find("error") is not None for c in cases),
                "skipped": sum(c.find("skipped") is not None for c in cases),
            }
        else:
            report["junit_counts"] = None
        report["tracked_source_status_after"] = git(
            root, "status", "--porcelain", "--untracked-files=no").decode()
        report["status"] = run["status"]
        if run["status"] == "passed":
            require(xml.is_file() and report["junit_counts"]["testcase_elements"] > 0
                    and report["junit_counts"]["failures"] == 0
                    and report["junit_counts"]["errors"] == 0, "missing_or_failed_junit")
            # A green process is not proof every named module was collected.
            if report["modules_without_reported_nodeids"] or report["tracked_source_status_after"]:
                report["status"] = "coverage_or_source_residual"
        if graph2 is not None and report["status"] == "passed":
            require(report["junit_counts"]["testcase_elements"] == len(nodes), "graph2_junit_count")
            if report["junit_counts"]["skipped"] == len(nodes):
                report["status"] = "all_cases_skipped"
        return 0 if report["status"] == "passed" else 1
    except Exception as exc:
        report["status"] = "error"
        report["error"] = type(exc).__name__ + ": " + str(exc)
        return 1
    finally:
        report["files"] = {p.name: {"sha256": sha(p), "size_bytes": p.stat().st_size}
                           for p in sorted(out.iterdir()) if p.is_file()
                           and p.name not in ("batch_report.json", "batch_report.sha256")}
        path = out / "batch_report.json"
        write_json(path, report)
        (out / "batch_report.sha256").write_text(
            sha(path) + "  batch_report.json\n", encoding="ascii")
        print(json.dumps({k: report.get(k) for k in (
            "variant", "batch", "source_commit", "status", "error", "collected_nodeids",
            "junit_counts")}, sort_keys=True), flush=True)
        for name in ("collection.log", "execution.log"):
            p = out / name
            if p.is_file():
                with p.open("rb") as f:
                    f.seek(max(0, p.stat().st_size - 12000))
                    print(name + " tail:\n" + f.read().decode("utf-8", errors="replace"))


if __name__ == "__main__":
    sys.exit(main())
