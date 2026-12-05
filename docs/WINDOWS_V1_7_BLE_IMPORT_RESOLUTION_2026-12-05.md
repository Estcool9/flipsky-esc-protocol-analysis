# Windows V1.7 BLE: resolved Qt write mode and notification payload

**Checkpoint:** 2026-12-05. **Result:** the exact Windows V1.7 client calls `QLowEnergyService::writeCharacteristic` with **WriteWithoutResponse**, and requests notifications on its RX characteristic by writing **01 00** to CCCD **0x2902**. These are native Windows static observations, independent of the Android and macOS results. No Bluetooth operation or executable was run.

The former supposed protected-code address `0x00B5A1D0` is an **unbound PE import-name RVA**. Parsing the preserved original PE import table closes the previously missing call-site-to-symbol edge. The checked code, constants and import bytes also remain in the distributed wrapper.

## 1. Exact artifacts and reproducibility

| Input | SHA-256 |
|---|---|
| Distributed `Flipsky_ESC_Tool_V1.7_20261029.exe`, 50,611,200 bytes | `dba48a24cf8a65c16e752037ffa93407c0ebf9fa39883d03180db35bce557b38` |
| VFS-extracted original PE, 11,924,480 bytes | `e0cb1d84b8e2ee836c0a52270e07ee8c6038f4710a5b950b6dfea1bb2394911c` |
| Existing VFS extraction manifest | `74b030e5fa9e8505269912a58f8bc428bb5ef56cbf0fb089798201018a2a5b3a` |
| Existing Ghidra export index | `e4edc32a7ff267f91f774ed52a9f70431506d941ab6c867c1ff3c8c836c4b723` |

The extraction manifest binds the original application to the wrapper's compressed VFS member. The member's stored offset is 13,431,111 and stored size is 5,743,467 bytes. The existing Ghidra 12.2 export uses profile `b1b804f5100fed6b9b0f45e1166d71dc86deef3a141f64eea214faa2de0197f2`.

The new [collector](../scripts/inspect_v17_ble_imports.py) verifies the four input digests, the extraction relationship, **four selected export-file digests**, **15 named imports**, **11 aligned x86 instruction windows**, and four string literals. It also checks the complete raw sections below, including their RVA, file offset and size equality:

| Section | RVA | File offset | Raw bytes | Identical in wrapper and original |
|---|---:|---:|---:|---|
| `.text` | `0x1000` | `0x400` | 1,167,872 | Yes |
| `.rdata` | `0x120000` | `0x11DA00` | 10,531,328 | Yes |
| `.idata` | `0xB58000` | `0xB53000` | 49,152 | Yes |

Full section hashes, input paths, export provenance, code bytes and disassembly are in [windows-v1_7-ble-import-proof-20261205.json](../analysis-data/windows-v1_7-ble-import-proof-20261205.json), SHA-256 `6349de852a7feb9b004243ef5db0415bfaab92e38b0a20e7f265f51611662e01`. The collector's SHA-256 is `ca438fbfbcc6feb40aaaf1352cdfc8ffb02d156c6dbefb38c96bcf97ac856b4c`. It completed successfully as analysis user `rea`; no native-analysis session was reopened.

The equality establishes this exact original/wrapper relationship. It does not establish equivalence with a different Flipsky version or show the loader's runtime state.

## 2. Why the old computed target was misleading

Both PEs have preferred image base **0x400000**. The original PE selects import directory RVA **0xB58000**, while the wrapper selects its added directory at **0xB9F000**. The original `.idata` bytes are still present unchanged in the wrapper.

At native call **0x404FEC**, the instruction is `call dword ptr [0xF590E0]`. The preserved unbound slot contains the little-endian bytes `D0 A1 B5 00`. Its value **0xB5A1D0** is an RVA to an import hint/name record. Adding the image base gives **VA 0xF5A1D0**; the symbol text starts two bytes later at **0xF5A1D2**. Treating the raw RVA as an absolute function address led the earlier analysis into unrelated bytes and an invalid decompilation.

