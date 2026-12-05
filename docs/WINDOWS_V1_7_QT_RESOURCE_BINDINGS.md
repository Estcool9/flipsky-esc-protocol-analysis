# V1.7 Qt resource bindings: TopFlow table identified

**The V1.7 TopFlow XML is now bound to its Qt resource name.**
`:/ftesc/1.7/TopFlowSetupValueTable.xml` resolves to the zlib stream at file offset
`0x20fe7f`, which expands to 100,744 bytes with SHA-256
`0e3f2d99e64222b9cfdcb6dbb7446ea21cae4824d8f90977220ca88a688bcf57`.
It is the already extracted 62-parameter table previously labelled
`encoder_setup` by a field-name heuristic. Its content also covers GPS, IMU,
magnetometer, anchoring and thruster configuration.

This resolves resource identity for the exact Windows executable with SHA-256
`dba48a24cf8a65c16e752037ffa93407c0ebf9fa39883d03180db35bce557b38`
(50,611,200 bytes). Device/SKU selection, firmware compatibility, gateway
response correlation and live behavior remain separate questions. The later
[Windows CAN import proof](WINDOWS_V1_7_CAN_IMPORT_RESOLUTION_2026-12-05.md)
independently resolves the local outgoing prefix to `10 | canId | INFO`.

## Evidence available for review and reuse

| Artifact | Purpose | SHA-256 |
|---|---|---|
| [Registration evidence](../analysis-data/windows-v1_7-qrc-registration-2026-12-04.json) | Exact routine bytes, objdump output and argument addresses | `a5069e593d37727eb732b0636b73bc66e268431bcbc73963443aa5532c61ca77` |
| [Complete tree binding](../analysis-data/windows-v1_7-qrc-binding-2026-12-04.json) | 42 nodes, 32 named files, record offsets and payload hashes | `4ee055745950f934e4e6681b4aef6e293a95979a40f8ff48945352e8c55d883f` |
| [Named profile bindings](../analysis-data/windows-v1_7-named-profile-bindings.json) | 24 named profile occurrences mapped to the 19 existing XML/catalog identities | `989ff06e8c651c17379de66884eca36acdd275457d571adbac77962cce1ab4fd` |
| [Qt format reference](../analysis-data/qt-resource-format-reference.json) | Pinned upstream format/lookup implementation identity | Pinned Qt commit and blob IDs |

No new raw XML body is published by this change. The existing catalog profile
`resource_19_0020fe7f.xml` has the TopFlow SHA above. The new scanner's sequential
filename is different; filenames assigned during extraction are not the Qt
resource name or an identity key.

## Registration argument chain

Two independently disassembled routines, `0x004aa2c0` and `0x005102e0`, contain
a call to `0x004c07e8` after writing the following four arguments to the stack:

| Argument | Virtual address / value | File offset |
|---|---|---|
| Format version | `3` | — |
| Tree array | `0x005e4d20` | `0x001e2720` |
| Name array | `0x005e50c0` | `0x001e2ac0` |
| Data array | `0x005e52e0` | `0x001e2ce0` |

The target thunk is `jmp [0x00f59170]`. The preserved import table associates that
slot with `_Z21qRegisterResourceDataiPKhS0_S0_`, whose import-by-name record is at
file offset `0x00b55834`. This is independent static byte/objdump evidence, not an
authenticated REA Evidence object or a runtime trace. API identity follows from
the preserved import name, thunk and matching argument layout; the resource
arrays themselves are independently validated below.

The two registration routines were absent from the then-current 4,019-entry
Ghidra export inventory, while the import thunk was present. Their byte ranges
and empty containing-function matches are recorded in the registration evidence.
This is direct evidence that a completed export of discovered functions is not
proof that all actual code has been discovered.

## Structural validation and the TopFlow path

The parser follows the pinned Qt implementation's 22-byte tree records for
format version 3. It decodes the big-endian UTF-16 names and validates their
stable Qt hashes, sorted child ranges, bounds, reachability and unique path/locale
bindings. Data records have a four-byte stored length; zlib-compressed resources
then contain a four-byte expanded-length prefix. The expanded bytes are bounded
and checked against that length and the exact compressed record boundary.

