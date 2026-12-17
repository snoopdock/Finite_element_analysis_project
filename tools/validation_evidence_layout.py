"""Opt-in separated validation evidence layout (report schema 1.2).

JUnit outcomes remain XML; ordered property value records are bounded JSON
shards. Reassembly verifies the original parsed XML tree, not original bytes.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

SCHEMA = "validation-junit-properties/v1"
MAX_RAW = 64 * 1024 * 1024
MAX_SHARD = 8 * 1024 * 1024
MAX_FILE = 32 * 1024 * 1024
MAX_SHARDS = 8
STAGES = ("targeted", "regression")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(obj):
    return (json.dumps(obj, ensure_ascii=True, separators=(",", ":"), sort_keys=True,
                       allow_nan=False) + "\n").encode("ascii")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def parse_xml(raw):
    require(type(raw) is bytes and 0 < len(raw) <= MAX_RAW, "Invalid XML input size")
    # Pytest output has no DTD. Reject entity declarations before parsing.
    raw.decode("utf-8")
    require(b"\x00" not in raw and b"<!DOCTYPE" not in raw and b"<!ENTITY" not in raw,
            "Unsupported XML declaration")
    root = ET.fromstring(raw)
    require(root.tag in ("testsuite", "testsuites"), "Unexpected JUnit root")
    return root


def tree_bytes(root):
    return ET.tostring(root, encoding="utf-8", short_empty_elements=True)


def property_groups(root):
    """Paths to properties containers; never traverse their property children."""
    groups = []
    stack = [((), root)]
    while stack:
        path, item = stack.pop()
        if item.tag == "properties":
            require(all(child.tag == "property" and len(child) == 0 for child in item),
                    "Unexpected JUnit property structure")
            groups.append((path, item))
            continue
        require(item.tag != "property", "Property outside properties container")
        stack.extend((path + (i,), child) for i, child in reversed(list(enumerate(item))))
    return groups


def record_for(name, raw):
    return {"path": name, "size_bytes": len(raw), "sha256": sha(raw)}


def shard_name(stage, i):
    return f"{stage}-properties-{i:02d}.json"


def separate(raw, stage):
    require(stage in STAGES, "Unsupported stage")
    root = parse_xml(raw)
    original_tree = sha(tree_bytes(root))
    shards, batch, size, count = [], [], 3, 0
    for path, group in property_groups(root):
        for i, child in enumerate(list(group)):
            line = canonical([list(path), i, list(map(list, child.attrib.items())),
                              child.text, child.tail]).rstrip(b"\n")
            require(len(line) + 3 <= MAX_SHARD, "Individual property exceeds shard capacity")
            if batch and size + len(line) + 1 > MAX_SHARD:
                shards.append(b"[" + b",".join(batch) + b"]\n")
                batch, size = [], 3
            batch.append(line)
            size += len(line) + 1
            count += 1
            group.remove(child)
    if batch:
        shards.append(b"[" + b",".join(batch) + b"]\n")
    require(len(shards) <= MAX_SHARDS, "Too many property shards")
    slim = tree_bytes(root)
    require(len(slim) <= MAX_FILE, "Outcome XML exceeds evidence member cap")
    members = {shard_name(stage, i): data for i, data in enumerate(shards)}
    meta = {"schema": SCHEMA, "property_count": count,
            "original_xml": {"size_bytes": len(raw), "sha256": sha(raw)},
            "parsed_xml_sha256": original_tree,
            "shards": [record_for(name, data) for name, data in members.items()]}
    # Verify lossless parsed-tree roundtrip before any output is published.
    restore(slim, stage, meta, members.__getitem__)
    return slim, meta, members


def checked_record(record, name, read):
    require(type(record) is dict and set(record) == {"path", "size_bytes", "sha256"}
            and record["path"] == name, "Invalid property member record")
    require(type(record["size_bytes"]) is int and 0 < record["size_bytes"] <= MAX_SHARD,
            "Invalid shard size")
    raw = read(name)
    require(record == record_for(name, raw), "Shard digest or size mismatch")
    return raw


def restore(slim, stage, meta, read):
    require(stage in STAGES and type(meta) is dict and set(meta) == {
        "schema", "property_count", "original_xml", "parsed_xml_sha256", "shards"}
        and meta["schema"] == SCHEMA, "Invalid property layout")
    require(type(meta["property_count"]) is int and meta["property_count"] >= 0,
            "Invalid property count")
    original = meta["original_xml"]
    require(type(original) is dict and set(original) == {"size_bytes", "sha256"}
            and type(original["size_bytes"]) is int and 0 < original["size_bytes"] <= MAX_RAW
            and isinstance(original["sha256"], str) and re.fullmatch(r"[a-f0-9]{64}", original["sha256"]),
            "Invalid original XML observation")
    require(isinstance(meta["parsed_xml_sha256"], str)
            and re.fullmatch(r"[a-f0-9]{64}", meta["parsed_xml_sha256"]), "Invalid tree digest")
    require(len(slim) <= MAX_FILE, "Outcome XML exceeds member cap")
    root = parse_xml(slim)
    groups = dict(property_groups(root))
    require(all(len(group) == 0 for group in groups.values()), "Properties remain in outcome XML")
    shards = meta["shards"]
    require(type(shards) is list and len(shards) <= MAX_SHARDS, "Invalid property shard count")
    previous, count = None, 0
    for i, rec in enumerate(shards):
        raw = checked_record(rec, shard_name(stage, i), read)
        records = json.loads(raw)
        require(type(records) is list and bool(records) and raw == canonical(records),
                "Noncanonical or empty property shard")
        for record in records:
            require(type(record) is list and len(record) == 5, "Invalid property record")
            path, index, attrs, body, tail = record
            require(type(path) is list and all(type(k) is int and k >= 0 for k in path)
                    and type(index) is int and index >= 0, "Invalid property coordinate")
            key = (tuple(path), index)
            require(previous is None or previous < key, "Repeated or unordered property coordinate")
            require(tuple(path) in groups and len(groups[tuple(path)]) == index,
                    "Property coordinate missing or out of sequence")
            require(type(attrs) is list and all(type(pair) is list and len(pair) == 2
                    and all(type(v) is str for v in pair) for pair in attrs)
                    and len(dict(attrs)) == len(attrs), "Invalid property attributes")
            require((body is None or type(body) is str) and (tail is None or type(tail) is str),
                    "Invalid property text")
            child = ET.SubElement(groups[tuple(path)], "property", dict(attrs))
            child.text, child.tail = body, tail
            previous, count = key, count + 1
    require(count == meta["property_count"], "Property count mismatch")
    result = tree_bytes(root)
    require(sha(result) == meta["parsed_xml_sha256"], "Reconstructed XML digest mismatch")
    return result


def separate_file(xml: Path, stage):
    require(xml.is_file() and not xml.is_symlink() and xml.stat().st_size <= MAX_RAW,
            "Unsafe or oversized input XML")
    original = xml.read_bytes()
    slim, meta, members = separate(original, stage)
    # Exclusive creation; roll back partial publication on errors.
    created = []
    temp = xml.with_name(xml.name + ".split-tmp")
    try:
        for name, raw in members.items():
            dest = xml.parent / name
            with dest.open("xb") as stream:
                created.append(dest)
                stream.write(raw)
        with temp.open("xb") as stream:
            created.append(temp)
            stream.write(slim)
        temp.replace(xml)
    except BaseException:
        for dest in created:
            dest.unlink(missing_ok=True)
        raise
    return meta


def verify_layout(report, read):
    """Validate all split stages and return exactly their declared shard names."""
    schema = report.get("schema_version")
    names = set()
    for stage, entry in report.get("results", {}).items():
        meta = entry.get("investigation_evidence")
        if schema != "1.2":
            require(meta is None, "Separate evidence requires report schema 1.2")
            continue
        if entry.get("junit") is None:
            require(meta is None, "Orphan property evidence")
            continue
        require(meta is not None, "Missing separated property evidence")
        slim = read(stage + ".xml")
        restore(slim, stage, meta, read)
        for record in meta["shards"]:
            name = record["path"]
            require(name not in names, "Duplicate declared shard")
            names.add(name)
    return names


def reconstruct_cli():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence-dir", type=Path, required=True)
    parser.add_argument("--stage", choices=STAGES, default="targeted")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = args.evidence_dir.resolve()
    def read(name):
        p = root / name
        require(p.is_file() and not p.is_symlink() and p.stat().st_size <= MAX_FILE,
                "Unsafe evidence member")
        return p.read_bytes()
    report = json.loads(read("validation_report.json"))
    require(read("validation_report.sha256") ==
            (sha(read("validation_report.json")) + "  validation_report.json\n").encode("ascii"),
            "Report digest mismatch")
    verify_layout(report, read)
    entry = report["results"][args.stage]
    slim = read(args.stage + ".xml")
    require(entry["junit"] == record_for(args.stage + ".xml", slim), "Outcome XML digest mismatch")
    result = restore(slim, args.stage, entry["investigation_evidence"], read)
    with args.output.open("xb") as output:
        output.write(result)


if __name__ == "__main__":
    reconstruct_cli()
