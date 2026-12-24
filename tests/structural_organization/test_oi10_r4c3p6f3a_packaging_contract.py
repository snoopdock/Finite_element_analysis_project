"""P6f.3a: exact package authorization and historical source migration."""
import hashlib
import json
from pathlib import Path

import pytest
import test_f1_packaging_baseline as f1

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = "docs/audit-engine/regression-campaign/p6f3a-packaging-migration.json"
MANIFEST_BLOB = "46278fd7788223fa5aa1a1c4437fb93562df4488"
MEMBER = "graph_engine/model/snapshot_integrity.py"
MEMBER_BLOB = "c2ce596f2b3c5cfe38a82df91fbab98576946506"
OLD = {
    "tests/structural_organization/test_f1_packaging_baseline.py": "12578ba999346caaf7fd0ed11ec2b7c981f88448",
    "tests/structural_organization/test_f2b3_packaging_integrity.py": "ac2f335a4ce355393bc963b65ebb194a49c0cbdc",
}
NEW = {
    "tests/structural_organization/test_f1_packaging_baseline.py": "62070c980766ea35011a8696444fcc65e9e5e41c",
    "tests/structural_organization/test_f2b3_packaging_integrity.py": "de763da8d2006c3b344f1d33a177eacf01b8c59a",
}


def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def replace_once(raw, before, after):
    assert raw.count(before) == 1
    return raw.replace(before, after, 1)


def reconstruct(raw_manifest, current):
    assert blob(raw_manifest) == MANIFEST_BLOB
    m = json.loads(raw_manifest)
    assert m["schema"] == "oi10-p6f3a-package-contract/v1"
    assert m["historical_commit"] == "51c49643e934c0cf822a7f5619eb2898ede306d4"
    assert (m["authorized_member"], m["authorized_member_blob"]) == (MEMBER, MEMBER_BLOB)
    assert len(m["records"]) == 2 and {r["path"] for r in m["records"]} == set(OLD)
    assert set(current) == set(OLD)
    restored = {}
    for row in m["records"]:
        path = row["path"]
        assert row["historical_blob"] == OLD[path] and row["current_blob"] == NEW[path]
        raw = current[path]
        assert blob(raw) == NEW[path]
        for edit in reversed(row["edits"]):
            raw = replace_once(raw, edit["new"].encode(), edit["old"].encode())
        assert blob(raw) == OLD[path]
        restored[path] = raw
        for edit in row["edits"]:
            raw = replace_once(raw, edit["old"].encode(), edit["new"].encode())
        assert raw == current[path]
    return restored


P733_MANIFEST = 'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.3.2a-P7.3.3-Qualification-51557230009.json'
P733_MANIFEST_SHA256 = 'f40630b8a3ae9885d9e7306f035c36ff4fc4c0bd1536ffc43c07585116948b5e'


def p733_manifest():
    raw=(ROOT / P733_MANIFEST).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==P733_MANIFEST_SHA256
    result=json.loads(raw)
    assert result["schema"]=="ae46/p7.3.3/conditional-qualification/v1"
    return result


def p733_replay_edits(raw, edits, reverse=False):
    """Apply ordered line-span replacements with exact context and offsets."""
    lines=raw.decode("utf-8").splitlines(keepends=True)
    out=[];cursor=0
    for edit in edits:
        start=edit["new_start" if reverse else "old_start"]
        before=edit["new" if reverse else "old"]
        after=edit["old" if reverse else "new"]
        assert type(start) is int and cursor<=start<=len(lines)
        assert lines[start:start+len(before)]==before
        out.extend(lines[cursor:start]);out.extend(after)
        cursor=start+len(before)
    out.extend(lines[cursor:])
    return "".join(out).encode("utf-8")


