"""Reverify recorded JADX outputs and compare exact DEX/source bytes offline.

Input is the existing android-dex-decompilation acquisition/export report.
No APK is loaded or executed. Source normalization removes only the exact
JADX provenance comment for a report's verified DEX input path.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from pathlib import Path
import re
import struct
import zipfile
import zlib


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_hash(path: Path) -> str:
    result = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            result.update(block)
    return result.hexdigest()


def dex_declarations(data: bytes) -> dict:
    """Read bounded standard DEX header and class-descriptor declarations.

    This is not a DEX verifier, disassembler or method-behavior comparator.
    Non-ASCII class descriptors are refused instead of decoding MUTF-8 loosely.
    """
    if len(data) < 112 or data[:4] != b'dex\n' or data[7] != 0:
        raise ValueError('unsupported/truncated DEX header')
    if struct.unpack_from('<I', data, 32)[0] != len(data):
        raise ValueError('DEX declared file size mismatch')
    if struct.unpack_from('<II', data, 36) != (112, 0x12345678):
        raise ValueError('only standard little-endian DEX headers supported')
    declared_sha1 = data[12:32].hex()
    computed_sha1 = hashlib.sha1(data[32:]).hexdigest()
    declared_adler32 = struct.unpack_from('<I', data, 8)[0]
    computed_adler32 = zlib.adler32(data[12:]) & 0xFFFFFFFF
    # Preserve malformed header observations. File/container SHA-256 identity
    # remains a separate mandatory check; these bytes are never repaired.
    integrity = {'declared_sha1': declared_sha1, 'computed_sha1': computed_sha1,
                 'sha1_matches': declared_sha1 == computed_sha1,
                 'declared_adler32': declared_adler32, 'computed_adler32': computed_adler32,
                 'adler32_matches': declared_adler32 == computed_adler32}

    def table(header: int, width: int) -> tuple[int, int]:
        count, offset = struct.unpack_from('<II', data, header)
        if count and (offset < 112 or offset + count * width > len(data)):
            raise ValueError('DEX table outside file')
        return count, offset

    strings, string_off = table(56, 4)
    types, type_off = table(64, 4)
    methods, _ = table(88, 8)
    classes, class_off = table(96, 32)
    descriptors = []
    for index in range(classes):
        type_index = struct.unpack_from('<I', data, class_off + 32 * index)[0]
        if type_index >= types:
            raise ValueError('class type index outside table')
        string_index = struct.unpack_from('<I', data, type_off + type_index * 4)[0]
        if string_index >= strings:
            raise ValueError('descriptor string index outside table')
        cursor = struct.unpack_from('<I', data, string_off + string_index * 4)[0]
        size = 0
        for shift in range(0, 35, 7):
            if cursor >= len(data):
                raise ValueError('truncated descriptor length')
            byte = data[cursor]
            cursor += 1
            size |= (byte & 127) << shift
            if byte < 128:
                break
        else:
            raise ValueError('descriptor length exceeds ULEB128 width')
        end = data.find(b'\x00', cursor, min(cursor + 65537, len(data)))
        if end < 0:
            raise ValueError('unterminated/oversized descriptor')
        descriptor = data[cursor:end].decode('ascii')
        if len(descriptor) != size or not descriptor.startswith('L') or not descriptor.endswith(';'):
            raise ValueError('unsupported class descriptor')
        descriptors.append(descriptor)
    if len(descriptors) != len(set(descriptors)):
        raise ValueError('duplicate DEX class descriptors')
    return {
        'version': data[4:7].decode('ascii'),
        'header_integrity': integrity,
        'class_definitions': classes,
        'top_level_class_descriptors': sum('$' not in x for x in descriptors),
        'nested_class_descriptors': sum('$' in x for x in descriptors),
        'method_ids_including_references': methods,
        'class_descriptors': sorted(descriptors),
        'declared_foreground_service_defined': 'Lcom/ftesc/VForegroundService;' in descriptors,
    }


def normalize_provenance(data: bytes, paths: list[str]) -> bytes:
    for path in paths:
        comment = ('/* JADX INFO: loaded from: ' + path + ' */').encode()
        data = b''.join(
            b'/* JADX INFO: loaded from: <verified-dex-input> */' + line[len(comment):]
            if line.rstrip(b'\r\n') == comment else line
            for line in data.splitlines(keepends=True)
        )
    return data


def difference_ranges(left: bytes, right: bytes) -> dict:
    if len(left) != len(right):
        return {'same_size': False, 'left_bytes': len(left), 'right_bytes': len(right)}
    positions = [i for i, (a, b) in enumerate(zip(left, right)) if a != b]
    groups = []
    for _, values in itertools.groupby(enumerate(positions), lambda x: x[1] - x[0]):
        offsets = [x[1] for x in values]
        start, end = offsets[0], offsets[-1] + 1
        row = {'start_offset': start, 'end_offset_exclusive': end}
        if end - start <= 64:
            row.update(left_hex=left[start:end].hex(), right_hex=right[start:end].hex())
        groups.append(row)
    return {'same_size': True, 'differing_byte_positions': len(positions),
            'range_count': len(groups), 'ranges': groups[:64],
            'ranges_truncated': len(groups) > 64}


def audit(report_path: Path) -> dict:
    report_bytes = report_path.read_bytes()
    report = json.loads(report_bytes)
    records, source_maps, dex_maps = [], {}, {}
    for artifact in report['artifacts']:
        artifact_id = artifact['artifact_id']
        if artifact_id in source_maps:
            raise ValueError('duplicate artifact identity')
        apk = Path(artifact['apk_path'])
        if file_hash(apk) != artifact['apk_sha256']:
            raise ValueError('APK digest mismatch: ' + artifact_id)
        source_root = Path(artifact['output_directory'])
        inputs = artifact['dex_inputs']
        dex_rows, dex_map = [], {}
        with zipfile.ZipFile(apk) as archive:
            actual_names = sorted(n for n in archive.namelist() if re.fullmatch(r'classes(?:[2-9]|[1-9][0-9]+)?\.dex', n))
            if actual_names != sorted(x['name'] for x in inputs):
                raise ValueError('report does not cover all conventional root DEX members')
            for entry in inputs:
                dex = Path(entry['path']).read_bytes()
                if len(dex) > 16 * 1024 * 1024 or len(dex) != entry['bytes'] or sha256(dex) != entry['sha256']:
                    raise ValueError('DEX size/digest mismatch')
                info = archive.getinfo(entry['name'])
                if info.file_size != len(dex) or archive.read(info) != dex:
                    raise ValueError('DEX does not match exact APK member')
                dex_rows.append({'name': entry['name'], 'sha256': sha256(dex),
                                 'bytes': len(dex), **dex_declarations(dex)})
                dex_map[entry['name']] = dex
        files, source_map = [], {}
        expected_paths = [x['path'] for x in artifact['output_files']]
        if len(expected_paths) != len(set(expected_paths)):
            raise ValueError('duplicate output path')
        actual_paths = sorted(p.relative_to(source_root).as_posix() for p in source_root.rglob('*.java'))
        if actual_paths != sorted(p for p in expected_paths if p.endswith('.java')):
            raise ValueError('Java output inventory mismatch')
        for entry in artifact['output_files']:
            relative = Path(entry['path'])
            if relative.is_absolute() or '..' in relative.parts:
                raise ValueError('unsafe output path')
            data = (source_root / relative).read_bytes()
            if len(data) != entry['size_bytes'] or sha256(data) != entry['sha256']:
                raise ValueError('recorded JADX output digest mismatch')
            normalized = normalize_provenance(data, [x['path'] for x in inputs])
            files.append({'path': entry['path'], 'bytes': len(data), 'sha256': sha256(data),
                          'provenance_normalized_sha256': sha256(normalized)})
            source_map[entry['path']] = normalized
        records.append({'artifact_id': artifact_id, 'apk_sha256': artifact['apk_sha256'],
                        'jadx_exit_code_recorded': artifact['exit_code'],
                        'dex': dex_rows, 'verified_output_files': len(files), 'files': files})
        source_maps[artifact_id], dex_maps[artifact_id] = source_map, dex_map
    pairs = []
    for left, right in itertools.combinations(source_maps, 2):
        a, b = source_maps[left], source_maps[right]
        common = sorted(a.keys() & b.keys())
        pairs.append({'left': left, 'right': right,
                      'same_source_paths': sorted(a) == sorted(b),
                      'provenance_normalized_unchanged_files': sum(a[p] == b[p] for p in common),
                      'provenance_normalized_changed_files': [p for p in common if a[p] != b[p]],
                      'raw_dex_differences': {n: difference_ranges(dex_maps[left][n], dex_maps[right][n])
                                              for n in sorted(dex_maps[left].keys() & dex_maps[right].keys())}})
    return {'schema_version': 1, 'source_report_sha256': sha256(report_bytes),
            'tool_sha256': file_hash(Path(__file__)), 'artifacts': records, 'comparisons': pairs,
            'normalization': 'Replace only exact JADX loaded-from comment paths for verified DEX inputs.',
            'limitations': ['Source-file equality is not a method-level correctness or runtime-equivalence proof.',
                            'DEX method_ids count includes references; it is not the number of implemented methods.',
                            'Standard root classes*.dex members are checked; dynamically loaded code remains unmeasured.',
                            'Native libraries, QML, firmware assets and hardware behavior are outside this comparison.',
                            'Missing foreground-service class is scoped to these DEX class definitions.',
                            'DEX SHA-1/Adler-32 mismatches are preserved; structural reads do not certify a valid DEX.']}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('report', type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(args.report), ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
