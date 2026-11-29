#!/usr/bin/env python3
"""Build and replay M7.5.13 extractor execution evidence."""
import argparse
import json
import sys
from pathlib import Path

# Executing a script from tools/ puts that directory, not the repository root,
# at sys.path[0]. Pin imports to this checkout explicitly.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from audit_engine.semantic_audit.ae32c.git_object_source import GitObjectSourceProvider
from audit_engine.semantic_audit.epistemic.source_inventory import build_source_extractor_inventory
from audit_engine.semantic_audit.epistemic.extractor_execution import (
    build_extractor_execution_report, verify_extractor_execution_report,
)


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write(path, value):
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_name(target.name + ".tmp")
    temporary.write_text(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )
    temporary.replace(target)


def _source_reader(args, source_manifest):
    if args.source_mode == "git-object":
        return GitObjectSourceProvider(args.repository, source_manifest)
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="cmd", required=True)

    execute = subparsers.add_parser("execute")
    execute.add_argument("--repository", default=".")
    execute.add_argument("--source-manifest", required=True)
    execute.add_argument("--inventory-output", required=True)
    execute.add_argument("--report-output", required=True)
    execute.add_argument("--source-mode", choices=("worktree", "git-object"),
                         default="worktree")

    verify = subparsers.add_parser("verify")
    verify.add_argument("--repository", default=".")
    verify.add_argument("--source-manifest", required=True)
    verify.add_argument("--inventory", required=True)
    verify.add_argument("--report", required=True)
    verify.add_argument("--source-mode", choices=("worktree", "git-object"),
                         default="worktree")

    args = parser.parse_args()
    source_manifest = read(args.source_manifest)
    reader = _source_reader(args, source_manifest)

    if args.cmd == "execute":
        inventory = build_source_extractor_inventory(source_manifest)
        if reader is None:
            report = build_extractor_execution_report(
                source_manifest, inventory, args.repository)
        else:
            report = build_extractor_execution_report(
                source_manifest, inventory, source_reader=reader)
        write(args.inventory_output, inventory)
        write(args.report_output, report)
        print(json.dumps({
            "schema": report["schema"],
            "source_reader_identity": report.get("source_reader_identity"),
            "execution_status": report["execution_status"],
            "candidate_count": report["candidate_count"],
            "outcome_count": report["outcome_count"],
            "outcome_counts": report["outcome_counts"],
            "report_sha256": report["report_sha256"],
        }, sort_keys=True))
    else:
        result = verify_extractor_execution_report(
            source_manifest, read(args.inventory), read(args.report),
            args.repository if reader is None else None,
            source_reader=reader,
        )
        print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
