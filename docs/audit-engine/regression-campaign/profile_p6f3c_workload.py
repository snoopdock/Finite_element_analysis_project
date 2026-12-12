"""P6f.3c: fixed source, external resource sampling, optional scoped phase attribution.

Linux runner only. Neither mode replaces fingerprint/witness functions or changes
the original M7.4 assertions. Monitored control invokes pytest directly; scoped
mode wraps a small set of methods in its detached child only.
"""
from __future__ import annotations

import argparse
from collections import Counter
from functools import wraps
import hashlib
import json
import os
from pathlib import Path
import resource
import signal
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

import profile_p6f3b_workload as prior

SCRIPT = "docs/audit-engine/regression-campaign/profile_p6f3c_workload.py"
PRIOR_BLOB = "b316ffd4eaeb8f899413f0cc5075df2ee71b08e4"
BUDGET = 600
INTERVAL = 5
require, git, sha, write, load = prior.require, prior.git, prior.sha, prior.write, prior.load


def read(path):
    try:
        return Path(path).read_text(encoding="utf-8").strip()
    except OSError:
        return None


def fields(text):
    return {} if text is None else dict(line.split(":", 1) for line in text.splitlines() if ":" in line)


def proc_sample(pid):
    base = Path("/proc") / str(pid)
    raw = read(base / "stat")
    if raw is None:
        return None
    # comm can contain spaces and parentheses: split after its final ')'.
    tail = raw[raw.rfind(")") + 2:].split()
    if len(tail) < 22:
        return None
    hz = os.sysconf("SC_CLK_TCK")
    status = fields(read(base / "status"))
    sched = read(base / "schedstat")
    sched = [int(x) for x in sched.split()] if sched else None
    return {"pid": pid, "start_ticks": int(tail[19]), "state": tail[0],
            "user_seconds": int(tail[11]) / hz, "system_seconds": int(tail[12]) / hz,
            "minor_faults": int(tail[7]), "major_faults": int(tail[9]),
            "rss_kib": int(tail[21]) * os.sysconf("SC_PAGE_SIZE") // 1024,
            "peak_rss": status.get("VmHWM", "").strip() or None,
            "threads": int(tail[17]), "schedstat_main_thread": sched,
            "allowed_cpus": status.get("Cpus_allowed_list", "").strip() or None,
            "voluntary_context_switches": status.get("voluntary_ctxt_switches", "").strip() or None,
            "involuntary_context_switches": status.get("nonvoluntary_ctxt_switches", "").strip() or None,
            "io": fields(read(base / "io"))}


def cgroup_locations():
    """Resolve process membership against actual mounted controller roots."""
    memberships = read("/proc/self/cgroup")
    mountinfo = read("/proc/self/mountinfo")
    result = []
    if not memberships or not mountinfo:
        return result
    for membership in memberships.splitlines():
        _, controllers, group = membership.split(":", 2)
        for line in mountinfo.splitlines():
            left, sep, right = line.partition(" - ")
            if not sep:
                continue
            ls, rs = left.split(), right.split()
            if len(ls) < 6 or len(rs) < 3 or rs[0] not in ("cgroup", "cgroup2"):
                continue
            wanted = set(controllers.split(",")) if controllers else set()
            if rs[0] == "cgroup2" and wanted:
                continue
            if rs[0] == "cgroup" and not (wanted & set(rs[2].split(","))):
                continue
            # Kernel mountinfo encodes whitespace/backslash in octal.
            def unescape(value):
                for a, b in (("\\040", " "), ("\\011", "\t"), ("\\012", "\n"), ("\\134", "\\")):
                    value = value.replace(a, b)
                return value
            root, mount = Path(unescape(ls[3])), Path(unescape(ls[4]))
            try:
                relative = Path(group).relative_to(root)
            except ValueError:
                continue
            location = mount / relative
            if location.is_dir():
                row = {"type": rs[0], "controllers": controllers, "path": str(location)}
                if row not in result:
                    result.append(row)
    return result


