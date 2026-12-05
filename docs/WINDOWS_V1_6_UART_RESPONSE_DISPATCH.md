# Windows V1.6 UART response dispatcher — command-to-signal map

> **Correction, 5 December 2026:** the three V1.6 slots previously treated as protected UUID/MCU helpers resolve to `QByteArray::replace(int, int, QByteArray const&)`. CMD21 passes the complete remaining DATA to its signal; CMD22 builds `22 | entire_argument`. The constants 12 and 16 are destination replacement lengths, not source-size limits. The same per-build evidence independently proves the CAN prefix `10 | canId | INFO`. See [the corrected native contract](WINDOWS_V1_6_QBYTEARRAY_CONTRACTS_2026-12-05.md). The historical protected-target and unknown-transform interpretations below are superseded for these exact calls.

**Reference date:** 2026-11-22  
**Artifact:** `Flipsky_ESC_Tool_V1.6_20260912.exe`  
**SHA-256:** `051d57a776782ae8daaeaa45179f9b568f7e89b4a78ab8dd8e558ecd3e53b968`  
**Analysis:** REA 6.10.1 / Ghidra 12.2; Rizin 0.9.1 for Qt signal-stub checks  
**Scope:** static analysis only; no application or hardware execution.

## 1. Receive dispatcher entry

The Qt `UartComm` meta-object maps method index 19, `uartPackHandle(QByteArray&)`, to `FUN_004948d0` at `0x004948d0`.

The handler:

1. Receives a validated INFO QByteArray from the UART stream layer.
2. Reads the first INFO byte as command ID using the native byte reader.
3. Routes the command through a switch/jump-table dispatcher when the command value is at most `0x29`.
4. Invokes command-specific parsing and Qt signal wrappers.
5. Resets relevant request-throttle counters for responses which complete outstanding operations.

The response function has a non-contiguous body of approximately 5,093 bytes in the Ghidra FunctionManager view. Ghidra pseudocode identifies these command cases:

`00, 01, 09, 0A, 0D, 0E, 0F, 11, 14, 16, 18, 1A, 1B, 1C, 1E, 21, 22, 24, 29`.

A command not listed here is not proven to be unsupported by the device or by another application path; it simply does not have a recovered branch in this dispatcher view.

## 2. Command-to-Qt-signal mapping

The signal index is resolved against the V1.6 `UartComm` QMetaObject at `0x00519248`. The wrapper functions below were checked by their immediate method-index argument passed to the Qt activation helper.

