# Windows profile resource comparison — 4 December 2026

All **nine available Windows distributions were scanned successfully**, with each
binary's SHA-256 and size checked against the input manifest. The result is **94
per-build profile occurrences, 24 distinct XML byte strings and 17 distinct
ordered ID/`valType` sequences**. This describes the accessible compressed XML
resources; it is not a function-decompilation or hardware-compatibility score.

The three V1.6 builds contain the **same 14 XML resources byte for byte**. V1.7
retains all 14 and adds five. The 19 V1.7 resources exactly match the existing
repository extraction manifest, so the new result is their cross-version
provenance and comparison, not a claim that those 19 XML bodies were newly found.

## Evidence files

- [Input identities](../analysis-data/windows-profile-inputs-2026-12-04.json)
- [Complete metadata and comparison report](../analysis-data/windows-profile-comparison-2026-12-04.json)
- [CSV matrix](../analysis-data/windows-profile-matrix-2026-12-04.csv)
- [Reproducible comparison script](../scripts/compare_windows_profiles.py)

The complete report's SHA-256 is
`0a13bec6c1dc777431d912ce6d0badc3ad1b32887c27bc121fefdb63b983a599`.
Raw newly extracted XML remains in the private analysis workspace. The public
report contains hashes, offsets, identifiers, type metadata and differences.

## Per-build results

Counts of ordered/omitted values sum across profiles; distinct IDs are a union
across each build. Multiple profiles can describe different models or feature
sets, so their counts must not be interpreted as one device's configuration size.

| Windows distribution | XML profiles | Ordered values | Omitted values | Distinct IDs | Ordered ID/valType schemas |
|---|---:|---:|---:|---:|---:|
| V1.1 | 2 | 45 | 3 | 48 | 2 |
| V1.2 | 4 | 93 | 6 | 52 | 4 |
| V1.3 | 6 | 150 | 9 | 62 | 5 |
| V1.4 — 2024-08-26 | 9 | 314 | 11 | 107 | 7 |
| V1.5 — 2025-05-11 | 12 | 495 | 13 | 135 | 10 |
| V1.6 — 2025-10-14 | 14 | 715 | 14 | 223 | 11 |
| V1.6 — 2026-08-06 | 14 | 715 | 14 | 223 | 11 |
| V1.6 — 2026-09-12 | 14 | 715 | 14 | 223 | 11 |
| V1.7 — 2026-10-29 | 19 | 1135 | 17 | 286 | 15 |

Family labels reuse `ftesc_profiles.classify_family`, which is a field-name
heuristic. V1.1–V1.5 contain control/motor profiles under that heuristic. Each V1.6
build has 6 control, 6 motor and 2 motor-signal profiles. V1.7 has 7 control,
6 motor, 5 motor-signal and 1 encoder-labelled profile. The last label is
incomplete as a product description: that 62-value table also contains GPS,
IMU, magnetometer, anchoring and thruster parameters.

## Exact XML reuse and changes

“Removed” means absent from the next build's observed set of XML hashes. It does
not imply that a device feature was removed. “New schema” counts newly observed
ordered ID/`valType` sequences, not new hardware models.

| Transition | Exact XML shared | Earlier XML absent | New XML bytes | New ordered schemas |
|---|---:|---:|---:|---:|
| V1.1 → V1.2 | 2 | 0 | 2 | 2 |
| V1.2 → V1.3 | 2 | 2 | 4 | 1 |
| V1.3 → V1.4 — 2024-08-26 | 6 | 0 | 3 | 2 |
| V1.4 — 2024-08-26 → V1.5 — 2025-05-11 | 8 | 1 | 4 | 3 |
| V1.5 — 2025-05-11 → V1.6 — 2025-10-14 | 10 | 2 | 4 | 3 |
| V1.6 — 2025-10-14 → V1.6 — 2026-08-06 | 14 | 0 | 0 | 0 |
| V1.6 — 2026-08-06 → V1.6 — 2026-09-12 | 14 | 0 | 0 | 0 |
| V1.6 — 2026-09-12 → V1.7 — 2026-10-29 | 14 | 0 | 5 | 4 |

