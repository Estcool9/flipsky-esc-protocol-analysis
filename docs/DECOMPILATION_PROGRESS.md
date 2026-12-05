# Progress of principal application images

Snapshot UTC: `2026-12-05T14:28:47.620400+00:00`. Generated from the explicit image universe and native export snapshot.

| Metric | Result | Meaning |
|---|---:|---|
| Images with a measured export | 20 / 20 (100.0%) | Explicit application-image scope; failures may remain within each inventory |
| Verified bodies in measured application inventories | 154,016 / 154,026 (99.993508%) | Only functions discovered by the recorded provider |
| Images without an unambiguous verified export | 0 | Their function counts are unknown |
| Complete software reconstruction | Unknown | No complete semantic or source-equivalence denominator |
| Hardware validation | Not measured here | See the separately maintained project hardware record |

These are separate measures. A written body can contain incomplete or incorrect pseudocode. Wrapper observations are excluded from this table. The [distribution scope audit](DISTRIBUTION_SCOPE_BEYOND_MAIN_IMAGES_2026-12-05.md) records bundled dependencies and resource layers outside this principal-image metric. The [native export quality audit](NATIVE_EXPORT_QUALITY_2026-12-05.md) separately records section placement and overlapping pseudocode diagnostics; neither changes these provider-inventory denominators.

| Application image | State | Native rows | Verified bodies | Failed / unavailable |
|---|---|---:|---:|---:|
| `android-v1_4-arm64` | measured | 14215 | 14215 | 0 |
| `android-v1_4-arm32` | measured | 9592 | 9592 | 0 |
| `android-v1_4-x86` | measured | 14592 | 14591 | 1 |
| `android-v1_4-x86_64` | measured | 15315 | 15315 | 0 |
| `android-v1_5-arm64` | measured | 14303 | 14303 | 0 |
| `android-v1_5-arm32` | measured | 9668 | 9667 | 1 |
| `android-v1_6-arm64` | measured | 14374 | 14374 | 0 |
| `android-v1_6-arm32` | measured | 25333 | 25332 | 1 |
| `macos-v1_4` | measured | 3980 | 3980 | 0 |
| `macos-v1_5` | measured | 4003 | 4003 | 0 |
| `macos-v1_6` | measured | 13113 | 13112 | 1 |
| `windows-v1_1-restored` | measured | 1601 | 1601 | 0 |
| `windows-v1_2-restored` | measured | 1633 | 1633 | 0 |
| `windows-v1_3-restored` | measured | 1643 | 1643 | 0 |
| `windows-v1_4-20240826-restored` | measured | 1650 | 1649 | 1 |
| `windows-v1_5-20250511-restored` | measured | 1773 | 1772 | 1 |
| `windows-v1_6-20251014-restored` | measured | 1795 | 1794 | 1 |
| `windows-v1_6-20260806-embedded-original` | measured | 1807 | 1806 | 1 |
| `windows-v1_6-20260912-embedded-original` | measured | 1807 | 1806 | 1 |
| `windows-v1_7-embedded-original` | measured | 1829 | 1828 | 1 |

## Provenance and reproduction

Universe SHA-256: `7624ad413446a8d0fb8783e27d9941bb6668eb9a0fc472954eea00e14d6c6040`.
Snapshot SHA-256: `973d8dfe16cb991392178344b2326b2e3f0e1d522eed2a1450635cb1332312ac`.

```sh
python scripts/summarize_application_coverage.py APPLICATION_UNIVERSE.json NATIVE_SNAPSHOT.json --format markdown
```

See [coverage definitions](RE_COVERAGE_METRICS.md) and [session journal](SESSION_2026-12-05.md) for historical snapshots, evidence and remaining work.

