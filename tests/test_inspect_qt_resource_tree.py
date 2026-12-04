import hashlib
import struct
import unittest
import zlib

from scripts.inspect_qt_resource_tree import ResourceFormatError, inspect, name_hash


def fixture(version=3, *, trailing=b'', declared=None):
    tree, names, data = 0x20, 0x100, 0x200
    stride = 14 if version == 1 else 22
    raw = bytearray(1024)
    offsets = {}
    cursor = names
    for name in ('ftesc', 'a.xml', 'b.xml'):
        encoded = name.encode('utf-16-be')
        offsets[name] = cursor - names
        entry = struct.pack('>HI', len(encoded)//2, name_hash(name)) + encoded
        raw[cursor:cursor + len(entry)] = entry
        cursor += len(entry)
    def node(index, name, flags, tail):
        body = struct.pack('>IH', offsets.get(name, 0), flags) + tail
        if version > 1:
            body += bytes(8)
        raw[tree + index*stride:tree + (index+1)*stride] = body
    node(0, '', 2, struct.pack('>II', 1, 1))
    node(1, 'ftesc', 2, struct.pack('>II', 2, 2))
    node(2, 'a.xml', 1, struct.pack('>HHI', 0, 1, 0))
    node(3, 'b.xml', 1, struct.pack('>HHI', 0, 1, 0))
    body = b'<ValueSetups/>'
    payload = struct.pack('>I', len(body) if declared is None else declared) + zlib.compress(body) + trailing
    raw[data:data+4+len(payload)] = struct.pack('>I', len(payload)) + payload
    args = dict(tree_offset=tree, names_offset=names, data_offset=data, node_count=4, version=version)
    return raw, args, body


class QtResourceTreeTests(unittest.TestCase):
    def test_versions_paths_and_shared_payload_binding(self):
        for version in (1, 2, 3):
            with self.subTest(version=version):
                raw, args, body = fixture(version)
                report = inspect(bytes(raw), **args)
                self.assertEqual([x['path'] for x in report['files']], [':/ftesc/a.xml', ':/ftesc/b.xml'])
                self.assertEqual(report['file_count'], 2)
                self.assertEqual(report['unique_decoded_payload_count'], 1)
                self.assertEqual(report['files'][0]['decoded_sha256'], hashlib.sha256(body).hexdigest())
                self.assertEqual(report['files'][0]['zlib_offset'], args['data_offset']+8)
                self.assertEqual(report['files'][0]['parent_indices'], [0, 1])
                self.assertEqual(report['node_stride'], 14 if version == 1 else 22)

    def test_observed_topflow_name_hash_and_utf16_units(self):
        self.assertEqual(name_hash('TopFlowSetupValueTable.xml'), 0x0419F1FC)
        self.assertEqual(name_hash('\U0001f600'), 0xE61D0)

    def test_bad_name_hash_and_range_are_rejected(self):
        raw, args, _ = fixture()
        raw[args['names_offset']+2] ^= 0x80
        with self.assertRaisesRegex(ResourceFormatError, 'hash mismatch'):
            inspect(bytes(raw), **args)
        raw, args, _ = fixture()
        struct.pack_into('>I', raw, args['tree_offset']+2*22, 0xFFFFFF)
        with self.assertRaisesRegex(ResourceFormatError, 'range outside'):
            inspect(bytes(raw), **args)

    def test_cycle_and_child_bounds_are_rejected(self):
        raw, args, _ = fixture()
        struct.pack_into('>II', raw, args['tree_offset']+22+6, 1, 1)
        with self.assertRaisesRegex(ResourceFormatError, 'cyclic/shared'):
            inspect(bytes(raw), **args)
        raw, args, _ = fixture()
        struct.pack_into('>II', raw, args['tree_offset']+6, 10, 1)
        with self.assertRaisesRegex(ResourceFormatError, 'outside tree'):
            inspect(bytes(raw), **args)

    def test_qcompress_bounds_and_record_boundary(self):
        raw, args, _ = fixture()
        with self.assertRaisesRegex(ResourceFormatError, 'expanded-payload limit'):
            inspect(bytes(raw), **args, max_payload_bytes=3)
        for options in ({'declared': 1}, {'trailing': b'extra'}):
            with self.subTest(options=options):
                raw, args, _ = fixture(**options)
                with self.assertRaisesRegex(ResourceFormatError, 'stream-boundary mismatch'):
                    inspect(bytes(raw), **args)

    def test_duplicate_path_and_locale_is_not_a_unique_binding(self):
        raw, args, _ = fixture()
        a = args['tree_offset']+2*22
        b = args['tree_offset']+3*22
        raw[b:b+4] = raw[a:a+4]
        with self.assertRaisesRegex(ResourceFormatError, 'duplicate path'):
            inspect(bytes(raw), **args)


if __name__ == '__main__':
    unittest.main()
