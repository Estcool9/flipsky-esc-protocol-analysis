# Flipsky ESC Tool Protocol Research

Static reverse engineering and protocol research for **Flipsky ESC Tool V1.1–V1.7**, including Windows, Android and macOS distributions, with a source-pinned VESC Tool comparison. Most existing semantic findings concern Windows V1.7 and Android V1.6; findings are not automatically transferable to another build. This public repository contains the evidence log, extracted application metadata, protocol documentation, offline codecs, reproducible scripts and test suite.

<!-- BEGIN GENERATED PROJECT PROGRESS -->
## Project progress

[![Project progress: readiness, measured exports and hardware validation](docs/assets/project-progress.svg)](docs/PROJECT_PROGRESS.md)

The project goal is a maintainable client for Flipsky controllers, with separate FTESC and VESC/FSESC adapters and evidence-backed protocol contracts. The FTESC client is reserved for REVOLT ENGINE; this repository holds the protocol research.

**Readiness: 89.9% — 98.9 / 110 points. Excluding hardware validation: 94.2%.**

Reassessed on 2026-12-24 against each package's acceptance criteria, keeping the earlier weights. Points that need a controller stay open. Estimates are reviewed judgement, not a measured fraction.

### Measured coverage

| Measured indicator | Result | Scope |
|---|---:|---|
| Principal images with a measured export | **20 / 20** | 15 supplied distributions; [image inventory](analysis-data/application-progress-20261205T1848Z.json) |
| Verified application body files | **154,026 / 154,026 · 100%** | Provider-discovered nonexternal rows; 0 remaining failures |
| Applications plus Windows wrappers | **184,229 / 184,616 · 99.790376%** | 387 wrapper failures tracked separately; [snapshot](analysis-data/decompilation-corpus-manifest-20261205T1848Z.json) |
| Validated hardware sessions | **0** | Exact device/firmware/transport outcomes required |
| Whole-software semantic reconstruction | **Unknown** | No complete reviewed denominator or equivalence proof |

Measurement snapshot: **2026-12-05T18:48:39.921722+00:00**. File hashes establish identity; the separate diagnostic audit flags **41,327 application files** for review. Neither measure establishes complete function discovery or semantic correctness.

### Detailed work packages

