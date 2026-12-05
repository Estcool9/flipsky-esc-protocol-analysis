"""Compare pinned QLowEnergyService sources; no sample or Qt code execution.

Each input directory contains qlowenergyservice.h and qlowenergyservice.cpp
from src/bluetooth in the named qt/qtconnectivity commit. The whole-file Git
blob identities are verified before comparing the enum and source files.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re

SOURCES = {
    '5.14.2': {'tag': 'v5.14.2', 'tag_object': '8ea37293e9a96c28be73bbcbc3f6b53ebe83b3e6',
               'commit': 'b445ea4ff203fbcb5011adae0236dd028f11bc89'},
    '5.15.2': {'tag': 'v5.15.2', 'tag_object': '5f7355d5b3b3d7a7c4df2b8ea5b7c0aa928751ff',
               'commit': 'ca6cc606d9fc0947ea6c27738a1ca8f12f3258ea'},
}
BLOBS = {'qlowenergyservice.h': 'a271547195339c2d3c474d749a808faff578cb0a',
         'qlowenergyservice.cpp': '2e6d1f9b0780299c04f1167a7f41384e2034d6cf'}


def compare(paths):
    data, versions = {}, []
    for version, root in paths.items():
        files = []
        for name, blob in BLOBS.items():
            raw = (root / name).read_bytes()
            actual = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
            if actual != blob:
                raise ValueError('primary source blob mismatch: ' + version + '/' + name)
            data[version, name] = raw
            files.append({'path': 'src/bluetooth/' + name, 'git_blob': actual,
                          'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw)})
        text = data[version, 'qlowenergyservice.h'].decode()
        matches = list(re.finditer(r'enum WriteMode\s*\{([^}]+)\}', text))
        if len(matches) != 1:
            raise ValueError('ambiguous WriteMode declaration')
        declared, value = {}, -1
        for part in matches[0].group(1).split(','):
            part = part.strip()
            if not part:
                continue
            fields = part.split('=')
            value = int(fields[1].strip(), 0) if len(fields) == 2 else value + 1
            declared[fields[0].strip()] = value
        if declared != {'WriteWithResponse': 0, 'WriteWithoutResponse': 1, 'WriteSigned': 2}:
            raise ValueError('unexpected WriteMode values')
        versions.append({'version': version, **SOURCES[version], 'files': files,
                         'WriteMode': declared,
                         'enum_start_line': text[:matches[0].start()].count('\n') + 1})
    return {'schema_version': 1, 'date': '2026-12-05', 'repository': 'qt/qtconnectivity',
            'versions': versions,
            'whole_selected_files_equal': {n: data['5.14.2', n] == data['5.15.2', n] for n in BLOBS},
            'consequence': 'The observed native argument 1 retains the WriteWithoutResponse interpretation in both source versions.',
            'limitations': ['Source-file equality is not whole-Qt or shipped-module identity.',
                'QtCore version identification does not independently identify QtBluetooth or platform backend versions.',
                'No sample execution, runtime backend/MTU measurement or controller validation.']}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--qt514', type=Path, required=True)
    p.add_argument('--qt515', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    result = compare({'5.14.2': args.qt514, '5.15.2': args.qt515})
    result['script_sha256'] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    with args.output.open('x') as out:
        json.dump(result, out, indent=2, sort_keys=True)
        out.write('\n')
    print(json.dumps(result['whole_selected_files_equal']))


if __name__ == '__main__':
    main()
