
# V1.7 binary cross-reference against the public V1.6 UART specification

**V1.7 executable:** Flipsky_ESC_Tool_V1.7_20261029.exe  
**SHA-256:** dba48a24cf8a65c16e752037ffa93407c0ebf9fa39883d03180db35bce557b38

## Confirmed in V1.7 binary

### Outer UART frame

The private parser at VA 0x0049C830 and frame builder at VA 0x0049C5C0 independently demonstrate the public V1.6 envelope:
- 0xAA + one-byte INFO length for lengths through 255;
- 0xBB + 16-bit big-endian INFO length for larger frames;
- INFO bytes copied unchanged;
- CRC high byte then low byte;
- trailing 0xDD.

The parser calculates CRC over INFO and compares the two-byte big-endian trailer. Tables at 0x005310C0 and 0x005311C0 match split CRC-16/MODBUS lookup tables.

### Receive path

    QSerialPort::readyRead()
      -> UartComm::uartDataHandleAvailable()  VA 0x00481030
         -> uartPackDataHandle()              VA 0x0049CA30
            -> outer frame parser             VA 0x0049C830

The parser call occurs at 0x0049CC8D. The caller continues through the buffer, advances one byte after an invalid candidate, or uses a separate incomplete-input path. See RECEIVE_BUFFER_STATE.md.

### Numeric readers

The private V1.7 reader helpers assemble 16-bit values big-endian at VA 0x0049D3B0 and 32-bit values big-endian at VA 0x0049D450.

### Qt façade and method strings

Previously recovered method names include:
- ftescGetRealtimeDataOnce(FTESC_REALTIME_DATA);
- ftescAutoGetRealtimeDataAck();
- ftescGetIDResAck(QVector<int>,bool);
- ftescMotorSignalReadAck(QString,bool);
- ftescTopFlowSetupReadAck(QString,bool);
- ftescMotorSignalSecretKeyCheckAck(int).

These method names help target future call-graph analysis. They are not, by themselves, proof of numeric command IDs.

## Historical public-spec mapping checklist

The public V1.6 document defines command IDs and payloads in FTESC_UART_PROTOCOL_V1.6.md. At the original checkpoint, the V1.7 analysis had not mapped all numeric command IDs to individual outbound builders and response handlers. The following checklist is retained as a historical discovery record, not a current list of unresolved contracts. Current request/response mappings are maintained in [the request map](V1_7_REQUEST_DISPATCH_MAP.md) and [the response map](V1_7_RESPONSE_DISPATCH_MAP.md).

Original end-to-end tracing checklist:
- CMD 00 one-shot and auto-telemetry response decoding;
- CMD 02 UART-control request field order and PAS-mode alias;
- CMD 10 CAN forwarding and slave-response dispatch;
- CMD 11 firmware/hardware identity;
- CMD 19 keepalive and CMD 1A periodic telemetry scheduling;
- CMD 1E master/slave ID enumeration;
- CMD 20 telemetry response;
- CMD 25-27 position, D-axis current and speed request construction.

Do not treat the public V1.6 command list as proof that each command is exposed by the V1.7 GUI or implemented identically.

**5 December 2026 reconciliation:** [native V1.7 imports](WINDOWS_V1_7_CAN_IMPORT_RESOLUTION_2026-12-05.md) now prove the outgoing `10 | canId | INFO` envelope. The [BLE import proof](WINDOWS_V1_7_BLE_IMPORT_RESOLUTION_2026-12-05.md) establishes `WriteWithoutResponse` and the `01 00` notification request; the [shared transport trace](TRANSPORT_PIPELINE.md) independently maps BLE to the existing framed-byte send path and AA/BB receive parser. Slave-response correlation, negotiated MTU, effective scheduling and device outcomes remain open.

## V1.6 comparison binaries in Nextcloud

The user's Nextcloud directory contains:
- V1.6 2025-10-14 Windows executable — 97,949,184 bytes;
- V1.6 2026-08-06 Windows executable — 44,867,072 bytes;
- V1.6 2026-09-12 Windows executable — 45,582,336 bytes;
- V1.7 2026-10-29 Windows executable — 50,611,200 bytes.

All three V1.6 Windows executables are staged under `/data/analysis/pe/` on REA CT107, and V1.7 is staged under `/data/samples/`. A targeted Ghidra string-marker comparison across all four builds is complete; see [WINDOWS_V1_6_V1_7_STATIC_COMPARISON.md](WINDOWS_V1_6_V1_7_STATIC_COMPARISON.md). Full function-level PE diffing, each Windows V1.6 build's BLE call-path reconstruction and runtime behavior remain open. The V1.7 BLE call is independently resolved; its former protected-target interpretation was an import-name RVA error and is not evidence about the other builds. The V1.6 protocol PDF and associated ECU sample C source were read from Nextcloud and documented here.

## Next steps

1. Continue tracing still-unmapped outbound ftescObtain*/ftescGet* cases using the current request map, retaining established builders.
2. Resolve remaining response-dispatch questions and CAN slave-response correlation using the current response map.
3. Resolve the actual command 02 byte offsets in V1.7 against the public V1.4/V1.6 delta.
4. Validate BLE runtime behavior, including negotiated MTU, queue/error handling and reconnection; shared application framing is already established for V1.7.
5. Complete function-level comparison of the staged V1.6 Windows builds against V1.7, including remaining Qt static-metacall edges and each V1.6 BLE implementation. Do not transfer the V1.7 import proof to those builds.
6. Keep hardware interaction out of scope until payload meanings and safety conditions are understood.


## Newly mapped Qt API names

The V1.7 Qt string/meta-object region also exposes high-level API names for the control methods, automatic telemetry, CAN ID lookup/identification and firmware update. See [V1_7_QT_API_STRING_MAP.md](V1_7_QT_API_STRING_MAP.md) for the complete list and confidence labels.

The string inventory alone establishes names, not native caller paths, payload layouts or numeric command bytes. Follow the current request/response reports and the scoped native proofs above for the mappings already established.
