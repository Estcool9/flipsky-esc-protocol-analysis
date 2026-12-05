# FTESC V1.7 vs VESC Tool — source-pinned protocol and architecture comparison

**Initial research:** 2026-11-22
**Source recheck and evidence reconciliation:** 2026-12-04
**Windows V1.7 CAN/BLE/firmware proof reconciliation:** 2026-12-05
**FTESC binary:** `Flipsky_ESC_Tool_V1.7_20261029.exe`, SHA-256 `dba48a24cf8a65c16e752037ffa93407c0ebf9fa39883d03180db35bce557b38`

## Executive conclusion

Both products use Qt/C++ technologies and expose familiar ESC functions (duty, current, speed, telemetry, setup, CAN and firmware update). That similarity is at the application/product level only.

The public VESC Tool source and the Flipsky V1.7 binary have different UART frame markers, CRC algorithms, request command namespaces, firmware-update protocols, and CAN identifier layouts. Flipsky explicitly categorizes FT ESC as **NON-VESC** and says FT ESC and FSESC/VESC programming tools are not interchangeable. A client must select a protocol profile for the exact controller family; it must never select a protocol from a name such as “Flipsky” or from a matching numeric command ID.

**The independent FTESC codec in this repository must not be used to control a VESC, and VESC Tool's codec must not be used to control an FTESC.**

## 1. Source material pinned for this comparison

The comparison uses source code rather than relying only on screenshots or product descriptions.

### VESC Tool application