| Operation | IAT VA | Slot file offset | Hint/name RVA | DLL and resolved API |
|---|---:|---:|---:|---|
| Characteristic write | `0xF590E0` | `0xB540E0` | `0xB5A1D0` | Qt5Bluetooth: `QLowEnergyService::writeCharacteristic(..., WriteMode)` |
| Descriptor write | `0xF590D8` | `0xB540D8` | `0xB5A150` | Qt5Bluetooth: `QLowEnergyService::writeDescriptor(...)` |
| Hex decoding | `0xF591BC` | `0xB541BC` | `0xB5AABC` | Qt5Core: `QByteArray::fromHex(...)` |
| String-byte construction | `0xF591C8` | `0xB541C8` | `0xB5AB1C` | Qt5Core: `QByteArray::QByteArray(char const*, int)` |

The distinction between an unbound import-name RVA and a runtime-resolved IAT address follows the [Microsoft PE import specification](https://learn.microsoft.com/en-us/windows/win32/debug/pe-format#import-lookup-table). The JSON retains complete mangled names and file offsets. This report does not claim that every address previously described as protected has the same explanation.

## 3. Native TX argument flow and write mode

`FUN_00404E80` looks up the characteristic from `BleUart + 0x2C`. The constructor's checked literal/member assignments identify that field as **FFF2**. The lookup places the characteristic object at the local address **EBP−0x44**. The queued `QByteArray` is retained at the pointer in **ESI**.

Immediately before the resolved call:

| Instruction address | Recovered argument |
|---|---|
| `0x404FCD` | Form the characteristic reference, `EBP−0x44` |
| `0x404FD3` | Load service receiver into ECX from `BleUart + 0x10` |
| `0x404FDD` | Store **1** in the third explicit stack argument |
| `0x404FE5` | Store the queued byte-array reference in the second argument |
| `0x404FE9` | Store the characteristic reference in the first argument |
| `0x404FEC` | Call through IAT **0xF590E0** |

The [official Qt header](https://github.com/qt/qtconnectivity/blob/ca6cc606d9fc0947ea6c27738a1ca8f12f3258ea/src/bluetooth/qlowenergyservice.h) assigns value **0** to `WriteWithResponse` and the following value **1** to `WriteWithoutResponse`. This is Qt tag v5.15.2, commit `ca6cc606d9fc0947ea6c27738a1ca8f12f3258ea`, header blob `a271547195339c2d3c474d749a808faff578cb0a`. Thus the Windows application's recovered public-API request is **WriteWithoutResponse**. The header identifies the API's enum meaning; it is not presented as a verified build identity for the packaged Qt DLL.

The previously observed application chunking is also checked directly: `FUN_004050C0` starts at offset zero, requests `QByteArray::mid(offset, 0x14)`, enqueues that slice and advances by 0x14. These are **20-byte application slices**, including a shorter final slice. They do not measure ATT MTU.

The pump schedules a `QTimer::singleShotImpl` call at `0x405028` with first argument 3 and a functor whose operation-1 path returns to `0x404E80`. That is a static queue-continuation path; the evidence does not establish actual scheduling latency or a BLE acknowledgment-based pacing rule.

Evidence windows: `tx_characteristic_lookup`, `tx_write_and_queue_timer`, `chunk_source_and_initial_offset`, `chunk_stride_slice_and_enqueue`, `queue_callback_reentry`, and the constructor member windows.

## 4. Native RX descriptor and exact CCCD bytes

The service-state handler at `0x401920` first obtains the characteristic identified by `BleUart + 0x30`, **FFF1**, at local **EBP−0x54**. It independently checks the TX characteristic from +0x2C. On the valid path:

1. **0x401C50** constructs descriptor UUID **0x2902**.
2. **0x401C72** calls the imported `QLowEnergyCharacteristic::descriptor` on the saved RX characteristic. The returned descriptor is copied to member **BleUart + 0x14** at **0x401C86**, then checked for validity.
3. **0x401D1D** supplies literal VA **0x5200E0** to the byte-array constructor; the checked bytes are ASCII **`0100`** followed by NUL, at file offset **0x11DAE0**. The length argument is -1, so it uses the NUL-terminated literal.
4. **0x401D37** calls imported `QByteArray::fromHex` on that local byte array, producing the two bytes **01 00**.
5. **0x401D4C** calls imported `QLowEnergyService::writeDescriptor`. ECX is the service pointer; its first explicit argument is the saved descriptor member +0x14, and its second is the decoded two-byte array at **EBP−0x2C**.

The descriptor lookup returns a nontrivial C++ object. Its hidden return-object argument differs from the later void-returning write call; this reconstruction follows the actual register/stack assignments instead of relying on the retained decompiler's incomplete prototypes.

The [official Qt notification example](https://github.com/qt/qtconnectivity/blob/ca6cc606d9fc0947ea6c27738a1ca8f12f3258ea/src/bluetooth/doc/snippets/doc_src_qtbluetooth.cpp) uses the same hex payload for notification enablement on the client-characteristic-configuration descriptor; its blob is `a2c4d8b1d507a50938967ace9118565a20139fba`. The recovered Windows client therefore **requests notifications** on FFF1. The evidence does not show that the descriptor write succeeded or that a notification was received.

Evidence windows: `service_rx_tx_characteristics`, `rx_cccd_lookup_and_validity`, `cccd_literal_fromhex_write`, and checked literal `notification_hex`.

## 5. Superseded statements and remaining scope

The historical [GATT reconstruction](BLE_GATT_V1_7_REVERSE_ENGINEERED.md) and [transport queue report](BLE_TRANSPORT_SHARED_PARSER_AND_CHUNKING.md) remain available with explicit supersession notices. Their Windows-specific unknowns for the final import edge, C++ write mode and exact notification payload are now closed for the two pinned PE artifacts. Android corroboration is no longer needed to establish those Windows facts.

The native observations support these bounded contracts:

| Contract | Static result |
|---|---|
| Service / application-to-device / device-to-application UUIDs | FFF0 / FFF2 / FFF1 |
| Final characteristic-write API edge | Resolved through original PE IAT |
| C++ write mode | 1, `WriteWithoutResponse` |
| RX CCCD lookup and payload | 0x2902, bytes 01 00 |
| Application slice length | At most 20 bytes |

Negotiated ATT MTU, effective timing, error recovery, retry and reconnect behavior, complete notification enable/disable sequencing, device-property compatibility, and live outcomes remain unresolved. No hardware validation, executable equivalence or percentage of complete application understanding follows from these selected checks.

Historical BLE estimates such as 80% or 85% are not recalculated here. Progress accounting should record the changed evidence states with their artifact scope, while keeping native export coverage, semantic understanding and hardware validation separate.

## Reproduction

Run the collector against the existing exact files with pefile and Capstone available:

```bash
python3 scripts/inspect_v17_ble_imports.py \
  --wrapper /path/to/distributed/Flipsky_ESC_Tool_V1.7_20261029.exe \
  --embedded /path/to/vfs-main/files/Flipsky_ESC_Tool_V1.7_20261029.exe \
  --index /path/to/windows-v1_7-embedded-original-decompile-20261204/decompile-index.json \
  --extraction-manifest /path/to/vfs-main/extraction-manifest.json \
  --output /path/to/new-ble-proof.json
```

The output path must not already exist. The collector reads preserved artifacts and writes only the requested derived evidence file.


## Shipped Qt dependency follow-up

The [QtCore dependency audit](QTCORE_DEPENDENCY_IDENTITY_2026-12-05.md)
resolves the selected delivered QtCore versions to 5.14.2. The selected
QByteArray bodies and QLowEnergyService source/header used to interpret these
imports are unchanged between the pinned 5.14.2 and 5.15.2 sources. This
supports the API interpretation without claiming that every packaged Qt
component is an unmodified upstream build or identifying a runtime-loaded
library.
