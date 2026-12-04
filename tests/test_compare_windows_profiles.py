import hashlib
import json
from pathlib import Path
import tempfile
import unittest
import zlib

from scripts.compare_windows_profiles import analyze, summarize_profile, profile_delta, reparse_extracted


def xml(ids, types, maximum='100', marker=''):
    values = ''.join(f'<{key}><valName>{"Motor Current(A)" if key == "a" else key + marker}</valName><valType>{types[key]}</valType><maximum_int>{maximum}</maximum_int></{key}>' for key in ids)
    sequence = ''.join(f'<entry>{key}</entry>' for key in ids)
    return f'<ValueSetups><Values>{values}</Values><ValueSeque>{sequence}</ValueSeque></ValueSetups>'.encode()


class WindowsProfileComparisonTests(unittest.TestCase):
    def test_middle_enum_and_unknown_nested_metadata_changes_are_retained(self):
        base = xml(['a'], {'a': '7'})
        extra = (b'<elistName>OFF</elistName><elistName>UART</elistName><elistName>PAS</elistName>'
                 b'<newField mode="0"><label>value</label></newField>')
        left = base.replace(b'</a>', extra + b'</a>')
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            a = root / 'a.xml'; a.write_bytes(left)
            summary_a, fields_a = summarize_profile(a)
            self.assertEqual(summary_a['ordered_enum_labels']['a'], ['OFF', 'UART', 'PAS'])
            for body, changed in [(left.replace(b'>UART<', b'>PPM<'), 'elistName'),
                                  (left.replace(b'mode="0"', b'mode="1"'), 'newField')]:
                b = root / 'b.xml'; b.write_bytes(body)
                summary_b, fields_b = summarize_profile(b)
                self.assertEqual(summary_a['ordered_id_types_sha256'], summary_b['ordered_id_types_sha256'])
                self.assertNotEqual(summary_a['all_fields_sha256'], summary_b['all_fields_sha256'])
                delta = profile_delta(summary_a, summary_b, fields_a, fields_b)
                self.assertIn(changed, delta['metadata_fields_changed']['a'])

    def test_identity_schema_and_metadata_are_distinct(self):
        left = xml(['a', 'b'], {'a': '0', 'b': '0'})
        right = xml(['a', 'b', 'c'], {'a': '0', 'b': '1', 'c': '0'}, '200', ' TopFlow')
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            rows = []
            for name, body in [('left', left), ('right', right)]:
                sample = b'MZ synthetic ' + len(body).to_bytes(4, 'big') + zlib.compress(body)
                path = root / (name + '.exe')
                path.write_bytes(sample)
                rows.append({'artifact_id': name, 'local_path': str(path), 'size_bytes': len(sample), 'sha256': hashlib.sha256(sample).hexdigest()})
            manifest = root / 'manifest.json'
            manifest.write_text(json.dumps({'artifacts': rows}))
            report = analyze(manifest, root / 'derived')
            self.assertEqual([x['profile_count'] for x in report['versions']], [1, 1])
            comparison = report['adjacent_comparisons'][0]
            self.assertEqual(comparison['shared_profile_sha256'], [])
            candidate = comparison['new_profile_candidates'][0]
            self.assertEqual(candidate['candidate_count'], 1)
            delta = candidate['previous_candidates'][0]['delta']
            self.assertEqual(delta['ids_added'], ['c'])
            self.assertEqual(delta['type_changes'], [{'id': 'b', 'left': '0', 'right': '1'}])
            self.assertTrue(delta['relative_common_order_equal'])
            self.assertIn('maximum_int', delta['metadata_fields_changed']['a'])
            new = report['resources'][candidate['new_resource_sha256']]['profile']
            self.assertTrue(new['topflow_text_marker'])
            self.assertNotIn('maximum_int', new)
            self.assertNotIn('<ValueSetups>', json.dumps(report))
            with self.assertRaises(FileExistsError):
                analyze(manifest, root / 'derived')

    def test_identity_mismatch_prevents_extraction(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            source = root / 'sample.exe'
            source.write_bytes(b'wrong input')
            manifest = root / 'manifest.json'
            manifest.write_text(json.dumps([{'artifact_id': 'sample', 'local_path': str(source),
                                              'sha256': '0' * 64, 'size_bytes': 11}]))
            report = analyze(manifest, root / 'derived')
            self.assertEqual(report['versions'][0]['issues'], ['source-identity-mismatch'])
            self.assertEqual(list((root / 'derived').iterdir()), [])

    def test_reparse_uses_verified_xml_and_rejects_tampering(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            body = xml(['a'], {'a': '0'})
            sample = len(body).to_bytes(4, 'big') + zlib.compress(body)
            source = root / 'sample.exe'; source.write_bytes(sample)
            manifest = root / 'manifest.json'
            manifest.write_text(json.dumps([{'artifact_id': 'sample', 'local_path': str(source),
                'sha256': hashlib.sha256(sample).hexdigest(), 'size_bytes': len(sample)}]))
            previous = analyze(manifest, root / 'derived')
            report_file = root / 'previous.json'; report_file.write_text(json.dumps(previous))
            source.unlink()  # No binary scan is needed to reparse verified retained XML.
            refreshed = reparse_extracted(manifest, root / 'derived', report_file)
            self.assertEqual(refreshed['metadata_reparse']['verified_xml_occurrences'], 1)
            self.assertEqual(refreshed['resources'], previous['resources'])
            resource = next((root / 'derived/sample').glob('resource_*.xml'))
            resource.write_bytes(body + b'changed')
            with self.assertRaisesRegex(ValueError, 'extracted-resource-hash-mismatch'):
                reparse_extracted(manifest, root / 'derived', report_file)

    def test_reparse_preserves_non_profile_xml_and_current_parser_provenance(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            bodies = [xml(['a'], {'a': '0'}),
                      b'<FirmwareVersionInf><version>1.7</version></FirmwareVersionInf>']
            sample = b''.join(len(body).to_bytes(4, 'big') + zlib.compress(body) for body in bodies)
            source = root / 'sample.exe'; source.write_bytes(sample)
            manifest = root / 'manifest.json'
            manifest.write_text(json.dumps([{'artifact_id': 'sample', 'local_path': str(source),
                'sha256': hashlib.sha256(sample).hexdigest(), 'size_bytes': len(sample)}]))
            previous = analyze(manifest, root / 'derived')
            previous['profile_parser_sha256'] = '0' * 64
            previous['versions'][0]['family_counts'] = {'old-parser-classification': 99}
            previous['versions'][0]['profile_count'] = 99
            report_file = root / 'previous.json'; report_file.write_text(json.dumps(previous))
            refreshed = reparse_extracted(manifest, root / 'derived', report_file)
            self.assertEqual(refreshed['metadata_reparse']['verified_xml_occurrences'], 2)
            self.assertEqual(refreshed['versions'][0]['profile_count'], 1)
            self.assertEqual(refreshed['versions'][0]['family_counts'], {'motor_setup': 1})
            self.assertEqual(refreshed['resources'], previous['resources'])
            self.assertEqual(refreshed['ordered_schema_groups'], previous['ordered_schema_groups'])
            parser_path = Path(__file__).resolve().parents[1] / 'scripts/ftesc_profiles.py'
            self.assertEqual(refreshed['profile_parser_sha256'], hashlib.sha256(parser_path.read_bytes()).hexdigest())
            self.assertEqual(refreshed['scanner_sha256'], previous['scanner_sha256'])


if __name__ == '__main__':
    unittest.main()
