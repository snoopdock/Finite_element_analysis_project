"""Fail-closed runner for the separate P8.2b native matrix.

Preflight and pytest execute in separate processes so a compiled-library
crash produces a failed receipt rather than accidental native credit.
"""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET

REPORTS = Path("reports/p8_2b")
BRIDGE = "a24ccef6a20b0f877fff0903bdf3f37faa23b62a"
TEST_PATH = "tests/structural_organization/test_p8_2b_live_optional_public_service.py"
QUERY_LABELS = ("structural", "dependency", "path", "impact", "incoming", "both",
                "isolated", "relation", "depth", "step_bound", "unreachable")
EXPECTED = {"p8_2b_" + s for s in (
    "environment", "without_internal_parity", "rejection", "mutation_caller",
    "mutation_owned", "mutation_after_computation", "live_verifier_fallback",
    "native_corruption", "lifecycle",
    *("query_" + label for label in QUERY_LABELS),
)}
EXPECTED_CASES = {
    "test_source_and_live_environment", "test_native_without_internal_parity",
    "test_invalid_public_queries_and_no_publication", "test_witness_miss_and_match_exception_use_live_verifier",
    "test_actual_native_projection_corruption", "test_constructor_failure_and_in_process_release",
    *("test_live_public_query[" + label + "]" for label in QUERY_LABELS),
    *("test_mutation_and_prior_result[" + location + "]" for location in ("caller", "owned", "after_computation")),
}
PREFLIGHT = """
import importlib, importlib.util, json, os, sys
name = "igraph" if os.environ["AE46_P8_2B_BACKEND"] == "igraph" else "graph_tool"
try:
    if importlib.util.find_spec(name) is None:
        print(json.dumps({"disposition": "unavailable", "module": name}))
        sys.exit(3)
    module = importlib.import_module(name)
    if not hasattr(module, "Graph"):
        raise ImportError("no Graph API")
    graph = module.Graph(directed=True)
    print(json.dumps({"disposition": "imported_not_qualified", "module": name,
                      "version": str(module.__version__), "path": module.__file__,
                      "python": sys.version, "native_type": str(type(graph))}))
except (ImportError, OSError, AttributeError, TypeError, ValueError) as exc:
    print(json.dumps({"disposition": "incompatible", "module": name,
                      "error": type(exc).__name__, "detail": str(exc)}))
    sys.exit(4)
"""


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_status(status):
    REPORTS.mkdir(parents=True, exist_ok=True)
    tmp = REPORTS / "status.json.tmp"
    tmp.write_text(json.dumps(status, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    tmp.replace(REPORTS / "status.json")


def verify_xml(path, backend, source):
    """Reject missing/skipped/duplicated tests, properties, or route identities."""
    root = ET.parse(path).getroot()
    cases = root.findall(".//testcase")
    names = [c.attrib["name"] for c in cases]
    assert len(names) == len(EXPECTED_CASES) == 20 and set(names) == EXPECTED_CASES
    assert all(not any(c.find(tag) is not None for tag in ("failure", "error", "skipped")) for c in cases)
    props = [p for p in root.findall(".//property") if p.attrib["name"].startswith("p8_2b_")]
    assert len(props) == len(EXPECTED) == 20
    assert {p.attrib["name"] for p in props} == EXPECTED
    values = {p.attrib["name"]: json.loads(p.attrib["value"]) for p in props}
    for data in values.values():
        assert data["backend"] == backend and data["source"] == source and data["bridge_blob"] == BRIDGE
    assert values["p8_2b_environment"]["current_source_pins"] == 46
    assert values["p8_2b_environment"]["full_engine_pins"] == 393
    assert values["p8_2b_environment"]["route"] == "native_candidate"
    for label in QUERY_LABELS:
        value = values["p8_2b_query_" + label]
        assert value["independent_literal_oracle"] and value["reference_parity"]
        assert value["internal_parity_enabled"] and value["native_scc_claim"] is False
        receiver = value["native_receivers"]
        assert receiver["selected_drives"] == receiver["parity_drives"] > 0
        assert receiver["actual_adapter_calls"] == len(receiver["batches"]) > 0
        assert set(receiver["matched_witness_roles"]) == {"owned", "caller"}
        metrics = value["result"]["metadata"]["backend_analysis_execution"]
        assert metrics["native_adjacency_lookups"] == receiver["actual_adapter_calls"]
        assert metrics["native_edge_occurrences_read"] == sum(len(b["occurrences"]) for b in receiver["batches"])
        if label == "isolated":
            assert metrics["native_edge_occurrences_read"] == 0
        else:
            assert metrics["native_edge_occurrences_read"] > 0
    direct = values["p8_2b_without_internal_parity"]
    assert direct["internal_parity_enabled"] is False
    assert direct["native_receivers"]["selected_drives"] > 0 and direct["native_receivers"]["parity_drives"] == 0
    assert values["p8_2b_native_corruption"]["actual_native_property_mutated"]
    assert values["p8_2b_lifecycle"]["test_only_close_hook_called_synchronously"]
    assert values["p8_2b_lifecycle"]["native_binary_deallocation_claim"] is False
    return {"tests": len(cases), "properties": len(values), "junit_sha256": sha(path)}


def execute():
    backend, source = os.environ["AE46_P8_2B_BACKEND"], os.environ["AE46_SOURCE_SHA"]
    assert backend in ("igraph", "graph-tool")
    status = {"backend": backend, "source": source, "bridge_blob": BRIDGE,
              "state": "preflight_started", "native_credit": False}
    write_status(status)
    probe = subprocess.run([sys.executable, "-c", PREFLIGHT], capture_output=True, text=True)
    (REPORTS / "preflight.log").write_text(probe.stdout + probe.stderr, encoding="utf-8")
    print(probe.stdout + probe.stderr, flush=True)
    if probe.returncode:
        status.update(state={3: "unavailable", 4: "incompatible"}.get(
            probe.returncode, "preflight_crash_or_failure"), preflight_exit=probe.returncode)
        write_status(status)
        return 1
    status.update(state="live_tests_started", preflight_exit=0)
    write_status(status)
    argv = [sys.executable, "-m", "pytest", "-q", "-ra", "--junitxml=" + str(REPORTS / "targeted.xml"),
            TEST_PATH]
    with (REPORTS / "targeted.log").open("w", encoding="utf-8") as log:
        with subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              text=True, errors="replace", bufsize=1) as proc:
            for line in proc.stdout:
                print(line, end="", flush=True)
                log.write(line)
                log.flush()
            exit_code = proc.wait()
    status["pytest_exit"] = exit_code
    if exit_code:
        status.update(state="native_process_crash" if exit_code < 0 else "tests_failed")
        write_status(status)
        return 1
    try:
        measured = verify_xml(REPORTS / "targeted.xml", backend, source)
    except Exception as exc:
        status.update(state="receipt_rejected", reason=type(exc).__name__ + ": " + str(exc))
        write_status(status)
        raise
    status.update(state="native_executed", native_credit=True, **measured)
    write_status(status)
    print(json.dumps(status, sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(execute())
