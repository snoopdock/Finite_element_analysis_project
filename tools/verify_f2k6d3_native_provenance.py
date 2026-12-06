"""Typed detached-native/central-CAS evidence bridge; no central-report fabrication."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET
import zipfile

EXPECTED={
    "graph-tool":(15993493379,"0ef3f6b07b7bf9f77f16e0bf7f0a7f32565d7286006cf00f65930b70982e722d",21),
    "snap":(15993806750,"148f083b4f52f5341077dd5f1554778ab439f63eb2303be2218010b9209895d2",28),
    "central":(15994266084,"ca57ab56dd17360ca7a5f4d79941fc477b4ad7aa1c70e890c07a7614e3608da6",1468),
}
NATIVE_SOURCE="ae9f0fede8fa41c8da5ee4a66fb0d4c22d6007cd"
CENTRAL_SOURCE="04b71b6bcfdf419037f92e879ea0a72513e6d627"
CENTRAL_CAS="888179f88193f39df13a22414a4910118d623d46d27d47e3bcd83c862cc1d8b8"
CENTRAL_REPORT="5da5b5e6c4c32d9a59b68cf6aaae088385e1c118b7cb9b79d9211af84a259099"
OI="docs/audit-engine/AE-46-Operational-Improvement-Backlog.md"


def require(condition,message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def wire(value):
    return (json.dumps(value,sort_keys=True,separators=(",",":"))+"\n").encode()


def archive(raw):
    require(len(raw)<=64*1024*1024,"archive_input_limit")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names=z.namelist()
        require(len(names)==len(set(names)) and all(
            n and not n.startswith("/") and "\\" not in n and ".." not in Path(n).parts
            and not n.endswith("/") for n in names),"archive_members_invalid")
        require(sum(x.file_size for x in z.infolist())<=64*1024*1024,"archive_size_limit")
        require(z.testzip() is None,"archive_crc_failure")
        return {n:z.read(n) for n in names}


def junit(raw,count):
    require(b"<!DOCTYPE" not in raw and b"<!ENTITY" not in raw,"xml_dtd_forbidden")
    root=ET.fromstring(raw)
    cases=root.findall(".//testcase")
    keys=[(c.attrib["classname"],c.attrib["name"]) for c in cases]
    require(len(keys)==len(set(keys))==count,"junit_identity_count")
    require(all(c.find(tag) is None for c in cases for tag in ("failure","error","skipped")),"junit_not_passed")
    return root,keys


def native_files(files,backend):
    seen={}
    for line in files["SHA256SUMS"].decode("ascii").splitlines():
        match=re.fullmatch(r"([0-9a-f]{64})  \./([A-Za-z0-9_.-]+)",line)
        require(match is not None,"manifest_line_invalid")
        digest,name=match.groups()
        require(name not in seen and name!="SHA256SUMS","manifest_duplicate")
        seen[name]=digest
    require(set(seen)==set(files)-{"SHA256SUMS"},"manifest_membership")
    require(all(sha(files[name])==digest for name,digest in seen.items()),"manifest_digest")
    require(files["source.txt"].decode().strip()==NATIVE_SOURCE,"native_source")
    root,keys=junit(files["targeted.xml"],EXPECTED[backend][2])
    receipts={}
    for p in root.findall(".//property"):
        name=p.attrib["name"]
        require(name.startswith(("f2k6d1_","f2k6d2_")) and name not in receipts,"native_receipt_identity")
        val=json.loads(p.attrib["value"])
        require(val["source"]==NATIVE_SOURCE and val["backend"]==backend,"native_receipt_scope")
        receipts[name]=sha(wire(val))
    require(len(receipts)==len(keys),"native_receipt_count")
    require(sum(n.startswith("f2k6d1_") for n in receipts)==11,"native_retained_count")
    return {"backend":backend,"source":NATIVE_SOURCE,"tests":len(keys),
        "junit_sha256":sha(files["targeted.xml"]),"files":seen,"receipts":receipts,
        "identities_sha256":sha(wire(sorted(keys)))}


def central_files(files):
    report=json.loads(files["validation_report.json"])
    receipt=json.loads(files["bundle_receipt.json"])
    entry=json.loads(files["catalog/catalog_entry.json"])
    require(sha(files["validation_report.json"])==CENTRAL_REPORT,"central_report_digest")
    require(report["target_commit_sha"]==CENTRAL_SOURCE and report["profile_id"]=="G3.0.59"
        and report["status"]=="passed" and report["engine_unit_tests"]["count"]==53,"central_report_scope")
    require(receipt["bundle_sha256"]==entry["bundle_sha256"]==CENTRAL_CAS,"central_cas_reference")
    require(receipt["report_sha256"]==entry["report_sha256"]==CENTRAL_REPORT
        and receipt["source_commit_sha"]==entry["source_commit_sha"]==CENTRAL_SOURCE,"central_source_reference")
    require(entry["receipt_sha256"]==sha(files["bundle_receipt.json"]),"central_receipt_digest")
    bundle=files["bundles/"+CENTRAL_CAS+".validation.zip"]
    require(sha(bundle)==CENTRAL_CAS and len(bundle)==receipt["byte_size"]==entry["bundle_size_bytes"],"central_cas_digest")
    digests={sha(value) for value in archive(bundle).values()}
    require(CENTRAL_REPORT in digests and sha(files["targeted.xml"]) in digests,"central_cas_members")
    root,keys=junit(files["targeted.xml"],EXPECTED["central"][2])
    require(sum("reconstructed" in p.attrib["name"] for p in root.findall(".//property"))==102,"central_inverse_count")
    return {"source":CENTRAL_SOURCE,"profile":"G3.0.59","bundle_sha256":CENTRAL_CAS,
        "report_sha256":CENTRAL_REPORT,"catalog_entry_sha256":sha(files["catalog/catalog_entry.json"]),
        "junit_sha256":sha(files["targeted.xml"]),"tests":len(keys),
        "engine_commit":report["engine_commit_sha"],"independent_engine_tests":53,
        "identities_sha256":sha(wire(sorted(keys)))}


def consolidate(inputs,output,repository):
    def git(*args):
        return subprocess.check_output(["git","-C",str(repository),*args],timeout=30)
    require(git("diff","--name-only",NATIVE_SOURCE,CENTRAL_SOURCE).decode().splitlines()==[OI],"source_delta_scope")
    original=git("show",NATIVE_SOURCE+":"+OI)
    successor=git("show",CENTRAL_SOURCE+":"+OI)
    require(successor.startswith(original) and len(successor)>len(original),"source_delta_not_append_only")
    output=Path(output)
    output.mkdir(parents=True,exist_ok=False)
    objects=output/"objects"
    objects.mkdir()
    entries={}
    for backend,(artifact,digest,count) in EXPECTED.items():
        raw=Path(inputs[backend]).read_bytes()
        require(sha(raw)==digest,"archive_digest_mismatch")
        files=archive(raw)
        data=central_files(files) if backend=="central" else native_files(files,backend)
        (objects/(digest+".zip")).write_bytes(raw)
        entries[backend]={"artifact_id":artifact,"archive_sha256":digest,"archive_bytes":len(raw),**data}
    index={"schema":"ae46/native-central-evidence-bridge/v1","entries":entries,
        "source_relation":{"native":NATIVE_SOURCE,"central":CENTRAL_SOURCE,
            "only_changed_path":OI,"append_only":True},
        "scope":"historical detached native archives linked to existing central CAS; not central catalog entries"}
    raw=wire(index)
    (output/"index.json").write_bytes(raw)
    (output/"index.sha256").write_text(sha(raw)+"  index.json\n",encoding="ascii")
    require(sha((output/"index.json").read_bytes())==sha(raw),"index_readback")
    for entry in entries.values():
        require(sha((objects/(entry["archive_sha256"]+".zip")).read_bytes())==entry["archive_sha256"],"object_readback")
    return index


def main():
    parser=argparse.ArgumentParser()
    for name in EXPECTED:
        parser.add_argument("--"+name,required=True)
    parser.add_argument("--output",required=True)
    parser.add_argument("--repository",default=".")
    args=parser.parse_args()
    index=consolidate({name:getattr(args,name.replace("-","_")) for name in EXPECTED},args.output,args.repository)
    print(json.dumps({"schema":index["schema"],"entries":{key:value["tests"] for key,value in index["entries"].items()}},sort_keys=True))


if __name__=="__main__":
    main()
