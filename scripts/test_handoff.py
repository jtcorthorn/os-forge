"""Local, synthetic checks for a fresh build and a receiving-side readback."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import check_handoff
import forge


class HandoffTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='handoff-test-')
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.source = self.root / 'approved.md'
        self.copy = self.root / 'received.md'
        self.source.write_bytes(b'16 May')

    def test_isolated_generator_refuses_preview_and_apply_before_writing(self):
        target = self.root / 'workspace'
        with patch.object(forge, 'FACTORY', self.root / 'isolated'):
            for language in ('es', 'en'):
                for apply in (False, True):
                    with self.subTest(language=language, apply=apply):
                        with self.assertRaisesRegex(ValueError, 'complete OS Forge package'):
                            forge.deploy({'owner': 'Example', 'entry_language': language}, target, apply)
                        self.assertFalse(target.exists())

    def test_legacy_partial_build_without_managed_map_cannot_pass(self):
        meta = self.root / '_meta'
        meta.mkdir()
        files = {'approved.md': {'sha256': forge.sha(self.source.read_bytes())}}
        (meta / 'forge-manifest.json').write_text(json.dumps({'files': files}), encoding='utf-8')
        (self.root / 'MAPA.md').write_text('# Unmanaged map', encoding='utf-8')
        result = forge.verify(self.root)
        self.assertFalse(result['root_map_managed'])
        self.assertFalse(result['pass'])

    def test_existing_links_can_lead_to_old_and_corrected_dates(self):
        result = check_handoff.demo()
        self.assertTrue(result['pass'], result)
        self.assertIn('14 May', result['before']['found'])
        self.assertEqual(result['after']['found'], result['approved'])

    def test_verification_keeps_previous_build_distinct_from_current_checker(self):
        target = self.root / 'workspace'
        with patch.object(forge, 'VERSION', '1.0.0'):
            forge.deploy({'owner': 'Example'}, target, apply=True)
        result = forge.verify(target)
        self.assertTrue(result['pass'])
        self.assertEqual(result['deployed_version'], '1.0.0')
        self.assertEqual(result['checker_version'], forge.VERSION)
        self.assertNotEqual(result['checker_version'], result['deployed_version'])

    def test_missing_and_same_file_are_inconclusive(self):
        for candidate in (self.copy, self.root, self.source):
            self.assertEqual(check_handoff.compare(self.source, candidate)['status'], 'incomplete')
        self.assertFalse(self.copy.exists())

    def test_same_length_wrong_copy_and_repeat_read(self):
        self.copy.write_bytes(b'14 May')
        self.assertEqual(check_handoff.compare(self.source, self.copy)['status'], 'different')
        self.assertEqual(self.copy.read_bytes(), b'14 May')
        self.copy.write_bytes(b'16 May')
        before = {p: p.read_bytes() for p in self.root.iterdir()}
        for _ in range(2):
            self.assertEqual(check_handoff.compare(self.source, self.copy)['status'], 'match')
        self.assertEqual(before, {p: p.read_bytes() for p in self.root.iterdir()})

    def test_access_denied_and_mid_read_change_are_inconclusive(self):
        self.copy.write_bytes(b'16 May')
        with patch.object(check_handoff, 'digest', side_effect=PermissionError):
            self.assertEqual(check_handoff.compare(self.source, self.copy)['status'], 'incomplete')
        read = check_handoff.digest

        def edit_after_read(stream):
            value = read(stream)
            if Path(stream.name) == self.copy:
                self.copy.write_bytes(b'Room confirmed')
            return value

        with patch.object(check_handoff, 'digest', side_effect=edit_after_read):
            self.assertEqual(check_handoff.compare(self.source, self.copy)['status'], 'incomplete')