| INFO CMD | Parser/branch action observed | Qt signal or follow-up | Confidence / remaining question |
|---:|---|---|---|
| `0x00` | Reads a telemetry block: status/byte fields, scaled numeric fields and angular values; builds a structured set of values | `FUN_004b59a0`, index 11 `ftescGetRealtimeDataOnce` | Wrapper link confirmed; exact field-name/unit mapping should be cross-checked against the existing CMD00 schema |
| `0x01` | Parses an ESC-ID byte vector and manages the list object | `FUN_004b5b40`, index 17 `ftescGetIDResAck(QVector<int>,bool)` | The native path reads all DATA bytes as unsigned integers; command semantics and the secondary boolean remain undocumented in the public V1.6 command table. Preserved as a raw vector only |
| `0x09` | Validates marker `0xD2C6EF10`; on match iterates the configured profile's ValueSeque and decodes each property through `FUN_0049a5c0`; increments the setup progress counter by 1 | `FUN_004b5830`, index 7 `ftescMotorSignalReadAck(QString, bool)` | One-block V1.6 motor-setup response; marker mismatch logs `Invalid SecretKey` and returns false. Offline decoder now added |
| `0x0A` | Validates marker `0x4879187D`; on match iterates the configured profile's ValueSeque and decodes each property through `FUN_0049a5c0`; increments the setup progress counter by 2 | `FUN_004b5830`, index 7 `ftescMotorSignalReadAck(QString, bool)` | One-block V1.6 motor-signal-setup response; marker mismatch logs `Invalid SecretKey` and returns false. Offline decoder now added |
| `0x0D` | Parses PPM signal response, resets throttle at `this+0x30` | `FUN_004b5a10`, index 14 `signalPPMRecAck` | Wrapper method index 14 confirmed |
| `0x0E` | Parses ADC signal response, resets throttle at `this+0x34`; recovers six values for the signal arguments | `FUN_004b5a60`, index 15 `signalADCRecAck` | Wrapper index 15 directly confirmed in the tail of the function; exact units still need review |
| `0x0F` | Parses motor-identification response and forwards result values | `FUN_004b5950`, index 16 `motorIdentifyResAck` | Wrapper index 16 confirmed; full response payload schema not yet recovered |
| `0x11` | Parses firmware major/minor/type/status fields; resets firmware-version throttle at `this+0x20` | `FUN_004b57e0`, index 5 `ftescFirmwareVerRecType`, then `FUN_004b57a0`, index 3 `ftescFirmwareVerRec` | Both wrappers confirmed; the three version/status fields need a typed schema write-up |
| `0x14` | Scans DATA up to the first NUL byte, converts that prefix to the terminal string, then routes it to output | `FUN_004b58d0`, index 12 `ftescTermialPrint` | C-style NUL termination is observed in the native handler; UTF-8 display decoding remains the offline display convention |
| `0x16` | Converts response status to a boolean-like value | `FUN_004b5700`, index 4 `ftescFirmwareEraseRespenseFlag` | Wrapper index 4 confirmed; no retry policy inferred |
| `0x18` | Converts response status to a boolean-like value | `FUN_004b5750`, index 6 `ftescFirmwareWriteBlockSuccessFalg` | Wrapper index 6 confirmed; ACK sequence/retry semantics remain open |
| `0x1A` | Auto-realtime status response | `FUN_004b55c0`, index 9 `ftescAutoGetRealtimeDataAck` | No-argument wrapper index 9 confirmed |
| `0x1B` | Parses motor-signal/setup read response, including multiple values | `FUN_004b5830`, index 7 `ftescMotorSignalReadAck` | Shared signal index 7 confirmed; the branch's marker and field semantics need fuller annotation |
| `0x1C` | Checks setup/secret-key acknowledgement path and produces an integer-like result; resets motor-signal related cooldown at `this+0x24` | `FUN_004b5910`, index 8 `ftescMotorSignalSecretKeyCheckAck` | Wrapper index 8 confirmed; do not infer cryptographic algorithm or key material from the ACK handler |
| `0x1E` | Parses the master/slave ID vector; resets CAN/ID cooldown at `this+0x38` | `FUN_004b5b40`, index 17 `ftescGetIDResAck(QVector<int>,bool)` | Official V1.6 spec defines D0 as master ID and D1 onward as slave IDs; offline decoder added. The secondary signal boolean is not interpreted |
| `0x21` | Resets UUID throttle at `this+0x28`, passes the prepared output QByteArray through the shared indirect helper, then emits the result | `FUN_004b5670`, index 1 `ftescGetUuidAck(QByteArray)` in the 2026-09-12 build | The import is `QByteArray::replace(0,12,DATA)` on an empty destination: all DATA bytes are preserved. The replacement length does not truncate the source; canonical device UUID semantics remain open. |
| `0x22` | Reads an encryption/write-success status byte; resets encryption throttle at `this+0x2c` | `FUN_004b56b0`, index 2 `writeEncryptSuccess` | Wrapper index 2 confirmed; no key or challenge bytes are exposed |
| `0x24` | Passes the complete DATA QByteArray to the sample/diagnostic output signal | `FUN_004b5630`, index 13 `ftescSamplesPrint` | Full byte-array length is preserved; unlike CMD14, no NUL scan is observed |
| `0x29` | Parses a set of IMU calibration numeric values | `FUN_004b5b90`, index 18 `imuCalibrationReceived` | Wrapper index 18 confirmed; full units/ranges/field names not yet documented |

