"""P6f.4b.1: exact migration of both historical engine-identity consumers."""
import ast
import json
from pathlib import Path

import pytest

import test_f2b6_cumulative_extraction_gate as history

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = "docs/audit-engine/regression-campaign/p6f4b1-consumer-ledger-migration.json"
MANIFEST_BLOB = "66f23fbe373c1d68f5550ed689e75db92249865e"
OLD = {
    "tests/structural_organization/test_f2j1_scc_boundary.py": "6df4b9688e64dfd6012c6e284c3e3090d08c7cf7",
    "tests/structural_organization/test_oi09_r2b1_legacy_binding.py": "ff4e652fbf25157fcc345d2fd09bbd2ec7443356",
}
NEW = {
    "tests/structural_organization/test_f2j1_scc_boundary.py": "aef4790694b8ad662cc88149cd228cc756850835",
    "tests/structural_organization/test_oi09_r2b1_legacy_binding.py": "53ac3c909362df86d9367d2c867188645bdb7e40",
}


def replace_once(raw, before, after):
    assert raw.count(before) == 1
    return raw.replace(before, after, 1)


def reconstruct(raw_manifest, current):
    assert history.blob_id(raw_manifest) == MANIFEST_BLOB
    record = json.loads(raw_manifest)
    assert record["schema"] == "oi10-p6f4b1-consumer-ledger-migration/v1"
    assert record["historical_commit"] == "9bd319c3a9942327378735d5f1177d678539ba70"
    assert record["engine_blob"] == history.P6F4B_ENGINE_BLOB == "8f45666ca9423bc621026a464022da0d3e4ce636"
    assert record["intermediate_engine_blob"] == history.R4_2A_CURRENT_ENGINE_BLOB == "d3b30d6cf52cb8160eb936c9be0f5b8d6679b44c"
    assert record["historical_engine_blob"] == history.R4_2A_HISTORICAL_ENGINE_BLOB == "ffd87a826eb67fe40f6a9a25d2b501410bc38511"
    assert len(record["records"]) == 2 and {r["path"] for r in record["records"]} == set(OLD)
    assert set(current) == set(OLD)
    restored = {}
    for row in record["records"]:
        path = row["path"]
        assert row["historical_blob"] == OLD[path] and row["current_blob"] == NEW[path]
        raw = current[path]
        assert history.blob_id(raw) == NEW[path]
        for edit in reversed(row["edits"]):
            raw = replace_once(raw, edit["new"].encode(), edit["old"].encode())
        assert history.blob_id(raw) == OLD[path]
        restored[path] = raw
        for edit in row["edits"]:
            raw = replace_once(raw, edit["old"].encode(), edit["new"].encode())
        assert raw == current[path]
    return restored


def original_pins(raw):
    node = next(n for n in ast.parse(raw).body if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == "PINS" for t in n.targets))
    # Compare syntax rather than assuming every historical key/value is literal.
    return ast.dump(node, include_attributes=False)


def test_exact_consumer_migration_and_engine_chain(record_testsuite_property):
    current = {p: history.p10_2h1_prior(p) for p in OLD}
    restored = reconstruct((ROOT / MANIFEST).read_bytes(), current)
    for path in OLD:
        assert original_pins(restored[path]) == original_pins(current[path])
        live = history.git(ROOT, "show", "HEAD:" + path)
        assert live == (ROOT / path).read_bytes()
        previous = history.p10_2h1_manifest()["after"].get(path, NEW[path])
        expected = history.p10_4a_manifest()["after"].get(path, previous)
        assert history.blob_id(live) == expected
        assert history.blob_id(history.p10_4a_prior(path)) == previous
        assert original_pins(live) == original_pins(current[path])
    engine = (ROOT / history.R4_2A_ENGINE_PATH).read_bytes()
    assert history.blob_id(engine) == history.P6F4B_ENGINE_BLOB
    intermediate = history.p6f4b_inverse_engine(engine)
    assert history.blob_id(intermediate) == history.R4_2A_CURRENT_ENGINE_BLOB
    historical = history.r4_2a_inverse_engine(intermediate)
    assert history.blob_id(historical) == history.R4_2A_HISTORICAL_ENGINE_BLOB
    record_testsuite_property("oi10_p6f4b1_consumer_migration", json.dumps({
        "historical_test_blobs": OLD, "current_test_blobs": NEW,
        "engine_chain": [history.blob_id(x) for x in (engine, intermediate, historical)],
        "historical_pins_unchanged": True, "exact_forward_inverse": True}, sort_keys=True))


@pytest.mark.parametrize("target", ["manifest", *OLD])
def test_consumer_migration_rejects_tampering(target):
    raw = (ROOT / MANIFEST).read_bytes()
    current = {p: history.p10_2h1_prior(p) for p in OLD}
    if target == "manifest":
        raw += b" "
    else:
        current[target] += b" "
    with pytest.raises(AssertionError):
        reconstruct(raw, current)
