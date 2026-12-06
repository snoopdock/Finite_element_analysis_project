"""F2k.6D.3b: exact current evidence plus reached negative controls.

Detached evidence only; never creates central catalog entries or authorizes repair.
"""
import argparse
import json
from pathlib import Path
import tempfile
import xml.etree.ElementTree as ET

import verify_f2k6d3_native_provenance as historical

sha, wire, require, archive, junit = (
    historical.sha, historical.wire, historical.require, historical.archive,
    historical.junit,
)
SOURCE = "7fb1875e93336dad0e1a056fabf393843addacae"
ENGINE = "23992ad568db49cc01ea35276592f17a0db6f8d4"
REPORT = "1412ea9e9e0164e96b808ef6e895fef91d7b8d0fc53ebe484511614b4524cffc"
CAS = "f1ada53a4d9b800595cf697fbb702bded1001e441393613cc2d2088c5758147c"
HISTORY_INDEX = "d751890fddde9eea9f1f685f6414fce749c45dbc1d09f05cb429342ee47de6c1"
EXPECTED = {
    "graph-tool": (15998478873, "50b4ec64a5cd2d3b5fde36f84ab32beaeee1aa0ec3a16d4a563052c7ea125cdc", 39),
    "snap": (15998093046, "3f56f0412047770632fa979613efd7c1da51dafebd33180d8184558457b26aa8", 46),
    "central": (15998489308, "580111e84ca140b39b970809e8d60c7344aa9bef4b0e47bc4d3ab56556bc72c9", 1468),
    "history": (15998322309, "9d167bdb064feefaa760ddeac9333982cda4c34275507989e93d9770a3b9391e", None),
}


def exact(raw, name):
    require(sha(raw) == EXPECTED[name][1], "archive_digest_mismatch")
    return archive(raw)


def sidecar(files, name):
    parent, _, leaf = name.rpartition("/")
    side = name + ".sha256" if not leaf.endswith(".json") else name[:-5] + ".sha256"
    require(files[side] == (sha(files[name]) + "  " + leaf + "\n").encode(),
            "sidecar_digest")


def identities(root):
    return {(c.attrib["classname"], c.attrib["name"]) for c in root.findall(".//testcase")}


def manifest(files):
    import re
    seen = {}
    for line in files["SHA256SUMS"].decode("ascii").splitlines():
        m = re.fullmatch(r"([0-9a-f]{64})  \./([A-Za-z0-9_.-]+)", line)
        require(m is not None, "manifest_line_invalid")
        digest, name = m.groups()
        require(name not in seen and name != "SHA256SUMS", "manifest_duplicate")
        seen[name] = digest
    require(set(seen) == set(files) - {"SHA256SUMS"}, "manifest_membership")
    require(all(sha(files[n]) == d for n, d in seen.items()), "manifest_digest")
    return seen


def old_evidence(files):
    require(sha(files["index.json"]) == HISTORY_INDEX, "historical_index_digest")
    sidecar(files, "index.json")
    index = json.loads(files["index.json"])
    require(index["schema"] == "ae46/native-central-evidence-bridge/v1", "historical_schema")
    require(set(index["entries"]) == set(historical.EXPECTED), "historical_membership")
    old = {}
    expected_names = {"index.json", "index.sha256"}
    for name, (aid, digest, count) in historical.EXPECTED.items():
        member = "objects/" + digest + ".zip"
        expected_names.add(member)
        raw = files[member]
        require(sha(raw) == digest, "historical_object_digest")
        data = archive(raw)
        info = historical.central_files(data) if name == "central" else historical.native_files(data, name)
        require(index["entries"][name] == {"artifact_id": aid, "archive_sha256": digest,
                "archive_bytes": len(raw), **info}, "historical_entry_mismatch")
        root, _ = junit(data["targeted.xml"], count)
        old[name] = (identities(root), {p.attrib["name"] for p in root.findall(".//property")})
    require(set(files) == expected_names, "historical_membership")
    return old


def native(files, name, old):
    hashes = manifest(files)
    require(files["source.txt"].decode().strip() == SOURCE, "native_source")
    root, keys = junit(files["targeted.xml"], EXPECTED[name][2])
    require(old[0] <= set(keys) and len(set(keys) - old[0]) == 18, "native_case_retention")
    receipts = {}
    for p in root.findall(".//property"):
        key, value = p.attrib["name"], json.loads(p.attrib["value"])
        require(key not in receipts and key.startswith(("f2k6d1_", "f2k6d2_", "f2k6d3_")),
                "native_receipt_identity")
        require(value["source"] == SOURCE and value["backend"] == name, "native_receipt_scope")
        receipts[key] = value
    require(len(receipts) == len(keys) and old[1] <= set(receipts), "native_receipt_retention")
    for prefix, count in (("f2k6d1_", 11), ("f2k6d2_", 10 if name == "graph-tool" else 17), ("f2k6d3_", 18)):
        require(sum(k.startswith(prefix) for k in receipts) == count, "native_receipt_count")
    defect = receipts["f2k6d3_default_replay_PATH"]
    require(defect["intent_preserved"] is False and defect["known_selector_loss_defect"] is True
            and defect["direct"]["analysis_id"] == defect["replay"]["analysis_id"]
            and defect["direct"]["discovered_entities"] == ["b"]
            and defect["replay"]["discovered_entities"] == []
            and defect["direct_drive"]["examined"] == 3 and defect["replay_drive"]["examined"] == 0
            and defect["replay"]["status"] == "no_match", "path_defect_disposition")
    return {"source": SOURCE, "backend": name, "tests": len(keys), "files": hashes,
            "identities_sha256": sha(wire(sorted(keys))),
            "receipt_digests": {k: sha(wire(v)) for k, v in receipts.items()},
            "retained_cases": len(old[0]), "path_replay": "known_defect_not_accepted"}


