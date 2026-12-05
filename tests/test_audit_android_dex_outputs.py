import hashlib
from pathlib import Path
import struct
import sys
import unittest
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from audit_android_dex_outputs import dex_declarations, difference_ranges, normalize_provenance


def dex_fixture(descriptor=b'Lexample/Test;'):
    data = bytearray(152 + 1 + len(descriptor) + 1)
    data[:8] = b'dex\n035\0'
    struct.pack_into('<III', data, 32, len(data), 112, 0x12345678)
    struct.pack_into('<II', data, 56, 1, 112)
    struct.pack_into('<II', data, 64, 1, 116)
    struct.pack_into('<II', data, 96, 1, 120)
    struct.pack_into('<I', data, 112, 152)
    data[152:] = bytes([len(descriptor)]) + descriptor + b'\0'
    return finish_checksums(data)


def finish_checksums(data):
    data = bytearray(data)
    data[12:32] = hashlib.sha1(data[32:]).digest()
    struct.pack_into('<I', data, 8, zlib.adler32(data[12:]) & 0xFFFFFFFF)
    return bytes(data)


class AndroidDexAuditTests(unittest.TestCase):
    def test_definitions_and_nested_class_counts(self):
        result = dex_declarations(dex_fixture(b'Lexample/Test$Inner;'))
        self.assertEqual(result['class_definitions'], 1)
        self.assertEqual(result['nested_class_descriptors'], 1)
        self.assertTrue(result['header_integrity']['sha1_matches'])
        self.assertTrue(result['header_integrity']['adler32_matches'])

    def test_stale_signature_is_reported_without_repair(self):
        data = bytearray(dex_fixture())
        data[12] ^= 1
        struct.pack_into('<I', data, 8, zlib.adler32(data[12:]) & 0xFFFFFFFF)
        before = bytes(data)
        result = dex_declarations(data)
        self.assertFalse(result['header_integrity']['sha1_matches'])
        self.assertTrue(result['header_integrity']['adler32_matches'])
        self.assertEqual(bytes(data), before)

    def test_out_of_bounds_table_is_rejected(self):
        data = bytearray(dex_fixture())
        struct.pack_into('<I', data, 100, len(data) - 1)
        with self.assertRaisesRegex(ValueError, 'table outside'):
            dex_declarations(finish_checksums(data))

    def test_truncated_header_and_bad_size_are_rejected(self):
        with self.assertRaises(ValueError):
            dex_declarations(b'dex\n035\0')
        data = bytearray(dex_fixture())
        struct.pack_into('<I', data, 32, len(data) + 1)
        with self.assertRaisesRegex(ValueError, 'size mismatch'):
            dex_declarations(data)

    def test_normalization_preserves_string_literals_and_unlisted_paths(self):
        comment = b'/* JADX INFO: loaded from: /verified/classes.dex */'
        source = comment + b'\nString s = "' + comment + b'";\n/* JADX INFO: loaded from: /other/classes.dex */\n'
        result = normalize_provenance(source, ['/verified/classes.dex'])
        self.assertIn(b'String s = "' + comment + b'";', result)
        self.assertIn(b'/other/classes.dex', result)
        self.assertEqual(result.count(b'<verified-dex-input>'), 1)

    def test_raw_differences_preserve_exact_offsets(self):
        result = difference_ranges(b'abcdef', b'aXYdeZ')
        self.assertEqual(result['differing_byte_positions'], 3)
        self.assertEqual([(r['start_offset'], r['end_offset_exclusive']) for r in result['ranges']], [(1, 3), (5, 6)])
        self.assertFalse(difference_ranges(b'abc', b'a')['same_size'])


if __name__ == '__main__':
    unittest.main()
