#!/usr/bin/env python3
"""Extract regular app executables/resources from a DMG using 7-Zip, statically.

No mount, application execution, symlink extraction or source mutation occurs.
The selected files keep their original archive-relative paths in `files/`.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
import subprocess


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as src:
        for block in iter(lambda: src.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def parse_listing(text: str) -> list[dict[str, str]]:
    entries = []
    for block in text.replace('\r\n', '\n').split('\n\n'):
        row = dict(line.split(' = ', 1) for line in block.splitlines() if ' = ' in line)
        if 'Path' in row:
            entries.append(row)
    return entries


def select_entries(entries: list[dict[str, str]]) -> list[dict[str, str]]:
    selected = []
    for row in entries:
        name = row['Path']
        path = PurePosixPath(name)
        if (path.is_absolute() or path.as_posix() != name or '..' in path.parts
                or '\n' in name or '\r' in name or '\\' in name):
            raise ValueError(f'unsafe archive path: {name!r}')
        if row.get('Folder') != '-' or row.get('Alternate Stream') == '+':
            continue
        if not row.get('Mode', '').startswith('-'):
            continue
        app_parts = [i for i, part in enumerate(path.parts) if part.endswith('.app')]
        if not app_parts:
            continue
        tail = path.parts[app_parts[-1] + 1:]
        wanted = len(tail) >= 3 and tail[0] == 'Contents' and tail[1] in ('MacOS', 'Resources')
        wanted = wanted or tail == ('Contents', 'Info.plist')
        if wanted:
            selected.append(row)
    if not selected or len(selected) > 5000:
        raise ValueError(f'unexpected number of selected entries: {len(selected)}')
    if len({r['Path'] for r in selected}) != len(selected):
        raise ValueError('duplicate selected archive path')
    if sum(int(r['Size']) for r in selected) > 1024**3:
        raise ValueError('selected files exceed 1 GiB extraction bound')
    if any(int(r['Size']) > 512 * 1024**2 for r in selected):
        raise ValueError('selected entry exceeds 512 MiB bound')
    return selected


def extract(source: Path, output: Path, expected_sha256: str) -> dict:
    source = source.resolve(strict=True)
    actual = sha256(source)
    if actual != expected_sha256.lower():
        raise ValueError('source SHA-256 mismatch')
    if output.exists():
        raise FileExistsError('choose a new output directory; existing evidence is not overwritten')
    # 7-Zip technical listing includes the absolute input path in its header.
    listing = subprocess.run(['7z', 'l', '-slt', '--', str(source)], capture_output=True,
                             text=True, check=True, timeout=60).stdout
    entries = [r for r in parse_listing(listing) if r.get('Path') != str(source)]
    selected = select_entries(entries)
    output.mkdir(parents=True)
    (output / 'archive-listing.txt').write_text(listing)
    (output / 'selected-entries.json').write_text(json.dumps(selected, indent=2) + '\n')
    files_dir = output / 'files'
    files_dir.mkdir()
    # Archive members are literal names, never switch, list-file or glob syntax.
    command = ['7z', 'x', '-y', '-bb0', '-bsp0', '-spd', f'-o{files_dir}', '--', str(source), *[r['Path'] for r in selected]]
    result = subprocess.run(command, capture_output=True, text=True, timeout=120)
    (output / 'extraction.log').write_text(result.stdout + '\n' + result.stderr)
    if result.returncode:
        raise RuntimeError(f'7z extraction failed: exit {result.returncode}')
    records = []
    for row in selected:
        path = files_dir / row['Path']
        if path.is_symlink() or not path.is_file() or not path.resolve().is_relative_to(files_dir.resolve()):
            raise ValueError('extracted member is not a regular file beneath output')
        size = path.stat().st_size
        if size != int(row['Size']):
            raise ValueError(f'extracted size mismatch: {row["Path"]}')
        with path.open('rb') as stream:
            magic = stream.read(8).hex()
        records.append({'archive_path': row['Path'], 'path': str(path.resolve()),
                        'size_bytes': size, 'sha256': sha256(path), 'first_8_bytes_hex': magic})
    manifest = {'schema_version': 1, 'created_at_utc': datetime.now(timezone.utc).isoformat(),
                'source': {'path': str(source), 'size_bytes': source.stat().st_size, 'sha256': actual},
                'method': '7z l -slt; selected regular Contents/MacOS, Contents/Resources and Info.plist; 7z x',
                'tool_banner': listing.splitlines()[:8],
                'bounds': {'listing_timeout_seconds': 60, 'extraction_timeout_seconds': 120,
                           'max_selected_total_bytes': 1024**3, 'max_entry_bytes': 512 * 1024**2},
                'archive_entries': len(entries), 'selected_entries': len(records), 'files': records,
                'limitations': ['Frameworks, PlugIns, symlinks and other bundle entries were not extracted.',
                                'No application was executed and no device was accessed.']}
    (output / 'extraction-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--sha256', required=True)
    args = parser.parse_args()
    manifest = extract(args.source, args.output, args.sha256)
    print(json.dumps({'manifest': str(args.output / 'extraction-manifest.json'),
                      'source_sha256': manifest['source']['sha256'],
                      'selected_entries': manifest['selected_entries'],
                      'native_candidates': [r for r in manifest['files'] if '/Contents/MacOS/' in r['archive_path']]}))


if __name__ == '__main__':
    main()
