import copy
import unittest

from scripts.summarize_application_coverage import build


class ApplicationCoverageTests(unittest.TestCase):
    def setUp(self):
        self.universe = {'schema_version': 1, 'images': [
            {'id': 'app-a', 'target_sha256': 'a' * 64, 'distribution_id': 'dist-a'},
            {'id': 'app-b', 'target_sha256': 'b' * 64, 'distribution_id': 'dist-b'},
        ]}
        self.row = {'id': 'export-a', 'target_sha256': 'a' * 64,
                    'provider': {'id': 'ghidra', 'name': 'Ghidra', 'version': '12.2'},
                    'analysis_profile_digest': 'c' * 64, 'index_sha256': 'd' * 64,
                    'measurement_sha256': 'e' * 64, 'observed_at_utc': '2026-12-05T00:00:00Z',
                    'all_unfiltered_provider_inventory_rows_accounted_for': True,
                    'index_matches_measurement_now': True, 'issues': [],
                    'index_rows': 12, 'status_counts': {'written': 8, 'failed': 2, 'external': 2},
                    'verified_written_files': 8}
        self.snapshot = {'schema_version': 2, 'images': [self.row]}

    def test_missing_image_stays_in_image_denominator(self):
        got = build(self.universe, self.snapshot)
        self.assertEqual(got['image_inventory_fraction'], {'numerator': 1, 'denominator': 2, 'percent': 50.0})
        self.assertEqual(got['observed_application_inventory_body_fraction']['denominator'], 10)
        self.assertIsNone(got['images'][1]['native_inventory_rows'])
        self.assertIsNone(got['whole_software_percent'])

    def test_wrapper_cannot_inflate_application_count(self):
        self.snapshot['images'].append(dict(self.row, id='wrapper', target_sha256='f' * 64))
        got = build(self.universe, self.snapshot)
        self.assertEqual(got['observed_application_inventory_totals']['verified_written_files'], 8)

    def test_ambiguous_profiles_receive_no_image_success_credit(self):
        self.snapshot['images'].append(dict(self.row, analysis_profile_digest='f' * 64))
        got = build(self.universe, self.snapshot)
        self.assertEqual(got['image_inventory_fraction']['numerator'], 0)
        self.assertEqual(got['images'][0]['state'], 'ambiguous-provider-profiles')

    def test_unverified_index_receives_no_image_success_credit(self):
        self.row['index_matches_measurement_now'] = False
        got = build(self.universe, self.snapshot)
        self.assertEqual(got['image_inventory_fraction']['numerator'], 0)
        self.assertEqual(got['images'][0]['state'], 'unverified-export')

    def test_duplicate_universe_identity_is_rejected(self):
        self.universe['images'].append(copy.deepcopy(self.universe['images'][0]))
        with self.assertRaises(ValueError):
            build(self.universe, self.snapshot)


if __name__ == '__main__':
    unittest.main()
