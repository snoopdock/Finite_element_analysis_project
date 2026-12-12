"""P6f.1: source-pinned, observational guard-cost attribution.

No production binding, source file, workload selection, or guard is replaced.
A supervising process imposes the unchanged 600 second execution budget.
Inclusive timings include profiler overhead and overlap. Recursive witness
comparison and JSON leaf calls are deliberately not timed individually.
"""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter

SOURCE_COMMIT = "d5e1407a16d95b1dc078e56eafa34f7e8283e65b"
SOURCE_TREE = "09e1532412248dc316ae1b52df6fc495979433fa"
WORKLOAD = "tests/semantic_graph/test_m74_full_repository_task_campaign.py"
WORKLOAD_BLOB = "d5a616f9db751bd7b6221aeed8fdefee670cbafb"
GRAPH = "audit_engine/semantic_audit/graph/"
TARGETS = {
    "analysis/identity.py": {"graph_fingerprint", "_sort_graph_records"},
    "analysis/engine.py": {"_assert_snapshot_unchanged", "execute"},
    "analysis/traversal.py": {"walk", "context_edges"},
    "backend/networkx_traversal.py": {
        "_p6e_capture", "_p6e_matches", "_p6e_plain_payload", "_p6e_freeze",
        "_p6e_equal", "_p6e_original_bindings", "_assert_source_unchanged",
        "_verify_projection", "_build_adjacency", "_candidate_edges", "walk",
        "context_edges",
    },
    "backend/adapter_traversal.py": {
        "_assert_source_unchanged", "_verify_projection", "_build_adjacency",
        "_candidate_edges", "walk", "context_edges",
    },
}
WITNESS_CHILDREN = {"_p6e_plain_payload", "_p6e_freeze", "_p6e_equal",
                    "_p6e_original_bindings"}


def require(condition, reason):
    if not condition:
        raise RuntimeError(reason)


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args]).decode().strip()


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_identity(root):
    require(git(root, "rev-parse", "HEAD") == SOURCE_COMMIT, "source_commit")
    require(git(root, "rev-parse", "HEAD^{tree}") == SOURCE_TREE, "source_tree")
    require(git(root, "rev-parse", "HEAD:" + WORKLOAD) == WORKLOAD_BLOB,
            "workload_blob")
    require(not git(root, "status", "--porcelain", "--untracked-files=no"),
            "tracked_source_not_clean")


def nodeid(backend):
    return WORKLOAD + "::test_m74_full_repository_source_derived_task_campaign[" + backend + "]"


