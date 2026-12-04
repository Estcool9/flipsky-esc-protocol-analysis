# Reproducible corpus triage

`scripts/triage_corpus.py` inventories the Windows, Android and macOS distribution
files acquired for this project. It uses Python's standard library and performs
static reads only. It does not execute or load samples, invoke their installers,
mount disk images, or change originals.

## Manifest and commands

Use the acquisition manifest, with one entry per distribution:

```json
{
  "artifacts": [
    {
      "artifact_id": "windows-v1.7-20261029",
      "local_path": "samples/Flipsky_ESC_Tool_V1.7_20261029.exe",
      "sha256": "dba48a24cf8a65c16e752037ffa93407c0ebf9fa39883d03180db35bce557b38",
      "size_bytes": 50611200
    }
  ]
}
```

This example identifies the previously hashed V1.7 sample; set `local_path` to its
actual acquired location. Relative paths resolve from the manifest directory.
A top-level list is also accepted. IDs must be unique, contain only letters,
digits, dots, underscores or hyphens, and start with a letter or digit. Expected
SHA-256 and size are required; missing provenance is not silently invented.

```sh
python3 scripts/triage_corpus.py acquisition-manifest.json --output corpus-inventory.json
```

The output file must be new. For optional selected APK extraction:

```sh
python3 scripts/triage_corpus.py acquisition-manifest.json \
  --output corpus-inventory-with-extraction.json \
  --extract-dir derived-apk-resources
```

The extraction directory must also be new. Repeated runs therefore cannot
silently replace previous output. A SHA or size mismatch is reported and
prevents extraction for that artifact, while static inspection continues.

## Information recorded

| Format | Inventory |
|---|---|
| Every artifact | Expected and observed SHA-256/size, comparison results, initial magic bytes, format, issues |
| PE32 / PE32+ | Machine and architecture, raw COFF timestamp, entry-point RVA, image base, section names/addresses/sizes/flags/raw hashes, normal imports by name or ordinal, declared certificate and CLR directories, bytes beyond declared raw sections |
| APK / ZIP | Central-directory metadata, every member's size/compression/CRC/category, SHA-256 for DEX, native libraries and selected resources, native ABI directories, extraction outcomes |
| UDIF DMG | `koly` signature at the start of the final 512 bytes, trailer offset and SHA-256; contents remain uninspected |

PE fields and RVA interpretation follow the [Microsoft PE format description](https://learn.microsoft.com/en-us/windows/win32/debug/pe-format).
The UDIF marker follows the [`file` project's Apple format detector](https://github.com/file/file/blob/master/magic/Magdir/apple).
ZIP reading uses the [standard-library `zipfile` API](https://docs.python.org/3/library/zipfile.html), with explicit limits and member checks.
These references describe container structures, not Flipsky-specific semantics.

The JSON includes `source_manifest_sha256`, the running script's `tool_sha256`,
all configured limits and per-artifact outcomes. It contains no decompiled
function bodies. Re-running the same script against unchanged inputs produces
the same inventory when optional extraction is disabled.

## Extraction policy and bounds

Only native library basenames beginning with `libFlipsky` or `libFilpsky`
(case-insensitive) are extracted. All native `.so` members under `lib/<abi>/`
are hashed, including Qt dependencies; those dependencies are not extracted.
DEX files are hashed and never extracted by this tool. Selected resources are
`AndroidManifest.xml`, `resources.arsc`, files under `res/raw/`, and `.rcc`,
`.qrc`, `.qml`, `.xml`, `.json` or `.js` files under `assets/` or `res/`.
The selection is a filename rule, not a claim that every selected byte is
understood or belongs to the application author.

Paths containing traversal components, absolute forms, backslashes, drive-like
colons or NULs are rejected. Duplicate member names, symbolic links, encrypted
members and unsupported member types are reported without extraction. Output
uses exclusive creation; a failed/CRC-invalid read removes only its newly
created partial output. CRC and SHA are checked while streaming, without
loading complete expanded members into memory.

| Bound | Default |
|---|---:|
| Original artifact | 2 GiB |
| ZIP central directory | 16 MiB |
| ZIP entries | 20,000 |
| One expanded selected member | 128 MiB |
| Total selected expanded data read per APK | 512 MiB |
| PE sections | 256 |
| Normal import DLL descriptors | 256 |
| Total normal import symbols | 16,384 |

`--max-member-bytes` and `--max-expanded-bytes` configure the expansion budgets.
Unselected ZIP members are listed without decompression. ZIP64 and multipart
archives are reported as unsupported; a ZIP64 locator cannot bypass the
central-directory allocation limit. Only stored/deflate members are expanded.

## Reading results and limits

Exit status `0` means every listed artifact was inspected without recorded
issues; `1` means one or more artifacts have issues; `2` means invocation,
manifest or output setup failed. Inspect each artifact's `issues` and each
selected member's `hash_status`; a bounded or unsupported inspection is never
reported as fully hashed.

Normal PE import parsing does not reconstruct delay-loaded, dynamically resolved
or protected imports. Certificate table presence is not Authenticode validation.
A declared CLR directory is not proof of an intact managed runtime. The raw
COFF timestamp is not treated as an authoritative build date. Bytes beyond the
raw sections may include certificate or packer data and are not classified as
executable code by this inventory.

The APK inventory does not interpret Android binary XML, decompile DEX, parse
Qt resource contents or prove native function equivalence. ABI labels come from
ZIP paths. The DMG result identifies a UDIF trailer; it does not inspect APFS/HFS
contents or the packaged Mach-O application. Those are subsequent analysis steps.

## Validation

Eleven small synthetic-fixture tests cover PE32 and PE32+ sections/imports/ordinals,
invalid RVAs, oversized raw containers with separate virtual extents, real virtual-overlap rejection, multidex inventory, native ABI hashes, UDIF detection, selective
extraction, SHA mismatch, path traversal, duplicate members, symbolic links,
existing output preservation, expansion limits, a ZIP64 locator and cleanup of
a partially written member after a bad CRC. No synthetic executable is run.

```sh
python3 -m unittest discover -s tests -p test_triage_corpus.py -v
python3 -m compileall -q scripts/triage_corpus.py tests/test_triage_corpus.py
```

## Real-corpus validation on 4 December 2026

The first run exposed an RVA-reader error on every Windows sample: `.enigma1`
stores many more bytes on disk than its declared virtual extent. Treating its
entire raw size as a virtual mapping made valid later-section imports appear
ambiguous. The reader now bounds mapping to declared, file-backed virtual bytes,
while retaining the full raw section hash and size as container evidence. A zero
virtual size uses the raw extent as an explicit fallback. This is a conservative
static mapping rule, not Windows loader emulation.

A regression fixture reproduces the oversized container and also proves that an
actual overlap between virtual extents is still reported. The corrected full
15-artifact run completed with exit 0 and zero recorded issues. It found 200
normal imports per Windows image. The initial report and APK extractions remain
preserved privately; the final public inventory records the corrected tool hash.

The reviewed integration and corpus suite passes **204 tests** locally. Source
hashes, report hash and the script hash are in
[the inventory provenance record](../analysis-data/corpus-inventory-provenance-20261204.json).
