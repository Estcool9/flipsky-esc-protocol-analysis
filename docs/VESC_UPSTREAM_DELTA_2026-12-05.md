# VESC source delta and FTESC replacement implications — 5 December 2026

## Result and scope

The earlier [VESC comparison](VESC_COMPARISON.md) remains valid for its **21 November source pins**. The VESC Tool source inspected on 5 December changes BLE chunk sizing and configuration acknowledgement handling. These changes must not be attributed to FTESC or silently folded into the older VESC pin.

This review retrieved **11 files at each of two snapshots**, verified all **22 Git blob identities**, and compared **40 explicitly selected function definitions**: **25 unchanged source bodies, 8 changed and 7 added**. Three whole-file pairs are byte-identical. These counts describe the selected source review, not a percentage of VESC, FTESC, hardware compatibility or recovered Flipsky source.

The deterministic evidence is [vesc-upstream-delta-20261205.json](../analysis-data/vesc-upstream-delta-20261205.json). It records file sizes, Git blob SHA-1, SHA-256, immutable URLs, selected-function line intervals and body digests, and enum values. No VESC source file is vendored in this change.

| Source | Previous commit | Current inspected commit |
|---|---|---|
| VESC Tool | [`04614bf50909b78f23716af694bf19ab9745e7df`](https://github.com/vedderb/vesc_tool/commit/04614bf50909b78f23716af694bf19ab9745e7df) | [`0f5324fce4a67e146379db37f7c19729574e8981`](https://github.com/vedderb/vesc_tool/commit/0f5324fce4a67e146379db37f7c19729574e8981), 2026-12-05 13:14:40 UTC |
| VESC firmware | [`6fda11c299a475d5e6a6d1c5f5efd2539643d70b`](https://github.com/vedderb/bldc/commit/6fda11c299a475d5e6a6d1c5f5efd2539643d70b) | [`636576dbf16f93e3a5f6e12f5d2e3cf38dead899`](https://github.com/vedderb/bldc/commit/636576dbf16f93e3a5f6e12f5d2e3cf38dead899), 2026-12-05 09:18:24 UTC |

The current column identifies the master commit returned by GitHub at inspection, **not an asserted stable binary release**. Earlier snapshots remain available and their provenance is preserved.

## Compatibility matrix

| Area | FTESC evidence already in this repository | VESC change between the two pins | Replacement implication |
|---|---|---|---|
| UART framing and receive buffering | Windows V1.7 AA/BB, DD, CRC-16/MODBUS | `packet.cpp` and `packet.h` byte-identical: 02/03/04, ETX 03 and the zero-initialized 0x1021 CRC remain separate | Keep protocol-specific codecs and payload limits |
| UART command numbers | Version-scoped FTESC dispatcher maps; known collisions with VESC | All 157 `COMM_PACKET_ID` entries unchanged in both VESC Tool and firmware | Equal VESC IDs across these pins do not make FTESC command IDs compatible |
| Direct CAN command numbers | FTESC V1.4 prefix, target and command byte layout differ | 65 tool entries and 70 firmware entries unchanged within each project | Do not assume the desktop enum is the entire firmware enum |
| Basic control encoding | FTESC builders documented separately | Five UART builders and five CAN builders have unchanged source bodies | Preserve VESC duty/current/brake/eRPM/position units; no FTESC conversion is established |
| BLE segmentation | Windows V1.7, Android V1.6 and separately scoped Mac evidence use 20-byte application chunks | Current VESC computes a chunk from MTU, capped at 244; previous VESC used fixed 20 | Chunk policy belongs to a versioned transport profile |
| BLE UUIDs and write mode | FTESC FFF0/FFF2/FFF1 mapping and per-artifact call evidence | VESC Nordic UART UUIDs and WriteWithoutResponse remain present; selected service-state body unchanged | A shared byte-stream abstraction can coexist with different GATT profiles |
| Configuration wire model | FTESC `ValueSeque`, typed values and marker provenance | `serialize`, `deSerialize`, `setParamsXML`, `getSignature` bodies unchanged | Do not replace FTESC markers with a VESC configuration signature |
| Configuration edit state | FTESC full UI/native state machine remains a separate reconstruction task | New stored reference and write snapshot; ACK updates the acknowledged reference | Useful design pattern for tracking edits, not evidence FTESC has the same behavior |
| Configuration write scheduling | No cross-family retry equivalence established | Normal VESC writes become single emission; separate ACK-waiting methods added | Represent send, acknowledgement and readback as distinct states |
| Firmware builders | FTESC 0x13/0x16/0x18 and separate authorization/block transforms | Selected VESC erase/write/LZO builders unchanged | Source-body identity does not establish image or bootloader compatibility |

FTESC references: [framing](WIRE_FRAME_FORMAT.md), [request map](V1_7_REQUEST_DISPATCH_MAP.md), [Android native codec](ANDROID_V1_6_NATIVE_VALUESETUP_FIRMWARE_CODEC.md), [Mac comparison](MACOS_V1_4_V1_5_V1_6_STATIC_COMPARISON.md). VESC references and exact selectors are in the linked evidence JSON; the principal source links follow.

## BLE: fixed 20 bytes is now historical for VESC Tool

Current [`BleUart::writeData`](https://github.com/vedderb/vesc_tool/blob/0f5324fce4a67e146379db37f7c19729574e8981/bleuart.cpp#L254) chooses 20 when the reported MTU is at most 23, otherwise the smaller of MTU minus 3 and 244. The source comments explain the 244 cap using peripheral receive-buffer constraints. This is a source-level decision, not a measured negotiated MTU or throughput.

| MTU returned to the application | Current computed maximum chunk |
|---:|---:|
| unknown represented as -1 or 0 | 20 bytes |
| 23 | 20 bytes |
| 64 | 61 bytes |
| 247 | 244 bytes |
| 517 | 244 bytes |

The same file adds configurable connection timeouts and counted high-priority holds on Android. Priority requests do not prove the peripheral accepted an interval. `serviceStateChanged` is unchanged as a selected body; its callees and whole-program runtime behavior are not proven equivalent. The [previous BLE file](https://github.com/vedderb/vesc_tool/blob/04614bf50909b78f23716af694bf19ab9745e7df/bleuart.cpp) remains the authority for the old fixed-20 comparison.

For FTESC, keep the recovered per-build 20-byte behavior until new FTESC evidence supports a change. The VESC update is not evidence that an FTESC peripheral accepts 244-byte writes.

## Configuration writes and edited-state tracking

Current [`commands.cpp`](https://github.com/vedderb/vesc_tool/blob/0f5324fce4a67e146379db37f7c19729574e8981/commands.cpp#L1445) removes the duplicate emission from ordinary motor/app configuration writes. Added `setMcconfAck` and `setAppConfAck` attempt up to three emissions and wait up to 2,000 ms per attempt on the generic `ackReceived(QString)` signal. The selected code does **not** show transaction-ID correlation for that wait; it must not be described as proof that an arbitrary observed ACK belongs to one particular write.

`processPacket` records configuration reads and confirms pending snapshots on the corresponding configuration-write ACK. [`ConfigParams::recordWrite`, `confirmWrite` and `storeReference`](https://github.com/vedderb/vesc_tool/blob/0f5324fce4a67e146379db37f7c19729574e8981/configparams.cpp#L635) preserve what was sent separately from edits made while waiting. Comparison can use editor-resolution tolerance. Wire serialization order and signature computation have unchanged selected bodies.

For the future replacement, separate local edits, serialized bytes, acknowledgement, and verified readback. This is an architectural recommendation derived from the source review, not a newly recovered FTESC UI implementation.

## Other deltas that matter to an adapter

- `COMM_PRINT`, Lisp print and Lisp REPL paths use UTF-8 in the current VESC command source. This is not a statement that every VESC string operation changed. [`VByteArray::vbPopFrontString`](https://github.com/vedderb/vesc_tool/blob/0f5324fce4a67e146379db37f7c19729574e8981/vbytearray.cpp#L330) now consumes the NUL-terminated **byte length** separately from the decoded QString length. This avoids treating a multibyte string's character count as its wire-byte count.
- Both current [`datatypes.h` tool](https://github.com/vedderb/vesc_tool/blob/0f5324fce4a67e146379db37f7c19729574e8981/datatypes.h) and [`firmware`](https://github.com/vedderb/bldc/blob/636576dbf16f93e3a5f6e12f5d2e3cf38dead899/datatypes.h) add `FAULT_CODE_THROTTLE_RANGE=34`; the fault enum grows from 34 to 35 entries. This is a fault value, not a new UART command.
- Firmware CAN has five BMS status enum entries (64–68) absent from the tool's enum. This cross-project difference already existed at the previous pin; it is **not a new 5 December delta**. The evidence JSON keeps temporal and cross-project comparisons separate.
- Current [`comm/commands.c`](https://github.com/vedderb/bldc/blob/636576dbf16f93e3a5f6e12f5d2e3cf38dead899/comm/commands.c) centralizes battery-cut updates for both motors on dual-motor hardware, handles the second motor directly for temporary configuration, and preserves eRPM limits when speed conversion lacks a valid factor. [`comm/comm_can.c`](https://github.com/vedderb/bldc/blob/636576dbf16f93e3a5f6e12f5d2e3cf38dead899/comm/comm_can.c) uses that helper and gates internal second-motor status forwarding by VESC CAN mode. The full firmware behavior is outside this review.

## Offline position-encoding correction

The project previously rejected VESC CAN position values outside -180..180 degrees. That bound was not supported by the compared encoder. Upstream [`documentation/comm_can.md`](https://github.com/vedderb/bldc/blob/636576dbf16f93e3a5f6e12f5d2e3cf38dead899/documentation/comm_can.md#L52) documents 0..360 degrees, and [`comm_can_set_pos`](https://github.com/vedderb/bldc/blob/636576dbf16f93e3a5f6e12f5d2e3cf38dead899/comm/comm_can.c#L548) encodes signed 32-bit degrees times one million without that interval check.

`scripts/vesc_can.py::build_position` now preserves the raw representable value and performs no angle normalization. Numeric, finite-value and signed-32-bit overflow validation remain. Tests include 270 and 360 degrees, negative values, an unnormalized full second turn, and invalid/overflow cases. This expands an offline byte encoder's representable input; it does not assert those values are an operating recommendation or accepted by any physical controller.

The upstream CAN helper receives a C `float`; the Python codec uses Python floating-point arithmetic. The selected exact vectors agree, but this review does not promise identical quantization for every real number near a rounding boundary.

## Reproduce the review

Place the exact source files listed in `FILES` in two external directories, each containing `vesc_tool/` and `bldc/`. Obtain them using the immutable commit URLs recorded in the evidence; preserve byte content and line endings. Then run:

```bash
python scripts/audit_vesc_upstream_delta.py \
  --previous-root /path/to/previous-sources \
  --current-root /path/to/current-sources \
  --output analysis-data/vesc-upstream-delta-20261205.json
python -m unittest discover -s tests -p 'test_audit_vesc_upstream_delta.py' -v
python -m unittest discover -s tests -p 'test_vesc_can.py' -v
```

The audit fails on missing files, digest mismatch, ambiguous function selectors and unsupported enum syntax. It masks ordinary comments and quoted literals before counting braces; raw C++ strings are explicitly unsupported. It does not evaluate preprocessing, templates or transitive callees. The new source-audit tests and revised CAN tests pass: **19 tests total** in their isolated suite. The 22-source-file audit completed with the recorded identities.

No compiled VESC or Flipsky application was executed, no ESC was connected, and no transport command was transmitted. This update adds a source comparison checkpoint and a codec correction; it does not raise full-product completion or hardware-validation percentages.