class Observer:
    def __init__(self, root, output, report):
        self.root = root
        self.output = output
        self.report = report
        self.permitted = {str(root / GRAPH / path): (path, names)
                          for path, names in TARGETS.items()}
        self.names = frozenset().union(*TARGETS.values())
        self.active = {}
        self.rows = {}
        self.progress = []
        self.started = self.last = perf_counter()
        self.sequence = 0

    def checkpoint(self):
        now = perf_counter()
        self.sequence += 1
        self.report.update({
            "checkpoint_sequence": self.sequence,
            "elapsed_seconds": now - self.started,
            "methods": sorted(self.rows.values(), key=lambda row: (
                row["method"], row["caller"], row["backend"], row["boundary"],
                row["graph_role"], row["witness_state"])),
            "query_progress": self.progress,
            "in_flight": [
                {"method": row["method"], "caller": row["caller"],
                 "backend": row["backend"], "boundary": row["boundary"],
                 "graph_role": row["graph_role"], "witness_state": row["witness_state"],
                 "elapsed_seconds": now - start}
                for row, start, _ in self.active.values()
            ],
        })
        tmp = self.output.with_suffix(self.output.suffix + ".tmp")
        tmp.write_text(json.dumps(self.report, sort_keys=True, indent=2) + "\n",
                       encoding="utf-8")
        os.replace(tmp, self.output)
        self.last = now

    def location(self, frame):
        if frame is None:
            return "<none>"
        filename = frame.f_code.co_filename
        prefix = str(self.root) + os.sep
        if filename.startswith(prefix):
            return filename[len(prefix):] + ":" + frame.f_code.co_name
        return "<external>:" + frame.f_code.co_name

    def row(self, frame, path, name):
        parent = frame.f_back
        # Root witness helpers are attributed to their real capture/match parent.
        graph_frame = parent if name in WITNESS_CHILDREN else frame
        owner_frame = graph_frame
        if name == "graph_fingerprint" or graph_frame.f_code.co_name in (
                "_p6e_capture", "_p6e_matches"):
            owner_frame = graph_frame.f_back
        owner_locals = owner_frame.f_locals if owner_frame is not None else {}
        owner = owner_locals.get("self")
        owner_filename = owner_frame.f_code.co_filename if owner_frame is not None else ""
        backend = "unattributed"
        if owner_filename.endswith(GRAPH + "analysis/engine.py"):
            backend = vars(owner).get("traversal_backend", "unattributed") if owner is not None else "unattributed"
        elif owner_filename.endswith(GRAPH + "backend/networkx_traversal.py"):
            backend = "networkx"
        elif owner_filename.endswith(GRAPH + "backend/adapter_traversal.py"):
            backend = self.report["backend"]
        elif owner_filename.endswith(GRAPH + "analysis/traversal.py"):
            backend = "reference_or_inherited"
        if type(backend) is not str:
            backend = "unattributed"
        boundary = owner_locals.get("boundary", owner_locals.get("error_code", "-"))
        if type(boundary) is not str:
            boundary = "-"
        role = "-"
        graph = graph_frame.f_locals.get("graph")
        if graph is not None and owner is not None and backend != "unattributed":
            # Only inspect the known engine instances; avoid arbitrary
            # application-object property getters at unrelated digest sites.
            owner_dict = vars(owner)
            caller = graph is owner_dict.get("_caller_graph")
            owned = graph is owner_dict.get("graph")
            role = ("both" if caller and owned else "caller" if caller
                    else "owned" if owned else "other")
        witness_state = "-"
        if graph_frame.f_code.co_name == "_p6e_matches":
            witness_state = ("absent" if graph_frame.f_locals.get("captured") is None
                             else "present")
        key = (GRAPH + path + ":" + name, self.location(parent), backend,
               boundary, role, witness_state)
        if key not in self.rows:
            self.rows[key] = dict(zip(
                ("method", "caller", "backend", "boundary", "graph_role", "witness_state"), key),
                calls=0, returns=0, inclusive_seconds=0.0, outcomes={})
        return self.rows[key]

    def profile(self, frame, event, arg):
        if event != "call" and event != "return":
            return
        code = frame.f_code
        name = code.co_name
        if name not in self.names:
            return
        permitted = self.permitted.get(code.co_filename)
        if permitted is None or name not in permitted[1]:
            return
        if event == "call":
            if name in WITNESS_CHILDREN:
                parent = frame.f_back
                # Do not count recursive helpers or generator descendants.
                if (parent is None or parent.f_code.co_filename != code.co_filename
                        or parent.f_code.co_name not in ("_p6e_capture", "_p6e_matches")):
                    return
            row = self.row(frame, permitted[0], name)
            now = perf_counter()
            row["calls"] += 1
            query = None
            if name == "execute":
                query_id = getattr(frame.f_locals.get("query"), "query_id", None)
                query = {"backend": row["backend"], "query_id": query_id,
                         "started_seconds": now - self.started, "status": "in_flight"}
                self.progress.append(query)
            self.active[id(frame)] = (row, now, query)
        else:
            item = self.active.pop(id(frame), None)
            if item is None:
                return
            row, started, query = item
            now = perf_counter()
            row["returns"] += 1
            row["inclusive_seconds"] += now - started
            if name in ("_p6e_matches", "_p6e_equal", "_p6e_original_bindings"):
                outcome = ("true" if arg is True else "false" if arg is False
                           else "none_or_exception" if arg is None else "unexpected")
            elif name == "_p6e_capture":
                outcome = ("captured" if type(arg) is tuple else
                           "none_or_exception" if arg is None else "unexpected")
            elif name == "_p6e_plain_payload":
                outcome = ("eligible_payload" if type(arg) is dict else
                           "unsupported" if arg is frame.f_globals.get("_P6E_UNSUPPORTED")
                           and arg is not None else "none_or_exception" if arg is None
                           else "unexpected")
            elif name == "graph_fingerprint":
                outcome = ("digest_returned" if type(arg) is str else
                           "none_or_exception" if arg is None else "unexpected")
            elif name == "_p6e_freeze":
                outcome = ("frozen" if type(arg) is tuple else
                           "none_or_exception" if arg is None else "unexpected")
            else:
                outcome = "none_or_exception" if arg is None else "value_returned"
            counts = row["outcomes"]
            counts[outcome] = counts.get(outcome, 0) + 1
            if query is not None:
                query.update(status="returned_value" if arg is not None else "none_or_exception",
                             returned_seconds=now - self.started)
        if now - self.last >= 10:
            self.checkpoint()

    def reconcile(self):
        in_flight = Counter(id(row) for row, _, _ in self.active.values())
        for row in self.rows.values():
            require(row["calls"] == row["returns"] + in_flight[id(row)],
                    "profile_call_return_balance")
            require(row["returns"] == sum(row["outcomes"].values()),
                    "profile_outcome_balance")


