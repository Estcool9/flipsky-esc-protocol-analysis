import hashlib
import json
from pathlib import Path
import plistlib
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from scripts.inspect_macos_app import inspect, read_or_run


def manifest_file(root, archive_path, data):
    path = root / 'files' / archive_path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return {'path': str(path), 'archive_path': archive_path, 'size_bytes': len(data),
            'sha256': hashlib.sha256(data).hexdigest()}


class MacosInspectionTests(unittest.TestCase):
    def test_cache_is_bound_to_source_command_and_exact_output(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            command = ['rz-bin', '-sj', '/sample/one']
            completed = subprocess.CompletedProcess(command, 0, '{"symbols": []}', '')
            with patch('scripts.inspect_macos_app.subprocess.run', return_value=completed) as run:
                result = read_or_run(root, 'symbols', command, 90, native_sha256='1' * 64)
                self.assertEqual(read_or_run(root, 'symbols', command, 90, native_sha256='1' * 64), result)
                self.assertEqual(run.call_count, 1)
                for other_command, digest in [(command, '2' * 64),
                                                (['rz-bin', '-sj', '/sample/two'], '1' * 64)]:
                    with self.assertRaisesRegex(ValueError, 'cached evidence identity mismatch'):
                        read_or_run(root, 'symbols', other_command, 90, native_sha256=digest)
                (root / 'symbols.json').write_text('{"symbols": [{"name": "tampered"}]}')
                with self.assertRaisesRegex(ValueError, 'cached evidence identity mismatch'):
                    read_or_run(root, 'symbols', command, 90, native_sha256='1' * 64)
                self.assertEqual(run.call_count, 1)

    def test_legacy_cache_is_not_silently_adopted_or_overwritten(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            cached = root / 'symbols.json'
            cached.write_text('{"symbols": [{"name": "old-binary"}]}')
            before = cached.read_bytes()
            with patch('scripts.inspect_macos_app.subprocess.run') as run:
                with self.assertRaisesRegex(ValueError, 'unbound or incomplete cached evidence'):
                    read_or_run(root, 'symbols', ['rz-bin', '-sj', '/new/binary'], 90,
                                native_sha256='2' * 64)
                run.assert_not_called()
            self.assertEqual(cached.read_bytes(), before)

    def test_plist_identity_is_verified_before_any_reader_runs(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            native = manifest_file(root, 'Tool.app/Contents/MacOS/Tool', b'synthetic native input')
            plist = manifest_file(root, 'Tool.app/Contents/Info.plist',
                                  plistlib.dumps({'CFBundleShortVersionString': '1.4'}))
            (root / 'extraction-manifest.json').write_text(json.dumps({'files': [native, plist]}))
            Path(plist['path']).write_bytes(plistlib.dumps({'CFBundleShortVersionString': '1.7'}))
            with patch('scripts.inspect_macos_app.subprocess.run') as run:
                with self.assertRaisesRegex(ValueError, 'extracted file identity differs'):
                    inspect(root)
                run.assert_not_called()

    def test_separate_output_preserves_legacy_evidence_and_supports_verified_reuse(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            native = manifest_file(root, 'Tool.app/Contents/MacOS/Tool', b'synthetic native input')
            plist = manifest_file(root, 'Tool.app/Contents/Info.plist',
                                  plistlib.dumps({'CFBundleShortVersionString': '1.4'}))
            (root / 'extraction-manifest.json').write_text(json.dumps({'files': [native, plist]}))
            legacy = root / 'native-summary.json'
            legacy.write_text('historical evidence')
            output = root / 'analysis-v2'
            def static_reader(command, **kwargs):
                result = {'symbols': []} if command[1] == '-sj' else {}
                return subprocess.CompletedProcess(command, 0, json.dumps(result), '')
            with patch('scripts.inspect_macos_app.subprocess.run', side_effect=static_reader) as run:
                summary = inspect(root, output)
                self.assertEqual(inspect(root, output), summary)
                self.assertEqual(run.call_count, 4)
            self.assertEqual(legacy.read_text(), 'historical evidence')
            self.assertEqual(summary['verified_plist_files'], [plist])
            self.assertEqual(summary['plist'][0]['CFBundleShortVersionString'], '1.4')
            self.assertEqual(len(list(output.glob('*.provenance.json'))), 4)


if __name__ == '__main__':
    unittest.main()
