"""Schema 1.2 split evidence contract; no target checkout dependency."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import validation_evidence_layout as layout
import validation_split_store as store
import verify_validation_evidence as verifier
import validation_registry_runner as runner

XML = (b'<testsuites><testsuite tests="1" failures="0" errors="0" skipped="0">'
       b'<properties><property name="repeat" value="a&amp;b"/>'
       b'<property name="repeat" value="two"/></properties><testcase name="x">'
       b'<properties><property name="nested" value="three"/></properties>'
       b'</testcase></testsuite></testsuites>')


class LayoutTests(unittest.TestCase):
    def test_roundtrip_duplicate_names_and_location(self):
        slim, meta, shards = layout.separate(XML, "targeted")
        self.assertNotIn(b'<property ', slim)
        self.assertEqual(meta["property_count"], 3)
        self.assertEqual(layout.restore(slim, "targeted", meta, shards.__getitem__),
                         layout.tree_bytes(layout.parse_xml(XML)))

    def test_empty_properties(self):
        raw = b'<testsuite tests="1"><testcase name="x"/></testsuite>'
        slim, meta, shards = layout.separate(raw, "targeted")
        self.assertEqual(shards, {})
        self.assertEqual(meta["property_count"], 0)
        self.assertEqual(layout.restore(slim, "targeted", meta, shards.__getitem__), slim)

    def test_multishard_and_reordered_manifest(self):
        with patch.object(layout, "MAX_SHARD", 105):
            slim, meta, shards = layout.separate(XML, "targeted")
            self.assertGreater(len(shards), 1)
            bad = {**meta, "shards": list(reversed(meta["shards"]))}
            with self.assertRaises(ValueError):
                layout.restore(slim, "targeted", bad, shards.__getitem__)

    def test_resealed_property_change_fails_tree_binding(self):
        slim, meta, shards = layout.separate(XML, "targeted")
        name, raw = next(iter(shards.items()))
        rows = json.loads(raw)
        rows[0][2][1][1] = "changed"
        altered = layout.canonical(rows)
        bad = {**meta, "shards": [layout.record_for(name, altered)]}
        with self.assertRaises(ValueError):
            layout.restore(slim, "targeted", bad, {name: altered}.__getitem__)

    def test_missing_duplicate_and_inline_property_rejected(self):
        slim, meta, shards = layout.separate(XML, "targeted")
        with self.assertRaises(KeyError):
            layout.restore(slim, "targeted", meta, {}.__getitem__)
        name, raw = next(iter(shards.items()))
        rows = json.loads(raw)
        altered = layout.canonical([rows[0], *rows])
        bad = {**meta, "property_count": 4, "shards": [layout.record_for(name, altered)]}
        with self.assertRaises(ValueError):
            layout.restore(slim, "targeted", bad, {name: altered}.__getitem__)
        with self.assertRaises(ValueError):
            layout.restore(XML, "targeted", meta, shards.__getitem__)

    def test_runner_opt_in_records_slim_xml_and_shards(self):
        from types import SimpleNamespace
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            def execute(*args, **kwargs):
                (root / "targeted.xml").write_bytes(XML)
                return SimpleNamespace(returncode=0)
            with patch.object(runner.subprocess, "run", execute):
                result = runner.run_command("targeted", ["python", "-m", "pytest"],
                                            root, root, separate_evidence=True)
            self.assertEqual(result["status"], "passed")
            self.assertEqual(result["counts"]["tests"], 1)
            self.assertIn("investigation_evidence", result)
            self.assertNotIn(b"<property ", (root / "targeted.xml").read_bytes())
            self.assertEqual(result["junit"], layout.record_for("targeted.xml",
                                                               (root / "targeted.xml").read_bytes()))

    def test_file_roundtrip_store_and_undeclared_member(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            evidence = root / "evidence"
            evidence.mkdir()
            xml = evidence / "targeted.xml"
            xml.write_bytes(XML)
            meta = layout.separate_file(xml, "targeted")
            files = {p.name: p.read_bytes() for p in evidence.iterdir()}
            counts = dict(tests=1, failures=0, errors=0, skipped=0)
            report = {"schema_version": "1.2", "status": "passed", "profile_id": "G3.0.115",
                      "target_commit_sha": "a"*40, "engine_commit_sha": "b"*40,
                      "started_at": "2026-01-01T00:00:00+00:00",
                      "finished_at": "2026-01-01T00:00:01+00:00",
                      "regression_mode": "profile", "error": None,
                      "engine_unit_tests": {"status": "passed", "count": 1,
                                             "log": layout.record_for("engine-unit-tests.log", b"Ran 1 test in 0s\nOK\n")},
                      "results": {"targeted": {"status": "passed", "exit_code": 0,
                                  "log": layout.record_for("targeted.log", b"passed\n"),
                                  "junit": layout.record_for("targeted.xml", files["targeted.xml"]),
                                  "counts": counts, "investigation_evidence": meta},
                                  "regression": {"status": "not_run"}}}
            files["engine-unit-tests.log"] = b"Ran 1 test in 0s\nOK\n"
            files["targeted.log"] = b"passed\n"
            raw = layout.canonical(report)
            files["validation_report.json"] = raw
            files["validation_report.sha256"] = (layout.sha(raw) + "  validation_report.json\n").encode()
            for name, data in files.items():
                (evidence / name).write_bytes(data)
            self.assertEqual(verifier.verify(evidence)["status"], "passed")
            cas = store.EvidenceBundleStore(root / "cas")
            receipt = cas.publish(evidence)
            self.assertEqual(cas.verify(receipt.bundle_sha256).report_sha256, layout.sha(raw))
            self.assertFalse(cas.publish(evidence).committed)
            (evidence / "extra.json").write_text("{}")
            with self.assertRaises(ValueError):
                verifier.verify(evidence)
            with self.assertRaises(store.EvidenceBundleError):
                cas.publish(evidence)