def self_test(output):
    """Known call/return, root recursion, hit/miss and role classification.

    Synthetic functions exercise only the observer. No production module is
    imported, and these counts never enter an actual workload report.
    """
    root = output.parent / "synthetic-root"
    space = {"__name__": "synthetic"}
    identity_source = "def graph_fingerprint(graph):\n    return 'graph:synthetic'\n"
    exec(compile(identity_source, str(root / GRAPH / "analysis/identity.py"), "exec"), space)
    native_source = """
_P6E_UNSUPPORTED = object()
def _p6e_plain_payload(graph):
    return {"value": graph}
def _p6e_equal(value, witness):
    if isinstance(value, list):
        return _p6e_equal(value[0], witness)
    return value == witness
def _p6e_matches(graph, captured, expected):
    return _p6e_equal(_p6e_plain_payload(graph)["value"], captured)
class Native:
    def __init__(self):
        self.graph = [1]
        self._caller_graph = [2]
    def _assert_source_unchanged(self, error_code):
        for graph in (self.graph, self._caller_graph):
            if not _p6e_matches(graph, 1, "digest"):
                graph_fingerprint(graph)
"""
    exec(compile(native_source, str(root / GRAPH / "backend/networkx_traversal.py"),
                 "exec"), space)
    outer_source = """
class Engine:
    def __init__(self):
        self.traversal_backend = "networkx"
        self.graph = [1]
        self._caller_graph = [2]
    def _assert_snapshot_unchanged(self, boundary):
        graph_fingerprint(self.graph)
        graph_fingerprint(self._caller_graph)
    def execute(self, query):
        self._assert_snapshot_unchanged("before_analysis")
        return "result"
"""
    exec(compile(outer_source, str(root / GRAPH / "analysis/engine.py"), "exec"), space)
    from types import SimpleNamespace
    observer = Observer(root, output, {"schema": "oi10-p6f1-observer-self-test/v1",
                                       "backend": "networkx", "status": "self_test"})
    hook = observer.profile
    require(sys.getprofile() is None, "existing_profiler")
    sys.setprofile(hook)
    try:
        space["Native"]()._assert_source_unchanged("synthetic_boundary")
        space["Engine"]().execute(SimpleNamespace(query_id="synthetic-query"))
        require(sys.getprofile() is hook, "profile_hook_replaced")
    finally:
        sys.setprofile(None)
    observer.reconcile()
    rows = list(observer.rows.values())
    def selected(name):
        return [r for r in rows if r["method"].endswith(":" + name)]
    require(sum(r["calls"] for r in selected("_p6e_equal")) == 2, "root_recursion_count")
    matches = {r["graph_role"]: r["outcomes"] for r in selected("_p6e_matches")}
    require(matches == {"owned": {"true": 1}, "caller": {"false": 1}}, "match_roles")
    fp = {(r["caller"].split(":")[-1], r["graph_role"]): r["calls"]
          for r in selected("graph_fingerprint")}
    require(fp == {("_assert_source_unchanged", "caller"): 1,
                   ("_assert_snapshot_unchanged", "owned"): 1,
                   ("_assert_snapshot_unchanged", "caller"): 1}, "fingerprint_attribution")
    require(len(observer.progress) == 1 and observer.progress[0]["status"] == "returned_value",
            "query_progress")
    require(not observer.active, "self_test_in_flight")
    observer.report["status"] = "passed"
    observer.checkpoint()
    print("P6f.1 observer synthetic self-test passed", flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path)
    parser.add_argument("--backend", choices=("networkx", "scipy", "igraph"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    output = args.output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    if args.self_test:
        self_test(output)
        return 0
    require(args.source is not None and args.backend is not None, "source_and_backend_required")
    root = args.source.resolve()
    require(not output.is_relative_to(root), "output_inside_source")
    source_identity(root)
    require(not os.getenv("PYTEST_ADDOPTS") and not os.getenv("AE32C_M74_BACKEND"),
            "unexpected_selection_override")
    os.chdir(root)
    sys.path.insert(0, str(root))
    import pytest
    node = nodeid(args.backend)
    report = {
        "schema": "oi10-r4c3-p6f1-observational-profile/v1",
        "qualification": "diagnostic_only_not_promotion",
        "status": "running", "backend": args.backend,
        "source_commit": SOURCE_COMMIT, "source_tree": SOURCE_TREE,
        "workload_blob": WORKLOAD_BLOB, "nodeid": node, "execution_budget_seconds": 600,
        "diagnostic_script_sha256": sha(Path(__file__).resolve()),
        "python": sys.version, "requirements_sha256": sha(root / "requirements.txt"),
        "pyproject_sha256": sha(root / "pyproject.toml"),
        "github_run_id": os.getenv("GITHUB_RUN_ID"),
        "github_run_attempt": os.getenv("GITHUB_RUN_ATTEMPT"),
        "github_workflow_sha": os.getenv("GITHUB_WORKFLOW_SHA"),
        "timing_semantics": "inclusive_with_profiler_overhead_not_additive",
        "return_semantics": "profile return None can also denote exception unwinding",
    }
    observer = Observer(root, output, report)
    hook = observer.profile
    require(sys.getprofile() is None, "existing_profiler")
    observer.checkpoint()
    sys.setprofile(hook)
    try:
        code = pytest.main([node, "-s", "-vv", "-ra", "--tb=short",
                            "-o", "faulthandler_timeout=60", "-o", "junit_family=xunit1",
                            "--junitxml", str(output.parent / "results.xml")])
        report["pytest_exit_code"] = int(code)
        report["profile_hook_retained"] = sys.getprofile() is hook
        require(report["profile_hook_retained"], "profile_hook_replaced")
        observer.reconcile()
        require(not observer.active, "unfinished_observed_frames")
        if code == 0:
            progress = Counter((q["backend"], q["status"]) for q in observer.progress)
            require(progress[(args.backend, "returned_value")] >= 4
                    and progress[("reference", "returned_value")] >= 4,
                    "incomplete_query_observation")
            if args.backend == "networkx":
                require(any(row["method"].endswith(":_p6e_matches")
                            for row in observer.rows.values()), "witness_not_observed")
        report["status"] = "completed" if code == 0 else "failed"
        return int(code)
    except BaseException as exc:
        report["status"] = "observer_or_execution_error"
        report["error"] = type(exc).__name__ + ": " + str(exc)
        raise
    finally:
        sys.setprofile(None)
        report["tracked_source_status_after"] = git(root, "status", "--porcelain",
                                                    "--untracked-files=no")
        observer.checkpoint()
        require(not report["tracked_source_status_after"], "tracked_source_changed")


if __name__ == "__main__":
    raise SystemExit(main())
