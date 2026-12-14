#!/usr/bin/env python3
"""Regression tests for the G02.2 archive-admission boundary (no downloads)."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import admit
import qualify


class ArchivePinTests(unittest.TestCase):
    def test_historical_evidence_agreement(self):
        pin = admit.validate_grammar_pin()
        self.assertEqual(pin['bytes'], 8139)
        self.assertEqual(len(pin['sha256']), 64)
        self.assertEqual(pin['sha256'],
            'a2a1f146c3d689001d96f02acd9fa468658520a2a6ca57e754bd331b3ec5ce71')

    def test_exact_observed_grammar_accepted(self):
        observed = {'bytes': 8139, 'sha256':
            'a2a1f146c3d689001d96f02acd9fa468658520a2a6ca57e754bd331b3ec5ce71'}
        self.assertTrue(admit.compare_fingerprints(observed, admit.validate_grammar_pin()))

    def test_original_truncated_pin_rejected(self):
        with patch.object(admit, 'GRAMMAR_SHA',
                'a2a1f146c3d689001d96f02acd9fa468520a2a6ca57e754bd331b3ec5ce71'):
            with self.assertRaisesRegex(ValueError, 'Malformed'):
                admit.validate_grammar_pin()

    def test_well_formed_but_wrong_pin_rejected(self):
        with patch.object(admit, 'GRAMMAR_SHA', '0'*64):
            with self.assertRaisesRegex(ValueError, 'disagrees'):
                admit.validate_grammar_pin()

    def test_changed_size_rejected(self):
        expected = admit.validate_grammar_pin()
        self.assertFalse(admit.compare_fingerprints(dict(expected, bytes=8140), expected))

    def test_same_size_wrong_digest_rejected(self):
        expected = admit.validate_grammar_pin()
        self.assertFalse(admit.compare_fingerprints(dict(expected, sha256='0'*64), expected))

    def test_real_file_fingerprint_and_mutation(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)/'sample.zip'
            p.write_bytes(b'abc')
            expected = {'bytes': 3, 'sha256':
                'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad'}
            self.assertTrue(admit.compare_fingerprints(qualify.fingerprint(p), expected))
            p.write_bytes(b'abd')
            self.assertFalse(admit.compare_fingerprints(qualify.fingerprint(p), expected))

    def test_binary_pin_well_formed(self):
        _, size, sha, _ = qualify.PROFILES['5_7_0']
        self.assertEqual(admit.validate_pin({'bytes': size, 'sha256': sha}),
                         {'bytes': size, 'sha256': sha})


if __name__ == '__main__':
    unittest.main(verbosity=2)
