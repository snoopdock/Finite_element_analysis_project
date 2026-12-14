"""Offline regression tests for the G03.2a-C01 modern layout boundary."""
from pathlib import Path
import tempfile
import unittest
from modern_classpath import resolve_probe_classpath, CORE_PATH


class ModernClasspathTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / 'distribution'
        (self.root / 'bin').mkdir(parents=True)
        (self.root / 'lib').mkdir()

    def file(self, relative):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b'layout fixture, not executable JAR')
        return path.resolve()

    def resolve(self, text):
        return resolve_probe_classpath(self.root, {'Class-Path': text})

    def test_exact_modern_layout_and_order(self):
        core = self.file('lib/groove-8.0.0.jar')
        dep = self.file('lib/picocli-4.7.7.jar')
        self.assertEqual(CORE_PATH, 'lib/groove-8.0.0.jar')
        self.assertEqual(self.resolve('../lib/groove-8.0.0.jar ../lib/picocli-4.7.7.jar'), [core, dep])

    def test_historical_style_path_rejected(self):
        self.file('bin/groove-8_0_0.jar')
        with self.assertRaisesRegex(RuntimeError, 'Pinned modern core'):
            self.resolve('groove-8_0_0.jar')

    def test_unlisted_core_not_added(self):
        self.file('lib/groove-8.0.0.jar')
        self.file('lib/picocli-4.7.7.jar')
        with self.assertRaisesRegex(RuntimeError, 'Pinned modern core'):
            self.resolve('../lib/picocli-4.7.7.jar')

    def test_missing_dependency_rejected(self):
        self.file('lib/groove-8.0.0.jar')
        with self.assertRaisesRegex(RuntimeError, 'missing or outside'):
            self.resolve('../lib/groove-8.0.0.jar ../lib/missing.jar')

    def test_outside_root_rejected(self):
        self.file('lib/groove-8.0.0.jar')
        outside = self.root.parent / 'outside.jar'
        outside.write_bytes(b'outside')
        with self.assertRaisesRegex(RuntimeError, 'missing or outside'):
            self.resolve('../lib/groove-8.0.0.jar ../../outside.jar')

    def test_duplicate_resolved_entry_rejected(self):
        self.file('lib/groove-8.0.0.jar')
        with self.assertRaisesRegex(RuntimeError, 'Duplicate'):
            self.resolve('../lib/groove-8.0.0.jar ../lib/./groove-8.0.0.jar')

    def test_empty_manifest_rejected(self):
        with self.assertRaisesRegex(RuntimeError, 'Empty'):
            resolve_probe_classpath(self.root, {})


if __name__ == '__main__':
    unittest.main(verbosity=2)
