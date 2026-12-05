# Measured application-image progress

Snapshot UTC: `2026-12-05T13:49:48.453040+00:00`. Generated from the explicit image universe and native export snapshot.

| Metric | Result | Meaning |
|---|---:|---|
| Images with a measured export | 12 / 20 (60.0%) | Explicit application-image scope; failures may remain within each inventory |
| Verified bodies in measured application inventories | 98,321 / 98,332 (99.988813%) | Only functions discovered by the recorded provider |
| Images without an unambiguous verified export | 8 | Their function counts are unknown |
| Complete software reconstruction | Unknown | No complete semantic or source-equivalence denominator |
| Hardware validation | Not measured here | See the separately maintained project hardware record |

These are separate measures. A written body can contain incomplete or incorrect pseudocode. Wrapper observations are excluded from this table.

| Application image | State | Native rows | Verified bodies | Failed / unavailable |
|---|---|---:|---:|---:|
| `android-v1_4-arm64` | measured | 14215 | 14214 | 1 |
| `android-v1_4-arm32` | no-measured-export | unknown | unknown | unknown |
| `android-v1_4-x86` | no-measured-export | unknown | unknown | unknown |
| `android-v1_4-x86_64` | no-measured-export | unknown | unknown | unknown |
| `android-v1_5-arm64` | measured | 14303 | 14302 | 1 |
| `android-v1_5-arm32` | no-measured-export | unknown | unknown | unknown |
| `android-v1_6-arm64` | measured | 14374 | 14373 | 1 |
| `android-v1_6-arm32` | measured | 25333 | 25332 | 1 |
| `macos-v1_4` | measured | 3980 | 3980 | 0 |
| `macos-v1_5` | measured | 4003 | 4003 | 0 |
| `macos-v1_6` | measured | 13113 | 13112 | 1 |
| `windows-v1_1-restored` | no-measured-export | unknown | unknown | unknown |
| `windows-v1_2-restored` | no-measured-export | unknown | unknown | unknown |
| `windows-v1_3-restored` | no-measured-export | unknown | unknown | unknown |
| `windows-v1_4-20240826-restored` | no-measured-export | unknown | unknown | unknown |
| `windows-v1_5-20250511-restored` | measured | 1773 | 1772 | 1 |
| `windows-v1_6-20251014-restored` | measured | 1795 | 1793 | 2 |
| `windows-v1_6-20260806-embedded-original` | measured | 1807 | 1806 | 1 |
| `windows-v1_6-20260912-embedded-original` | measured | 1807 | 1806 | 1 |
| `windows-v1_7-embedded-original` | measured | 1829 | 1828 | 1 |

## Provenance and reproduction

Universe SHA-256: `7624ad413446a8d0fb8783e27d9941bb6668eb9a0fc472954eea00e14d6c6040`.
Snapshot SHA-256: `32aab37f088fb4986a77a16217c7241d239413ed0fed6fa35a9d7af5cba50bcc`.

```sh
python scripts/summarize_application_coverage.py APPLICATION_UNIVERSE.json NATIVE_SNAPSHOT.json --format markdown
```

See [coverage definitions](RE_COVERAGE_METRICS.md) and [session journal](SESSION_2026-12-05.md) for historical snapshots, evidence and remaining work.

