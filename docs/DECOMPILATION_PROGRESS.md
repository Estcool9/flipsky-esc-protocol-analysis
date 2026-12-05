# Progress of principal application images

Snapshot UTC: `2026-12-05T18:48:39.921722+00:00`. Generated from the explicit image universe and native export snapshot.

| Metric | Result | Meaning |
|---|---:|---|
| Images with a measured export | 20 / 20 (100.0%) | Explicit application-image scope; failures may remain within each inventory |
| Verified bodies in measured application inventories | 154,026 / 154,026 (100.000000%) | Only functions discovered by the recorded provider |
| Images without an unambiguous verified export | 0 | Their function counts are unknown |
| Complete software reconstruction | Unknown | No complete semantic or source-equivalence denominator |
| Hardware validation | Not measured here | See the separately maintained project hardware record |

These are separate measures. A written body can contain incomplete or incorrect pseudocode. Wrapper observations are excluded from this table. The [distribution scope audit](DISTRIBUTION_SCOPE_BEYOND_MAIN_IMAGES_2026-12-05.md) records bundled dependencies and resource layers outside this principal-image metric. The [native export quality audit](NATIVE_EXPORT_QUALITY_2026-12-05.md) separately records section placement and overlapping pseudocode diagnostics; neither changes these provider-inventory denominators.

| Application image | State | Native rows | Verified bodies | Failed / unavailable |
|---|---|---:|---:|---:|
| `android-v1_4-arm64` | measured | 14215 | 14215 | 0 |
| `android-v1_4-arm32` | measured | 9592 | 9592 | 0 |
| `android-v1_4-x86` | measured | 14592 | 14592 | 0 |
| `android-v1_4-x86_64` | measured | 15315 | 15315 | 0 |
| `android-v1_5-arm64` | measured | 14303 | 14303 | 0 |
| `android-v1_5-arm32` | measured | 9668 | 9668 | 0 |
| `android-v1_6-arm64` | measured | 14374 | 14374 | 0 |
| `android-v1_6-arm32` | measured | 25333 | 25333 | 0 |
| `macos-v1_4` | measured | 3980 | 3980 | 0 |
| `macos-v1_5` | measured | 4003 | 4003 | 0 |
| `macos-v1_6` | measured | 13113 | 13113 | 0 |
| `windows-v1_1-restored` | measured | 1601 | 1601 | 0 |
| `windows-v1_2-restored` | measured | 1633 | 1633 | 0 |
| `windows-v1_3-restored` | measured | 1643 | 1643 | 0 |
| `windows-v1_4-20240826-restored` | measured | 1650 | 1650 | 0 |
| `windows-v1_5-20250511-restored` | measured | 1773 | 1773 | 0 |
| `windows-v1_6-20251014-restored` | measured | 1795 | 1795 | 0 |
| `windows-v1_6-20260806-embedded-original` | measured | 1807 | 1807 | 0 |
| `windows-v1_6-20260912-embedded-original` | measured | 1807 | 1807 | 0 |
| `windows-v1_7-embedded-original` | measured | 1829 | 1829 | 0 |

## Provenance and reproduction

Universe SHA-256: `7624ad413446a8d0fb8783e27d9941bb6668eb9a0fc472954eea00e14d6c6040`.
Snapshot SHA-256: `ee284841692e001dcde8d46a50b367e856f4e941e7dadaf3cb35ba48d456f9de`.

```sh
python scripts/summarize_application_coverage.py APPLICATION_UNIVERSE.json NATIVE_SNAPSHOT.json --format markdown
```

See [coverage definitions](RE_COVERAGE_METRICS.md) and [session journal](SESSION_2026-12-05.md) for historical snapshots, evidence and remaining work.


## Latest accepted campaign

The [four remaining Windows entries](REMAINING_WINDOWS_EXPORT_CLOSURE_2026-12-05.md) now have verified exports, with all prior bodies preserved. The [T1848Z ledger](../analysis-data/remaining-work-ledger-20261205T1848Z.json) contains zero application failures and 387 separate wrapper failures. This exhausts the recorded application inventories; complete function discovery and semantic reconstruction remain unknown.

See the [project scorecard](PROJECT_PROGRESS.md), [broader distribution scope](DISTRIBUTION_SCOPE_BEYOND_MAIN_IMAGES_2026-12-05.md), [quality audit](NATIVE_EXPORT_QUALITY_2026-12-05.md) and [session journal](SESSION_2026-12-05.md).