- Repository: [vedderb/vesc_tool](https://github.com/vedderb/vesc_tool)
- Default branch at inspection: `master`
- Pinned commit: [`04614bf50909b78f23716af694bf19ab9745e7df`](https://github.com/vedderb/vesc_tool/commit/04614bf50909b78f23716af694bf19ab9745e7df), dated 2026-11-21
- Relevant files:
  - [`packet.cpp`](https://github.com/vedderb/vesc_tool/blob/04614bf50909b78f23716af694bf19ab9745e7df/packet.cpp) — UART frame encoder, parser and CRC
  - [`commands.cpp`](https://github.com/vedderb/vesc_tool/blob/04614bf50909b78f23716af694bf19ab9745e7df/commands.cpp) — command builders, response dispatch and CAN forwarding
  - [`datatypes.h`](https://github.com/vedderb/vesc_tool/blob/04614bf50909b78f23716af694bf19ab9745e7df/datatypes.h) — UART and CAN command IDs
  - [`bleuart.cpp`](https://github.com/vedderb/vesc_tool/blob/04614bf50909b78f23716af694bf19ab9745e7df/bleuart.cpp) — BLE UART service and characteristics
  - [`configparams.cpp`](https://github.com/vedderb/vesc_tool/blob/04614bf50909b78f23716af694bf19ab9745e7df/configparams.cpp) — XML serialization order, typed values and configuration signature
  - [`README.md`](https://github.com/vedderb/vesc_tool/blob/04614bf50909b78f23716af694bf19ab9745e7df/README.md) — project and licence statement

### VESC firmware

Some CAN identifier and command semantics belong to the firmware rather than the desktop application. The firmware reference was pinned separately:

- Repository: [vedderb/bldc](https://github.com/vedderb/bldc)
- Pinned commit: [`6fda11c299a475d5e6a6d1c5f5efd2539643d70b`](https://github.com/vedderb/bldc/commit/6fda11c299a475d5e6a6d1c5f5efd2539643d70b), dated 2026-11-21
- Relevant files:
  - [`datatypes.h`](https://github.com/vedderb/bldc/blob/6fda11c299a475d5e6a6d1c5f5efd2539643d70b/datatypes.h)
  - [`comm/comm_can.c`](https://github.com/vedderb/bldc/blob/6fda11c299a475d5e6a6d1c5f5efd2539643d70b/comm/comm_can.c)
  - [`comm/commands.c`](https://github.com/vedderb/bldc/blob/6fda11c299a475d5e6a6d1c5f5efd2539643d70b/comm/commands.c)
  - [`documentation/comm_can.md`](https://github.com/vedderb/bldc/blob/6fda11c299a475d5e6a6d1c5f5efd2539643d70b/documentation/comm_can.md)

The file hashes and commit identities are also recorded in [`analysis-data/vesc-reference-manifest.json`](../analysis-data/vesc-reference-manifest.json).

The VESC columns below retain these November source pins. The separately
pinned [5 December upstream delta](VESC_UPSTREAM_DELTA_2026-12-05.md)
records later changes, including MTU-dependent BLE slicing. Windows V1.7
updates in this document come from its exact original PE and preserved
imports; Android/macOS observations are not substituted for Windows proof.

## 2. Application architecture: similar toolkit, different product

| Area | FTESC V1.7 | VESC Tool |
|---|---|---|
| Implementation | Native PE32 x86 application | Public C++/Qt source |
| UI technology observed | Qt 5 / QML, QtQuick, QtCharts | Qt/C++ application with application/pages/widgets and resource collections |
| Transport abstractions | Flipsky `FtescLowLevelFace`, `uartcomm`, `bleuart` | `Packet`, `Commands`, `BleUart` |
| Configuration model | 19 recovered ValueSetup XML variants, ordered by `ValueSeque`, marker-prefixed blocks | XML-backed `ConfigParams`, explicit `SerOrder`, typed serialization and a computed 32-bit signature; motor/app configuration commands |
| Protocol family | FTESC-specific UART and CAN | VESC COMM and VESC CAN |
| Source availability | The analyzed Flipsky V1.7 program is a shipped binary; its source was not available in the supplied project | Official public source repository; GPL-3.0 |

The shared use of Qt and similar control features is not evidence of shared command implementations, data structures or wire compatibility.

## 3. UART framing: not wire-compatible

### FTESC V1.7

```text
Short:     AA | LEN8      | INFO | CRC16_BE | DD
Extended:  BB | LEN16_BE  | INFO | CRC16_BE | DD
```

- CRC covers INFO (command byte plus DATA).
- CRC-16/MODBUS: reflected polynomial `0xA001`, initial value `0xFFFF`, high byte then low byte.
- The V1.7 send path selects short form through 255 INFO bytes, then extended form.
- The native constructor sets a maximum payload field to `0x2710` (10,000 bytes).

### VESC Tool

The pinned `Packet::sendPacket()` implementation uses three forms:

```text
Short:      02 | LEN8       | PAYLOAD | CRC16_BE | 03
Medium:     03 | LEN16_BE   | PAYLOAD | CRC16_BE | 03
Long:       04 | LEN24_BE   | PAYLOAD | CRC16_BE | 03
```

- CRC covers the payload (including the VESC command byte).
- The VESC CRC lookup table is the non-reflected `0x1021` family and the accumulator starts at zero; the wire order is high byte then low byte.
- VESC's parser validates the `0x03` stop byte and CRC before returning the payload.
- At this pinned commit, `Packet::Packet()` initializes `mMaxPacketLen` to **10,000 INFO bytes**, and both send and receive paths enforce it. The 24-bit wire form exists in the implementation, but cannot pass that default bound. A generic capture codec that accepts larger frames does not reproduce this application limit.
- Sender boundaries and parser boundaries differ by one: the sender selects medium form from 256 bytes and long form from 65,536 bytes; `try_decode_packet()` accepts medium lengths from 255 and long lengths from 65,535 before applying the 10,000-byte bound. FTESC V1.7 similarly accepts a BB frame of length 255 while its sender uses AA at that length. Preserve these distinctions when testing encoders versus parsers.

**Interoperability consequence:** even though both systems use a length, payload, CRC and terminator, the start/stop markers, extended-length forms and CRC initialisation/polynomial differ. A VESC packet encoder cannot emit a valid FTESC frame by changing only the command ID.

## 4. UART command namespace: numeric collisions are real

Representative VESC command IDs from the pinned VESC `datatypes.h` and Flipsky V1.7 commands recovered from the executable:

| Operation | FTESC V1.7 | VESC |
|---|---:|---:|
| Realtime values request | `0x00` | `0x04` (`COMM_GET_VALUES`) |
| Firmware version | `0x11` | `0x00` (`COMM_FW_VERSION`) |
| Enter bootloader | `0x13` | `0x01` (`COMM_JUMP_TO_BOOTLOADER`) |
| Erase application | `0x16` | `0x02` (`COMM_ERASE_NEW_APP`) |
| Write firmware block | `0x18` | `0x03` (`COMM_WRITE_NEW_APP_DATA`) |
| Duty | `0x03` | `0x05` (`COMM_SET_DUTY`) |
| Current | `0x04` | `0x06` (`COMM_SET_CURRENT`) |
| Brake current | `0x06` | `0x07` (`COMM_SET_CURRENT_BRAKE`) |
| Speed / RPM | `0x27` | `0x08` (`COMM_SET_RPM`) |
| Position | `0x26` | `0x09` (`COMM_SET_POS`) |

Examples of dangerous collisions:
- FTESC `0x04` is a current-control command; VESC `0x04` requests telemetry.
- FTESC `0x00` requests realtime telemetry; VESC `0x00` requests firmware-version information.
- FTESC `0x06` is brake current; VESC `0x06` is motor current.

Additional collisions matter for configuration and firmware integration:

| Numeric command | FTESC meaning and evidence scope | VESC meaning at the pinned commit |
|---|---|---|
| `0x01` | Windows V1.7 `ftescObtainIdOverCan` request | Jump to bootloader |
| `0x10` | Published FTESC UART V1.6 and independently proven Windows V1.7 CAN forwarding | Write app configuration |
| `0x11` | Windows V1.7 firmware identity query | Read app configuration |
| `0x22` | Android V1.6 `writeMcuEncrypt` authorization request | Forward a VESC command over CAN |

FTESC sources: [V1_7_REQUEST_DISPATCH_MAP.md](V1_7_REQUEST_DISPATCH_MAP.md), [FTESC_UART_PROTOCOL_V1.6.md](FTESC_UART_PROTOCOL_V1.6.md), and [ANDROID_V1_6_NATIVE_VALUESETUP_FIRMWARE_CODEC.md](ANDROID_V1_6_NATIVE_VALUESETUP_FIRMWARE_CODEC.md). VESC source: pinned [`datatypes.h`](https://github.com/vedderb/vesc_tool/blob/04614bf50909b78f23716af694bf19ab9745e7df/datatypes.h). These are version-scoped observations, not a universal mapping for every release.

Never send an opcode based only on its numeric value or a UI label.

## 5. UART-to-CAN forwarding: similar idea, different opcode and context

Both tools can address a remote ESC through a UART forwarding command:

| Detail | FTESC | VESC |
|---|---|---|
| UART forwarding command | `0x10` | `COMM_FORWARD_CAN = 34 = 0x22` |
| Target ID | one-byte slave ESC ID | one-byte `mCanId` |
| Nested content | slave command followed by slave DATA | VESC command followed by DATA |
| Desktop implementation observed | Windows V1.7 original imports and Mac V1.4/V1.5/V1.6 native calls independently prove `[0x10, id, INFO]` | `Commands::emitData()` prepends `COMM_FORWARD_CAN` and `mCanId` when CAN forwarding is enabled |

The command families use different opcodes. [The three Mac artifacts](MACOS_V1_4_V1_5_V1_6_STATIC_COMPARISON.md) establish their native wrapper bytes. The [Windows V1.7 original-import proof](WINDOWS_V1_7_CAN_IMPORT_RESOLUTION_2026-12-05.md) separately resolves IAT `0xF591C0` to `QByteArray::prepend(char)`: prepend ID, then prepend `0x10`. It supersedes the [older helper trace's](V1_7_TOPFLOW_CAN_FORWARD_TRACE.md) claim that protected code obscured the final bytes; the mistaken targets were import-name RVAs. Gateway behavior and slave-response correlation remain open. The standalone `build_can_forward_info()` implements the versioned FTESC protocol envelope; it does not reproduce every V1.7 UI call path.

## 6. Direct CAN: identifier layout, command IDs and payloads differ

### VESC CAN

The pinned VESC firmware uses:

```text
Extended ID:
B28..B16 = unused
B15..B8  = CAN_PACKET command ID
B7..B0   = VESC controller ID
```

The firmware builds identifiers as:

```text
controller_id | (CAN_PACKET_ID << 8)
```

Its basic CAN command IDs are:
- `0` duty;
- `1` current;
- `2` brake current;
- `3` RPM;
- `4` position.

The documented basic commands carry a four-byte signed big-endian value with command-specific scaling; the CAN link supplies the data-link CRC, and the simple command payload does not append a second application CRC.

### FTESC direct CAN V1.4

The Flipsky document describes:
- a 29-bit extended ID;
- a fixed upper prefix (the decoder uses `0x10000000`);
- ESC ID in bits 8–15;
- CAN command in bits 0–7.

The offline codec encodes this as:

```text
0x10000000 | (esc_id << 8) | command
```

Representative FTESC commands include:
- `0x00` current with gear + CRC16;
- `0x01` brake current + CRC16;
- `0x02` duty with gear + CRC16;
- `0x0B`, `0x0C`, `0x0D` periodic telemetry + CRC16;
- `0x12` eRPM with gear + CRC16;
- `0x13` position with gear + CRC16;
- `0x14` D-axis current + CRC16.

The node/command byte positions are **reversed** relative to VESC, the upper identifier bits differ, the command IDs have different meanings, and FTESC adds application-level CRC16 to the documented data payloads.

### A PDF ambiguity left open

The FTESC V1.4 PDF's C enum assigns decimal values `26` and `27` to the two no-CRC brake commands (which are `0x1A` and `0x1B`), while their section headings label them `20H` and `21H` (which are `0x20` and `0x21`). The offline builder exposes both variants and requires an explicit command ID. It does not guess which one a shipping ESC accepts.

The same PDF's section 3.1.7 says CAN telemetry 0x0B is emitted every 10 ms, while the C enum comment says every 20 ms. Section 3.1.8 and 3.1.9 say 10 ms. The 0x0B timing conflict is unresolved.

## 7. Parameter and firmware-update data models

### Configuration: explicit order in both applications, different prefix semantics

| Property | FTESC evidence | VESC Tool pinned source |
|---|---|---|
| Parameter metadata | `ValueSetups` XML with typed `Values` definitions | `ConfigParams` metadata and typed `ConfigParam` values |
| Serialization order | `ValueSeque/seque` populates an ordered list; Android ARM64 `ValueSetups::configValueStreamXml` at `0x002539E8` | `SerOrder/ser` populates `mSerializeOrder` in `ConfigParams::setParamsXML` |
| Wire prefix | Caller-supplied 32-bit marker, checked by the matching decoder | 32-bit value returned by `getSignature()`, checked before deserialization |
| Signature/marker origin | No equivalence to VESC's signature algorithm established | CRC32C over an ordered UTF-8 string built from parameter names, outer types, wire types and enum labels |
| Value serialization | Ordered per-parameter encoders with `valueTET` and `evalScl` | Ordered `getParamSerial` calls with `vTx` and scaling metadata |
| Configuration commands | FTESC motor/signal setup command families and version-specific profiles | Motor configuration `13/14/15`; app configuration `16/17/18` (write/read/default) |

The FTESC marker and order behavior is directly evidenced in Android ARM64 `valueArralize` at `0x0025324C` and `valueDeArralize` at `0x002532F8`; the Windows V1.7 order is separately documented in [V1_7_PROFILE_SERIALIZATION_ORDER.md](V1_7_PROFILE_SERIALIZATION_ORDER.md). The VESC observations come from [`configparams.cpp`](https://github.com/vedderb/vesc_tool/blob/04614bf50909b78f23716af694bf19ab9745e7df/configparams.cpp) (`serialize`, `deSerialize`, `setParamsXML`, `getSignature`) and [`commands.cpp`](https://github.com/vedderb/vesc_tool/blob/04614bf50909b78f23716af694bf19ab9745e7df/commands.cpp) (`getMcconf`, `setMcconf`, `getAppConf`, `setAppConf`).

**Correction to the earlier comparison:** VESC `COMM_GET_VALUES_SETUP=47` returns setup-oriented **telemetry** (temperatures, currents, duty, RPM, speed, etc.). It is not the motor/app configuration-block read command. Both projects use explicit metadata-driven serialization order; this architectural similarity does not establish byte-for-byte compatibility, shared source, or a valid parameter conversion.

For a new application, retain the exact profile identifier, ordered field list, primitive wire type, scale and marker/signature provenance. Map user-visible physical quantities only after their units and version scopes agree. Never serialize from alphabetical field order or UI grouping.

### Firmware: compare exact stages and preserve version scope

| Area | FTESC recovered behavior | VESC Tool pinned source |
|---|---|---|
| Basic boot/erase/write opcodes | `0x13 / 0x16 / 0x18` in the analyzed Windows V1.7 and Android V1.6 paths | `0x01 / 0x02 / 0x03`; additional explicit all-CAN, hardware-targeted and LZO variants exist |
| Erase message | Windows V1.7: CMD `0x16` plus original-image size as BE32, before adding the upload footer | `eraseNewApp` appends a 32-bit firmware size |
| Write message | Windows V1.7: CMD `0x18` plus per-block XOR-transformed bytes, sequentially; no explicit offset field observed | `writeNewAppData` appends a 32-bit offset followed by the supplied data; LZO variant also appends a 16-bit decompressed length |
| Complete upload stream | Windows V1.7: original image, then original size BE32 and image CRC16/MODBUS BE16; the suffix is appended before chunking/XOR | No equivalence to this FTESC suffix is established by the compared VESC builders |
| Preflight | Android V1.6 uses a 16-byte TEA input and a distinct `0x22` request; complete device-side validation semantics remain unknown | No equivalence to the FTESC challenge/response is established by the compared functions |
| Image slices | Windows V1.7: at most 240 bytes from the image-plus-footer stream; Android V1.6 has its own independent proof | The command builder accepts its supplied data; this inspection does not establish one universal upload chunk size |
| Retry evidence | Windows V1.7 `0x00485130`: 2,000 ms per block attempt, three total attempts only on timeout; false ACK exits. Erase waits 20,000 ms once. Android V1.6 is separately documented | Not reconstructed here; do not transfer the FTESC constants into VESC or other FTESC builds |

The [Windows V1.7 instruction/import proof](WINDOWS_V1_7_FIRMWARE_STREAM_2026-12-05.md) resolves the previously unknown size/CRC-buffer consumer: `QByteArray::append` at `0x485226` appends the six-byte footer to the original image. The CRC covers the original image only. Erase/write response data is reduced to a boolean, then internal result `+1` or `-1`; this is client interpretation, not proof of device acceptance. See [FIRMWARE_UPDATE_FLOW.md](FIRMWARE_UPDATE_FLOW.md) and the separate [Android V1.6 state machine](ANDROID_V1_6_FIRMWARE_STATE_MACHINE_2026-12-05.md). The bytewise XOR layer is an observed transform, not evidence of image authentication. Exact hardware/image compatibility, preflight/device-side validation, failure recovery, remaining bootloader transitions and live behavior remain open. No key material or firmware image is included in this comparison.

## 8. BLE: distinct GATT services with a shared stream-transport pattern

The earlier UUID-unknown statement is superseded by the Windows V1.7 constructor and subsequent Android transport analysis. Directions below are described from the application toward the peripheral to avoid ambiguity in TX/RX naming.

| Property | FTESC Windows V1.7 | FTESC Android V1.6 | VESC Tool pinned source |
|---|---|---|---|
| Service UUID | `0000fff0-0000-1000-8000-00805f9b34fb` | Do not infer the constructor mapping from transport evidence alone | `6e400001-b5a3-f393-e0a9-e50e24dcca9e` |
| Configured application TX / write characteristic | FTESC member named TX: `0000fff2-0000-1000-8000-00805f9b34fb` | Final call resolves the configured characteristic; exact UUID mapping is not newly established here | VESC member named RX: `6e400002-b5a3-f393-e0a9-e50e24dcca9e` |
| Configured application RX / notification characteristic | FTESC member named RX: `0000fff1-0000-1000-8000-00805f9b34fb` | Exact UUID mapping is not newly established here | VESC member named TX: `6e400003-b5a3-f393-e0a9-e50e24dcca9e` |
| Application chunk size | 20 bytes in `FUN_004050C0` | 20 bytes in ARM64 `BleUart::writeData` at `0x000FE09C`, independently corroborated on ARMv7 | 20 bytes in `BleUart::writeData` |
| Characteristic write mode | Original IAT `0xF590E0` resolves call `0x00404FEC` to `writeCharacteristic`; argument `1` establishes WriteWithoutResponse | Direct Qt call at `0x000FE2C4` with C++ enum `1`: WriteWithoutResponse | Explicit WriteWithoutResponse |
| Notification CCCD value | RX FFF1 descriptor `0x2902`; literal `0100` → `fromHex` → `writeDescriptor` at `0x401D4C`, requesting bytes `01 00` | ARM64 `serviceStateChanged` at `0x000FF648` writes bytes `01 00`; ARMv7 literal-to-call link remains weaker | `serviceStateChanged` writes `01 00` on the notification characteristic |
| Application receive payload | Shared FTESC AA/BB stream parser | Shared FTESC stream-parser slot; constructor connection edge remains separately unresolved | `updateData` emits received characteristic bytes for the VESC stream path |

Windows constructor `FUN_004051C0` assigns the UUID literals at VAs `0x005206A0 / 0x005206C8 / 0x005206F0`. The [original-import BLE proof](WINDOWS_V1_7_BLE_IMPORT_RESOLUTION_2026-12-05.md) closes the final API/argument and notification-literal chains. The earlier supposed protected target `0xB5A1D0` is an unbound import-name RVA, not the address of a native helper. These are **static Windows client observations**; they do not prove a live peripheral accepted either operation. The [historical Windows report](BLE_GATT_V1_7_REVERSE_ENGINEERED.md) and [independent Android report](ANDROID_V1_6_NATIVE_BLE_REVERSE_ENGINEERED.md) retain their scopes. VESC details are directly visible in [`bleuart.cpp`](https://github.com/vedderb/vesc_tool/blob/04614bf50909b78f23716af694bf19ab9745e7df/bleuart.cpp), functions `BleUart`, `writeData`, `serviceStateChanged` and `updateData`.

At the November VESC source pin, the two applications share a 20-byte application segmentation pattern. The [December VESC delta](VESC_UPSTREAM_DELTA_2026-12-05.md) records its later MTU-dependent slicing. The FTESC slice size is **not a negotiated ATT MTU measurement** and does not imply matching GATT UUIDs, identical write-queue scheduling, or compatible command payloads. Runtime MTU, reconnect behavior and controller-specific acceptance have not been measured. A new application can share a generic byte-stream transport interface while supplying the GATT profile and UART codec explicitly for each supported build.

## 9. Compatibility verdict

| Question | Result |
|---|---|
| Can VESC Tool's UART packet codec be reused for FTESC? | **No** — markers and CRC algorithm differ. |
| Can VESC UART command IDs be reused? | **No** — multiple numeric IDs have different meanings. |
| Can VESC direct-CAN IDs be reused? | **No** — node/command bit positions and command IDs differ. |
| Is UART-to-CAN forwarding conceptually similar? | **Yes** — both prefix a target ID and nested command, but opcode and native routing differ. |
| Is BLE transport known to be identical? | **No at the configured GATT-profile level** — FTESC Windows V1.7 uses FFF0/FFF2/FFF1; VESC uses Nordic UART UUIDs. The shared 20-byte segmentation pattern is not wire compatibility. |
| Are configuration records interchangeable? | **No evidence** — FTESC uses ValueSetup/ValueSeque and marker blocks. |
| Are firmware images or update flows interchangeable? | **No evidence; treat as incompatible** — different commands and authorization/block formats. |

Flipsky's [official product-family statement](https://flipsky.net/blogs/vesc-tool/differences-between-ft-esc-and-fsesc) explicitly says FT ESC is NON-VESC and its programming tool is not interchangeable with VESC Tool. The low-level evidence independently supports that warning.

## 10. Licence and clean-room boundary

The VESC Tool repository declares GPL-3.0. This project records protocol and architecture observations and links to the exact source locations; it does not copy VESC source files or source-code snippets into the FTESC implementation. Any future port/adaptation of VESC code must be reviewed for GPL obligations and attribution. The current comparison is not legal advice.

## 11. Next VESC/FTESC comparison tasks

1. Obtain and hash a legitimate VESC Tool binary only if binary-to-source analysis is needed; the current comparison uses the VESC public source.
2. Compare VESC and FTESC receive-buffer handling under identical fragmented/concatenated synthetic packet sequences using independent test harnesses.
3. Verify the Android UUID-constructor mapping per APK and compare runtime BLE behavior when captures are available; Windows V1.7's GATT call, write mode and notification request are now independently resolved.
4. Extend the configuration comparison from the explicit order/prefix semantics below to versioned field units and signatures; do not translate VESC source into the FTESC implementation.
5. Keep V1.7's slave reply routing, exact SKU/firmware selection, bootloader recovery and live behavior in the residual-unknown list. Its outgoing CAN prefix is resolved, and [TopFlow XML identity is established](WINDOWS_V1_7_QT_RESOURCE_BINDINGS.md) through the Qt resource tree.

No ESC was connected and no VESC/FTESC control command was transmitted.


## 12. Flipsky's own VESC V1.0 PDFs added to the comparison

The user supplied four Flipsky documents from Nextcloud: English/Chinese VESC UART V1.0 and English/Chinese VESC CAN V1.0. Their document numbers are `VESC-CM-UART-20250331-01` and `VESC-CM-CAN-20250331-01`; both are dated 2025-04-15 and target VESC firmware V3.00 and above. The full digest is in [FLIPSKY_VESC_PROTOCOL_V1.0.md](FLIPSKY_VESC_PROTOCOL_V1.0.md).

Newly corroborated details:

- Flipsky's VESC UART V1.0 uses the same 02/03/04 length-dependent framing, INFO CRC coverage, 0x1021 non-reflected CRC initialized to zero, big-endian CRC trailer and ETX 03 as the pinned VESC Tool `packet.cpp`.
- Its VESC UART enum agrees with the pinned `vedderb/vesc_tool/datatypes.h` for `COMM_FW_VERSION=0`, `COMM_GET_VALUES=4`, control commands 5–10, reboot 29, alive 30, CAN forward 34 and chuck data 35.
- VESC UART CAN forwarding uses `0x22 | SlaveID | SlaveCMD | SlaveDATA`. VESC Tool's `Commands::emitData()` prepends `COMM_FORWARD_CAN` and `mCanId` in its normal CAN-enabled send path.
- The Flipsky VESC CAN V1.0 C example and pinned VESC firmware `comm_can.c` agree on the extended ID construction `controller_id | (CAN_PACKET_ID << 8)`: target/controller ID is in bits 0..7; command ID is in bits 8..15.
- The VESC CAN V1.0 basic scales (duty ×100000, current/brake ×1000, RPM raw int32, position ×1000000) agree with the pinned firmware's command builders.

These details validate a separate VESC adapter; they do not make FTESC compatible with VESC. FTESC V1.7's AA/BB + DD framing and MODBUS CRC remain distinct, and multiple UART command numbers collide with different meanings.

### Explicit differences in forwarding paths

| Product/path | Forward command | Wrapper |
|---|---:|---|
| VESC Tool / VESC UART | `0x22` | target VESC ID, then inner VESC command and DATA; confirmed in `Commands::emitData()` |
| Published FTESC V1.6 UART | `0x10` | slave ESC ID, then inner FTESC command and DATA |
| FTESC Tool V1.7 normal UartComm path | `0x10` | `FUN_00495910` uses imported `QByteArray::prepend(char)` twice when forwarding is active, proving `[0x10, id, INFO]` in the exact original/wrapper pair |
| FTESC macOS V1.4/V1.5/V1.6 | `0x10` | Native `QByteArray::prepend(char)` calls prove `[0x10, id, INFO]` for each of the three exact Mach-O artifacts |

Use separate VESC and FTESC forwarding adapters. Keep [Windows import/byte evidence](WINDOWS_V1_7_CAN_IMPORT_RESOLUTION_2026-12-05.md) and [Mac native byte evidence](MACOS_V1_4_V1_5_V1_6_STATIC_COMPARISON.md) scoped by artifact; neither proves every UI path or slave-response behavior.

### Flipsky's current product-family and Gateway statements

Flipsky's [Differences Between FT ESC and FSESC](https://flipsky.net/blogs/vesc-tool/differences-between-ft-esc-and-fsesc) article says FT ESC is NON-VESC and FSESC is VESC-based; it states that the programming tools are not interchangeable. Its 20 November 2026 [CAN Gateway explainer](https://flipsky.net/blogs/vesc-tool/what-is-a-can-gateway) describes distinct FTESC and FSESC gateways and their corresponding programming tools.

### Clean-room implementation

The new `scripts/vesc_uart.py` and `scripts/vesc_can.py` modules are independent offline implementations of Flipsky VESC V1.0 protocol details. They do not import FTESC code and do not include VESC Tool source. Their tests include the Flipsky VESC GET_VALUES reference frame `02 01 04 40 84 03`, 02/03/04 length boundaries and the documented direct-CAN identifier/scaling examples.


## 13. Machine-readable comparison for the replacement application

[`analysis-data/protocol-capabilities.json`](../analysis-data/protocol-capabilities.json) records the current framing, command namespaces, BLE profiles, CAN envelopes and configuration/firmware boundaries as scoped claims. Every claim names its build/document scope and evidence references. A null value with UNKNOWN confidence is an unresolved observation, not a feature flag set to false.

The 5 December reconciliation records 32 claims, 14 scopes and 30 sources. It preserves the older VESC pins and adds a distinct current Tool BLE claim, plus the independently established Windows V1.7 firmware stream. Android firmware ACK/timer semantics are enriched with the corrected native evidence. Derived state models and offline codecs are referenced separately from native/source evidence; neither hardware validation nor coverage of every Flipsky version is claimed.

Use the matrix to choose adapters and label capability support; it is not permission to transmit commands or evidence that every released Flipsky version behaves identically. Capture and replay code should retain the protocol family alongside the command byte. Checks at the 255/256 boundary must distinguish canonical transmitter output from the broader parser acceptance, and the 10,000-byte application defaults from the representable wire length.

This update re-read the pinned VESC source files and reconciled the existing hash/address-backed FTESC reports. It does not claim a new hardware capture or a complete decompilation.


## DA32 and VESC float32-auto — 5 December 2026

The [source-pinned numerical comparison](DA32_VESC_FLOAT32_AUTO_COMPARISON_2026-12-05.md)
compares the recovered Flipsky DA32 helper with the current VESC Tool and
firmware float32-auto implementations. Their mantissa/exponent decode
formula agrees, while the VESC encoders apply an absolute-value clamp below
`1.5e-38` that is absent from the established Flipsky helpers. This includes
some normal binary32 numbers: the minimum positive normal `2^-126` is
predicted to encode as `00800000` in Flipsky and zero in both VESC helpers.
The report also distinguishes Tool's double-before-conversion threshold
from the firmware's already-float input. These are source/formula findings
under explicit floating-point assumptions, not device observations or
whole-protocol compatibility. No VESC codec was changed by this comparison.
