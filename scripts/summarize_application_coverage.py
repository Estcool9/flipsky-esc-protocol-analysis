"""Join an explicit application-image universe to verified native export records.

Wrapper observations remain separate. Percentages describe measured inventories,
never original source recovery, complete code discovery or hardware equivalence.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re

try:
    from .summarize_decompile_corpus import summarize
except ImportError:
    from summarize_decompile_corpus import summarize


def build(universe: dict, snapshot: dict) -> dict:
    if not isinstance(universe, dict) or universe.get('schema_version') != 1:
        raise ValueError('unsupported application universe')
    images = universe.get('images')
    if not isinstance(images, list) or not images:
        raise ValueError('empty or invalid application universe')
    if not isinstance(snapshot, dict) or snapshot.get('schema_version') not in (1, 2) or not isinstance(snapshot.get('images'), list):
        raise ValueError('invalid native snapshot')
    ids, digests = set(), set()
    rows, selected = [], []
    for image in images:
        if not isinstance(image, dict):
            raise ValueError('invalid universe image')
        image_id, digest = image.get('id'), image.get('target_sha256')
        if not isinstance(image_id, str) or not image_id or image_id in ids:
            raise ValueError('missing or duplicate application image ID')
        if not isinstance(digest, str) or not re.fullmatch('[0-9a-f]{64}', digest) or digest in digests:
            raise ValueError('missing or duplicate application target digest')
        ids.add(image_id)
        digests.add(digest)
        matches = [r for r in snapshot['images'] if isinstance(r, dict) and r.get('target_sha256') == digest]
        row = {'id': image_id, 'distribution_id': image.get('distribution_id'),
               'target_sha256': digest, 'measured_export': False, 'issues': [],
               'native_inventory_rows': None, 'verified_bodies': None, 'failed_or_unavailable': None}
        if not matches:
            row['state'] = 'no-measured-export'
        elif len(matches) > 1:
            row['state'] = 'ambiguous-provider-profiles'
            row['issues'].append('multiple-observations-for-target')
        else:
            result = summarize(dict(snapshot, images=matches))
            row['issues'] = result['issues']
            if result['issues']:
                row['state'] = 'unverified-export'
            else:
                totals = result['totals']
                row.update(state='measured', measured_export=True,
                           export_id=matches[0]['id'],
                           provider=matches[0]['provider'],
                           analysis_profile_digest=matches[0]['analysis_profile_digest'],
                           observed_at_utc=matches[0]['observed_at_utc'],
                           native_inventory_rows=totals['native_inventory_rows'],
                           verified_bodies=totals['verified_written_files'],
                           failed_or_unavailable=totals['failed_rows'] + totals['unavailable_rows'])
                selected.extend(matches)
        rows.append(row)
    observed = summarize(dict(snapshot, images=selected))
    measured = sum(row['measured_export'] for row in rows)
    distributions = {}
    for row in rows:
        key = row['distribution_id']
        if not isinstance(key, str) or not key:
            raise ValueError('missing distribution identity')
        group = distributions.setdefault(key, {'images': 0, 'measured_images': 0})
        group['images'] += 1
        group['measured_images'] += int(row['measured_export'])
    return {
        'schema_version': 1,
        'snapshot_time_utc': snapshot.get('consolidated_at_utc'),
        'universe_observed_at_utc': universe.get('observed_at_utc'),
        'image_inventory_fraction': {'numerator': measured, 'denominator': len(rows),
                                     'percent': round(100 * measured / len(rows), 6)},
        'observed_application_inventory_body_fraction': observed['totals']['export_inventory_fraction'],
        'observed_application_inventory_totals': observed['totals'],
        'missing_or_unverified_image_count': len(rows) - measured,
        'distributions': distributions,
        'images': rows,
        'whole_software_percent': None,
        'semantic_coverage': 'unknown',
        'hardware_validation_percent': None,
        'hardware_validation_basis': 'Not measured by this script; see the separately maintained hardware record.',
        'limitations': [
            'The universe is an explicit supplied scope; this join does not discover additional modules or authenticate its completeness.',
            'A measured image has a complete accounted provider inventory and verified output records; failed functions may remain.',
            'Function percentages cover only observed provider inventories; missing images have unknown function denominators.',
            'All wrapper exports and other non-universe targets are excluded from application counts.',
            'Function discovery completeness, pseudocode correctness, original source and behavioral equivalence remain unknown.',
        ],
    }


def markdown(data: dict) -> str:
    images = data['image_inventory_fraction']
    bodies = data['observed_application_inventory_body_fraction']
    percent = f"{bodies['percent']:.6f}%" if bodies['percent'] is not None else 'unknown'
    lines = [
        '# Progress of principal application images', '',
        f"Snapshot UTC: `{data['snapshot_time_utc']}`. Generated from the explicit image universe and native export snapshot.", '',
        '| Metric | Result | Meaning |', '|---|---:|---|',
        f"| Images with a measured export | {images['numerator']} / {images['denominator']} ({images['percent']:.1f}%) | Explicit application-image scope; failures may remain within each inventory |",
        f"| Verified bodies in measured application inventories | {bodies['numerator']:,} / {bodies['denominator']:,} ({percent}) | Only functions discovered by the recorded provider |",
        f"| Images without an unambiguous verified export | {data['missing_or_unverified_image_count']} | Their function counts are unknown |",
        '| Complete software reconstruction | Unknown | No complete semantic or source-equivalence denominator |',
        '| Hardware validation | Not measured here | See the separately maintained project hardware record |', '',
        'These are separate measures. A written body can contain incomplete or incorrect pseudocode. Wrapper observations are excluded from this table. The [distribution scope audit](DISTRIBUTION_SCOPE_BEYOND_MAIN_IMAGES_2026-12-05.md) records bundled dependencies and resource layers outside this principal-image metric. The [native export quality audit](NATIVE_EXPORT_QUALITY_2026-12-05.md) separately records section placement and overlapping pseudocode diagnostics; neither changes these provider-inventory denominators.', '',
        '| Application image | State | Native rows | Verified bodies | Failed / unavailable |',
        '|---|---|---:|---:|---:|',
    ]
    for row in data['images']:
        values = [str(row[k]) if row[k] is not None else 'unknown'
                  for k in ('native_inventory_rows', 'verified_bodies', 'failed_or_unavailable')]
        lines.append(f"| `{row['id']}` | {row['state']} | " + ' | '.join(values) + ' |')
    lines.extend(['', '## Provenance and reproduction', '',
                  f"Universe SHA-256: `{data.get('universe_sha256', 'not supplied')}`.",
                  f"Snapshot SHA-256: `{data.get('snapshot_sha256', 'not supplied')}`.", '',
                  '```sh', 'python scripts/summarize_application_coverage.py APPLICATION_UNIVERSE.json NATIVE_SNAPSHOT.json --format markdown', '```', '',
                  'See [coverage definitions](RE_COVERAGE_METRICS.md) and [session journal](SESSION_2026-12-05.md) for historical snapshots, evidence and remaining work.', ''])
    return '\n'.join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('universe', type=Path)
    parser.add_argument('snapshot', type=Path)
    parser.add_argument('--format', choices=('json', 'markdown'), default='json')
    args = parser.parse_args()
    universe_bytes, snapshot_bytes = args.universe.read_bytes(), args.snapshot.read_bytes()
    data = build(json.loads(universe_bytes), json.loads(snapshot_bytes))
    data.update(universe_sha256=hashlib.sha256(universe_bytes).hexdigest(),
                snapshot_sha256=hashlib.sha256(snapshot_bytes).hexdigest())
    print(markdown(data) if args.format == 'markdown' else json.dumps(data, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