## 3. Wrapper verification

Rizin inspection of the short signal wrappers confirms the method-index immediates loaded before the common Qt activation helper:

| Wrapper | Meta-object index | QMetaObject name |
|---|---:|---|
| `FUN_004b59a0` | 11 | `ftescGetRealtimeDataOnce` |
| `FUN_004b5b40` | 17 | `ftescGetIDResAck` |
| `FUN_004b5830` | 7 | `ftescMotorSignalReadAck` |
| `FUN_004b5a10` | 14 | `signalPPMRecAck` |
| `FUN_004b5a60` | 15 | `signalADCRecAck` |
| `FUN_004b5950` | 16 | `motorIdentifyResAck` |
| `FUN_004b57e0` | 5 | `ftescFirmwareVerRecType` |
| `FUN_004b57a0` | 3 | `ftescFirmwareVerRec` |
| `FUN_004b58d0` | 12 | `ftescTermialPrint` |
| `FUN_004b5700` | 4 | `ftescFirmwareEraseRespenseFlag` |
| `FUN_004b5750` | 6 | `ftescFirmwareWriteBlockSuccessFalg` |
| `FUN_004b55c0` | 9 | `ftescAutoGetRealtimeDataAck` |
| `FUN_004b5910` | 8 | `ftescMotorSignalSecretKeyCheckAck` |
| `FUN_004b5670` | 1 | `ftescGetUuidAck` |
| `FUN_004b56b0` | 2 | `writeEncryptSuccess` |
| `FUN_004b5630` | 13 | `ftescSamplesPrint` |
| `FUN_004b5b90` | 18 | `imuCalibrationReceived` |

All wrapper methods use the same `UartComm` static meta-object address `0x00519248`; the index is the key to the exact signal name in the fully reconstructed metadata table.

## 4. Cooldown bookkeeping observed in the response handler

The response handler clears these request throttle fields:

| Response CMD | Object offset reset |
|---:|---:|
| `0x11` firmware version | `this+0x20` |
| `0x21` UUID | `this+0x28` |
| `0x22` encryption/write key helper | `this+0x2c` |
| `0x0D` PPM | `this+0x30` |
| `0x0E` ADC | `this+0x34` |
| `0x01`, `0x1E` ID/CAN discovery | `this+0x38` |

The timer slot `FUN_004947f0` decrements positive fields at offsets `+0x20` through `+0x38` on each timer tick. Therefore the request-side cooldown value `200` for CMD01 is a tick count, not a confirmed number of milliseconds; the actual QTimer interval remains unverified.

## 5. Offline implementation status

The response dispatcher now provides a command-to-signal map, but this is not yet sufficient to implement every response codec safely.

Already represented elsewhere in the repository:
- CMD00 realtime telemetry decode work.
- CMD11 firmware version decoder.
- Firmware ACK signal surface and partial firmware-flow analysis.
- CMD0F motor-identification request builder, with the native signed-conversion rules corrected and tests passing.

Now implemented for V1.6 as profile-block decoders (marker + metadata-driven ValueSeque parsing):
- CMD `0x09` / marker `0xD2C6EF10` → `parse_v16_motor_setup_response()`.
- CMD `0x0A` / marker `0x4879187D` → `parse_v16_motor_signal_setup_response()`.

Still requiring full field-level reconstruction before implementation:
- CMD01 / CMD1E ESC ID list formats and target correlation.
- CMD1B status text and distinctions among the motor-signal read response paths.
- CMD0D PPM and CMD0E ADC six-field response schemas.
- CMD0F identify response payload.
- CMD14 / CMD24 text/sample output encoding and lengths.
- CMD16 / CMD18 exact success/failure status semantics and retry/timeout behavior.
- CMD1C secret-key/setup ACK meaning (no secrets).
- CMD21 UUID byte order/format.
- CMD29 IMU calibration units, ranges and conversion rules.

