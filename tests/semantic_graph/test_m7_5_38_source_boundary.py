from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from audit_engine.semantic_audit.ae32b import RepositoryEvidenceTools


def _write(root: Path, relative: str, content: str) -> None:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


class DecisionLedgerSourceBoundaryTests(unittest.TestCase):
    def test_records_are_not_indexed_but_implementation_and_schema_are(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            _write(root, "src/module.py", "VALUE = 1\n")
            _write(root, "audit_engine/decision_ledger/__init__.py", '"""Ledger package."""\n')
            _write(root, "audit_engine/decision_ledger/ledger.py", "def verify():\n    return True\n")
            _write(root, "audit_engine/decision_ledger/schemas/event.json", '{"type":"object"}\n')
            _write(root, "audit_engine/decision_ledger/records/approval.json", '{"approval_id":"APR-1"}\n')
            _write(root, "audit_engine/decision_ledger/records/README.md", "authoritative records\n")

            server = RepositoryEvidenceTools(root)
            indexed = set(server.contents)
            self.assertIn("audit_engine/decision_ledger/__init__.py", indexed)
            self.assertIn("audit_engine/decision_ledger/ledger.py", indexed)
            self.assertIn("audit_engine/decision_ledger/schemas/event.json", indexed)
            self.assertNotIn("audit_engine/decision_ledger/records/approval.json", indexed)
            self.assertNotIn("audit_engine/decision_ledger/records/README.md", indexed)

            rows = {row["path"]: row for row in server.report["source_manifest"]}
            for path in (
                "audit_engine/decision_ledger/records/approval.json",
                "audit_engine/decision_ledger/records/README.md",
            ):
                self.assertEqual(
                    rows[path]["status"], "declared_excluded_decision_ledger_record"
                )
            policy = server.report["audit"]["scope_policy"]
            self.assertEqual(
                policy["declared_source_exclusion_prefixes"][0]["prefix"],
                "audit_engine/decision_ledger/records/",
            )
            self.assertEqual(server.report["audit"]["status"], "complete")


if __name__ == "__main__":
    unittest.main()
