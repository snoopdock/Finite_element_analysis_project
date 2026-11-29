"""Integration of M7.5.13 extraction with immutable Git-object source bytes."""
from __future__ import annotations

import hashlib
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.ae32c_source_snapshot_manifest import capture_manifest, verify_manifest
from audit_engine.semantic_audit.ae32c.git_object_source import GitObjectSourceProvider
from audit_engine.semantic_audit.epistemic.source_inventory import build_source_extractor_inventory
from audit_engine.semantic_audit.epistemic.extractor_execution import (
    build_extractor_execution_report, verify_extractor_execution_report,
)


class GitObjectExtractorIntegrationTests(unittest.TestCase):
    def _git(self, root: Path, *args: str) -> str:
        result = subprocess.run(["git", *args], cwd=root, text=True,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
        return result.stdout.strip()

    def test_extractor_and_replay_read_committed_bytes_not_worktree(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self._git(root, "init")
            self._git(root, "config", "user.email", "audit-test@example.invalid")
            self._git(root, "config", "user.name", "Audit Test")
            (root / "src").mkdir()
            committed = b"VALUE = 'committed'\n"
            (root / "src" / "module.py").write_bytes(committed)
            symlink_available = True
            try:
                (root / "src" / "linked.py").symlink_to("module.py")
            except (OSError, NotImplementedError):
                symlink_available = False
            self._git(root, "add", ".")
            self._git(root, "commit", "-m", "initial source")
            manifest = capture_manifest(root, event_name="push",
                                        repository_name="test/repo",
                                        ref="refs/heads/test")
            manifest["status"] = "VERIFIED"
            manifest["verification"]["status"] = "VERIFIED"
            payload = {k: v for k, v in manifest.items() if k != "manifest_sha256"}
            manifest["manifest_sha256"] = hashlib.sha256(
                (json.dumps(payload, ensure_ascii=False, sort_keys=True,
                            separators=(",", ":"), allow_nan=False) + "\n").encode()
            ).hexdigest()
            manifest_path = root.parent / (root.name + "-source-manifest.json")
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
            manifest = verify_manifest(root, manifest_path)
            provider = GitObjectSourceProvider(root, manifest)
            inventory = build_source_extractor_inventory(manifest)

            # The worktree is intentionally changed after provider construction.
            (root / "src" / "module.py").write_text("CHANGED = True\n", encoding="utf-8")
            report = build_extractor_execution_report(manifest, inventory,
                                                       source_reader=provider)
            outcome = next(x for x in report["outcomes"]
                           if x["source_path"] == "src/module.py")
            self.assertEqual(outcome["status"], "EXECUTED")
            self.assertEqual(outcome["source_content_sha256"],
                             hashlib.sha256(committed).hexdigest())
            self.assertTrue(any(x["symbol"] == "VALUE"
                                for x in outcome["result"]["symbols"]))
            self.assertFalse(any(x["symbol"] == "CHANGED"
                                 for x in outcome["result"]["symbols"]))
            if symlink_available:
                link = next(x for x in report["outcomes"]
                            if x["source_path"] == "src/linked.py")
                self.assertEqual(link["status"], "UNSUPPORTED_INPUT")
                self.assertEqual(link["diagnostic_code"], "source_not_regular_file_blob")
            replay = verify_extractor_execution_report(
                manifest, inventory, report, source_reader=provider)
            self.assertTrue(replay["replay_matches"])


if __name__ == "__main__":
    unittest.main()