Do not implement a field schema from method names alone. Keep undecoded response branches as raw/unknown values until all byte readers, lengths, marker checks and signal argument positions are documented.

## 6. Safety and limitations

- Static PE analysis only; the Windows application was not executed.
- No physical ESC was connected and no UART/CAN/BLE command was sent.
- No firmware was flashed.
- Cryptographic key material, protected lookup tables and secret provisioning values are intentionally excluded.
- Ghidra decompiler output is derived pseudocode, not the original source code.


## 7. V1.6 single-profile response decoding

The V1.6 response handler separates two profile responses which the V1.7 path later presents through the combined CMD `0x1C` response:

- CMD `0x09` validates the 32-bit marker `0xD2C6EF10`, then walks the configured profile's ordered values and calls `FUN_0049a5c0` for each value. The setup progress counter advances by one.
- CMD `0x0A` validates marker `0x4879187D`, performs the same metadata-driven value walk, and advances the progress counter by two.
- Both success paths activate `ftescMotorSignalReadAck(QString,bool)` (UartComm signal index 7). If the expected marker/control value does not match, `FUN_0049ab10` emits the diagnostic `Invalid SecretKey` and returns false.

The per-value parser `FUN_0049a5c0` reads the same native value families supported by `decode_profile_block`: scaled 16-/32-bit integers and float32 for floating entries; unsigned/signed 8-, 16- and 32-bit integers for integer entries; and signed byte values for the remaining enum/boolean-like classes. The offline V1.6 functions reuse `decode_profile_block()` with the correct marker and caller-supplied profile order/metadata. Unconsumed tail bytes are preserved as `trailing_data` rather than silently discarded.


## 8. Offline codec coverage cross-check

The recovered V1.6 branches have the following existing or newly added offline decoders:

| V1.6 CMD | Offline decoder | Static layout cross-check |
|---:|---|---|
| `0x09` | `parse_v16_motor_setup_response` | One block, marker `D2C6EF10`, metadata-driven ValueSeque decode |
| `0x0A` | `parse_v16_motor_signal_setup_response` | One block, marker `4879187D`, metadata-driven ValueSeque decode |
| `0x0D` | `parse_signal_ppm_response` | One signed int32 scaled by 1e6 |
| `0x0E` | `parse_signal_adc_response` | Six signed int32 values with scales 1e6, 1e6, 1, 1, 1, 1e6 |
| `0x0F` | `parse_motor_identify_response` | Variable string/label plus trailing boolean status |
| `0x11` | `parse_firmware_version_response` | Major/minor/type, variable label and suffix byte |
| `0x14`, `0x24` | `parse_text_response` | Variable terminal/sample text paths |
| `0x16`, `0x18`, `0x22` | `parse_boolean_ack` | One-byte status values |
| `0x1A` | `parse_auto_realtime_ack` | No DATA |
| `0x1B` | `parse_setup_write_ack` | No-DATA motor-signal read status |
| `0x1C` | `parse_motor_signal_setup_response` | Two marker-prefixed blocks plus length/status check |
| `0x21` | `parse_uuid_response` | Raw UUID DATA preserved |
| `0x29` | `parse_imu_calibration_response` | Nine signed int32 values, each scaled by 1e6 |

CMD `0x1E` now has an offline decoder, `parse_esc_id_enumeration_response()`, which returns D0 as `master_id`, D1 onward as `slave_ids`, and preserves `raw_ids`. The native handler creates a QVector-like byte list and emits `ftescGetIDResAck(QVector<int>,bool)`; the secondary boolean is intentionally not inferred. CMD `0x01` follows a similar native byte-vector path but is not listed in the public V1.6 command table; `parse_unclassified_id_vector_response()` now preserves its DATA as a tuple of U8 values without semantic interpretation.


