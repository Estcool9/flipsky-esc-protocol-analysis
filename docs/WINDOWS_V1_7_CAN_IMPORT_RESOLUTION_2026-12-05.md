# V1.7 CAN prefix resolved through the preserved original imports

## Result

The V1.7 common send helper statically constructs the INFO envelope
**`0x10 | canId_u8 | original_INFO`** when UartComm forwarding is enabled.
It calls **`QByteArray::prepend(char)`** first with the target ID, then with
`0x10`, on the same QByteArray. The subsequent helper calls
**`QMetaObject::activate`** for the UartComm send signal.

The two addresses previously described as undecodable protected functions,
`0x00B5AADC` and `0x00B5AC7C`, are **unbound PE import hint/name RVAs** in the
preserved original import table. Treating them as absolute code addresses was
an analysis error. This corrects that classification for these two exact slots;
it does not classify every unusual or protected region in the executable.

This is a static application contract established from exact bytes and import
bindings, not an observed hardware transmission. All earlier statements that
the helper API or prefix order remained unresolved are superseded for the
V1.7 artifact pair below. Other versions keep their own evidence scope.

Evidence: [reproducible JSON](../analysis-data/windows-v1_7-can-import-proof-20261205.json)
and [static inspection script](../scripts/inspect_v17_can_imports.py).

## 1. Exact artifact lineage and address mapping

| Artifact | Bytes | SHA-256 |
|---|---:|---|
| Supplied V1.7 Windows wrapper | 50,611,200 | `dba48a24cf8a65c16e752037ffa93407c0ebf9fa39883d03180db35bce557b38` |
| Original application extracted from its VFS | 11,924,480 | `e0cb1d84b8e2ee836c0a52270e07ee8c6038f4710a5b950b6dfea1bb2394911c` |

The extraction manifest is
`/data/analysis/extracted/evb-v1_7-20261204/vfs-main/extraction-manifest.json`,
SHA-256 `74b030e5fa9e8505269912a58f8bc428bb5ef56cbf0fb089798201018a2a5b3a`.
It records the original application as a VFS member at source file offset
13,431,111, stored size 5,743,467, with 182 aPLib chunks. The extracted bytes
were re-hashed during this inspection. The source wrapper was not modified.

Both PEs are x86 with preferred image base **`0x00400000`**. The complete raw
`.text` and `.idata` sections have the same RVA, file offset, size and bytes:

| Section | RVA | File offset | Virtual bytes | Raw bytes | SHA-256 of raw bytes |
|---|---:|---:|---:|---:|---|
| `.text` | `0x1000` | `0x400` | 1,167,744 | 1,167,872 | `2505411c14f4b5790540bf7286084da4cbef960d15ec582bd69c8fe9752fed1f` |
| `.idata` | `0xB58000` | `0xB53000` | 48,796 | 49,152 | `d180468be318925d9192f59ea07f531db15db1c45769237a115de46ec16975b7` |

The raw-section hash includes section padding; it is deliberately not the
earlier hash of only `min(VirtualSize, RawSize)` bytes. Equality of both sections
supports the same code and original import interpretation for this exact pair.
No arbitrary address rebasing or transfer from another version is involved.

The PE header selects import-directory RVA `0xB9F000` in the wrapper and
`0xB58000` in the extracted original application. The original import data
remained present and byte-identical inside the wrapper. Parsing the original
directory reveals the Qt names that the wrapper's selected directory obscured.
The wrapper's loader and runtime bindings were not executed or observed.

## 2. RVA values are not runtime function addresses