The zero differences between V1.6 resource sets are precise evidence for those
14 XML bodies. They do not establish that the surrounding executables, dispatch
logic, firmware operations or transport behavior are identical.

The [Mac/Windows intersection report](../analysis-data/macos-windows-profile-parity-2026-12-04.json)
also finds 7/9 identical XML bodies for the V1.4 pair, 11/12 for V1.5 and 14/14
for V1.6 against Windows 2025-10-14. Platform and exact artifact identity remain
necessary provenance even when the version labels and profile counts match.

## Changes relevant to an application built from scratch

The detailed report retains all best-scoring previous-profile candidates when
ID overlap is ambiguous; it never silently declares them the same model.
Examples below refer to these explicit metadata comparisons.

- A V1.2 control variant adds `adc1_voltage_mid`, `enum_smart_switch` and
  `uart_slow_release_motor`, while its closest V1.1 candidate has
  `bool_smart_switch`. `adc_control_mode` and `uart_control_mode` have `valType`
  changes from 6 to 7. A matching parameter name alone is insufficient to reuse
  its metadata contract.
- V1.3 adds a control variant with ten PAS-related IDs. V1.4 adds another variant
  with four ESC-position IDs, parking/off-road/tank-turn modes and cruise-control
  fields. The shared IDs retain their relative order in these candidates, but
  additional values change the complete serialized sequence.
- V1.5 introduces FOC and ramp-time variants. The report keeps two equally
  plausible motor-profile predecessors where both share the same ID overlap;
  it does not resolve that ambiguity into a model assignment.
- V1.6 adds two control profiles and two motor-signal profiles relative to the
  V1.5 set. One control comparison changes `adc_control_device_type` from
  `valType=7` to `valType=4`. The other candidate changes differ, reinforcing the
  need to select a concrete profile rather than a generic version-wide table.
- V1.7 adds 63 IDs to the build-wide union without losing V1.6 IDs. Most are in
  the 62-value encoder/GPS/IMU/thruster table; the other new identifiers include
  custom motor-temperature sensor metadata.

### Five XML additions in V1.7

Offsets below are **file offsets to the zlib stream**, not virtual addresses.
Their matching Qt qCompress length prefixes start four bytes earlier.

| Stream offset | XML SHA-256 prefix | Heuristic family | Ordered / omitted | Change observed |
|---|---|---|---:|---|
| `0x204444` | `45172ce2ba57f30b` | control | 69 / 0 | Existing ordered ID/valType schema; input-signal option list extended |
| `0x209c88` | `9174a70828c6145c` | motor signal | 98 / 1 | Adds current-sense metadata and custom temperature metadata relative to both nearest V1.6 candidates |
| `0x20cd8c` | `666e78c332626873` | motor signal | 95 / 1 | Adds `motor_temp_custom_base_temp` and `motor_temp_custom_res` |
| `0x20fe7f` | `0e3f2d99e64222b9` | encoder-labelled | 62 / 0 | Encoder, GPS, IMU, magnetometer, anchoring and thruster table |
| `0x21c2bb` | `71467575ef14cf04` | motor signal | 96 / 1 | Adds `c_current_gain`, `c_shunt_resistor`, `c_shunt_series` |

For the control pair, direct inspection of the already published V1.7 resources
`resource_16_001fed4a.xml` and `resource_17_00204444.xml` confirms that the ordered
`input_signal_type` option list changes from
`OFF, UART, PPM, ADC, PAS` to
`OFF, UART, PPM, ADC, PAS, Main Controller`. The ordered parameter IDs and outer
types remain equal. An application must retain the profile's complete enumeration
metadata even when its ordered ID/type fingerprint matches another profile.

### TopFlow filename binding is now established for V1.7

No parsed XML text, element name or attribute contained a literal TopFlow marker.
That observation **does not exclude a TopFlow resource**: an XML body need not
contain its own Qt resource filename. The new 62-value table at `0x20fe7f` has IDs
include `anchorPosKp`, `anchorYawKp`, `thrusterServoUsPerRad`, `gpsMinSatellites`,
`encoderZeroRad` and `boolMultiEscSyncControl`.

