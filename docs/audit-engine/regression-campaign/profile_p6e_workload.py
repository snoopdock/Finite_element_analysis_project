"""Opt-in observational P6e profiler, not a qualification result.

Run on a clean pinned checkout with declared dependencies. A supervising
process must impose the existing 600s execution limit. Partial checkpoints
survive a timeout. Python profiling perturbs timings; inclusive costs
overlap and are not additive. No source or import binding is replaced.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
WORKLOAD = "tests/semantic_graph/test_m74_full_repository_task_campaign.py"
WORKLOAD_BLOB = "d5a616f9db751bd7b6221aeed8fdefee670cbafb"
TARGETS = {
    "analysis/identity.py": {"graph_fingerprint", "_canonical_json", "_sort_graph_records"},
    "backend/networkx_traversal.py": {"_assert_source_unchanged", "_verify_projection",
                                      "_build_adjacency", "_candidate_edges", "walk", "context_edges"},
    "backend/adapter_traversal.py": {"_assert_source_unchanged", "_verify_projection",
                                    "_build_adjacency", "_candidate_edges", "walk", "context_edges"},
    "analysis/engine.py": {"_assert_snapshot_unchanged", "execute"},
}


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args]).decode().strip()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--backend", choices=("networkx", "scipy", "igraph"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    if output.is_relative_to(ROOT):
        raise ValueError("diagnostic output must be outside source checkout")
    if git("status", "--porcelain", "--untracked-files=no"):
        raise RuntimeError("tracked source is not clean")
    if git("rev-parse", "HEAD:" + WORKLOAD) != WORKLOAD_BLOB:
        raise RuntimeError("workload identity mismatch")
    if os.getenv("PYTEST_ADDOPTS"):
        raise RuntimeError("unexpected pytest options")
    import pytest
    os.chdir(ROOT)
    sys.path.insert(0, str(ROOT))
    node = WORKLOAD + "::test_m74_full_repository_source_derived_task_campaign[" + args.backend + "]"
    base = ROOT / "audit_engine/semantic_audit/graph"
    permitted = {str(base / name): methods for name, methods in TARGETS.items()}
    report = {"schema": "oi10-r4c3-p6e-observational-profile/v1", "backend": args.backend,
              "source_commit": git("rev-parse", "HEAD"), "source_tree": git("rev-parse", "HEAD^{tree}"),
              "workload_blob": WORKLOAD_BLOB, "nodeid": node, "status": "running",
              "python": sys.version, "requirements_sha256": hashlib.sha256(
                  (ROOT / "requirements.txt").read_bytes()).hexdigest(), "methods": {}}
    active = {}
    last = perf_counter()

    def checkpoint():
        tmp = output.with_suffix(output.suffix + ".tmp")
        report["in_flight"] = sorted(name for name, _ in active.values())
        tmp.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        os.replace(tmp, output)

    def profile(frame, event, arg):
        nonlocal last
        code = frame.f_code
        if code.co_name not in permitted.get(code.co_filename, ()):
            return
        if event == "call":
            name = str(Path(code.co_filename).relative_to(ROOT)) + ":" + code.co_name
            row = report["methods"].setdefault(name, {"calls": 0, "returns": 0, "inclusive_seconds": 0.0})
            row["calls"] += 1
            active[id(frame)] = (name, perf_counter())
        elif event == "return":
            item = active.pop(id(frame), None)
            if item is not None:
                name, started = item
                row = report["methods"][name]
                row["returns"] += 1
                row["inclusive_seconds"] += perf_counter() - started
        else:
            return
        now = perf_counter()
        if now - last >= 10:
            last = now
            checkpoint()

    if sys.getprofile() is not None:
        raise RuntimeError("existing profiler would be replaced")
    checkpoint()
    sys.setprofile(profile)
    try:
        code = pytest.main([node, "-s", "-vv", "-o", "faulthandler_timeout=60"])
        report["pytest_exit_code"] = int(code)
        report["status"] = "completed" if code == 0 else "failed"
        return int(code)
    finally:
        sys.setprofile(None)
        report["tracked_source_status_after"] = git("status", "--porcelain", "--untracked-files=no")
        checkpoint()


if __name__ == "__main__":
    raise SystemExit(main())
