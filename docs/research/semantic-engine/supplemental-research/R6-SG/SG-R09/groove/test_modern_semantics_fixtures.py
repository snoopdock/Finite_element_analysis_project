#!/usr/bin/env python3
"""Offline G03.2b fixture-generation regression; no native-runtime claim."""
import hashlib
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET
from modern_semantics_fixtures import generate, check_fixtures, CASES


class FixtureTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.a = self.root/'a'
        generate(self.a)

    def test_inventory_and_determinism(self):
        b = self.root/'b'
        self.assertEqual(generate(b), [c[0] for c in CASES])
        self.assertEqual(check_fixtures(self.a), 7)
        self.assertEqual(check_fixtures(b), 7)
        def inventory(root):
            return {str(f.relative_to(root)): hashlib.sha256(f.read_bytes()).hexdigest()
                    for f in root.rglob('*') if f.is_file()}
        self.assertEqual(len(inventory(self.a)), 28)
        self.assertEqual(inventory(self.a), inventory(b))

    def test_independent_host_structure(self):
        ns = {'g':'http://www.gupro.de/GXL/gxl-1.0.dtd'}
        for name, sem, regex, kind, n, expected in CASES:
            with self.subTest(case=name):
                g = ET.parse(self.a/(name+'.gps')/'start.gst').find('g:graph',ns)
                self.assertEqual(len(g.findall('g:node',ns)), 2*n if kind=='overlap' else 2)
                labels = [e.find('g:attr/g:string',ns).text for e in g.findall('g:edge',ns)]
                expanded = sum(1 if l=='a' else int(l[5:].split(':')[0])
                               if l.startswith('mult=') else 0 for l in labels)
                self.assertEqual(expanded, n)

    def test_unknown_endpoint_rejected(self):
        f = self.a/'overlap-spo.gps'/'start.gst'
        f.write_bytes(f.read_bytes().replace(b'from="n0"', b'from="n999"', 1))
        with self.assertRaisesRegex(ValueError, 'incidence'):
            check_fixtures(self.a)

    def test_profile_mutation_rejected(self):
        f = self.a/'overlap-spo.gps'/'system.properties'
        f.write_text(f.read_text().replace('SPO-multi','DPO'))
        with self.assertRaisesRegex(ValueError, 'profile'):
            check_fixtures(self.a)

    def test_extra_file_rejected(self):
        (self.a/'overlap-spo.gps'/'extra.txt').write_text('extra')
        with self.assertRaisesRegex(ValueError, 'inventory'):
            check_fixtures(self.a)


if __name__ == '__main__':
    unittest.main(verbosity=2)