CGROUP_FILES = ("cpu.stat", "cpu.max", "cpu.pressure", "cpu.cfs_quota_us",
                "cpu.cfs_period_us", "cpuacct.usage", "cpuset.cpus.effective",
                "memory.current", "memory.peak", "memory.max", "memory.events",
                "memory.pressure", "memory.usage_in_bytes", "memory.max_usage_in_bytes",
                "memory.limit_in_bytes", "memory.failcnt", "io.pressure")


def resource_sample(pid, locations, started):
    stat = read("/proc/stat")
    return {"elapsed_seconds": time.monotonic() - started,
            "process": proc_sample(pid),
            "host_cpu_aggregate": stat.splitlines()[0] if stat else None,
            "host_loadavg": read("/proc/loadavg"),
            "host_cpu_pressure": read("/proc/pressure/cpu"),
            "host_memory_pressure": read("/proc/pressure/memory"),
            "host_io_pressure": read("/proc/pressure/io"),
            "cgroups": [{**row, "values": {name: read(Path(row["path"]) / name)
                                          for name in CGROUP_FILES}} for row in locations]}


def usage():
    x = resource.getrusage(resource.RUSAGE_CHILDREN)
    return {key: getattr(x, key) for key in ("ru_utime", "ru_stime", "ru_maxrss",
            "ru_minflt", "ru_majflt", "ru_nvcsw", "ru_nivcsw", "ru_inblock", "ru_oublock")}