The corresponding primary implementation is
[QResourceRoot and qRegisterResourceData](https://github.com/qt/qtbase/blob/f5bcf9b017a84c08983d8e8d00d7177ecd6bbd2e/src/corelib/io/qresource.cpp),
with the stable name hash in
[qt_hash](https://github.com/qt/qtbase/blob/f5bcf9b017a84c08983d8e8d00d7177ecd6bbd2e/src/corelib/tools/qhash.cpp).
This reference establishes the parsed format; it does not identify the precise
Qt library build embedded in the sample.

For the requested V1.7 path, the verified tree walk is root node 0 → `ftesc`
node 1 → `1.7` node 9 → `TopFlowSetupValueTable.xml` node 10.

| Binding component | Observed value |
|---|---|
| Tree entry | Index 10; file offset `0x1e27fc` |
| Name offset within name array | `0x1de` |
| Name record / first UTF-16BE character | `0x1e2c9e` / `0x1e2ca4` |
| Name hash | `0x0419f1fc`, recomputed and matched |
| Flags | `1`, zlib compressed file |
| Locale | Country 0; language 1 |
| Data offset within data array | `0x2d197` |
| Stored-length record | `0x20fe77` |
| Stored payload | `0x20fe7b`, 5,370 bytes including qCompress prefix |
| Zlib stream | `0x20fe7f` |
| Expanded XML | 100,744 bytes; SHA `0e3f2d99…` above |
| Catalog sequence | 62 values, none omitted |

The entire 42-node tree has SHA-256
`80ee61ac770510958ce528766444c49336bf6fa677f363ea38a835d52ab7d465`.
All 32 files resolve successfully, with 27 distinct expanded payload hashes:
19 distinct setup XML bodies plus eight firmware-version information bodies.

## A second internal path, and its precise scope

The same V1.7 executable also contains
`:/ftesc/1.6/TopFlowSetupValueTable.xml`. It uses node 16, data-relative offset
`0x3f5c3`, record offset `0x2222a3` and zlib offset `0x2222ab`. Its stored and
expanded payload hashes equal the V1.7-path payload hashes.

**This is an internal path in the V1.7 executable.** It does not establish that
any distributed Windows V1.6 executable contains the same table. The separate
nine-build scan found 14 profiles in each acquired V1.6 binary and 19 in V1.7;
those source identities remain separate from version-like directory names.

## Using the binding in a future profile API

The named-profile JSON gives each occurrence its source binary SHA, exact Qt
path, tree node, file offsets, XML SHA, existing catalog filename and sequence
count. A caller can resolve a known resource name into the already available
profile catalog without guessing from English field names:

```python
import json
from pathlib import Path

manifest = json.loads(Path("analysis-data/windows-v1_7-named-profile-bindings.json").read_text())
by_name = {item["resource_path"]: item for item in manifest["bindings"]}
profile_identity = by_name[":/ftesc/1.7/TopFlowSetupValueTable.xml"]
assert profile_identity["xml_sha256"] == "0e3f2d99e64222b9cfdcb6dbb7446ea21cae4824d8f90977220ca88a688bcf57"
# Use catalog_profile_file with the restored profile-order catalog.
# Retain the source binary SHA and validate the XML SHA when materializing it.
```

This establishes named schema selection within an artifact. Choosing that schema
for a particular connected controller still requires the separate model/firmware
selection evidence. The `encoder_setup` heuristic should no longer be used to
argue that the TopFlow table is missing.

## Correction of the earlier negative finding

Earlier notes found 19 decoded XML bodies but searched for the literal filename
inside their text. None of those bodies contained that filename. An XML file need
not contain its own resource name: the association lives in the Qt name and tree
arrays. The resource bytes had already been recovered, while their TopFlow name
binding had not. The registration/table evidence now closes that gap.

The remaining unknowns are the exact product/SKU mapping, target firmware and
configuration-marker behavior, full response/retry and gateway correlation,
and hardware verification. No target execution, ESC
connection or parameter/firmware write was performed.

## Reproduction and tests

```sh
python3 scripts/inspect_qt_resource_tree.py /path/to/Flipsky_ESC_Tool_V1.7_20261029.exe \
  --expected-sha256 dba48a24cf8a65c16e752037ffa93407c0ebf9fa39883d03180db35bce557b38 \
  --tree-offset 0x1e2720 --names-offset 0x1e2ac0 --data-offset 0x1e2ce0 \
  --node-count 42 --version 3 \
  --registration-evidence analysis-data/windows-v1_7-qrc-registration-2026-12-04.json \
  --output /path/to/new-binding-report.json
```

The report file must be new. The source hash must match. Built-in bounds are
128 MiB input, 4 MiB expanded per resource, 64 MiB total expanded data, 4,096 nodes,
32 levels and 1,024 UTF-16 code units per name. Zstandard-compressed resources are
explicitly unsupported by this standard-library parser.

Six focused tests cover versions 1/2/3, path construction and shared payloads,
the observed TopFlow name hash and UTF-16 surrogate units, invalid hashes/ranges,
cycles/child bounds, qCompress expansion/record bounds and duplicate path/locale
bindings. The real V1.7 parse completed with exit 0 under `rea`, with a 30-second
wall/CPU cap and 512 MiB address-space cap. It did not rescan the nine binaries or
modify the original samples or active Ghidra session.
