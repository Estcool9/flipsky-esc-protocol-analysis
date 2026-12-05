# Protocol family matrix — explicit adapter selection

**Reference date:** 2026-12-05

The goal of the open-source replacement is to support Flipsky's two controller families without conflating them.

| Product family | Protocol adapter | Main public evidence | Configuration model | Programming tool |
|---|---|---|---|---|
| FT ESC / NON-VESC | FTESC V1.4 / V1.6 / V1.7 profiles | FTESC UART V1.6, FTESC CAN V1.4 PDFs and V1.7 executable | `ValueSetups` + `ValueSeque`, marker-prefixed blocks | Flipsky ESC Tool |
| FSESC / VESC-based | VESC V3.00+ protocol profile | Flipsky VESC UART/CAN V1.0 PDFs and `vedderb/bldc` | VESC `ConfigParams`, explicit `SerOrder` and computed 32-bit signature | VESC Tool |

## Adapter rules

1. A device profile must explicitly name both product family and protocol version.
2. Brand alone must never select a protocol.
3. UART framing, CRC, command namespaces, CAN identifier layouts and configuration schemas remain separate per adapter. Also retain the layer: FTESC UART command 0 and FTESC direct-CAN command 0 have different meanings.
4. Shared UI abstractions may expose concepts such as telemetry, motor settings, CAN node selection and firmware information, but their wire encoders/decoders are adapter-specific.
5. No auto-probe may send a potentially state-changing command. A passive identification response or user-selected profile is required.
6. Firmware update remains disabled until image format, authorization, bootloader sequence, rollback/recovery and hardware-specific compatibility have been verified.

## Evidence-driven profile selection

The [machine-readable comparison](../analysis-data/protocol-capabilities.json) contains **32 scoped claims, 30 sources and 14 scopes**, with seven representative UART command collisions. Each claim links to a pinned source or a hash/address-backed analysis report; derived models are listed separately from native evidence. The scopes distinguish the distributed and exact VFS Windows V1.7 images, three Windows V1.6 builds, Android V1.6 ARM64, all three Mac executables, vendor UART V1.6 and CAN V1.4 documents, two VESC Tool source pins and one VESC firmware source pin. The historical VESC BLE claim remains tied to its November pin; a separate December claim records `20` bytes at MTU <= 23, otherwise `min(MTU - 3, 244)`.

A profile should resolve at least:

- protocol family and transport layer;
- exact application/firmware version or an explicitly selected document profile;
- canonical transmit framing, parser acceptance thresholds and runtime length bounds;
- BLE endpoint direction and the build that establishes its UUID/write mode;
- configuration field order and marker/signature provenance;
- which operations remain unknown or contradictory.

A null value with UNKNOWN confidence is unresolved evidence. Do not silently convert it into a default setting. The [Windows V1.7 CAN import proof](WINDOWS_V1_7_CAN_IMPORT_RESOLUTION_2026-12-05.md) now establishes `10 | canId | INFO`, and the [Windows BLE proof](WINDOWS_V1_7_BLE_IMPORT_RESOLUTION_2026-12-05.md) establishes `WriteWithoutResponse` and the RX notification descriptor bytes `01 00`. Gateway response correlation, effective scheduling/reconnection and physical-device acceptance remain unresolved. The matrix is not a list of features already validated on hardware.

## Current implementation

- FTESC offline codecs and tests: substantial. TopFlow's name-to-XML binding and the native Windows V1.7 CAN prefix are established; exact SKU/firmware selection and gateway response correlation remain incomplete.
- VESC UART offline framing/CRC codec: added from Flipsky V1.0 document.
- VESC direct-CAN ID and basic offline command codec: added from Flipsky V1.0 document and cross-checked against VESC firmware.
- `scripts/esc_capture.py`: a common offline frame record retaining the explicitly selected family; it performs no transport I/O.
- Shared desktop UI, actual serial/BLE device transport, firmware upload UI and live-device integration: not implemented.

See [FLIPSKY_VESC_PROTOCOL_V1.0.md](FLIPSKY_VESC_PROTOCOL_V1.0.md), [VESC_COMPARISON.md](VESC_COMPARISON.md) and [STATUS.md](STATUS.md).