def monitored(argv, root, log, samples, budget=BUDGET, interval=INTERVAL):
    """Same process-group deadline/cleanup as historical harness, with sampling."""
    started = time.monotonic()
    before = usage()
    locations = cgroup_locations()
    parent_cpu = time.process_time()
    count = errors = 0
    peak = None
    last_process = None
    status = "error"
    rc = None
    with log.open("wb") as stream, samples.open("w", encoding="utf-8") as trace:
        p = subprocess.Popen(argv, cwd=root, stdout=stream, stderr=subprocess.STDOUT,
                             start_new_session=True)
        try:
            while True:
                try:
                    row = resource_sample(p.pid, locations, started)
                    sample = row["process"]
                    if sample is not None:
                        last_process = sample
                        peak = max(peak or 0, sample["rss_kib"])
                except (OSError, ValueError, IndexError) as exc:
                    errors += 1
                    row = {"elapsed_seconds": time.monotonic() - started,
                           "sample_error": type(exc).__name__ + ": " + str(exc)}
                trace.write(json.dumps(row, sort_keys=True) + "\n")
                trace.flush()
                count += 1
                remaining = budget - (time.monotonic() - started)
                if remaining <= 0:
                    status = "timeout"
                    break
                try:
                    rc = p.wait(timeout=min(interval, remaining))
                    status = "passed" if rc == 0 else "failed"
                    break
                except subprocess.TimeoutExpired:
                    if time.monotonic() - started >= budget:
                        status = "timeout"
                        break
        finally:
            if status in ("timeout", "error"):
                try:
                    os.killpg(p.pid, signal.SIGTERM)
                except ProcessLookupError:
                    pass
                try:
                    p.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    pass
                try:
                    os.killpg(p.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                p.wait()
                if status == "timeout":
                    stream.write(b"\nBATCH TIMEOUT: process group terminated\n")
    after = usage()
    delta = {k: after[k] - before[k] for k in before if k != "ru_maxrss"}
    # RUSAGE_CHILDREN maxrss is a historical maximum, not a subtractable counter.
    return {"argv": argv, "status": status, "exit_code": rc,
            "elapsed_seconds": time.monotonic() - started, "budget_seconds": budget,
            "resource_samples": count, "sample_errors": errors,
            "sample_interval_seconds": interval, "sampled_process_peak_rss_kib": peak,
            "last_process_sample": last_process, "child_usage_delta": delta,
            "children_maxrss_before_kib": before["ru_maxrss"],
            "children_maxrss_after_kib": after["ru_maxrss"],
            "supervisor_cpu_seconds": time.process_time() - parent_cpu,
            "cgroup_locations": locations}


class PhaseObserver:
    """Only coarse boundaries; no recursive leaf instrumentation."""
    def __init__(self, path):
        self.path = path
        self.start = time.monotonic()
        self.cpu_start = time.process_time()
        self.stack = []
        self.rows = {}
        self.phases = []
        self.patches = []
        self.last = self.start
        self.seq = 0
        self.status = "running"

    def checkpoint(self):
        now, cpu = time.monotonic(), time.process_time()
        self.seq += 1
        write(self.path, {"schema": "oi10-p6f3c-phase/v1", "status": self.status,
            "sequence": self.seq, "elapsed_seconds": now - self.start,
            "process_cpu_seconds": cpu - self.cpu_start,
            "phases": self.phases, "guards": list(self.rows.values()),
            "in_flight": [{"key": row["key"], "wall_seconds": now - start,
                           "cpu_seconds": cpu - cstart} for row, start, cstart in self.stack],
            "wrapped_methods": [label for _, _, _, _, label in self.patches]})

        self.last = now

    def install(self, cls, method, kind):
        original = cls.__dict__.get(method)
        require(callable(original), "missing_original:" + cls.__name__ + "." + method)
        label = cls.__module__ + "." + cls.__name__ + "." + method
        observer = self

        @wraps(original)
        def wrapper(instance, *args, **kwargs):
            now, cpu = time.monotonic(), time.process_time()
            if kind == "phase":
                query = args[0] if method == "execute" and args else kwargs.get("query")
                query_id = getattr(query, "query_id", None)
                backend = getattr(instance, "traversal_backend", kwargs.get("traversal_backend",
                                  kwargs.get("graph_backend", "unattributed")))
                entry = {"label": label, "query_id": query_id, "backend": str(backend),
                         "start_seconds": now - observer.start, "start_cpu_seconds": cpu - observer.cpu_start,
                         "status": "in_flight"}
                observer.phases.append(entry)
                observer.checkpoint()
                try:
                    value = original(instance, *args, **kwargs)
                except BaseException as exc:
                    entry.update(status="raised", exception_type=type(exc).__name__)
                    raise
                else:
                    entry["status"] = "returned"
                    return value
                finally:
                    entry.update(end_seconds=time.monotonic() - observer.start,
                                 end_cpu_seconds=time.process_time() - observer.cpu_start,
                                 backend=str(getattr(instance, "traversal_backend", backend)))
                    observer.checkpoint()
            active = next((p for p in reversed(observer.phases) if p["status"] == "in_flight"), None)
            query_id = active["query_id"] if active else None
            backend = active["backend"] if active else "construction_or_other"
            boundary = args[0] if args and type(args[0]) is str and method.startswith("_assert") else (
                kwargs.get("boundary", kwargs.get("error_code", "-")) if method.startswith("_assert") else "-")
            parent = observer.stack[-1][0]["key"][2] if observer.stack else "-"
            key = (backend, query_id or "-", label, str(boundary), parent)
            row = observer.rows.setdefault(key, {"key": list(key), "calls": 0, "returns": 0,
                                                "raises": 0, "wall_seconds": 0.0, "cpu_seconds": 0.0})
            row["calls"] += 1
            observer.stack.append((row, now, cpu))
            if now - observer.last >= 10:
                observer.checkpoint()
            try:
                result = original(instance, *args, **kwargs)
            except BaseException:
                row["raises"] += 1
                raise
            else:
                row["returns"] += 1
                return result
            finally:
                row["wall_seconds"] += time.monotonic() - now
                row["cpu_seconds"] += time.process_time() - cpu
                observer.stack.pop()
                if time.monotonic() - observer.last >= 10:
                    observer.checkpoint()

        setattr(cls, method, wrapper)
        self.patches.append((cls, method, original, wrapper, label))

    def restore(self):
        for cls, method, original, wrapper, _ in reversed(self.patches):
            require(cls.__dict__[method] is wrapper, "wrapped_binding_replaced")
            setattr(cls, method, original)

    def verify(self):
        active = Counter(tuple(row["key"]) for row, _, _ in self.stack)
        for key, row in self.rows.items():
            require(row["calls"] == row["returns"] + row["raises"] + active[key],
                    "guard_count_balance")


def phase_child(root, out, backend):
    os.chdir(root)
    sys.path.insert(0, str(root))
    from audit_engine.semantic_audit.ae32b.evidence_tools import RepositoryEvidenceTools
    from audit_engine.semantic_audit.graph.analysis.engine import GraphAnalysisEngine
    from audit_engine.semantic_audit.graph.backend import networkx_traversal as nx
    from audit_engine.semantic_audit.graph.backend import adapter_traversal as native
    from audit_engine.semantic_audit.graph.analysis import identity
    from graph_engine.model import snapshot_integrity as neutral
    import pytest
    prior.no_global_observer()
    bindings = (nx.graph_fingerprint, nx._p6e_matches, nx._p6e_capture, nx._p6e_equal,
                identity.graph_fingerprint, neutral.capture_witness, neutral.matches_witness)
    observer = PhaseObserver(out / "phases.json")
    observer.checkpoint()
    try:
        for cls, name in ((RepositoryEvidenceTools, "__init__"),
                          (GraphAnalysisEngine, "__init__"), (GraphAnalysisEngine, "execute")):
            observer.install(cls, name, "phase")
        observer.install(GraphAnalysisEngine, "_assert_snapshot_unchanged", "guard")
        for cls, names in (
            (nx.NetworkXGraphTraversalEngine, ("_assert_source_unchanged", "_verify_projection",
                                               "_build_adjacency", "_candidate_edges", "walk")),
            (native.NativeAdapterGraphTraversalEngine, ("_assert_source_unchanged", "_build_adjacency",
                                                        "_candidate_edges", "walk"))):
            for name in names:
                observer.install(cls, name, "guard")
        observer.checkpoint()
        code = int(pytest.main(pytest_args(backend, out)))
        prior.no_global_observer()
        require(bindings == (nx.graph_fingerprint, nx._p6e_matches, nx._p6e_capture, nx._p6e_equal,
                identity.graph_fingerprint, neutral.capture_witness, neutral.matches_witness),
                "identity_bindings_changed")
        observer.verify()
        require(not observer.stack and not any(p["status"] == "in_flight" for p in observer.phases),
                "active_phase_after_test")
        if code == 0:
            progress = Counter((p["backend"], p["status"]) for p in observer.phases if p["query_id"])
            require(progress[(backend, "returned")] == 4 and progress[("reference", "returned")] == 4,
                    "query_progress_missing")
            require(any(r["key"][0] == backend and r["key"][2].endswith("._assert_source_unchanged")
                        and r["returns"] > 0 for r in observer.rows.values()), "native_guard_missing")
        observer.status = "completed" if code == 0 else "failed"
        return code
    except BaseException:
        observer.status = "error"
        raise
    finally:
        observer.restore()
        observer.checkpoint()


def pytest_args(backend, out):
    return [prior.nodeid(backend), "-s", "-vv", "-ra", "--tb=short", "-o",
            "faulthandler_timeout=0", "-o", "junit_family=xunit1", "--junitxml", str(out / "results.xml")]


def verify_phase(path):
    p = load(path)
    require(p["schema"] == "oi10-p6f3c-phase/v1", "phase_schema")
    active = Counter(tuple(r["key"]) for r in p["in_flight"])
    keys = [tuple(r["key"]) for r in p["guards"]]
    require(len(keys) == len(set(keys)) and set(active) <= set(keys), "phase_row_identity")
    for row in p["guards"]:
        require(row["calls"] == row["returns"] + row["raises"] + active[tuple(row["key"])]
                and row["wall_seconds"] >= 0 and row["cpu_seconds"] >= 0, "phase_counts")
    return p


def self_test(out):
    from types import SimpleNamespace
    class Trial:
        traversal_backend = "synthetic"
        def execute(self, query):
            return self.guard(query.fail)
        def guard(self, fail):
            if fail:
                raise marker
            return 7
    marker = ValueError("original")
    originals = Trial.execute, Trial.guard
    observer = PhaseObserver(out / "selftest_phases.json")
    observer.install(Trial, "execute", "phase")
    observer.install(Trial, "guard", "guard")
    try:
        require(Trial().execute(SimpleNamespace(query_id="q", fail=False)) == 7, "forward_value")
        try:
            Trial().execute(SimpleNamespace(query_id="q", fail=True))
        except ValueError as exc:
            require(exc is marker, "exception_identity")
        else:
            raise RuntimeError("suppressed_exception")
        observer.verify()
        require(len(observer.rows) == 1 and next(iter(observer.rows.values()))["calls"] == 2,
                "synthetic_count")
    finally:
        observer.restore()
        observer.status = "completed"
        observer.checkpoint()
    require((Trial.execute, Trial.guard) == originals and not observer.stack, "restore")
    verify_phase(observer.path)
    # Separate finite synthetic processes; no production workload or additional retry.
    good = monitored([sys.executable, "-c", "sum(range(10000))"], out,
                     out / "selftest_pass.log", out / "selftest_pass.jsonl", budget=5, interval=.05)
    bad = monitored([sys.executable, "-c", "import time; time.sleep(20)"], out,
                    out / "selftest_timeout.log", out / "selftest_timeout.jsonl", budget=.2, interval=.05)
    require(good["status"] == "passed" and bad["status"] == "timeout"
            and good["resource_samples"] >= 1 and bad["resource_samples"] >= 1,
            "synthetic_supervisor")
    write(out / "selftest.json", {"status": "passed", "pass": good, "timeout": bad})


def supervise(root, diagnostic, out, mode, backend):
    prior.source_check(root)
    require(git(diagnostic, "rev-parse", "HEAD:" + prior.SCRIPT) == PRIOR_BLOB
            and git(diagnostic, "hash-object", prior.SCRIPT) == PRIOR_BLOB, "prior_harness_blob")
    require(not git(diagnostic, "status", "--porcelain", "--untracked-files=no"), "diagnostic_dirty")
    report = {"schema": "oi10-r4c3-p6f3c-envelope/v1", "status": "error",
              "qualification": "diagnostic_only_not_promotion", "mode": mode, "backend": backend,
              "source_commit": prior.SOURCE, "source_tree": prior.TREE,
              "workload_blob": prior.WORKLOAD_BLOB, "neutral_blob": prior.NEUTRAL_BLOB,
              "networkx_blob": prior.NETWORKX_BLOB, "diagnostic_commit": git(diagnostic, "rev-parse", "HEAD"),
              "diagnostic_tree": git(diagnostic, "rev-parse", "HEAD^{tree}"),
              "diagnostic_blob": git(diagnostic, "hash-object", SCRIPT),
              "script_sha256": sha(Path(__file__)), "prior_harness_blob": PRIOR_BLOB,
              "github_run_id": os.getenv("GITHUB_RUN_ID"), "github_run_attempt": os.getenv("GITHUB_RUN_ATTEMPT"),
              "github_workflow_sha": os.getenv("GITHUB_WORKFLOW_SHA"),
              "python": sys.version, "execution_budget_seconds": BUDGET, "global_profile": False,
              "method_wrappers": mode == "scoped", "nodeid": prior.nodeid(backend),
              "runner_context": {"cpu_count": os.cpu_count(), "affinity": sorted(os.sched_getaffinity(0)),
                  "cpuinfo": read("/proc/cpuinfo"), "meminfo": read("/proc/meminfo"),
                  "cgroup_membership": read("/proc/self/cgroup"),
                  "kernel": os.uname().release, "clock_ticks": os.sysconf("SC_CLK_TCK")}}
    try:
        with (out / "dependencies.txt").open("wb") as stream:
            subprocess.run([sys.executable, "-m", "pip", "freeze", "--all"], stdout=stream,
                           stderr=subprocess.STDOUT, check=True, timeout=60)
        # Reuse the previously qualified exact collection supervisor, not the workload.
        import importlib.util
        spec = importlib.util.spec_from_file_location("p6_harness",
                       root / "docs/audit-engine/regression-campaign/run_p6_batch.py")
        harness = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(harness)
        self_test(out)
        collect = harness.run_command([sys.executable, "-m", "pytest", prior.nodeid(backend),
                                       "--collect-only", "-q"], root, out / "collection.log", 180)
        report["collection"] = collect
        nodes = [line for line in (out / "collection.log").read_text().splitlines()
                 if line.startswith("tests/") and "::" in line]
        require(collect["status"] == "passed" and nodes == [prior.nodeid(backend)], "exact_collection")
        write(out / "collected_nodeids.json", nodes)
        common = [sys.executable, "-B", "-X", "faulthandler"]
        argv = (common + ["-m", "pytest"] + pytest_args(backend, out) if mode == "control" else
                common + ["-u", str(Path(__file__).resolve()), "--action", "child",
                          "--source", str(root), "--output", str(out), "--backend", backend, "--mode", mode])
        execution = monitored(argv, root, out / "execution.log", out / "resource_samples.jsonl")
        report.update(execution=execution, status=execution["status"])
        rows = [json.loads(line) for line in (out / "resource_samples.jsonl").read_text().splitlines()]
        require(len(rows) == execution["resource_samples"] and rows, "sample_count")
        require(all(a["elapsed_seconds"] <= b["elapsed_seconds"] for a, b in zip(rows, rows[1:])),
                "sample_order")
        process_rows = [r["process"] for r in rows if r.get("process") is not None]
        require(process_rows and len({(r["pid"], r["start_ticks"]) for r in process_rows}) == 1,
                "sample_process_identity")
        report["process_samples_available"] = len(process_rows)
        if mode == "scoped":
            if (out / "phases.json").is_file():
                phases = verify_phase(out / "phases.json")
                report["phase_status"] = phases["status"]
                if execution["status"] == "passed":
                    require(phases["status"] == "completed" and not phases["in_flight"], "phase_incomplete")
            else:
                require(execution["status"] != "passed", "phase_missing")
                report["phase_status"] = "absent"
        xml = out / "results.xml"
        report["junit_counts"] = None
        if xml.is_file():
            cases = list(ET.parse(xml).iter("testcase"))
            require(len(cases) == 1 and cases[0].get("file") == prior.WORKLOAD
                    and cases[0].get("name") == prior.nodeid(backend).split("::")[1], "junit_identity")
            report["junit_counts"] = {"testcase_elements": len(cases),
                "failures": sum(c.find("failure") is not None for c in cases),
                "errors": sum(c.find("error") is not None for c in cases),
                "skipped": sum(c.find("skipped") is not None for c in cases)}
        if execution["status"] == "passed":
            require(report["junit_counts"] == {"testcase_elements": 1, "failures": 0, "errors": 0,
                                                "skipped": 0}, "workload_junit")
            report["workload_summary"] = prior.workload_summary(out / "execution.log", backend)
            report["original_parity_assertions_passed"] = True
        prior.source_check(root)
        require(not git(diagnostic, "status", "--porcelain", "--untracked-files=no"), "diagnostic_changed")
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
        print(json.dumps({k: v for k, v in report.items() if k != "runner_context"}, sort_keys=True), flush=True)
        for name in ("execution.log", "phases.json"):
            if (out / name).is_file():
                print(name + " tail:\n" + (out / name).read_text(errors="replace")[-24000:], flush=True)
    return 0 if report["status"] == "passed" else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--action", choices=("supervise", "child"), required=True)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--diagnostic", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--mode", choices=("control", "scoped"), required=True)
    parser.add_argument("--backend", choices=prior.BACKENDS, required=True)
    a = parser.parse_args()
    root, out = a.source.resolve(), a.output.resolve()
    require(not out.is_relative_to(root), "output_inside_source")
    out.mkdir(parents=True, exist_ok=True)
    prior.source_check(root)
    if a.action == "child":
        require(a.mode == "scoped", "control_requires_supervisor")
        return phase_child(root, out, a.backend)
    require(a.diagnostic is not None, "diagnostic_required")
    diagnostic = a.diagnostic.resolve()
    require(not out.is_relative_to(diagnostic), "output_inside_diagnostic")
    return supervise(root, diagnostic, out, a.mode, a.backend)


if __name__ == "__main__":
    raise SystemExit(main())