| Work package | Weight (points) | Estimate | Earned points | Evidence and remaining work |
|---|---:|---:|---:|---|
| [V1.7 inventory and initial static mapping](docs/PROJECT_PROGRESS.md#inventory) | 10 | 100% | 10.0 | Original V1.7 identity and principal architecture mapped; all 15 supplied distributions acquired and hashed. **Remaining scope:** Complete function/dependency coverage and other builds' semantics remain outside this historical mapping scope. |
| [FTESC UART framing, parser and stream handling](docs/PROJECT_PROGRESS.md#framing) | 10 | 100% | 10.0 | AA/BB framing, CRC-16/MODBUS, explicit lengths and incremental recovery implemented and tested offline. **Remaining scope:** Live timing and controller compatibility are tracked separately from this completed offline scope. |
| [V1.7 request/response command coverage](docs/PROJECT_PROGRESS.md#commands) | 20 | 98% | 19.6 | V1.7 ledger of command identifiers with layouts, handlers, timeouts, errors and explicit unknowns. **Remaining scope:** One `0x0F` byte and the device-side effect of the `0x1D` flag; reference captures. |
| [Setup metadata, ValueSeque ordering and typed serializer](docs/PROJECT_PROGRESS.md#setup) | 10 | 98% | 9.8 | Table selection by version and marker read in the binary; wire scale (valDouScl) corrected for ten integer settings. **Remaining scope:** Byte-for-byte comparison of a real setup block with the official tool. |
| [Direct CAN and V1.7 gateway/slave routing](docs/PROJECT_PROGRESS.md#can) | 10 | 80% | 8.0 | Outgoing prefix, discovery, target selection, timeouts and the absence of host-side reply correlation. **Remaining scope:** Reply form, late replies and errors with two physical controllers. |
| [Firmware authorization, transfer and bootloader flow](docs/PROJECT_PROGRESS.md#firmware) | 10 | 80% | 8.0 | Host preflight, transfer, abort and retry documented; the official tool ignores a failed encryption check. **Remaining scope:** Device-side verification, bootloader transitions and recovery on a sacrificial board. |
| [Separate VESC/FSESC adapter foundations and comparison](docs/PROJECT_PROGRESS.md#vesc) | 10 | 100% | 10.0 | Read-only firmware-version and telemetry decoders, supported generations and refusal policy. **Remaining scope:** Hardware behaviour is counted in the hardware package. |
| [Client and live serial/BLE integration](docs/PROJECT_PROGRESS.md#desktop) | 15 | 90% | 13.5 | Private web client (serial and Bluetooth, telemetry, log and replay, setup, reconnection), tested against a simulator, merged and deployed. **Remaining scope:** Sessions with real hardware; no VESC screen. |
| [Reproducible extraction, offline tests and CI](docs/PROJECT_PROGRESS.md#reproducibility) | 10 | 100% | 10.0 | Hash manifests, payload restoration, deterministic regeneration and CI; latest recorded integrated suite: 292 tests. **Remaining scope:** Maintain this pipeline and add meaningful fixtures as new contracts and integrations are implemented. |
| [Hardware validation](docs/PROJECT_PROGRESS.md#hardware) | 5 | 0% | 0.0 | No validated controller session. **Remaining scope:** Create a model/firmware/transport/scenario matrix and record reference captures and observed outcomes. |
| **Weighted total** | **110** | **89.9%** | **98.9** | **Relative weights total 110 points.** |

**Calculation:** sum(weight × estimate / 100) = **98.9 points**; 98.9 / 110 × 100 = **89.909091%**, displayed as **89.9%**. Weights are relative points, so they do not need to total 100.

**Still needs a real controller:** live serial and Bluetooth sessions, setup bytes compared with the official tool, motor timeout behaviour, CAN with two controllers, and bootloader acceptance on a sacrificial board ([checklist](docs/PROTOCOL_LEDGER_2026-12-24.md)).

[Evidence, acceptance criteria and update rules](docs/PROJECT_PROGRESS.md) · [Native export dashboard](docs/DECOMPILATION_PROGRESS.md) · [Remaining reconstruction work](docs/RECONSTRUCTION_REMAINING_WORK_2026-12-05.md)
<!-- END GENERATED PROJECT PROGRESS -->

## Latest research — 5 December 2026

- **Four remaining Windows exports recovered:** the accepted T1848Z snapshot has **154,026 / 154,026 verified application body files**, with the same provider-discovered denominator. The nine Windows wrappers retain **387 failures** separately. See [campaign closure](docs/REMAINING_WINDOWS_EXPORT_CLOSURE_2026-12-05.md) and [independent review](reports/REMAINING_WINDOWS_RETRY_INDEPENDENT_REVIEW_2026-12-05.md).
- **V1.7 setup-response association refined:** selected ACKs use shared UartComm state and carry QString/bool without an explicit CAN target or request token. The examined wait connects its signal directly to event-loop quit; six Qt connections and the unchanged 200 ms timer argument are resolved. Physical response identity and gateway behavior remain open. See [native receive proof](docs/WINDOWS_V1_7_CAN_RECEIVE_ASSOCIATION_2026-12-05.md).
- **Realtime UI mapped across five Windows builds:** 90 named fields, 106 setup-property calls and 31 translation-property calls per build form identical recovered tuples. Parent/layout relationships, handlers and live bindings remain open; 38 argument cases and 24 indirect targets are explicit unknowns. See [the partial UI contract](docs/REALTIME_UI_STATIC_CONTRACT_2026-12-05.md) and [independent review](reports/REALTIME_UI_CONTRACT_INDEPENDENT_REVIEW_2026-12-05.md).
- **Quality and readiness remain distinct:** four new files add no diagnostic motifs under the existing rules. The application audit still flags 41,327 files; semantic completeness remains unknown. The capability matrix now contains **33 scoped claims and 32 sources**. The historical readiness estimate stays **72.6%**.

## Research checkpoints

<details>
<summary>Earlier measurements and findings — 4–5 December 2026</summary>

### Checkpoint — 5 December 2026, T1442Z

- **New native contracts:** independent Windows V1.7 proofs resolve the [CAN prefix](docs/WINDOWS_V1_7_CAN_IMPORT_RESOLUTION_2026-12-05.md), [BLE write mode and notification request](docs/WINDOWS_V1_7_BLE_IMPORT_RESOLUTION_2026-12-05.md), and [firmware size/CRC footer and ACK/retry path](docs/WINDOWS_V1_7_FIRMWARE_STREAM_2026-12-05.md). The [Android V1.6 firmware state machine](docs/ANDROID_V1_6_FIRMWARE_STATE_MACHINE_2026-12-05.md) separately corrects the Android ACK interpretation. The [application-image dashboard](docs/DECOMPILATION_PROGRESS.md) separates the 20 application images from Windows wrapper observations.

- **Principal-image inventory/export coverage: 20 / 20 (100.0%)**. At **14:42:21 UTC on 5 December**, all **20 / 20 principal application images have a measured export (100.0% of this image cohort)**, with **154,022 / 154,026 verified body files (99.997403%)** and four retained deadline failures. Across all **29 application-plus-wrapper observations**, the final snapshot contains **184,225 / 184,616 verified body files (99.788209%)**, 391 failures and 23,136 external rows. The two bounded retry campaigns add 17 verified bodies without changing the denominators. All six final selected attempts succeeded; the four remaining Windows application deadlines were outside that final selection. The nine wrappers retain 387 failures separately. All counted written files have hash-verified measurements, and the bounded native campaigns are closed. Complete function discovery, semantics and source equivalence remain unknown. See the [application dashboard](docs/DECOMPILATION_PROGRESS.md) and [exact snapshot](analysis-data/decompilation-corpus-manifest-20261205T1442Z.json).
- **Preserved baseline, reverified on 5 December.** The preserved 4 December native-image snapshot records **67,108 hash-verified generated bodies / 67,500 nonexternal inventory rows = 99.419259% export coverage**, with 392 failures kept explicit. All 67,108 bodies were re-hashed on 5 December and match. This covers the 15 listed image/provider/profile observations, **not all distributions, all functions or semantic understanding**. See [coverage metrics](docs/RE_COVERAGE_METRICS.md), [snapshot](analysis-data/decompilation-progress-20261204T1751Z.json) and [integrity recheck](analysis-data/corpus-integrity-reverification-20261205.json).
- **Scope beyond the principal images is now explicit:** the [distribution audit](docs/DISTRIBUTION_SCOPE_BEYOND_MAIN_IMAGES_2026-12-05.md) records 550 other Android ELF occurrences, 496 other Windows VFS files and 219 other macOS regular files. These counts have different meanings and are not added into a software-completion percentage.
- **QtCore dependency identity:** all 20 QtCore occurrences across the 15 distributions resolve `qVersion()` to **5.14.2**, representing six distinct binaries. The [dependency report](docs/QTCORE_DEPENDENCY_IDENTITY_2026-12-05.md) separates that reported version from upstream authenticity and proves that the selected QByteArray/BLE APIs agree with the 5.15.2 references used earlier.
- **Additional native corrections:** the three Windows V1.6 builds independently establish [complete UUID/MCU byte-array copies and the CAN prefix](docs/WINDOWS_V1_6_QBYTEARRAY_CONTRACTS_2026-12-05.md). The [DA32 contract](docs/DA32_NATIVE_CONTRACT_2026-12-05.md) corrects the former generic IEEE assumption: −0 encodes as +0, and the strict offline codec supports zero and finite normal binary32 values. All 717 DA32 initializers retain their prior bytes. These findings have independent native reviews.
- **Retry closure and next work:** the [campaign results](docs/APPLICATION_DEADLINE_RETRY_RESULTS_2026-12-05.md) preserve the four remaining application deadlines, all wrapper failures and every rejected/unstarted attempt. The [reconstruction backlog](docs/RECONSTRUCTION_REMAINING_WORK_2026-12-05.md) defines evidence and acceptance criteria beyond file export.
- **Pseudocode quality is measured separately:** the [quality audit](docs/NATIVE_EXPORT_QUALITY_2026-12-05.md) records ELF entry-section anomalies and overlapping warning motifs. The [final diagnostic audit](reports/PSEUDOCODE_WARNING_FINAL_AUDIT_2026-12-05.md) records 41,327 of 154,022 principal-image body files matching at least one rule. It reads and hashes the 17 new bodies and reuses the 184,208 earlier diagnostics under the preserved SHA chain. These are review signals, with possible false positives, not a count of incorrect functions or a semantic percentage.
- **The historical 72.6% replacement-readiness estimate is a separate metric.** No whole-software decompilation or functional-equivalence percentage is established. Hardware validation remains 0%.
- **Source corpus reverified:** all 15 distribution files match their expected SHA-256 and size (679,786,643 bytes). The two interrupted Windows exports and the twelve missing principal images have completed their bounded campaigns; both bounded application retry campaigns are closed, with preserved prior exports and explicit residual failures. Each completed measurement is recorded separately in the [session journal](docs/SESSION_2026-12-05.md).
- **VESC comparison refreshed at exact upstream commits:** UART framing and the selected command namespaces remain unchanged in the reviewed sources. Current VESC BLE transmission uses 20 bytes when MTU is at most 23, otherwise `min(MTU - 3, 244)`; this differs from the older pinned VESC implementation and the fixed 20-byte Flipsky paths. Configuration ACK handling and selected fault/text behavior also changed. See [source delta](docs/VESC_UPSTREAM_DELTA_2026-12-05.md). The [versioned matrix](analysis-data/protocol-capabilities.json) now records 32 claims across 14 explicit scopes and 30 sources, retaining both historical and current VESC pins.
- **Offline VESC CAN position codec corrected:** remove the unsupported ±180-degree restriction, preserve signed-32-bit microdegree representation, and reject nonfinite/scaled-overflow inputs. The integrated offline suite now passes **286 tests**, with Python compilation also passing. These tests do not establish device compatibility.

### Checkpoint — 4 December 2026

- The offline suite passes **220 tests** locally, including corpus triage, profile metadata, Qt resource binding and Mac evidence-provenance regressions. The earlier integration review fixes VESC wire-length accounting and a fragmentation bug that could emit a frame embedded inside another valid frame. See [integration review](reports/INTEGRATION_REVIEW_2026-12-04.md), [resource review](reports/RESOURCE_INTEGRATION_REVIEW_2026-12-04.md) and [capture API contract](docs/OFFLINE_CAPTURE_INTEGRATION.md).
- The [protocol capabilities matrix](analysis-data/protocol-capabilities.json) records 25 scoped claims, with source and artifact scopes recorded explicitly and seven opcode collisions. [VESC comparison](docs/VESC_COMPARISON.md) distinguishes XML serialization order, signatures, BLE directions and application limits from format capacity.
- All **15 distributions: nine Windows EXEs, three Android APKs and three macOS DMGs** have been acquired and independently hashed after transfer. A root-level V1.7 copy is byte-identical by SHA-256: 16 source occurrences, 15 distinct distributions. See the [source manifest](analysis-data/corpus-manifest-20261204.json), [current inventory](docs/NEXTCLOUD_SOFTWARE_INVENTORY.md) and [triage provenance](analysis-data/corpus-inventory-provenance-20261204.json). Native export results remain separate from semantic understanding.
- **TopFlow is identified:** the V1.7 Qt resource tree binds `:/ftesc/1.7/TopFlowSetupValueTable.xml` to the existing 62-parameter XML. The [binding report](docs/WINDOWS_V1_7_QT_RESOURCE_BINDINGS.md) and [named profile map](analysis-data/windows-v1_7-named-profile-bindings.json) provide 24 named occurrences for all 19 existing profile bodies.
- [Nine-build Windows profile comparison](docs/WINDOWS_PROFILE_CORPUS_2026-12-04.md): 94 occurrences, 24 distinct XML bodies and 17 ordered ID/type schemas. All three V1.6 builds share the same 14 XML bodies; V1.7 retains them and adds five. Full repeated enum labels and unknown metadata fields are preserved in the comparison.
- [macOS V1.4/V1.5/V1.6 native comparison](docs/MACOS_V1_4_V1_5_V1_6_STATIC_COMPARISON.md) proves the CAN envelope and BLE UUID roles, WriteWithoutResponse, notification CCCD and 20-byte chunks separately for each Mach-O. V1.6 changes the BLE send path and ADC signal reader; equal resource hashes do not establish equal application behavior.

</details>

## Artifact under analysis

- File: `Flipsky_ESC_Tool_V1.7_20261029.exe`
- Size: 50,611,200 bytes
- SHA-256: `dba48a24cf8a65c16e752037ffa93407c0ebf9fa39883d03180db35bce557b38`
- Format: PE32, x86, native Windows GUI application
- CLR/.NET header: absent
- Analysis tools: Ghidra 12.2, Rizin 0.9.1 and the REA reverse-engineering toolkit

The binary contains unusual `.enigma1` and `.enigma2` sections and other protection-like characteristics. The exact VFS application has since been extracted, with SHA-256 `e0cb1d84b8e2ee836c0a52270e07ee8c6038f4710a5b950b6dfea1bb2394911c`; its preserved application sections support the Windows proofs above. The former CAN/BLE claim that selected indirect targets were protected functions is superseded: those values were unbound PE import-name RVAs. This correction does not classify every other unexplained address or establish the loader's runtime behavior.

The 50.6 MB executable remains on the REA analysis host; it is not included in this repository. It has not been replaced by a truncated copy or an LFS pointer. Its exact identity and hash are recorded in [ARTIFACT_INVENTORY](docs/ARTIFACT_INVENTORY.md).

## Confirmed application architecture

The application is built around Qt 5, C++ and QML. Identified modules include QtQuick, QtQuick.Controls, QtQuick.Layouts, QtCharts, Qt5SerialPort and Qt5Bluetooth, plus internal Flipsky modules:

- `Flipsky.ftesc.FtescLowLevelFace`
- `Flipsky.ftesc.ToolLib`
- `Flipsky.ftesc.uartcomm`
- `Flipsky.ftesc.valuesetups`
- `Flipsky.ftesc.bleuart`

The high-level `FtescLowLevelFace` façade coordinates UART and BLE. The separate `uartPackData` Qt meta-object exposes `sendDataToESC`, `uartPackDataFromESC`, `uartPackDataHandle` and `uartPackDataTimerSl`.

See [QT_CONNECTION_REGISTRATION](docs/QT_CONNECTION_REGISTRATION.md), [QT_METAOBJECT](docs/QT_METAOBJECT.md), [QT_METACALL_DISPATCH_MAP](docs/QT_METACALL_DISPATCH_MAP.md), [TRANSPORT_PIPELINE](docs/TRANSPORT_PIPELINE.md) and the new [V1.7 BLE GATT reconstruction](docs/BLE_GATT_V1_7_REVERSE_ENGINEERED.md).

## V1.7 UART framing

The V1.7 sender and receiver support two frame forms.

**Short frame**

`AA | LEN8 | INFO | CRC16_BE | DD`

**Extended frame**

`BB | LEN16_BE | INFO | CRC16_BE | DD`

INFO is the command byte followed by command-specific DATA. The sender selects the short form for INFO lengths 1–255 and the extended form above 255. The receiver rejects zero-length short payloads and extended lengths at or below 254. The constructor initializes the maximum-payload field to `0x2710` (10,000 bytes).

The checksum is **CRC-16/MODBUS**: reflected polynomial `0xA001`, initial value `0xFFFF`, final XOR `0x0000`. It covers INFO only and is transmitted high byte first. The embedded split lookup tables match CRC-16/MODBUS; the standard check vector `123456789` yields `0x4B37`.

The receive parser distinguishes valid consumed frames, invalid candidates and incomplete candidates. It advances one byte after invalid input and loops after each complete frame, so multiple frames in one input buffer are supported. See [WIRE_FRAME_FORMAT](docs/WIRE_FRAME_FORMAT.md), [RECEIVE_BUFFER_STATE](docs/RECEIVE_BUFFER_STATE.md) and [TRANSPORT_PIPELINE](docs/TRANSPORT_PIPELINE.md).

## Parameter resources

**Nineteen unique Zlib XML resources** were recovered from 20 candidate offsets (one duplicate). The derived parameter catalog now contains:

- 1,152 metadata rows across profile variants;
- 286 distinct XML parameter IDs;
- 19 profile/resource variants;
- 1,135 parameters listed in `ValueSeque` transmission order;
- 17 metadata entries omitted from `ValueSeque` (preserved as omitted, not serialized).

Field-name heuristic families: 7 control, 6 motor, 5 motor-signal/FOC and 1 encoder-labelled profile. The last is now bound by its Qt resource name to the 62-parameter TopFlow table. Only 1 of 19 profiles has its `Values` XML order identical to `ValueSeque`; the serializer therefore uses the explicit sequence, never document order.

Families include CAN, UART, PPM, ADC, PAS, battery and motor current, eRPM, phase resistance and inductance, flux, FOC gains, encoders, PWM, thermal sensing and battery cutoffs.

The XML files are application metadata, not firmware images. Values and limits in them are **not** recommendations for safe ESC or motor configuration.

The large catalog/resource artifacts are stored as gzip-compressed Base64 payloads to keep transfers reproducible. Restore them with:

```bash
python scripts/restore_payloads.py --root .
```

Rebuild the catalog and ordered profiles with `scripts/build_parameter_catalog.py` and `scripts/ftesc_profiles.py`.

## Offline protocol implementation

The repository contains standard-library-only Python codecs for both protocol families. They build and parse byte structures only; they do not open serial/CAN/BLE interfaces or transmit commands.

- `scripts/ftesc_frame.py`: CRC-16/MODBUS, short/extended frame encoder, frame decoder and concatenated-frame decoder.
- `scripts/ftesc_stream.py`: incremental UART decoder, retaining incomplete frames and recovering after invalid candidates.
- `scripts/ftesc_protocol.py`: INFO envelopes, realtime telemetry, V1.4/V1.6 legacy response parsing and ESC-ID lists.
- `scripts/ftesc_requests.py`: V1.7 request builders plus version-specific V1.4/V1.6 UART builders, including CMD 0x10 CAN forwarding, CMD 0x02 control layouts and CMD 0x20.
- `scripts/ftesc_responses.py`: shared V1.6/V1.7 PPM/ADC, firmware identity, UUID, text, setup ACK, motor-signal and generic TopFlow response decoders; also V1.6 CMD09/CMD0A single-profile, CMD01 raw-vector and CMD1E master/slave-ID decoders.
- `scripts/ftesc_setup_serializer.py`: typed ValueSetup encoder and marker-validated ValueSeque response decoder.
- `scripts/ftesc_firmware.py`: offline-only V1.7 firmware erase/write codec, appending the original-image size/CRC footer before 240-byte XOR blocks.
- `scripts/ftesc_can.py`: direct FTESC CAN V1.4 extended-ID codec, CRC validation, periodic telemetry decoders and offline control-command encoders.
- `scripts/vesc_uart.py`: VESC 0x02/0x03/0x04 UART frame codec and CRC-16/XMODEM-compatible checksum parameters.
- `scripts/vesc_can.py`: VESC 29-bit extended CAN identifier composition and offline basic command encoders.
- `scripts/extract_embedded_xml.py`, `scripts/build_parameter_catalog.py`, `scripts/ftesc_profiles.py`: reproducible XML extraction, catalog generation and ValueSeque ordering.
- `tests/`: unit tests covering framing, streaming, requests, responses, setup encoding/decoding, firmware blocks and direct CAN.

Run the test suite from the repository root:

```bash
python -m unittest discover -s tests -v
python -m compileall -q scripts tests
```

**Historical merged CI result (PR #2):** [PR #2's GitHub Actions run](https://github.com/Estcool9/flipsky-esc-protocol-analysis/actions/runs/47387846736) passed **204 tests, 0 failures**, including payload restoration, deterministic catalog/profile generation and Python compilation. The dated Windows V1.6 sections below retain their historical test counts.

## Official V1.4/V1.6 protocol references

The repository keeps published protocol versions distinct from direct observations of the V1.7 executable.

- [FTESC UART Protocol V1.6](docs/FTESC_UART_PROTOCOL_V1.6.md): serial framing, CRC, command layouts, CAN-over, keepalive, firmware identity and V1.4-to-V1.6 differences.
- [FTESC Direct CAN Protocol V1.4](docs/FTESC_CAN_PROTOCOL_V1.4.md): 29-bit extended IDs, fixed prefix, direct-CAN command namespace, CRC and periodic telemetry.
- [CAN forwarding state](docs/CAN_FORWARDING_STATE.md): V1.7 target-ID state and the proven native `10 | canId | INFO` prefix; gateway behavior and slave-response correlation remain open.
- [External implementation cross-check](docs/EXTERNAL_IMPLEMENTATION_CROSSCHECK.md): independent FT85BD implementation and concrete frame-vector comparison.
- [External references](docs/EXTERNAL_REFERENCES.md): official Flipsky product and update references.

Important version differences:
- V1.4 and V1.6 use different byte ordering for the first four DATA bytes of UART CMD 0x02. Separate builders are provided.
- V1.4/V1.6 CMD 0x1A documents a seven-byte response; the V1.7 desktop response dispatcher emits a no-DATA acknowledgement.
- V1.4 CMD 0x1D is reset/reboot with one reserved zero byte. V1.7 reuses 0x1D for TopFlow and motor-signal setup operations.
- Direct-CAN command 0x00 means current-with-gear; UART INFO command 0x00 means realtime telemetry. Numeric command IDs are bus-specific.

## Windows V1.6 executable comparison — current checkpoint

The Windows V1.6 follow-on is a static comparison against V1.7, not a separate claim of live-device compatibility.

- **Historical sub-workstream estimate: 85%** (the separate historical replacement-readiness baseline is **72.6%**).
- Reconstructed the V1.6 `FtescLowLevelFace` AA/BB frame builder, candidate parser and incremental receive path; matched their roles against V1.7.
- Decoded the full `UartComm` Qt meta-object: **50 methods, 19 signals and 31 slots/invokable methods**.
- Mapped **19 INFO response commands** to their Qt signal wrappers; field layouts are fully implemented only where supported by native readers/markers.
- Added offline decoders for V1.6 CMD09/CMD0A single-marker setup blocks, CMD1C combined profile/status response, CMD1E master/slave ID enumeration and CMD01 raw unclassified ID vectors.
- Verified numeric readers: signed S32/S16 and raw U8/U16/U32 byte readers use big-endian order; PPM/ADC/IMU scaling matches the existing codecs. Corrected CMD14 NUL-terminated text handling while keeping CMD24's full QByteArray.
- Cross-build static trace, corrected on 5 December: the shared CMD22/CMD21 import is `QByteArray::replace(int,int,QByteArray const&)`. The source arrays are copied in full, with no 16/12-byte source limit in these helpers. The same three builds independently prove the CAN prefix. See [the corrected byte-array contracts](docs/WINDOWS_V1_6_QBYTEARRAY_CONTRACTS_2026-12-05.md).
- Mapped six static `VirtualProtect` call sites per Windows V1.6 build: a six-byte RWX patcher, a four-byte import-resolver write/restore pair, one PAGE_READWRITE region path and one unclassified wrapper call. None is statically tied to the three UUID helper target addresses.
- Historical CI at that checkpoint: **177 passed / 0 failed**, run [#301](https://github.com/Estcool9/flipsky-esc-protocol-analysis/actions/runs/45066338144).

Detailed evidence: [V1.6 UART frame/parser](docs/WINDOWS_V1_6_UART_FRAME_PARSER.md), [UartComm method map](docs/WINDOWS_V1_6_UARTCOMM_QTMETAOBJECT.md), [response dispatcher](docs/WINDOWS_V1_6_UART_RESPONSE_DISPATCH.md), [numeric readers](docs/WINDOWS_V1_6_NUMERIC_READERS.md) and [three-build UUID/helper trace](docs/WINDOWS_V1_6_UUID_HELPER_CROSS_BUILD.md).

## Firmware update analysis

The Windows V1.7 analysis has a UUID-based TEA authorization hypothesis recorded separately in the V1.7 firmware report. The independent Android V1.6 native implementation TEA-encrypts the first 12 UUID-response bytes followed by four 0x01 bytes, then sends CMD 0x22 through UartComm::writeMcuEncrypt. The corrected 5 December instruction trace shows a **boolean** writeEncryptSuccess signal: its callback stores the value and exits, while the firmware caller tests timer activity without re-reading that boolean. The integer ACK-equals-zero check belongs to a separate CMD 0x1C configuration-secret path. This is a static client observation, not proof that a controller accepts an unsuccessful authorization. See the [Android firmware state machine](docs/ANDROID_V1_6_FIRMWARE_STATE_MACHINE_2026-12-05.md). Do not assume the Android V1.6 key handling is identical to Windows V1.7.

Separate native request methods implement boot mode (0x13), erase (0x16) and firmware block write (0x18). The [independent Windows V1.7 proof](docs/WINDOWS_V1_7_FIRMWARE_STREAM_2026-12-05.md) establishes the original-image upper bound of 200,600 bytes and the stream `IMAGE || LEN_BE32 || CRC16_MODBUS(IMAGE)_BE16`, split into at most 240-byte blocks before their per-block XOR transform. Erase uses the original size and waits up to 20 seconds. Each write waits up to 2 seconds, with three total attempts only on timeout; a false boolean ACK exits without retry. Bootloader transitions, preflight/device-side validation, recovery and image-container compatibility remain incomplete. The separate Android V1.6 trace reaches its own scoped conclusions; neither platform's proof is substituted for the other. The V1.6 Android APK now provides 17 unique embedded firmware images (165,880 bytes each) with raw Cortex-M-like vector-table headers; this does not prove their MCU/SKU mapping or establish the V1.7 update image format. No firmware was flashed. See [Android V1.6 QML/ValueSetup/firmware resources](docs/ANDROID_V1_6_QML_VALUESETUPS_AND_FIRMWARE_RESOURCES.md). The Android V1.6 setup parser explicitly reads XML ValueSeque children into the same ordered native list traversed by valueArralize/valueDeArralize; all nine valueTET formats and big-endian marker/value encoding are mapped. See [native ValueSetup and firmware codec report](docs/ANDROID_V1_6_NATIVE_VALUESETUP_FIRMWARE_CODEC.md).

See [FIRMWARE_UPDATE_FLOW](docs/FIRMWARE_UPDATE_FLOW.md).

## VESC / FSESC compatibility

The new Nextcloud source folder contained four Flipsky VESC V1.0 PDFs (UART and direct CAN, English and Chinese). They specify VESC firmware V3.00+ and match the pinned upstream VESC Tool/firmware source for UART framing, CRC, command IDs and basic CAN identifier composition.

This is a **different product family** from the FTESC binary analyzed here. Flipsky identifies FT ESC as NON-VESC and FSESC as VESC-based; their programming tools and CAN gateways are not interchangeable.

New offline modules:
- `scripts/vesc_uart.py`: VESC 02/03/04 framing and 0x1021 CRC.
- `scripts/vesc_can.py`: VESC extended CAN identifiers and basic control-payload encoders.
- `scripts/ftesc_*.py`: separate FTESC framing, commands and CRC.

See [Flipsky VESC V1.0 analysis](docs/FLIPSKY_VESC_PROTOCOL_V1.0.md), [protocol-family matrix](docs/PROTOCOL_FAMILY_MATRIX.md) and [source-pinned comparison](docs/VESC_COMPARISON.md).

## BLE GATT reconstruction

Static analysis of V1.7 confirms the BLE UART service UUID (`0000fff0-0000-1000-8000-00805f9b34fb`), TX characteristic UUID (`0000fff2-0000-1000-8000-00805f9b34fb`) and RX characteristic UUID (`0000fff1-0000-1000-8000-00805f9b34fb`). Controller/service state callbacks and the CCCD descriptor lookup (`0x2902`) are mapped.

The receive callback `FUN_004828D0` passes the incoming `QByteArray` to the shared AA/BB incremental frame-stream handler `FUN_0049CA30`, the same parser used by UART. On transmit, the shared lower-level send slot routes the already-framed byte array into a BLE branch which slices it into fixed 20-byte application chunks and processes them through an asynchronous queue. The independent V1.6 Android native implementation confirms 20-byte chunks, directly calls `QLowEnergyService::writeCharacteristic` with C++ `WriteMode=1` (`WriteWithoutResponse`), and writes CCCD bytes `01 00` to `0x2902` (notifications). Its `FtescLowLevelFace::bleDataRx` slot calls `uartPackData::uartPackDataHandle`, the same FTESC stream parser. These are static observations, not a live BLE capture; 20 bytes is not asserted to be the negotiated ATT MTU.

For Windows V1.7, the [original-import proof](docs/WINDOWS_V1_7_BLE_IMPORT_RESOLUTION_2026-12-05.md) now resolves call `0x00404FEC` through IAT `0x00F590E0` to `QLowEnergyService::writeCharacteristic`, with C++ `WriteMode=1` (`WriteWithoutResponse`) on FFF2. The RX FFF1 descriptor path independently writes bytes `01 00` to CCCD `0x2902`, requesting notifications. The earlier supposed protected function address `0x00B5A1D0` was an unbound import-name RVA. These are native Windows facts, without relying on Android corroboration. Negotiated ATT MTU, effective queue timing, retry/reconnect behavior and successful GATT operations remain unverified. Historical reports are retained with corrections: [BLE_GATT_V1_7_REVERSE_ENGINEERED](docs/BLE_GATT_V1_7_REVERSE_ENGINEERED.md), [BLE_TRANSPORT_SHARED_PARSER_AND_CHUNKING](docs/BLE_TRANSPORT_SHARED_PARSER_AND_CHUNKING.md), [ANDROID_V1_6_NATIVE_BLE_REVERSE_ENGINEERED](docs/ANDROID_V1_6_NATIVE_BLE_REVERSE_ENGINEERED.md) and [TRANSPORT_PIPELINE](docs/TRANSPORT_PIPELINE.md).

## What remains before 100%

1. Map the now-identified TopFlow profile and other named schemas to exact hardware SKUs, target firmware and configuration markers. Resource identity is established for the V1.7 executable; live controller compatibility remains separate.
2. Validate gateway behavior and complete slave response routing/correlation. The V1.7 native insertion point and exact `10 | canId | INFO` prefix are now statically proven.
3. Complete the remaining firmware preflight, bootloader transitions, recovery/resume and exact image-container/model mapping. Windows V1.7's upload footer, erase/write ACK mapping and timeout-only retries are now statically resolved; device-side acceptance remains untested.
4. Complete function-level comparison of the three staged V1.6 Windows executables against V1.7; first-pass PE32 identity/marker comparison is now recorded.
5. Resolve the remaining Android Qt signal/slot connection edge, dynamic QML/native method bindings and compare screen behavior with the Windows desktop version.
6. Map the remaining dynamic UI/property behavior and validate the deployed private web client with real hardware.
7. Validate protocol assumptions against captured UART/CAN/BLE traffic and hardware, including negotiated ATT MTU, retransmission, UART baud selection and timing units. Windows V1.7 and Android V1.6 have separately established BLE application chunking and write-mode/CCCD evidence; those static contracts do not establish live outcomes.

Hardware validation is still **0%**. The 89.9% weighted estimate reflects static evidence, offline and simulator-tested implementation and CI-verified tests; it does not mean the protocol is safe or verified on a live ESC.

## Safety and scope

No serial, CAN or BLE command was transmitted. No physical ESC was connected and no firmware was flashed. The builders are offline byte encoders, not hardware-control tools. Do not use parameter values, current limits, motor-control commands or firmware images from this research as operating recommendations without Flipsky documentation and controlled hardware validation.

## Maintainer and related work

This research is maintained by **Esteban Bueno**. For the maintainer’s portfolio and other engineering projects, see [est1.dev](https://est1.dev/). For practical electric-scooter electronics, controller diagnostics and preparation work in Réunion, see [Esteban’s profile at REVOLT ENGINE](https://revolt-engine.com/fr/equipe/esteban).