def central(files, old):
    report = json.loads(files["validation_report.json"])
    require(sha(files["validation_report.json"]) == REPORT, "central_report_digest")
    require(report["target_commit_sha"] == SOURCE and report["engine_commit_sha"] == ENGINE
            and report["github_run_id"] == "47676465084" and report["github_run_attempt"] == "1"
            and report["target_branch"] == "stage1/section-uuids" and report["profile_id"] == "G3.0.59"
            and report["status"] == "passed", "central_report_scope")
    require(report["engine_unit_tests"]["status"] == "passed" and report["engine_unit_tests"]["count"] == 53,
            "central_engine_status")
    targeted = report["results"]["targeted"]
    require(targeted["status"] == "passed" and targeted["exit_code"] == 0
            and targeted["counts"] == {"tests": 1468, "failures": 0, "errors": 0, "skipped": 0}
            and report["results"]["regression"]["status"] == "not_run", "central_test_status")
    for record in (targeted["junit"], targeted["log"], report["engine_unit_tests"]["log"]):
        raw = files[record["path"]]
        require(sha(raw) == record["sha256"] and len(raw) == record["size_bytes"], "central_report_member")
    for name in ("validation_report.json", "bundle_receipt.json", "catalog/catalog_entry.json", "catalog/index.json"):
        sidecar(files, name)
    receipt = json.loads(files["bundle_receipt.json"])
    entry = json.loads(files["catalog/catalog_entry.json"])
    require(json.loads(files["catalog/index.json"])["entries"] == [entry], "catalog_membership")
    require(receipt["bundle_sha256"] == entry["bundle_sha256"] == CAS
            and receipt["report_sha256"] == entry["report_sha256"] == REPORT
            and receipt["source_commit_sha"] == entry["source_commit_sha"] == SOURCE
            and receipt["engine_commit_sha"] == entry["engine_commit_sha"] == ENGINE
            and receipt["github_run_id"] == entry["github_run_id"] == "47676465084"
            and receipt["github_run_attempt"] == entry["github_run_attempt"] == "1"
            and receipt["source_profile_id"] == entry["profile_id"] == "G3.0.59"
            and entry["receipt_sha256"] == sha(files["bundle_receipt.json"])
            and entry["status"] == "passed" and entry["targeted_tests"] == 1468
            and entry["regression_status"] == "not_run", "central_cas_reference")
    raw = files["bundles/" + CAS + ".validation.zip"]
    require(sha(raw) == CAS and len(raw) == receipt["byte_size"] == entry["bundle_size_bytes"], "central_cas_digest")
    bundle = archive(raw)
    m = json.loads(bundle["bundle_manifest.json"])
    require(m["report_sha256"] == REPORT and m["schema_version"] == "validation-evidence-cas/v1",
            "central_bundle_manifest")
    names = [row["name"] for row in m["files"]]
    require(len(names) == len(set(names)) and set(names) == set(bundle) - {"bundle_manifest.json"}
            and set(names) == {"targeted.xml", "targeted.log", "engine-unit-tests.log",
                               "validation_report.json", "validation_report.sha256"}, "central_bundle_members")
    for row in m["files"]:
        n = row["name"]
        require(bundle[n] == files[n] and sha(bundle[n]) == row["sha256"]
                and len(bundle[n]) == row["size_bytes"], "central_bundle_member")
    root, keys = junit(files["targeted.xml"], 1468)
    require(set(keys) == old[0], "central_case_retention")
    require(sum("reconstructed" in p.attrib["name"] for p in root.findall(".//property")) == 108,
            "central_inverse_count")
    return {"source": SOURCE, "engine_commit": ENGINE, "tests": len(keys),
            "independent_engine_tests": 53, "reconstruction_receipts": 108,
            "identities_sha256": sha(wire(sorted(keys))), "report_sha256": REPORT,
            "bundle_sha256": CAS, "regression": "not_run"}


def with_manifest(files, name, raw):
    changed = dict(files)
    changed[name] = raw
    changed["SHA256SUMS"] = "".join(sha(changed[n]) + "  ./" + n + "\n"
                                     for n in sorted(changed) if n != "SHA256SUMS").encode()
    return changed


def with_sidecar(files, name, value):
    changed = dict(files)
    changed[name] = wire(value)
    changed[name[:-5] + ".sha256"] = (sha(changed[name]) + "  " + name.rsplit("/", 1)[-1] + "\n").encode()
    return changed


