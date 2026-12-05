# Distribution scope beyond the 20 principal application images

## Finding

**Completing the inventory/export work for 20 principal images would not
complete reconstruction of the software shipped in the 15 distributions.**
That universe contains nine Windows application images, eight Android
application ABI images and three macOS application executables. It excludes
many bundled dependencies and other content, and native function counts do
not establish the behavior of embedded QML or firmware resources.

A bounded audit of the existing containers and inventories establishes:

| Platform | Principal-image scope | Additional content outside that scope |
|---|---:|---|
| Android, three APKs | 8 application ELF images | **550 other ELF library occurrences**, representing **276 distinct recorded SHA-256 values**, plus DEX, RCC, manifests, resources and signing-related files |
| Windows, nine EXEs | 9 application images, including 6 metadata-restored analysis derivatives | **496 other VFS file occurrences**: 320 `.dll`-named candidates and 176 translation `.qm` files; wrapper/loader code is also outside the principal-image denominator |
| macOS, three DMGs | 3 application executables | **219 other regular files**, plus separately counted symlinks; each app includes framework and plugin candidates, metadata and resources |

These are different kinds of counts. A library occurrence is not a unique
implementation, a framework directory can contain metadata, and a filename
does not identify the code's author, upstream revision or license. This
report does not turn these file counts into a whole-software percentage.

The audit also does not claim that every excluded component has never been
studied: selected Qt APIs, Android glue and resources already have targeted
reports. It establishes exclusion from the **20-principal-image metric**,
not absence of all prior evidence.

## Evidence and reproducibility

The [collector](../scripts/audit_distribution_scope.py) completed under the
`rea` account without Ghidra/JADX, extraction, mounting, sample execution or
device access. With `--verify-containers`, this run:

- Recomputed all 15 source-container SHA-256 values and sizes against the
  preserved corpus inventory.
- Matched each APK's current ZIP directory to the complete preserved listing
  and inspected all 558 library headers. Every inspected library entry is
  ELF with `e_type = 3` (`ET_DYN`); the recorded ABI, class and machine remain
  available per occurrence.
- Reproduced all three `7z l -slt` DMG listings and compared their parsed
  records with the preserved listings.
- Joined the nine Windows VFS inventories by exact source SHA-256, checked
  the recorded stored ranges, and used the exact VFS extraction manifests
  to exclude the three embedded principal EXEs. The other six principal
  images are metadata-restored derivatives, not VFS members.

The [summary JSON](../analysis-data/distribution-scope-summary-20261205.json)
contains per-distribution counts, provenance, source hashes and examples.
The [complete evidence](../analysis-data/distribution-scope-20261205.json.gz.b64)
contains every excluded APK/VFS/regular DMG path and its available metadata,
plus the APK ELF-header observations. Its decompressed SHA-256 is
`3d0b2ba8ab3a6b96d8989edbc4ecc3f96c8ab5f4551432c37892b8c05101464e`
and its decompressed size is 514,277 bytes. It contains metadata, not copies
of proprietary dependency bodies.

The input corpus inventory is pinned to SHA-256
`a95d06b7049ffb95b65036b823b259e5a5d1ac5a647c0c2862564d564aab6c77`;
the Windows VFS inventory is pinned to
`1c11f5abde0f848f7c18b2eea7ed25c29a930b6019fac2f44179c085290d8dac`.
The explicit universe's hash is recorded in the output, independently of
any later export-progress snapshot.

## Android: native libraries are only one layer

| APK | Total ZIP entries | ELF library entries | Principal application images | Other ELF library occurrences |
|---|---:|---:|---:|---:|
| V1.4 | 290 | 280 | 4 | 276 |
| V1.5 | 150 | 140 | 2 | 138 |
| V1.6 | 148 | 138 | 2 | 136 |

The current header checks establish the ELF format of those entries.
Their complete content hashes come from the preserved fully hashed corpus
inventory; the new run rehashes the enclosing APK and verifies directory
metadata and headers, without claiming a second full per-library hash pass.

The excluded files include names such as `libQt5Core_*`,
`libQt5Bluetooth_*` and platform/plugin libraries. Such names are useful
locators, not proof that the content is an unmodified official Qt build.
The 550 occurrences reduce to 276 distinct recorded content digests; do not
add them as 550 independent implementations or multiply any recovered
function total by this occurrence count.

Each APK also contains ten other entries, including:

- `classes.dex`, separate from the native-image metric. Its Java-shell
  comparison and header-integrity observations are documented in the
  [DEX comparison](ANDROID_DEX_COMPARISON_2026-12-05.md).
- `assets/android_rcc_bundle.rcc`, a resource container rather than a native
  application image.
- `AndroidManifest.xml`, `resources.arsc`, splash/icon resources and
  signing-related `META-INF` files. Presence of those signing filenames is
  not verification of the APK's signature or publisher.

Native/JNI interactions, class/service declarations, dynamic loading,
resource bindings and actual platform behavior remain separate contracts
even when the principal ELF exports have been exhausted.

## Windows: embedded files and the wrapper remain distinct

