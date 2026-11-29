from __future__ import annotations

import tarfile
import tempfile
import unittest
import zipfile
from pathlib import Path

from setuptools.build_meta import build_sdist, build_wheel

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_SUFFIX = "audit_engine/decision_ledger/schemas/ledger-event-v1.schema.json"
RECORDS_MARKER = "audit_engine/decision_ledger/records/"


class DecisionLedgerPackagingBoundaryTests(unittest.TestCase):
    def test_schema_is_packaged_but_operational_records_are_not(self):
        with tempfile.TemporaryDirectory() as output:
            wheel_name = build_wheel(output)
            sdist_name = build_sdist(output)
            output_path = Path(output)

            wheel_path = output_path / wheel_name
            with zipfile.ZipFile(wheel_path) as archive:
                wheel_names = archive.namelist()
            self.assertTrue(any(name.endswith(SCHEMA_SUFFIX) for name in wheel_names))
            self.assertFalse(any(RECORDS_MARKER in name for name in wheel_names))

            sdist_path = output_path / sdist_name
            with tarfile.open(sdist_path, "r:gz") as archive:
                sdist_names = archive.getnames()
            self.assertTrue(any(name.endswith("/" + SCHEMA_SUFFIX) for name in sdist_names))
            self.assertFalse(any(RECORDS_MARKER in name for name in sdist_names))


if __name__ == "__main__":
    unittest.main()