def reconstruct_p732_packaging(current):
    """Reverse P733 probe addition and P732 package delta before P6 replay."""
    m=p733_manifest()
    assert set(current)==set(NEW)
    restored=dict(current)
    for stage in reversed(m["package_stages"]):
        assert set(stage["records"])==set(NEW)
        for path,row in stage["records"].items():
            raw=restored[path]
            assert blob(raw)==row["new_blob"]
            predecessor=p733_replay_edits(raw,row["edits"],reverse=True)
            assert blob(predecessor)==row["old_blob"]
            assert p733_replay_edits(predecessor,row["edits"])==raw
            restored[path]=predecessor
    assert {k:blob(v) for k,v in restored.items()}==NEW
    return restored


def test_exact_packaging_migration(record_testsuite_property):
    current = {p: (ROOT / p).read_bytes() for p in OLD}
    p6_current = reconstruct_p732_packaging(current)
    restored = reconstruct((ROOT / MANIFEST).read_bytes(), p6_current)
    assert blob((ROOT / MEMBER).read_bytes()) == MEMBER_BLOB
    # Keep both original historical manifest digests, not new expected values.
    assert f1.BASELINE_SDIST_MEMBERS == "e8bd0389a804898c50dbddb83428fbdafe463b1d4a894ec7d8bee4026aa20aa6"
    assert f1.BASELINE_WHEEL_MEMBERS == "6a2debdb0dda3159f9154f500ca4a2df00b548149ae5428dc79e640b4a1ef2e5"
    # Historical F2b3 cardinalities and digests remain the exact source lines.
    import ast
    old_source = restored["tests/structural_organization/test_f2b3_packaging_integrity.py"]
    def baseline(raw):
        node = next(n for n in ast.parse(raw).body if isinstance(n, ast.Assign)
                    and any(isinstance(t, ast.Name) and t.id == "BASELINE" for t in n.targets))
        return ast.literal_eval(node.value)
    assert baseline(old_source) == baseline((ROOT / "tests/structural_organization/test_f2b3_packaging_integrity.py").read_bytes())
    record_testsuite_property("oi10_p6f3a_packaging_inverse", json.dumps({
        "historical_blobs": OLD, "current_blobs": NEW, "member_blob": MEMBER_BLOB,
        "exact_inverse": True, "historical_manifest_digests_unchanged": True}, sort_keys=True))
    record_testsuite_property("oi10_p7_3_2a_packaging_inverse", json.dumps({
        "manifest_sha256": P733_MANIFEST_SHA256, "stages": ["P7.3.3", "P7.3.2", "P6f.3a"],
        "current_blobs": {k: blob(v) for k,v in current.items()},
        "reconstructed_p6_current": NEW, "reconstructed_historical": OLD,
        "original_receipt_preserved": True}, sort_keys=True))


@pytest.mark.parametrize("target", ["manifest", *OLD])
def test_migration_rejects_tampering(target):
    raw = (ROOT / MANIFEST).read_bytes()
    current = reconstruct_p732_packaging({p: (ROOT / p).read_bytes() for p in OLD})
    if target == "manifest":
        raw += b" "
    else:
        current[target] += b" "
    with pytest.raises(AssertionError):
        reconstruct(raw, current)


@pytest.mark.parametrize("fault", ["missing_authorized_member", "extra_unauthorized_module"])
def test_strict_membership_negative_control(fault, record_testsuite_property):
    assert f1.P6F3_FILES == {MEMBER}
    members = set(f1.REQUIRED)
    # First establish that this finite inventory passes the actual validator.
    f1.check_members(members)
    if fault == "missing_authorized_member":
        members.remove(MEMBER)
    else:
        members.add("graph_engine/model/unauthorized_snapshot.py")
    with pytest.raises(AssertionError):
        f1.check_members(members)
    record_testsuite_property("oi10_p6f3a_membership_negative_" + fault, "refused")


@pytest.mark.parametrize("target", sorted(NEW))
def test_p732a_current_packaging_tamper(target):
    current = {p: (ROOT / p).read_bytes() for p in NEW}
    current[target] += b" "
    with pytest.raises(AssertionError):
        reconstruct_p732_packaging(current)