## 9. CMD1E offline codec coverage

Added `EscIdEnumerationResponse` and `parse_esc_id_enumeration_response()` to `scripts/ftesc_responses.py`. The function validates CMD `0x1E`, preserves the raw DATA bytes, exposes D0 as the master ID and D1 onward as the slave IDs, and leaves the additional Qt signal boolean unspecified. The native case01 parser is kept as a raw/unknown vector because it is not documented in the official V1.6 command list.


## 10. CMD01 raw vector preservation

The V1.6 Windows handler builds a QVector-like byte list for command `0x01`, but the official V1.6 command table does not assign a command name/layout to this opcode. The offline API therefore exposes only `parse_unclassified_id_vector_response()` → `tuple[int, ...]`. It validates the command byte, preserves all DATA values as unsigned bytes and does not infer master/slave roles or the Qt signal's secondary boolean.


## 11. V1.6 numeric readers and text-length parity

The native reader family and the PPM/ADC/IMU response scaling are documented in [WINDOWS_V1_6_NUMERIC_READERS.md](WINDOWS_V1_6_NUMERIC_READERS.md). In short, multibyte primitives are big-endian; signedness is selected by the typed caller/wrapper. CMD14 scans its byte array to the first NUL before creating the terminal string, while CMD24 forwards the complete QByteArray. The offline `parse_text_response()` now matches this length distinction.


## 12. CMD1C combined profile status and length equation

The CMD1C branch is now reconstructed beyond the two marker names:

1. If the first profile object is configured, validate `0xD2C6EF10` and traverse that profile's ValueSeque through `FUN_0049ab10`.
2. If the second profile object is configured, validate `0x4879187D` and traverse its ValueSeque through the same helper.
3. When both configured blocks have been accepted, retrieve each decoded QByteArray length through `FUN_00497800`. The helper simply returns the stored length field at object offset `+0x0C`.
4. The dispatcher requires `decoded_block_1_size + decoded_block_2_size == INFO_length - 9`. The 9 bytes are the one-byte command and two four-byte markers; the remaining INFO DATA must be exactly the two serialized ValueSeque blocks.
5. On valid markers and length, it emits secret-key status 0 and the motor-signal read success notification. On a marker failure or length mismatch it emits secret-key status -1.

The offline `parse_motor_signal_setup_response()` now models this native result: it returns status -1 for a marker mismatch or extra/unaccounted DATA, and keeps the first decoded block if the second marker fails. Metadata/type/truncation errors remain exceptions so they are not silently relabelled as authentication failures.

The three new CMD1C failure-state tests are part of GitHub Actions run #298 (177 passed, 0 failed).


## 13. CMD21 UUID path — cross-build protected helper

The CMD21 handler and the outbound CMD22 `writeMcuEncrypt` path call the same version-specific indirect slot in each of the three staged Windows V1.6 builds. The slot addresses differ by build; each has exactly two static xrefs in the corresponding executable. The handler resets `this+0x28`, prepares an output QByteArray-like object, invokes the shared helper and passes that object to a Qt signal wrapper. Method index 1 is named `ftescGetUuidAck(QByteArray)` in the 2026-09-12 build; the 2025-10-14 wrapper also uses index 1, but its signal string was not independently confirmed in this pass.

**Superseded on 5 December:** the previous caution against calling this a raw copy came from misreading an import-name RVA as a protected function address. The original import and argument trace now establish a complete DATA copy through `QByteArray::replace`; the Python decoder already has the corresponding byte behavior. No canonical UUID length or field meaning is inferred. Full slot addresses, xrefs and caller contexts: [WINDOWS_V1_6_UUID_HELPER_CROSS_BUILD.md](WINDOWS_V1_6_UUID_HELPER_CROSS_BUILD.md).