According to the [Microsoft PE import-table specification](https://learn.microsoft.com/en-us/windows/win32/debug/pe-format#import-lookup-table),
unbound import entries can contain a hint/name-table RVA. Binding replaces these
with imported addresses. Here the file bytes and import descriptors establish:

| IAT slot VA | IAT file offset | Stored U32, interpreted as RVA | Hint/name VA (`base + RVA`) | Qt5Core.dll import |
|---|---:|---:|---:|---|
| `0x00F591AC` | `0xB541AC` | `0x00B5AA48` | `0x00F5AA48` | `QByteArray::append(char)` |
| `0x00F591C0` | `0xB541C0` | `0x00B5AADC` | `0x00F5AADC` | `QByteArray::prepend(char)` |
| `0x00F591F0` | `0xB541F0` | `0x00B5AC7C` | `0x00F5AC7C` | `QMetaObject::activate(QObject*, QMetaObject const*, int, void**)` |

The exact imported symbols are `_ZN10QByteArray6appendEc`,
`_ZN10QByteArray7prependEc` and
`_ZN11QMetaObject8activateEP7QObjectPKS_iPPv`. The hint/name structure begins
with a two-byte hint, followed by its NUL-terminated symbol string. These
hint/name VAs are data addresses, not addresses of the Qt function bodies.

The former attempted disassembly at absolute `0x00B5AADC` therefore could not
establish that a prepend routine was encrypted or invalid. It was interpreting
an import metadata value in the wrong address domain.

## 3. Both send branches prepend the target and then command 0x10

The common helper remains **`FUN_00495910`** in both images. UartComm offset
`+0x0C` is its forwarding flag and offset `+0x10` holds the target integer.
The native instruction takes that integer's low byte as the char argument.
Existing UI range checks are separate from this byte-level observation.

| Branch | Load target byte | First `prepend` call | Load literal `0x10` | Second `prepend` call |
|---|---:|---:|---:|---:|
| Diagnostic command ranges `0x1B..0x1D`, `0x3A..0x3D` | `0x49596E` | `0x49597E` | `0x495986` | `0x49598D` |
| Ordinary/common forwarding branch | `0x495EA0` | `0x495EB0` | `0x495EB6` | `0x495EBD` |

Both branches load the callee from IAT slot `0xF591C0`. Before each call,
`ECX` is reloaded from `[EBP+8]`, the same QByteArray argument. This establishes
that the two operations modify the same payload, rather than unrelated buffers.

The [pinned Qt 5 source for `QByteArray::prepend(char)`](https://github.com/qt/qtbase/blob/40143c189b7c1bf3c2058b77d00ea5c4e3be8b28/src/corelib/text/qbytearray.cpp)
inserts one byte at offset zero and shifts the prior contents forward.
That source file's Git blob SHA-1 is
`9a72df58d36777236f1ce4141235ddf90df83bc5`. It establishes the published Qt
operation used to interpret the imported API; it is not asserted to be the
exact source revision of the packaged DLL.

For an original INFO payload `P`, the observed call order therefore yields:

1. `prepend(canId)`: `canId | P`.
2. `prepend(0x10)`: `0x10 | canId | P`.

The ordinary branch rejoins the common send site at `0x495931`; the call at
`0x495939` reaches `FUN_004BBC20`. Its instruction at `0x4BBC4E` calls IAT
`0xF591F0`, now resolved as `QMetaObject::activate`. The arguments select
UartComm meta-object `0x51F248`, local signal index zero, and the QByteArray
argument. The existing Qt map names this signal `sendDataToESC(QByteArray&)`.

This signal carries **unframed INFO**. The separate low-level wrapper at
`0x4819C0` calls frame builder `0x49C5C0`, which adds AA/BB length, payload
CRC and DD. The CAN target prefix is consequently part of the INFO bytes
covered by that outer frame checksum. See the [transport pipeline](TRANSPORT_PIPELINE.md).

The TopFlow setup-read builder at `0x4972F0` appends command `0x3B` and calls
this same send helper. The append thunk at `0x49CE30` resolves through slot
`0xF591AC`; it is not an unidentified command-encryption operation.

## 4. Bounded receive-path result

The freshly hash-verified exports show:

- Candidate parser `0x49C830` constructs its QByteArray from the entire INFO
  region after validating the outer frame; it does not strip a CAN prefix.
- The receive slot at `0x481930` passes the payload to `0x4997A0`.
- The response dispatcher consumes the first INFO byte as its command.
- Its checked dispatch range is 0..`0x3D`; the 62-entry table is at VA
  `0x530E68`, file offset `0x12E868`, SHA-256
  `ae7b048eb4cd060f3236a6371f3244792aec635c013ae78313e35fdf698d6898`.
- Table entry `0x10` targets `0x499C70`, the shared cleanup/default return path.
  The table bytes match the wrapper exactly. There is no dedicated CMD 0x10
  envelope handler in this dispatcher.

This is consistent with the existing documented bridge-response format in which
the slave's response command is already the first INFO byte, as modeled by
`parse_can_forward_response()`. It does **not** establish which slave generated
a particular response or prove that a gateway emits that format under every
firmware/device combination. The selected-target/pending-request correlation,
gateway firmware routing and full retry policy remain unresolved.

## 5. Effect on the offline implementation and progress

`build_can_forward_info()` already constructs the now-confirmed native field
order. It needs no byte-format change. For target `0x2A` and TopFlow read
command `0x3B`, the expected INFO is `10 2A 3B`; this is an offline vector,
not a recorded transmission.

The capability claim `ftesc-v17-can-insertion` can now move from `UNKNOWN` to
`CONFIRMED` with **static** evidence, scoped to the exact wrapper and embedded
application hashes. Runtime validation stays false. No subjective full-project
or hardware percentage is increased by this finding.

## 6. Reproduction and limits

The script requires the already installed `pefile 2024.8.26` and `capstone 5.0.7`.
Run as the `rea` account on the analysis host:

```sh
python3 scripts/inspect_v17_can_imports.py \
  --wrapper /data/analysis/pe/v1.7_20261029/Flipsky_ESC_Tool_V1.7_20261029.exe \
  --embedded /data/analysis/extracted/evb-v1_7-20261204/vfs-main/files/Flipsky_ESC_Tool_V1.7_20261029.exe \
  --index /data/analysis/reports/windows-v1_7-embedded-original-decompile-20261204/decompile-index.json \
  --extraction-manifest /data/analysis/extracted/evb-v1_7-20261204/vfs-main/extraction-manifest.json
```

Optional `--output` requires a new file. The script re-hashes both binaries,
the extraction manifest, the original decompilation index and ten selected
pseudocode exports; checks complete `.text`/`.idata` equality; resolves three
imports; verifies five small aligned instruction windows byte-for-byte; and
checks the complete response dispatch table. It fails on an unexpected identity
or byte sequence. No broad native reanalysis is required.

The successful run is preserved at
`/data/analysis/reports/windows-v1_7-can-import-proof-20261205.json`.
Public JSON SHA-256:
`cc3dcc71b5b0a33c4a9fd6cf22f40a288bd4a7bee414fff536dff8564d0fa934`.
Script SHA-256:
`9f1771a6c3225f0b22d122b58642761a1a33ec58be139d23e00d892d64e7ec4c`.

No binary or DLL was executed. No key material, firmware body, source application
body or device secret is included in this report. Native sessions were not
opened or replaced, and no UART, BLE, CAN or firmware operation was transmitted.


## Shipped Qt dependency follow-up

The [QtCore dependency audit](QTCORE_DEPENDENCY_IDENTITY_2026-12-05.md)
resolves the selected delivered QtCore versions to 5.14.2. The selected
QByteArray bodies and QLowEnergyService source/header used to interpret these
imports are unchanged between the pinned 5.14.2 and 5.15.2 sources. This
supports the API interpretation without claiming that every packaged Qt
component is an unmodified upstream build or identifying a runtime-loaded
library.
