"""P6f.5a supplemental native qualification: exact previously blocked node IDs."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET
import run_p6_batch as prior

require, git, sha, write_json = prior.require, prior.git, prior.sha, prior.write_json
MANIFEST = "p6f5a-native-supplement.json"
ROOT_PATH = "docs/audit-engine/regression-campaign/"
MANIFEST_BLOB = "a7799a9ddf8ed6ec979ba4b0e7a145a9a92aeb44"
RUNNER_BLOB = "66c955dfe8400cc20a02a8b2363fd52b3340d701"


def oid(root, path):
    return git(root, "hash-object", path).decode().strip()


def rev(root, spec):
    return git(root, "rev-parse", spec).decode().strip()


def clean(root):
    require(not git(root, "status", "--porcelain", "--untracked-files=no"), "tracked_source_changed")


def digest(nodes):
    return hashlib.sha256(("\n".join(sorted(nodes)) + "\n").encode()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for n in ("source", "diagnostic", "output"):
        p.add_argument("--" + n, type=Path, required=True)
    p.add_argument("--group", required=True)
    a = p.parse_args()
    root, diagnostic, out = a.source.resolve(), a.diagnostic.resolve(), a.output.resolve()
    require(not out.is_relative_to(root) and not out.is_relative_to(diagnostic), "output_inside_checkout")
    out.mkdir(parents=True, exist_ok=True)
    manifest = diagnostic / ROOT_PATH / MANIFEST
    report = {"schema": "oi10-p6f5a-native-supplement-result/v1", "status": "error",
              "group": a.group, "source_commit": rev(root, "HEAD"), "source_tree": rev(root, "HEAD^{tree}"),
              "diagnostic_commit": rev(diagnostic, "HEAD"), "diagnostic_tree": rev(diagnostic, "HEAD^{tree}"),
              "github_run_id": os.getenv("GITHUB_RUN_ID"), "github_run_attempt": os.getenv("GITHUB_RUN_ATTEMPT"),
              "github_workflow_sha": os.getenv("GITHUB_WORKFLOW_SHA"), "python": sys.version,
              "manifest_sha256": sha(manifest), "script_sha256": sha(Path(__file__)),
              "qualification": "supplemental_finite_not_authority"}
    try:
        clean(root)
        clean(diagnostic)
        for path, expected in [(ROOT_PATH + MANIFEST, MANIFEST_BLOB),
                               (ROOT_PATH + "run_p6_batch.py", RUNNER_BLOB)]:
            require(oid(diagnostic, path) == rev(diagnostic, "HEAD:" + path) == expected, "diagnostic_pin:" + path)
        plan = json.loads(manifest.read_bytes())
        require(plan["schema"] == "oi10-p6f5a-native-supplement/v1"
                and plan["source_commit"] == report["source_commit"]
                and plan["source_tree"] == report["source_tree"], "source_identity")
        require(plan["collection_timeout_seconds"] == 180 and plan["execution_timeout_seconds"] == 1500, "limits")
        require(set(plan["groups"]) == {"graph-tool-g4", "graph-tool-task", "graph-tool-legacy",
                                        "snap-g4", "snap-task", "snap-allocation"}, "groups")
        every = [n for g in plan["groups"].values() for n in g["nodeids"]]
        require(len(every) == len(set(every)) == 82, "partition")
        for g in plan["groups"].values():
            require(len(g["nodeids"]) == g["count"] and digest(g["nodeids"]) == g["nodeids_sha256"], "manifest_node_digest")
        require(set(plan["source_pins"]) == {n.split("::")[0] for n in every}, "source_pin_scope")
        for path, expected in plan["source_pins"].items():
            require(oid(root, path) == rev(root, "HEAD:" + path) == expected, "source_pin:" + path)
        require(not os.getenv("PYTEST_ADDOPTS") and not os.getenv("AE32C_M74_BACKEND"), "selection_override")
        if a.group.startswith("snap-"):
            image = os.environ["AE32C_SNAP_WORKER_IMAGE"]
            image_id = os.environ["AE32C_SNAP_WORKER_IMAGE_ID"]
            actual = subprocess.check_output(["docker", "image", "inspect", image, "--format", "{{.Id}}"], text=True).strip()
            require(actual == image_id and image_id.startswith("sha256:") and len(image_id) == 71, "snap_image")
            report.update(snap_image=image, snap_image_id=image_id)
        else:
            import graph_tool
            report["graph_tool_version"] = graph_tool.__version__
        part = plan["groups"][a.group]
        nodes = part["nodeids"]
        report["selected_nodeids"] = nodes
        report["nodeids_sha256"] = part["nodeids_sha256"]
        with (out / "dependencies.txt").open("wb") as stream:
            subprocess.run([sys.executable, "-m", "pip", "freeze", "--all"], stdout=stream, check=True, timeout=60)
        argv = [sys.executable, "-B", "-m", "pytest", *nodes]
        report["collection"] = prior.run_command(argv + ["--collect-only", "-q"], root, out / "collection.log", 180)
        require(report["collection"]["status"] == "passed", "collection")
        collected = [s for s in (out / "collection.log").read_text(errors="replace").splitlines()
                     if s.startswith("tests/") and "::" in s]
        write_json(out / "collected_nodeids.json", collected)
        require(len(collected) == len(set(collected)) == len(nodes)
                and digest(collected) == part["nodeids_sha256"] and set(collected) == set(nodes), "collection_identity")
        report["execution"] = prior.run_command(argv + ["-s", "-vv", "-ra", "--tb=short", "--durations=20",
            "-o", "faulthandler_timeout=60", "-o", "junit_family=xunit1", "--junitxml", str(out / "results.xml")],
            root, out / "execution.log", 1500)
        report["status"] = report["execution"]["status"]
        xml = out / "results.xml"
        if xml.is_file():
            cases = list(ET.parse(xml).iter("testcase"))
            actual_nodes = [c.attrib["file"] + "::" + c.attrib["name"] for c in cases]
            require(len(actual_nodes) == len(set(actual_nodes)) == len(nodes)
                    and set(actual_nodes) == set(nodes), "junit_identity")
            report["junit_counts"] = {"testcase_elements": len(cases),
                **{k: sum(c.find(t) is not None for c in cases)
                   for k, t in (("failures", "failure"), ("errors", "error"), ("skipped", "skipped"))}}
        else:
            report["junit_counts"] = None
        if report["status"] == "passed":
            require(report["junit_counts"] is not None
                    and all(report["junit_counts"][k] == 0 for k in ("failures", "errors", "skipped")), "native_not_fully_executed")
        clean(root)
        clean(diagnostic)
    except Exception as exc:
        report.update(status="error", error=type(exc).__name__ + ": " + str(exc))
    finally:
        report["files"] = {p.name: {"sha256": sha(p), "size_bytes": p.stat().st_size}
            for p in sorted(out.iterdir()) if p.is_file() and p.name not in ("batch_report.json", "batch_report.sha256")}
        path = out / "batch_report.json"
        write_json(path, report)
        (out / "batch_report.sha256").write_text(sha(path) + "  batch_report.json\n")
        print(json.dumps({k: v for k, v in report.items() if k not in ("selected_nodeids", "files")}, sort_keys=True))
    return 0 if report["status"] == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