| Distribution | VFS files listed | Exact principal EXE inside VFS | Other `.dll`-named candidates | Other translation files |
|---|---:|---:|---:|---:|
| V1.1 | 48 | 0 | 26 | 22 |
| V1.2 | 51 | 0 | 29 | 22 |
| V1.3 | 51 | 0 | 29 | 22 |
| V1.4 2024-08-26 | 23 | 0 | 23 | 0 |
| V1.5 2025-05-11 | 55 | 0 | 33 | 22 |
| V1.6 2025-10-14 | 55 | 0 | 33 | 22 |
| V1.6 2026-08-06 | 72 | 1 | 49 | 22 |
| V1.6 2026-09-12 | 72 | 1 | 49 | 22 |
| V1.7 2026-10-29 | 72 | 1 | 49 | 22 |

Zero principal EXEs in the first six VFS lists does not mean the application
is missing. Those applications were preserved through retained PE sections
with restored metadata; their provenance explicitly distinguishes the
analysis derivative from an exact recovered original.

The VFS lists name root libraries and candidates under locations such as
`platforms`, `imageformats`, `iconengines` and `styles`. Examples include
`Qt5Core.dll`, `libGLESv2.dll`, `libstdc++-6.dll` and
`platforms/qwindows.dll`. This audit records their locations and declared
sizes, but does **not** decompress, hash or inspect their PE headers.
Consequently, 320 is a count of `.dll`-named VFS occurrences, not 320 newly
verified native binaries or 320 authenticated Qt components.

All 176 other listed files have `translations/*.qm` names. No additional
`.exe`-named VFS member remains after excluding the three exact principal
EXEs in these lists. This is a filename/listing result, not a proof that no
code can be loaded dynamically or stored under another name.

The distributed wrapper and its loader/VFS behavior are another scope. Some
wrapper exports already appear in the broader native corpus, but they are
intentionally excluded from the 20 principal-image fraction. Their code
may overlap retained application code, so adding both inventories does not
create a unique-code or whole-distribution denominator.

## macOS: listing a bundle is broader than extracting its main executable

Each DMG's technical listing contains 204 records. Of these, 203 are
filesystem entries; one is container/listing metadata. Each filesystem
listing has 74 regular files and 48 symlink entries. The principal executable
accounts for one regular file, leaving 73 others per distribution:

| Location within each app | Regular files outside principal executable | Interpretation |
|---|---:|---|
| `Contents/Frameworks` | 48 | Includes 16 execute-mode framework-file candidates and their metadata; not 48 established native libraries |
| `Contents/PlugIns` | 21 | `.dylib`-named plugin candidates in the listing |
| `Contents/Resources` | 2 | Resource files |
| `Contents/Info.plist` | 1 | Application metadata |
| `Contents/PkgInfo` | 1 | Package metadata |

The earlier extraction selected four files per DMG: the main executable,
`Info.plist` and the two resource files. The manifest explicitly excluded
frameworks, plugins, symlinks and other entries. This audit reproduces the
listings but does not extract the omitted dependencies or inspect their
Mach-O headers. Their content hashes, architecture, provenance and code
coverage therefore remain unmeasured here.

The symlinks are kept separate from regular files and must not be counted
as additional executable implementations. No second regular executable was
listed under `Contents/MacOS`; that statement is limited to these bundle
lists and does not resolve every runtime dependency.

## Resource and behavior scope still missing from a native-body fraction

Several remaining layers cannot be measured by increasing the principal
native function count:

| Layer | What the 20-image metric does not establish |
|---|---|
| Embedded RCC/QML/XML | Complete extraction, semantic interpretation, property bindings, UI transitions, editor constraints or cross-build equivalence |
| Firmware resources | Exact model/MCU mapping, device-side protocol, image acceptance, bootloader behavior or recovery |
| Frameworks and plugins | Authentic upstream identity, local modifications, ABI/API behavior or dynamically selected implementation |
| Java/JNI/platform glue | All runtime bindings, lifecycle behavior and interaction with native code |
| Wrapper and loading | Complete VFS/runtime import behavior or a unique nonoverlapping code inventory |
| External environment | OS services, drivers, peripheral firmware and actual UART/CAN/BLE behavior |

Some resources are embedded **inside** a selected principal image. They are
not outside its file boundary, but their semantics are outside a fraction
that counts decompiled native function bodies. Conversely, an external
dependency may be intentionally reused in a replacement rather than
reimplemented. That product decision needs explicit scope and provenance;
it must not silently turn an excluded dependency into a completed reverse-
engineering claim.

## Reproduce the map

Provide the explicit universe file on the analysis host, then run as `rea`:

```bash
python3 scripts/audit_distribution_scope.py \
  --universe /path/to/application-image-universe-20261205.json \
  --corpus /data/analysis/reports/corpus-inventory-v2-20261204.json \
  --windows /data/analysis/reports/windows-evb-inventory-20261204.json \
  --verify-containers
```

To inspect the retained complete evidence locally:

```bash
python3 - <<'PY'
from pathlib import Path
import base64, gzip, hashlib
src = Path('analysis-data/distribution-scope-20261205.json.gz.b64')
raw = gzip.decompress(base64.b64decode(src.read_bytes()))
assert hashlib.sha256(raw).hexdigest() == '3d0b2ba8ab3a6b96d8989edbc4ecc3f96c8ab5f4551432c37892b8c05101464e'
print(raw.decode())
PY
```

No percentage, export-progress snapshot or hardware-validation claim is
updated by this audit. Its purpose is to keep the explicit principal-image
scope separate from complete source, dependency and behavior reconstruction.