def controls(raw, files, old):
    outcomes = {}
    def reject(label, expected, callback):
        try:
            callback()
        except ValueError as exc:
            require(str(exc) == expected, "wrong_rejection:" + label + ":" + str(exc))
            outcomes[label] = {"rejected": True, "reason": expected}
        else:
            raise ValueError("unexpected_acceptance:" + label)
    reject("wrong_archive", "archive_digest_mismatch", lambda: exact(raw["snap"], "graph-tool"))
    reject("archive_byte_change", "archive_digest_mismatch",
           lambda: exact(raw["graph-tool"] + b"x", "graph-tool"))
    g = files["graph-tool"]
    reject("native_manifest_tamper", "manifest_digest",
           lambda: native({**g, "source.txt": b"wrong\n"}, "graph-tool", old["graph-tool"]))
    reject("native_rehashed_wrong_source", "native_source",
           lambda: native(with_manifest(g, "source.txt", b"wrong\n"), "graph-tool", old["graph-tool"]))
    root = ET.fromstring(g["targeted.xml"])
    cases = root.findall(".//testcase")
    cases[1].attrib.update(cases[0].attrib)
    reject("native_rehashed_duplicate_case", "junit_identity_count",
           lambda: native(with_manifest(g, "targeted.xml", ET.tostring(root)), "graph-tool", old["graph-tool"]))
    root = ET.fromstring(g["targeted.xml"])
    p = next(p for p in root.findall(".//property") if p.attrib["name"] == "f2k6d3_default_replay_PATH")
    value = json.loads(p.attrib["value"])
    value["intent_preserved"] = True
    p.attrib["value"] = json.dumps(value)
    reject("native_rehashed_false_replay_claim", "path_defect_disposition",
           lambda: native(with_manifest(g, "targeted.xml", ET.tostring(root)), "graph-tool", old["graph-tool"]))
    c = files["central"]
    reject("central_member_tamper", "central_report_member",
           lambda: central({**c, "targeted.log": c["targeted.log"] + b"x"}, old["central"]))
    receipt = json.loads(c["bundle_receipt.json"])
    receipt["source_commit_sha"] = "0" * 40
    reject("central_rehashed_wrong_receipt_source", "central_cas_reference",
           lambda: central(with_sidecar(c, "bundle_receipt.json", receipt), old["central"]))
    member = "bundles/" + CAS + ".validation.zip"
    reject("central_cas_bytes", "central_cas_digest",
           lambda: central({**c, member: c[member] + b"x"}, old["central"]))
    h = files["history"]
    member = "objects/" + historical.EXPECTED["snap"][1] + ".zip"
    reject("historical_object_bytes", "historical_object_digest",
           lambda: old_evidence({**h, member: h[member] + b"x"}))
    return outcomes


def consolidate(inputs, output):
    output = Path(output)
    require(not output.exists(), "output_exists")
    raw = {name: Path(inputs[name]).read_bytes() for name in EXPECTED}
    files = {name: exact(value, name) for name, value in raw.items()}
    old = old_evidence(files["history"])
    data = {n: native(files[n], n, old[n]) for n in ("graph-tool", "snap")}
    data["central"] = central(files["central"], old["central"])
    negative = controls(raw, files, old)
    require(len(negative) == 10, "negative_control_count")
    entries = {n: {"artifact_id": EXPECTED[n][0], "archive_sha256": sha(v), "archive_bytes": len(v),
                   **data.get(n, {"index_sha256": HISTORY_INDEX})} for n, v in raw.items()}
    index = {"schema": "ae46/native-central-evidence-bridge-current/v1", "entries": entries,
             "negative_controls": negative, "source": SOURCE, "native_run": "47675628619",
             "central_run": "47676465084", "scope": "detached evidence; no new central catalog entries",
             "disposition": {"native_consumer_qualification": "passed",
                             "path_replay_semantics": "known_defect_open",
                             "broad_regression": "not_run", "further_extraction": "hold"}}
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        stage = Path(tmp) / "publish"
        stage.mkdir()
        (stage / "objects").mkdir()
        for value in raw.values():
            path = stage / "objects" / (sha(value) + ".zip")
            path.write_bytes(value)
            require(sha(path.read_bytes()) == sha(value), "object_readback")
        payload = wire(index)
        (stage / "index.json").write_bytes(payload)
        (stage / "index.sha256").write_text(sha(payload) + "  index.json\n", encoding="ascii")
        require(sha((stage / "index.json").read_bytes()) == sha(payload), "index_readback")
        require(not output.exists(), "output_exists")
        stage.rename(output)
    return index


def main():
    parser = argparse.ArgumentParser()
    for name in EXPECTED:
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    index = consolidate({n: getattr(args, n.replace("-", "_")) for n in EXPECTED}, args.output)
    print(json.dumps({"schema": index["schema"], "negative_controls": index["negative_controls"],
                      "disposition": index["disposition"]}, sort_keys=True))


if __name__ == "__main__":
    main()
