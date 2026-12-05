# Windows V1.7: firmware footer, ACK and retry proof

## Result and scope

The Windows V1.7 client sends the following byte stream through its existing
240-byte firmware-block encoder:

```text
original image || original length as BE32 || CRC16/MODBUS(original image) as BE16
```

The six metadata bytes are a **suffix**, appended before chunking and before
the per-block XOR operation. The erase command receives the original size,
without those six bytes. This closes the downstream-consumer gap previously
left open in [FIRMWARE_UPDATE_FLOW.md](FIRMWARE_UPDATE_FLOW.md).

This finding comes directly from the exact extracted Windows application,
its imported Qt API, its x86 register/stack arguments, its CRC tables and
existing Ghidra exports. Android findings are not used as evidence. The
result establishes client behavior; bootloader acceptance and device
compatibility have not been tested.

The same bounded inspection resolves the erase/write response interpretation:
nonzero response-data bytes become boolean true and internal result `+1`;
zero becomes `-1`. Erase waits 20 seconds once. Each block waits 2 seconds
and retries only a timeout, with three total attempts. The authentication
preflight and key direction are outside this follow-up.

## Exact inputs and method

| Input | SHA-256 |
|---|---|
| V1.7 wrapper, 50,611,200 bytes | `dba48a24cf8a65c16e752037ffa93407c0ebf9fa39883d03180db35bce557b38` |
| Exact VFS main PE, 11,924,480 bytes | `e0cb1d84b8e2ee836c0a52270e07ee8c6038f4710a5b950b6dfea1bb2394911c` |
| VFS extraction manifest | `74b030e5fa9e8505269912a58f8bc428bb5ef56cbf0fb089798201018a2a5b3a` |
| Main-image decompile index | `e4edc32a7ff267f91f774ed52a9f70431506d941ab6c867c1ff3c8c836c4b723` |
| Ghidra analysis profile | `b1b804f5100fed6b9b0f45e1166d71dc86deef3a141f64eea214faa2de0197f2` |

Exact main-image path on the analysis host:

```text
/data/analysis/extracted/evb-v1_7-20261204/vfs-main/files/Flipsky_ESC_Tool_V1.7_20261029.exe
```

The main PE is the original VFS entry, not a reconstruction. The wrapper and
application `.text` and `.idata` sections are byte-identical. All addresses
below are preferred virtual addresses at image base `0x00400000`, for x86
32-bit code. No runtime relocation or loaded-memory address is implied.

The reproducible [collector](../scripts/inspect_v17_firmware_stream.py)
performs bounded file reads under the `rea` account, parses original imports,
disassembles 21 aligned instruction windows with Capstone, verifies 13
existing export files against their recorded SHA-256 values, and checks all
256 entries of both CRC tables. It does not execute the sample, start
Ghidra, change an active REA target or contact an ESC.

Full file paths, hashes, 11 import bindings, code-window bytes, disassembly,
CRC-table hashes and synthetic vectors are in
[the evidence JSON](../analysis-data/windows-v1_7-firmware-stream-proof-20261205.json).
Neither the full proprietary executable nor complete decompiler bodies are
included. The two callback entry points below are not standalone functions
in the existing main-image index; their callers and aligned code windows
provide the proof.

## Why the footer is appended

| Instruction or function | Observed operation | Consequence |
|---|---|---|
| `0x4851AD–0x4851BD` | Reads the image's current size and passes it to `0x484C50` | Erase uses original `N` |
| `0x4851D3–0x4851EB` | Reads original bytes/size and calls `0x49C7A0` | CRC covers the image before metadata |
| `0x4851F0–0x4851F6` | Initializes local array at `[EBP−0x60]` with `0x49CE00` | Footer starts empty |
| `0x485201–0x485207` | Passes original size to `0x49CFB0`, with local array as `this` | Appends four big-endian size bytes |
| `0x48520F–0x485215` | Passes the low 16 CRC bits to `0x49CF00`, same `this` | Appends two big-endian CRC bytes |
| `0x48521A–0x485226` | `ECX=[EBP+8]` is the original image object; stack argument is address of footer; calls `[0xF591A8]` | Appends footer to original image |
| `0x48522C` onward | Reads the mutated image size and takes `mid(0,min(size,240))` | Chunking includes all six footer bytes |