A separate traversal of the V1.7 Qt resource tree now binds this exact payload
to `:/ftesc/1.7/TopFlowSetupValueTable.xml`: node 10, data record at file offset
`0x20fe77`, zlib stream at `0x20fe7f`, and SHA-256
`0e3f2d99e64222b9cfdcb6dbb7446ea21cae4824d8f90977220ca88a688bcf57`.
The decoded XML is 100,744 bytes and contains 62 ordered parameters. The same
V1.7 executable also includes an internal `:/ftesc/1.6/TopFlowSetupValueTable.xml`
path with an identical payload. That internal path does not establish its
presence in any V1.6 distribution. Hardware SKU selection and the runtime
profile-selection branches remain separate questions.

The complete [Qt resource proof](WINDOWS_V1_7_QT_RESOURCE_BINDINGS.md) and
[named-profile manifest](../analysis-data/windows-v1_7-named-profile-bindings.json)
provide the reproducible path-to-payload associations.

## Integration decisions supported by these results

Use the source binary SHA and concrete XML SHA as provenance keys, and preserve
`ValueSeque` order exactly. Keep multiple profile variants within a single build;
do not collapse them to one generic motor/control profile. Deduplicate identical
XML bodies across versions by SHA where convenient, while retaining every
version's occurrence and offset.

`ordered_id_types_sha256` covers ordered IDs and outer `valType` only. It is not
a complete wire-format fingerprint: `valueTET`, scaling, enumeration metadata,
defaults and limits remain separate. Report schema 2 uses
`ordered-xml-fields-v2` for `all_fields_sha256` and metadata differences: repeated
elements, their order, attributes and unknown nested fields are preserved.
Complete ordered `elistName` lists are also exposed as `ordered_enum_labels`.
The existing `ftesc_profiles` parser remains the source for ordered parameter
IDs and outer types; its older single-value field projection is not used for
the new metadata fingerprint. Only the raw resource SHA establishes XML byte
identity; the metadata representation normalizes surrounding text whitespace.

Nothing in this comparison proves a model-to-profile binding, successful setup
write, live transport compatibility or safe operating parameter values.

## Reproduction and validation

Run from the repository root with exact input paths adjusted only if the acquired
files have moved:

```sh
python3 -m scripts.compare_windows_profiles   analysis-data/windows-profile-inputs-2026-12-04.json   --extract-root /path/to/new/private/windows-profile-corpus   --report /path/to/new/windows-profile-comparison.json
```

The script requires a new extraction root and a new report file. It reuses the
existing `scan_compressed_xml.py` and `ftesc_profiles.py`; their exact SHA-256
values are recorded in the report. Scanning is limited to 128 MiB input per
binary, 4 MiB decompressed bytes per XML, 256 unique XML documents and 128 MiB
extracted XML per binary.

The real run completed with exit status 0 under account `rea`, Python 3.13.5,
a 1 GiB address-space cap and a 600-second wall/CPU cap. Private outputs are in
`/data/analysis/extracted/windows-profile-corpus-20261204/<artifact_id>` and the
original metadata report is
`/data/analysis/reports/windows-profile-comparison-20261204.json`.

The published schema-2 report was then rebuilt from all 94 retained XML
occurrences, verifying each raw SHA-256, with `--reparse-existing-report`.
This second step did not rescan or rehash the source binaries. Its provenance
retains the original report SHA-256
`2fc08335b8b661ea86f7792a6b65c8d2a23a415dddacc66076433e7916eea201`
and records the updated comparison script hash. The private schema-2 output is
`/data/analysis/reports/windows-profile-comparison-v3-20261204.json`.

Validation: all nine source identities matched; all 94 per-build profiles parsed;
the V1.7 SHA set equals the existing 19-resource manifest; five focused synthetic
tests cover identity rejection, extraction-directory preservation, separate
raw/schema/metadata changes, repeated enum labels, unknown fields, metadata
reparsing, non-profile XML, current parser provenance and tampered retained XML. No sample was executed and no Ghidra session was
opened or modified.

The reused scanner recognizes zlib streams beginning with `0x78`. Protected,
transformed, differently encoded or otherwise unrecognized resources remain
outside this result; zero matches would not prove absence.
