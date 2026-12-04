#!/usr/bin/env python3
"""Inventory a hash-identified extracted Mach-O and disassemble selected methods.

Uses static rz-bin / Rizin readers; does not execute the target. Symbol counts
are explicitly not semantic coverage or decompiler function counts.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import plistlib
import shutil
import subprocess


CLASSES = ('BleUart', 'UartComm', 'FtescLowLevelFace', 'uartPackData',
           'ValueSetups', 'ValueSetup', 'ValueByteArr', 'ToolLib')
TARGETS = {
    'ble-constructor-base': 'BleUart::BleUart',
    'ble-write': 'BleUart::writeData',
    'ble-next': 'BleUart::sendNextPacket',
    'ble-service': 'BleUart::serviceStateChanged',
    'ble-update': 'BleUart::updateData',
    'can-send': 'UartComm::uartSendDataToFtesc',
    'can-setter': 'UartComm::setCanForwardSendFlag',
    'uart-dispatch': 'UartComm::uartPackHandle',
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def write_evidence(path: Path, text: str) -> None:
    """Retain prior evidence; a repeat may only confirm byte-identical output."""
    if path.exists():
        if path.is_symlink() or path.read_text() != text:
            raise ValueError(f'existing evidence differs: {path}; choose a fresh --output directory')
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x') as stream:
        stream.write(text)


def read_or_run(root: Path, key: str, command: list[str], timeout: int,
                *, native_sha256: str) -> dict:
    destination = root / (key + '.json')
    stderr_path = root / (key + '.stderr')
    provenance_path = root / (key + '.provenance.json')
    if any(path.exists() or path.is_symlink() for path in (destination, stderr_path, provenance_path)):
        if not all(path.is_file() and not path.is_symlink()
                   for path in (destination, stderr_path, provenance_path)):
            raise ValueError(f'unbound or incomplete cached evidence: {key}; choose a fresh --output directory')
        provenance = json.loads(provenance_path.read_text())
        if (provenance.get('schema_version') != 1 or provenance.get('native_sha256') != native_sha256
                or provenance.get('command') != command
                or provenance.get('stdout_sha256') != sha256_file(destination)
                or provenance.get('stderr_sha256') != sha256_file(stderr_path)):
            raise ValueError(f'cached evidence identity mismatch: {key}; choose a fresh --output directory')
        return json.loads(destination.read_text())
    executable = shutil.which(command[0])
    tool = ({'path': str(Path(executable).resolve()), 'sha256': sha256_file(Path(executable))}
            if executable else {'path': command[0], 'sha256': None})
    result = subprocess.run(command, capture_output=True, text=True,
                            check=True, timeout=timeout)
    data = json.loads(result.stdout)
    write_evidence(destination, result.stdout)
    write_evidence(stderr_path, result.stderr)
    provenance = {'schema_version': 1, 'native_sha256': native_sha256,
                  'command': command, 'timeout_seconds': timeout, 'tool_executable': tool,
                  'stdout_sha256': sha256_file(destination), 'stderr_sha256': sha256_file(stderr_path)}
    write_evidence(provenance_path, json.dumps(provenance, indent=2) + '\n')
    return data


def verified_file(record: dict, root: Path) -> Path:
    path = Path(record['path'])
    if path.is_symlink() or not path.is_file() or not path.resolve().is_relative_to(root):
        raise ValueError('extracted member is not a regular file beneath extraction directory')
    if path.stat().st_size != record['size_bytes'] or sha256_file(path) != record['sha256']:
        raise ValueError(f'extracted file identity differs from manifest: {record["archive_path"]}')
    return path


def inspect(root: Path, output: Path | None = None) -> dict:
    root = root.resolve(strict=True)
    output = root if output is None else output.resolve()
    manifest = json.loads((root / 'extraction-manifest.json').read_text())
    candidates = [r for r in manifest['files'] if '/Contents/MacOS/' in r['archive_path']]
    if len(candidates) != 1:
        raise ValueError('expected exactly one native executable in extraction manifest')
    native = candidates[0]
    path = verified_file(native, root)
    plist_records = [r for r in manifest['files'] if r['archive_path'].endswith('/Contents/Info.plist')]
    plists = [plistlib.loads(verified_file(record, root).read_bytes()) for record in plist_records]
    inventories = {}
    for flag, key in [('-Ij', 'binary-info'), ('-sj', 'symbols'), ('-ij', 'imports'), ('-Sj', 'sections')]:
        inventories[key] = read_or_run(output, key, ['rz-bin', flag, str(path)], 90,
                                       native_sha256=native['sha256'])
    symbols = inventories['symbols']['symbols']
    functions = [s for s in symbols if s.get('type') == 'FUNC' and not s.get('is_imported')]
    family_members = {c: [s for s in functions if s['name'].startswith(c + '::')] for c in CLASSES}
    write_evidence(output / 'protocol-symbols.json', json.dumps(family_members, indent=2) + '\n')
    targeted = []
    for key, prefix in TARGETS.items():
        matches = [s for s in functions if s['name'].startswith(prefix + '(')]
        if key == 'ble-constructor-base':
            matches = [s for s in matches if 'C2E' in s.get('realname', '')]
        if not matches:
            targeted.append({'key': key, 'status': 'symbol-not-present'})
            continue
        if len(matches) != 1:
            targeted.append({'key': key, 'status': 'ambiguous-symbols', 'count': len(matches)})
            continue
        symbol = matches[0]
        addr = symbol['vaddr']
        if any(isinstance(symbol[field], bool) or not isinstance(symbol[field], int) or symbol[field] < 0
               for field in ('vaddr', 'paddr')):
            raise ValueError('symbol addresses must be nonnegative integers')
        data = read_or_run(output, 'targeted-disassembly/' + key,
                           ['rizin', '-q', '-c', f'af @ {addr}; pdfj @ {addr}', str(path)], 50,
                           native_sha256=native['sha256'])
        targeted.append({'key': key, 'status': 'disassembled', 'name': symbol['name'],
                         'vaddr': hex(addr), 'file_offset': hex(symbol['paddr']),
                         'rizin_function_size': data['size'], 'instruction_count': len(data['ops'])})
    summary = {
        'native': native, 'binary_info': inventories['binary-info'], 'plist': plists,
        'verified_plist_files': plist_records,
        'analysis_provenance': {'extraction_manifest_sha256': sha256_file(root / 'extraction-manifest.json'),
                                'inspector_sha256': sha256_file(Path(__file__)),
                                'output_directory': str(output),
                                'cached_output_binding': 'native SHA-256, exact argv, stdout and stderr SHA-256'},
        'symbol_records': len(symbols), 'defined_function_records': len(functions),
        'distinct_defined_function_addresses': len({s['vaddr'] for s in functions}),
        'direct_class_function_records': {k: len(v) for k, v in family_members.items()},
        'targeted_disassembly': targeted,
        'topflow_symbol_matches': [s['name'] for s in symbols if 'topflow' in s['name'].lower()],
        'limitations': ['Rizin FUNC records include aliases and are not a decompiler function census.',
                        'Zero symbol sizes do not define native function boundaries.',
                        'Only selected functions were disassembled; no sample was executed.'],
    }
    write_evidence(output / 'native-summary.json', json.dumps(summary, indent=2) + '\n')
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('extraction_directory', type=Path)
    parser.add_argument('--output', type=Path,
                        help='Separate evidence directory; use a fresh path for legacy/unbound cached output')
    args = parser.parse_args()
    result = inspect(args.extraction_directory, args.output)
    print(json.dumps({key: result[key] for key in ('symbol_records', 'defined_function_records',
                      'distinct_defined_function_addresses', 'direct_class_function_records',
                      'targeted_disassembly', 'topflow_symbol_matches')}))


if __name__ == '__main__':
    main()