IAT slot `0xF591A8` names Qt5Core export
`_ZN10QByteArray6appendERKS_`. The demangled signature is
`QByteArray::append(QByteArray const&)`. The official
[Qt 5.15.2 source](https://github.com/qt/qtbase/blob/40143c189b7c1bf3c2058b77d00ea5c4e3be8b28/src/corelib/text/qbytearray.cpp)
adds the argument at the receiver's current size, then increases that size.
The source is pinned to commit `40143c189b7c1bf3c2058b77d00ea5c4e3be8b28`,
file blob `9a72df58d36777236f1ce4141235ddf90df83bc5`; it defines the API contract,
not the verified build identity of the packaged Qt DLL.
That API contract supports the interpretation of the imported operation;
the actual arguments and ordering come from this Windows PE.

The integer writers also call that append overload. The BE32 writer emits
byte shifts 24, 16, 8 and 0, in that order. The BE16 writer emits shift 8 then
the low byte. Their character appends resolve to the separate IAT slot
`0xF591AC`, `QByteArray::append(char)`. The unbound IAT values refer to import
hint/name records; they are not opaque executable helper addresses.

## CRC and boundary vectors

`0x49C7A0` starts both CRC accumulator bytes at `0xFF`. The tables at
`0x5311C0` and `0x5310C0` match the low/high halves of the reflected
`0xA001` CRC table for every possible index. The resulting 16-bit value is
CRC-16/MODBUS, with initial `0xFFFF`, no final XOR and check value
`0x4B37` for ASCII `123456789`.

The footer stores this value **big endian**. CRC bit-reflection and byte
serialization order are separate properties. The image CRC excludes the
footer, the block XOR and the command byte. The outer FTESC frame CRC is a
different application of a CRC function over a different byte sequence.

Synthetic inputs, generated from the independently verified native tables:

| Input | Six-byte footer | Data sizes of blocks |
|---|---|---|
| ASCII `123456789`, 9 bytes | `000000094b37` | 15 |
| 234 zero bytes | `000000ea033f` | 240 |
| 235 zero bytes | `000000eb1043` | 240, 1 |
| 240 zero bytes | `000000f00f41` | 240, 6 |
| 241 zero bytes | `000000f130cf` | 240, 7 |
| 200,600 zero bytes | `00030f984b17` | 835 × 240, then 206 |

The 235-byte case is decisive: the last CRC byte becomes the first data
byte of the second block, so the existing per-block XOR restarts there.
Its second INFO payload is `18 93` (`0x43 XOR 0xD0 = 0x93`). For an image
whose size is a multiple of 240, an additional block carries the six-byte
footer. The old whole-image iterator omitted that block.

The caller compares original size to `0x30F98` at `0x4866C2` and accepts the
less-than-or-equal branch. Appending the footer is later, so the maximum
observed upload stream is 200,606 bytes. This proves an upper size check;
it does not establish a lower bound or a valid firmware-container format.

## ACK interpretation and retry control flow

| Stage | Dispatcher | Signal and callback | Wait/result |
|---|---|---|---|
| Erase, CMD `0x16` | Jump-table target `0x49AAC0`; first data byte is compared with zero | Signal `0x4BBD30`, local index 4; callback `0x4807B0` | 20,000 ms; true → `+1`, false → `−1`, timeout leaves `−10`; helper returns success only for `+1` |
| Write, CMD `0x18` | Target `0x49AA90`; `0x49D330` pops U8, then compares it with zero | Signal `0x4BBD80`, local index 6; callback `0x480800` | 2,000 ms per attempt; same boolean mapping; only `−10` retries; third timeout becomes `−20` |

The signal functions pass one byte to `QMetaObject::activate`, using local
signal indexes 4 and 6. The callback implementations initialize the return
value from Qt's invoke operation code `1`, conditionally replace it with
`−1` when the boolean is false, store the result, and quit their event loop.
Thus `0x01`, `0x02` or `0xFF` response values all become true on this client
path. The client does not preserve those nonzero values as distinct status
codes.

The block attempt counter is initialized to 3 at `0x48527E`. At
`0x4853C5`, only result `−10` enters the decrement/retry branch; other
results leave immediately. Timeout exhaustion writes `−20` at
`0x4853D5`. A false ACK therefore terminates the current block without a
second attempt. The inspected erase helper has no local retry loop.

The write builder runs before the wait callback is connected. This static
ordering does not establish whether an actual response can race the
connection: transport scheduling requires runtime evidence. The CMD18
pop helper returns zero for an empty byte array; the CMD16 branch directly
reads the first data byte without a local length guard. Neither observation
establishes how every malformed incoming frame behaves end to end.

At `0x4853DC–0x4853F9`, the local stream removes the chunk and increments
the consumed-byte count before comparing the result to `+1`. A failure
then exits. The mutation is an internal sequencing fact, not a supported
resume mechanism. The successful progress update divides consumed bytes
by the saved original size, so for positive `N` its final block can report
`(N + 6)/N > 1`. The final progress notification explicitly passes `1.0`.

The previous general statement that any negative block result selects the
“Flashing failed” text was too broad. The export selects that specific text
for `−2`, while this boolean callback produces `−1`; that value remains in
the generic `Unknown failure: %1` branch. No source for `−2` was established
in this bounded callback/wait path.

## Offline codec correction and verification

[`scripts/ftesc_firmware.py`](../scripts/ftesc_firmware.py) now provides
`build_firmware_upload_stream(image)`. Both whole-image iterators use its
image-plus-footer result. `build_write_info(block)` continues to encode a
single already-selected raw block; `build_erase_info(N)` still sends only
original `N`.

The existing whole-image API's rejection of an empty image is retained and
explicitly documented as local API policy. It must not be mistaken for a
native lower-bound check. No authentication material, transport or flash
operation is implemented by this change.

All 14 firmware tests pass, including the known CRC value, suffix position,
the four boundary vectors above, per-block XOR restart, outer frame decode,
and the native original-size limit. The collector independently completed
all 21 windows, 11 imports, 13 existing exports and 256 CRC-table entries.
These are static/offline checks; no device capture or flash was performed.

Reproduce the evidence on the analysis host, as `rea`:

```bash
python3 scripts/inspect_v17_firmware_stream.py \
  --wrapper /data/analysis/pe/v1.7_20261029/Flipsky_ESC_Tool_V1.7_20261029.exe \
  --application /data/analysis/extracted/evb-v1_7-20261204/vfs-main/files/Flipsky_ESC_Tool_V1.7_20261029.exe \
  --index /data/analysis/reports/windows-v1_7-embedded-original-decompile-20261204/decompile-index.json \
  --extraction-manifest /data/analysis/extracted/evb-v1_7-20261204/vfs-main/extraction-manifest.json
```

## Remaining boundaries

The app's firmware parser, bootloader implementation, model-specific image
acceptance, device-side duplicate-block semantics and runtime behavior on
timeouts remain separate work. The native upper bound and the UI's 150-Kbyte
message are still distinct observations. No compatibility claim with VESC,
another FTESC version or a physical ESC follows from this proof.

This result closes one concrete Windows semantic gap and fixes generated
offline bytes. It does not change the meaning of whole-project coverage:
exported function bodies, reconstructed contracts and tested hardware
behavior require separate denominators.


## Shipped Qt dependency follow-up

The [QtCore dependency audit](QTCORE_DEPENDENCY_IDENTITY_2026-12-05.md)
resolves the selected delivered QtCore versions to 5.14.2. The selected
QByteArray bodies and QLowEnergyService source/header used to interpret these
imports are unchanged between the pinned 5.14.2 and 5.15.2 sources. This
supports the API interpretation without claiming that every packaged Qt
component is an unmodified upstream build or identifying a runtime-loaded
library.
