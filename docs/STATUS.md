# Project status

## Current accepted snapshot — T1848Z, 5 December 2026

All **20 / 20 principal application images** have measured exports. The [T1848Z corpus](../analysis-data/decompilation-corpus-manifest-20261205T1848Z.json) contains **154,026 / 154,026 verified application body files (100% of the discovered provider inventory)**, with **zero application export failures**. Across 29 application-plus-wrapper observations, there are **184,229 / 184,616 verified files (99.790376%)** and **387 separate wrapper failures**. The 23,136 external rows remain outside that denominator.

The [four-entry Windows continuation](REMAINING_WINDOWS_EXPORT_CLOSURE_2026-12-05.md) preserves 7,178 earlier bodies and changes no denominator, provider profile or address inventory. The [independent review](../reports/REMAINING_WINDOWS_RETRY_INDEPENDENT_REVIEW_2026-12-05.md) reconciles the final measurements. The [quality delta](../analysis-data/pseudocode-warning-audit-delta-20261205T1848Z.json) adds four files and no diagnostic motifs; 41,327 application files still match a diagnostic rule.

This closes the four measured application export failures. Complete function discovery, original-source recovery and semantic equivalence remain unknown. Hardware validation has zero sessions. Readiness on 24 December 2026 is **89.9% (94.2% excluding hardware)**, up from 72.6% on 5 December, as shown in the [generated project scorecard](PROJECT_PROGRESS.md). The [new CAN receive proof](WINDOWS_V1_7_CAN_RECEIVE_ASSOCIATION_2026-12-05.md) scopes host setup-ACK association without proving physical slave identity.


> Current progress presentation: [project dashboard, detailed scorecard and acceptance criteria](PROJECT_PROGRESS.md). Historical readiness estimates remain separate from measured native export coverage.

## Earlier measurement notice — T1442Z, 5 December 2026

The historical **72.6%** work-package estimate below measures replacement readiness. It is not a multi-version decompilation percentage. At **14:42:21 UTC on 5 December**, all **20 / 20 principal application images have a measured export (100.0% of this image cohort)**, with **154,022 / 154,026 verified body files (99.997403%)** and four retained deadline failures. Across all **29 application-plus-wrapper observations**, the final snapshot contains **184,225 / 184,616 verified body files (99.788209%)**, 391 failures and 23,136 external rows. The two bounded retry campaigns add 17 verified bodies without changing the denominators. All six final selected attempts succeeded; the four remaining Windows application deadlines were outside that final selection. The nine wrappers retain 387 failures separately. All counted written files have hash-verified measurements, and the bounded native campaigns are closed. Application semantics and complete functional equivalence remain unknown; hardware validation remains 0%. See the [application dashboard](DECOMPILATION_PROGRESS.md), [broader distribution scope](DISTRIBUTION_SCOPE_BEYOND_MAIN_IMAGES_2026-12-05.md), [coverage definitions](RE_COVERAGE_METRICS.md) and [session journal](SESSION_2026-12-05.md). The integrated offline suite passes **286 tests**. Dated sections below retain their historical results. See [retry closure](APPLICATION_DEADLINE_RETRY_RESULTS_2026-12-05.md) and [remaining reconstruction work](RECONSTRUCTION_REMAINING_WORK_2026-12-05.md).

> **4 December 2026 update:** the verified acquisition now includes all 15 Windows/Android/macOS distributions in the ESC Tool subtree. See [the current source inventory](NEXTCLOUD_SOFTWARE_INVENTORY.md), [corpus manifest](../analysis-data/corpus-manifest-20261204.json) and [triage method](CORPUS_STATIC_TRIAGE.md). The dated observations and estimates below are historical and do not measure complete multi-version decompilation.

The subsequent [nine-build Windows XML comparison](WINDOWS_PROFILE_CORPUS_2026-12-04.md), [three-build Mac native comparison](MACOS_V1_4_V1_5_V1_6_STATIC_COMPARISON.md) and [TopFlow Qt binding](WINDOWS_V1_7_QT_RESOURCE_BINDINGS.md) are now available. TopFlow resource identity is resolved for V1.7. The named profile map and 32-claim protocol matrix preserve artifact scopes; model/firmware compatibility and live operation remain separate work.

**Native contract corrections, 5 December:** the exact Windows V1.7 VFS
application independently proves the [CAN prefix](WINDOWS_V1_7_CAN_IMPORT_RESOLUTION_2026-12-05.md),
[BLE WriteWithoutResponse and CCCD notification request](WINDOWS_V1_7_BLE_IMPORT_RESOLUTION_2026-12-05.md),
and [firmware size/CRC footer and erase/write ACK/retry path](WINDOWS_V1_7_FIRMWARE_STREAM_2026-12-05.md).
The selected CAN/BLE values previously treated as protected function
addresses were unbound PE import-name RVAs. Historical statements to that
effect below are superseded for these exact calls, without extending the
finding to other builds or to hardware behavior.

**Further 5 December corrections:** the three [Windows V1.6 byte-array contracts](WINDOWS_V1_6_QBYTEARRAY_CONTRACTS_2026-12-05.md) resolve the UUID/MCU copy and CAN prefix independently per build. The [DA32 native contract](DA32_NATIVE_CONTRACT_2026-12-05.md) replaces the earlier complete-IEEE assumption and incorrect −0 encoder test. It retains all 717 catalogue initializer bytes and confines the strict codec to zero and finite normal binary32 values. The [Qt API comparison](QT_QBYTEARRAY_API_VERSION_CHECK_2026-12-05.md) checks the selected byte-array methods across 5.14.2 and 5.15.2.

**Pseudocode quality:** the [separate quality audit](NATIVE_EXPORT_QUALITY_2026-12-05.md) records diagnostic motifs and ELF entry-section placement, with explicit address mapping and executable-segment checks. Hash verification establishes file identity, not semantic correctness. The [final audit](../reports/PSEUDOCODE_WARNING_FINAL_AUDIT_2026-12-05.md) distinguishes new reads from diagnostics reused under the preservation chain. The [retry-accounting review](../reports/APPLICATION_RETRY_ACCOUNTING_REVIEW_2026-12-05.md) prevents changed denominators or lost prior results from earning progress.

**Reference date:** 2026-11-25  
**Historical replacement-readiness estimate: 79.9 / 110 = 72.636…%, displayed as 72.6% (73% to a whole percent)** toward a reusable open-source Flipsky client with explicitly separated FTESC and VESC/FSESC protocol adapters.

This is a weighted estimate for the complete desktop replacement, not an offline-codec-only score. The previous 90–92% figures overstated readiness because the desktop UI, serial/BLE integration and hardware validation remain incomplete.

| Work package | Relative weight (points) | Progress | Weighted contribution (points) |
|---|---:|---:|---:|
| Binary inventory and static application mapping | 10 | 100 | 10.0 |
| FTESC UART framing, parser and stream handling | 10 | 100 | 10.0 |
| V1.7 request/response command coverage | 20 | 87 | 17.4 |
| Setup metadata, ValueSeque ordering and typed serializer | 10 | 95 | 9.5 |
| Direct CAN and V1.7 gateway/slave routing | 10 | 60 | 6.0 |
| Firmware authorization, transfer and bootloader flow | 10 | 55 | 5.5 |
| Separate VESC/FSESC profile and source comparison | 10 | 85 | 8.5 |
| Open-source desktop UI and real serial/BLE integration | 15 | 20 | 3.0 |
| Reproducible extraction, tests and CI | 10 | 100 | 10.0 |
| Hardware validation | 5 | 0 | 0.0 |
| **Total relative weight** | **110** | | **79.9 / 110 = 72.64% ≈ 72.6%** |

The score does not mean safe or hardware-validated operation. All encoders are offline-only.

## Current evidence and status

- FTESC V1.7 executable SHA-256 verified: `dba48a24cf8a65c16e752037ffa93407c0ebf9fa39883d03180db35bce557b38`; the original sample is preserved at CT107 `/data/samples/`, and a read-only working copy is staged at `/data/analysis/pe/v1.7_20261029/` and opened in Ghidra 12.2.
- 19 unique compressed `ValueSetups` XML resources from 20 candidate offsets (one duplicate).
- 1,152 metadata rows, 286 distinct XML IDs, 1,135 `ValueSeque` entries and 17 values omitted from transmission sequences.
- Field-name heuristic families: 7 control, 6 motor, 5 motor-signal/FOC and 1 encoder-labelled profile. The last profile is now statically bound to `TopFlowSetupValueTable.xml`; see [Qt resource bindings](WINDOWS_V1_7_QT_RESOURCE_BINDINGS.md).
- Only 1 of 19 profiles has the same order in `Values` and `ValueSeque`; use the explicit sequence.
- Earlier REA baseline before the VESC stream addition: **148 tests passed, 0 failed**; `compileall` passed.
- Historical GitHub Actions run #301 verified the then-current suite: **177 tests passed, 0 failed**; research-payload restoration, catalog/profile regeneration and `compileall` passed. Run #301 is a docs-only follow-on to the tested #298 code head.
- V1.7 TopFlow selection traced: selector at object offset `+0x40`, value 1 selects `TopFlowMainController` and `ftesc/1.7/TopFlowSetupValueTable.xml`; the Read Setup manual path and TopFlow read command `0x3B` are mapped. SKU meaning remains unresolved. The XML payload is now bound by the Qt resource tree to SHA-256 `0e3f2d99e64222b9cfdcb6dbb7446ea21cae4824d8f90977220ca88a688bcf57` (62 ordered parameters).
- V1.7 Qt resource binding completed on 2026-12-04: 42 verified nodes resolve 32 named files, including 24 setup-profile occurrences backed by the 19 existing XML identities. `:/ftesc/1.7/TopFlowSetupValueTable.xml` resolves to zlib file offset `0x20fe7f`; absence of the filename inside XML was not evidence that the resource was missing.
- V1.7 CAN-forward helper resolved: `FUN_00495910` calls imported `QByteArray::prepend(char)` with `canId` then `0x10` when `canForward` is active, producing `10 | canId | INFO` before the common send signal. The former protected-target interpretation is superseded by the original PE import table. Slave-response correlation and gateway behavior remain unverified.
- The generic PE resource parser rejects V1.7 with `PE section raw bytes overlap headers`; Ghidra loads the PE successfully. The bounded alternate Qt tree/name/data parser now resolves TopFlow without relying on the generic PE resource parser.
- V1.7 BLE GATT service/TX/RX roles are FFF0/FFF2/FFF1. The native bleDataRx callback forwards its QByteArray to the shared AA/BB stream parser, and the outbound path slices the framed byte array into at most 20-byte application chunks. The original IAT now proves `WriteWithoutResponse` at `0x404FEC` and the RX CCCD `0x2902` write of `01 00` at `0x401D4C`. Negotiated MTU, effective timing, retry/reconnect behavior and successful GATT operations remain unverified.
- V1.7 firmware upload appends `LEN_BE32 || CRC16_MODBUS(IMAGE)_BE16` to the original image before chunking/XOR; erase receives original size `N`, while upload contains `N + 6` bytes. Erase waits once for 20 seconds; each block waits 2 seconds and retries only timeout, with three total attempts. Nonzero response data becomes true / `+1`, zero becomes false / `-1`. Device-side acceptance, preflight validation and recovery remain separate questions.
- No physical controller connected and no serial, BLE or CAN command transmitted.

## Source intake and tooling

- Scanned /Projet Perso/Revolt-Engine/Software in Nextcloud: 92 entries, tree not truncated.
- Acquired and staged the V1.6 Android BLE APK plus all three Windows V1.6 EXEs from Nextcloud through Gateway SSH. Source and destination SHA-256 matched for all four; originals were not modified. See [ANDROID_V1_6_NATIVE_BLE_REVERSE_ENGINEERED.md](ANDROID_V1_6_NATIVE_BLE_REVERSE_ENGINEERED.md).
- Ghidra 12.2 is available and sufficient for the current PE32 analysis. Hopper is missing, IDA is not configured, and Kuna is not configured/does not admit PE in the current provider.
- REA's Apktool 3.0.3, ADB 34.0.5 and JADX headless MCP 0.7.1 are operational. The V1.6 APK is staged and analyzed; no Android device was contacted. Other optional provider gaps are listed in [TOOLING_AUDIT.md](TOOLING_AUDIT.md).

## Workstream progress

| Workstream | Progress |
|---|---:|
| Binary inventory and integrity (V1.7) | 100% |
| Embedded XML extraction and validation | 100% |
| Parameter catalog and ValueSeque generation | 100% |
| Qt/QML architecture and class ownership | 90% |
| UART/Qt event and meta-object mapping | 100% |
| FTESC UART frame/CRC and incremental parser | 100% |
| V1.7 request payload schemas | 87% |
| V1.7 response dispatch/decoders | 90% |
| ValueSetup typed serializer/response decoder | 95% |
| Firmware authorization and block codec | 55% |
| Direct FTESC CAN V1.4 codec | 95% |
| V1.7 CAN target routing and slave response path | 40% |
| Flipsky VESC UART V1.0 profile codec | 95% |
| Flipsky VESC direct CAN V1.0 basic codec | 80% |
| VESC/FTESC family separation and compatibility evidence | 95% |
| Open-source GUI and live transport integration | 20% |
| BLE GATT UUIDs, controller/service lifecycle, shared parser ingress, Android V1.6 cross-ABI write mode and parser mapping | 95% |
| V1.6 executable comparison (PE identity, UART frame/parser, UartComm requests/ACKs, profile blocks, ID vectors, numeric readers, CMD1C failure status and three-build CMD21/CMD22 call graph) | 85% |
| Hardware validation | 0% |

## Confirmed evidence

### V1.7 BLE GATT static reconstruction

- **First-pass gaps superseded on 2026-12-05:** the final characteristic-write import, enum value and exact notification payload are independently resolved in [the Windows BLE proof](WINDOWS_V1_7_BLE_IMPORT_RESOLUTION_2026-12-05.md). The historical sub-workstream estimate below is retained.
- Identified service UUID `0000fff0-0000-1000-8000-00805f9b34fb`, TX UUID `0000fff2-0000-1000-8000-00805f9b34fb` and RX UUID `0000fff1-0000-1000-8000-00805f9b34fb` in `FUN_004051C0`; fields are `this+0x28`, `this+0x2C` and `this+0x30` respectively.
- Mapped controller/service setup, service discovery, service-state checks, characteristic-change callback and disconnect/error handlers across `FUN_00402ED0`, `FUN_004016B0`, `FUN_004023D0`, `FUN_00401920`, `FUN_00402000`, `FUN_00401810`, `FUN_00402120`, `FUN_00401EB0` and `FUN_00402A30`.
- Located lookup of descriptor UUID `0x2902` in the service-state path. The later instruction/import proof resolves the descriptor payload to `01 00` on RX FFF1 and the characteristic write mode to `WriteWithoutResponse` on TX FFF2; successful peripheral operations still require runtime evidence.
- The `BleUart` metadata includes `writeData`, `sendNextPacket` and `dataRx(QByteArray)`. The later transport trace closes the shared receive-parser route, and the original-import proof closes the final Windows `writeCharacteristic` call edge.
- Updated BLE reverse-engineering sub-workstream from 40% to 55%; no change to whole-product weighted progress (72.2% ≈ 72%) because no live transport or desktop functionality was implemented.
- See [BLE_GATT_V1_7_REVERSE_ENGINEERED.md](BLE_GATT_V1_7_REVERSE_ENGINEERED.md).

### Official direct CAN V1.4 protocol and decoder
- Read the user's Nextcloud copy of Flipsky FTESC CAN Communication Protocol V1.4 (FT-CM-CAN-20250423-04, 22 pages, 2025-04-23).
- Implemented an offline-only 29-bit extended-ID parser and CRC validation for documented command ranges.
- Implemented read-only telemetry decoding for CAN 0x0B (motor/battery current), 0x0C (eRPM/duty) and 0x0D (temperatures/voltage), including signed 24-bit sign extension.
- Added 9 tests. The direct CAN protocol is distinct from UART INFO framing and opcodes. See [FTESC_CAN_PROTOCOL_V1.4.md](FTESC_CAN_PROTOCOL_V1.4.md).

## Confirmed evidence

### Independent implementation cross-check
- Inspected a separate public FTESC UART V1.4 implementation at pinned commit `49989ac0cde531a68799284d1de9efdd7ba14c7f`.
- Its short AA frame, CRC-16/MODBUS, big-endian CRC trailer and 0xDD terminator match V1.7.
- Independently reproduced the reference frame `AA 01 11 4C 7F DD` and standard CRC vector `123456789 → 0x4B37`.
- The public implementation is a third-party project, not Flipsky source; its model/firmware compatibility claims are not independently validated.
- V1.7 CMD 0x00 extension decoder now exposes three scaled angular values plus PAS RPM, with unknown semantic labels preserved as generic names.

## Confirmed evidence

### V1.7 executable
- File: Flipsky_ESC_Tool_V1.7_20261029.exe; 50,611,200 bytes.
- SHA-256: dba48a24cf8a65c16e752037ffa93407c0ebf9fa39883d03180db35bce557b38.
- Native PE32 x86; no CLR/.NET header observed.
- Unusual .enigma1 and .enigma2 sections; protection/packing is plausible but the protector is not identified.

### Embedded metadata
- 19 unique embedded XML resources recovered and validated; one additional candidate was a duplicate.
- 1,152 catalog rows, 286 unique XML parameter IDs and 19 profile/resource variants; 1,135 are listed in ValueSeque and 17 are explicitly omitted.
- Derived catalogs and XML resources are stored as gzip/base64 and restored with scripts/restore_payloads.py.

### Qt architecture and UART code paths
- Qt 5, C++/QML, QtSerialPort and QtBluetooth.
- FtescLowLevelFace is the high-level Qt façade.
- Separate uartPackData meta-object includes sendDataToESC, uartPackDataFromESC, uartPackDataHandle and uartPackDataTimerSl.
- Receive path: 0x00481030 → 0x0049CA30 → 0x0049C830.
- Transmit wrapper: 0x004819C0 → 0x0049C5C0.

### Outer frame and CRC
- Short: AA | LEN8 | INFO | CRC16_BE | DD.
- Extended: BB | LEN16_BE | INFO | CRC16_BE | DD.
- INFO is CMD + DATA; DLEN counts the entire INFO field.
- CRC-16/MODBUS over INFO only: reflected polynomial A001, init FFFF, xorout 0000, sent big-endian.
- V1.7 table bytes match generated CRC-16/MODBUS tables; check vector 123456789 returns 4B37.
- V1.7 constructor initializes maximum payload to 0x2710 (10,000 bytes).
- Receive handler distinguishes valid, malformed and incomplete candidates; invalid candidates advance one byte, valid consumed sizes advance the parser.

See WIRE_FRAME_FORMAT.md, RECEIVE_BUFFER_STATE.md, RECEIVE_PATH_DEEP_DIVE.md, QT_METACALL_DISPATCH_MAP.md, V1_7_RESPONSE_DISPATCH_MAP.md and V1_7_REQUEST_DISPATCH_MAP.md.

### Public V1.6 UART protocol reference
- V1.6 official UART protocol PDF read from Nextcloud: document date 2025-12-09, firmware version V1.6, 23 pages.
- V1.4 counterpart also read, enabling a documented comparison.
- V1.6 ECU-side C example preserved under reference/. It is a sample implementation, not Flipsky ESC Tool source code or firmware source.
- V1.6 adds periodic telemetry extension fields to CMD 00, changes CMD 02 UART request data ordering, and adds a PAS-mode alias for CMD 02.
- V1.6 specifies 17 principal command IDs: 00, 02-06, 10, 11, 19, 1A, 1D, 1E, 20, 23 and 25-27.
- V1.6 manual supplies product coverage, input mode and bootloader/update workflow context.

See FTESC_UART_PROTOCOL_V1.6.md, V1_4_TO_V1_6_PROTOCOL_CHANGES.md, V1_7_BINARY_CROSS_REFERENCE.md, V1.6_MANUAL_NOTES.md and NEXTCLOUD_SOURCE_INVENTORY.md.

### Offline implementation tests
- scripts/ftesc_frame.py: frame codec.
- scripts/ftesc_protocol.py: V1.6 command/telemetry helpers.
- tests/test_ftesc_frame.py, tests/test_ftesc_protocol.py and tests/test_ftesc_stream.py.
- Executed on REA against the published GitHub copies: **148 tests passed, 0 failed** (26 frame/protocol tests plus 10 incremental-stream tests).

## Open technical questions
- Map V1.7 outbound command builders and response handlers to numeric command IDs.
- Confirm V1.7's implementation of the V1.6 CMD 02 offset order and PAS alias.
- Trace CAN gateway/slave response correlation and acknowledgements; the Windows V1.7 outgoing `10 | canId | INFO` prefix is resolved.
- Trace periodic telemetry 0x1A and keepalive 0x19 scheduling.
- Compare actual V1.6 Windows executables with V1.7 after staging a V1.6 build on REA.
- Determine negotiated BLE ATT MTU, effective queue timing, retry/reconnect and notification outcomes. Windows V1.7's static write mode, CCCD payload and application slice size are resolved in [the BLE proof](WINDOWS_V1_7_BLE_IMPORT_RESOLUTION_2026-12-05.md).
- Complete firmware preflight/TEA interpretation, image-container compatibility and bootloader recovery; the Windows V1.7 upload suffix and erase/write ACK/retry contract are resolved in [the firmware proof](WINDOWS_V1_7_FIRMWARE_STREAM_2026-12-05.md).
- Validate across actual ESC hardware revisions only when a safe, isolated test setup is available.

## Tooling and safety
Rizin 0.9.1 and Ghidra 12.2 are available on REA CT107. All three Windows V1.6 executables are staged under `/data/analysis/pe/`; marker-level Ghidra comparison against V1.7 is complete, while the full function-level PE comparison remains open. The selected Windows V1.7 CAN/BLE import edges are now resolved; this does not establish their equivalents in every V1.6 build. No physical ESC has been tested and no firmware has been flashed. Do not treat software defaults or limits as safe operating recommendations; do not transmit unknown frames to a motor-connected ESC.


### V1.7 Qt API string map
- High-level Qt string/meta-object data exposes method names for duty, current, brake current, D-axis current, speed, position, auto-realtime data, CAN enumeration/identification and firmware update.
- A separate uartPackData string group confirms a distinct low-level framing helper.
- writeMcuEncrypt and encrypt_res names are present, but ordinary UART payload encryption remains unproven.
- These are API names and candidate opcode relationships, not confirmed command IDs. See V1_7_QT_API_STRING_MAP.md.


### V1.7 CAN target-state mapping
- UartComm fields at +0x0C and +0x10 hold CAN-forward enabled and target ID; accessors and setter are mapped.
- UI target selection/clear flows, ID discovery request 0x01, per-target setup reads 0x1C and TopFlow reads 0x3B are traced.
- **Corrected 2026-12-05:** the V1.7 CMD 0x10 prefix is statically proven as `10 | canId | INFO` through the preserved Qt prepend import. Slave response correlation remains unresolved. See [CAN_FORWARDING_STATE.md](CAN_FORWARDING_STATE.md).


### V1.7 CMD 0x02 one-shot path
- The public V1.6 command layout is documented.
- No CMD 0x02 branch is present in the mapped V1.7 response dispatcher at 0x004997A0.
- No direct CMD 0x02 builder appears in the decoded UartComm request method table.
- UartComm signal index 13 `ftescGetRealtimeDataOnce(FTESC_REALTIME_DATA)` exists, but a signal name is not proof of an outbound request.
- See [V1_7_ONE_SHOT_CMD_02_STATUS.md](V1_7_ONE_SHOT_CMD_02_STATUS.md); class/QML bridge tracing remains open.


### V1.7 firmware erase/write pipeline
- Corrected earlier function classification: `0x00485130` is the erase-and-block-write orchestrator, not an image validator.
- Confirmed erase CMD 0x16 carries 32-bit BE image size.
- Confirmed CMD 0x18 blocks are at most 240 bytes, XOR-masked with a per-block reset, with up to 3 total attempts on 2-second timeouts only; a false ACK is not retried.
- **Resolved 2026-12-05:** the previously unassigned size/CRC buffer is appended to the image by imported `QByteArray::append` at `0x485226`. Erase uses original size `N`; the block stream is `IMAGE || LEN_BE32 || CRC16_MODBUS(IMAGE)_BE16`. Both erase and write callbacks map nonzero response data to `+1`, zero to `-1`; erase waits 20 seconds once. See [the independent Windows proof](WINDOWS_V1_7_FIRMWARE_STREAM_2026-12-05.md).
- Recovered the 239-byte XOR mask and implemented an offline-only block codec.
- The app's 150-Kbyte UI warning differs from its native 0x30F98-byte original-image bound. The checked client path applies that upper bound before adding the footer; the reason for the UI mismatch and model-specific acceptance remain unresolved.
- See [FIRMWARE_UPDATE_FLOW.md](FIRMWARE_UPDATE_FLOW.md).


### Exact setup serialization order recovered
- All 13 ValueSetups resources contain a `ValueSeque` list; its order differs from the `Values` order in all 13.
- Total: 736 Values entries, 721 ordered transmit entries, 15 omitted entries; no duplicate or unknown sequence IDs.
- Added `scripts/ftesc_profiles.py`, profile-aware serializer entry point, full compressed CSV/JSON order artifacts, summary JSON and tests.
- Omitted keys are recorded, not guessed. Product/hardware resource selection and conditional second-block selection remain open.
- See [V1_7_PROFILE_SERIALIZATION_ORDER.md](V1_7_PROFILE_SERIALIZATION_ORDER.md).


### CMD 0x00 / realtime-data signal correlation
- The CMD 0x00 response branch calls callback wrapper `0x004BC060`, corresponding to UartComm signal index 13 `ftescGetRealtimeDataOnce(FTESC_REALTIME_DATA)`.
- This is response-side telemetry. It is not evidence of a CMD 0x02 outbound request.
- CMD 0x02 remains unresolved; see [V1_7_ONE_SHOT_CMD_02_STATUS.md](V1_7_ONE_SHOT_CMD_02_STATUS.md).


### V1.7 firmware configuration discovery
- `0x00488010` selects embedded V1.7 table paths for TopFlow vs Motor+Control setup.
- `0x00492570` scans firmware directories and reads MotorSetupValueTable_official.xml, ControlSetupValueTable.xml, TopFlowSetupValueTable.xml and FirmwareVersionInf.xml.
- It matches two parsed integer fields to its input parameters; their exact meaning and the resource-ID-to-SKU mapping remain unresolved.
- The 13 extracted resources classify as 4 control, 6 motor and 3 motor-signal/FOC variants.
- See [V1_7_FIRMWARE_CONFIG_DISCOVERY.md](V1_7_FIRMWARE_CONFIG_DISCOVERY.md).


### Firmware-version selector resolved
- Both call sites invoke `FUN_00492570(...,1,7)`.
- These are the firmware major/minor selectors for the `ftesc/1.7` directory; the loader compares them with `FirmwareVersionInf.xml`.
- Hardware/SKU mapping of the 13 ValueSetups resource IDs remains unresolved.


### V1.6 C reference cross-check
- Inspected the user's `ftesc_v1.4_1.5_1.6_uart_handle.c` source.
- Independently confirms AA/BB framing, CRC high/low order, DD terminator, CMD 0x00 base telemetry and command enum.
- Declares CMD 0x02 and CMD 0x10 but does not implement either outbound path in the sample; this corroborates the two open V1.7 gaps.
- See [V1_6_C_REFERENCE_CROSSCHECK.md](V1_6_C_REFERENCE_CROSSCHECK.md).


### V1.7 request payload builders
- Added offline builders for resolved scalar controls, auto telemetry, setup marker blocks, reset variants and no-data requests.
- Added exact marker/payload schema report; command 0x0F, 0x02 and UART CAN-forward 0x10 remain deliberately unimplemented because semantics/path are unresolved.
- 9 new request-builder tests; fresh clone now has 89 passing tests.
- See [V1_7_REQUEST_PAYLOAD_SCHEMAS.md](V1_7_REQUEST_PAYLOAD_SCHEMAS.md).


### CMD 0x0F payload and numeric rounding
- Implemented the exact CMD 0x0F INFO field order from x86 instruction-level evidence; semantic labels/units for the five API arguments remain unknown.
- Confirmed native scalar scaling helpers use round-half-away-from-zero; offline builders now have tie-case tests.
- Request-builder suite now covers CMD 0x0F.


### V1.7 response payload decoders
- Added offline decoders for CMD 0x0D PPM, 0x0E six-value ADC (mixed scales), 0x16/0x18/0x22 boolean ACKs, 0x1A no-data ACK and 0x29 nine-value IMU calibration.
- Corrected earlier response-map note: CMD 0x0E parses six values, not five.
- CMD 0x01 and 0x1E ID-list responses share the same vector decoder.
- 8 new tests; 99 passing tests on a fresh clone.
- See [V1_7_RESPONSE_DISPATCH_MAP.md](V1_7_RESPONSE_DISPATCH_MAP.md).


### UUID response
- CMD 0x21 enters a shared indirect helper before the result is emitted as a QByteArray to the firmware-update preflight. The helper body and any transformation remain unresolved; the raw offline decoder deliberately preserves the DATA bytes and length.
- Added raw UUID decoder that preserves response length; TEA preflight consumes a 16-byte key, while the native response branch does not visibly enforce that length.
- Fresh clone now has 100 passing tests.


### Setup response decoder
- Decompiled `FUN_004A10C0` marker validation and `FUN_004A0B70` per-value decode.
- Added inverse ValueSeque decoder supporting float32, scaled signed16/32, signed/unsigned byte, signed/unsigned16 and signed/unsigned32.
- Decoder supports sequential marker blocks via `next_offset`, including the optional second CMD 0x1B block.
- The setup decoder's U32 marker mismatch is a separate validation path. **Corrected 2026-12-05:** firmware CMD 0x22 emits writeEncryptSuccess(bool); its callback stores the value and quits, while the caller checks timer activity without re-reading it. The integer ACK-equals-zero check belongs to configuration CMD 0x1C; the V1.6 UI contains a distinct Invalid SecretKey failure string. Do not conflate these errors.
- See [V1_7_SETUP_RESPONSE_DECODER.md](V1_7_SETUP_RESPONSE_DECODER.md).


### Reproducible CI and external cross-checks
- Added `.github/workflows/offline-checks.yml`: restore compressed artifacts, regenerate catalog/profile data, compare byte-for-byte, run unit tests and compileall.
- Initial catalog comparison found whitespace-normalization drift in the committed generated artifacts; regenerated the compressed CSV/JSON/ID catalog payloads using the current script.
- Re-ran the complete workflow-equivalent sequence on REA: all catalog/profile comparisons passed; **148 tests passed**; compileall passed.
- Verified repository visibility is public, default branch `main`, and write/admin permission is available.
- Added official FTESC Gateway USB-to-CAN passthrough context and official firmware update procedure cross-check.


### Variable-length response decoders
- Added CMD 0x0F motor-identification label+status decoder.
- Added CMD 0x11 firmware version decoder (major/minor/type, raw label bytes and suffix).
- Added CMD 0x14 terminal-print and CMD 0x24 samples-print text decoders.
- CMD 0x11 string convention remains unvalidated against a live response; raw bytes are preserved.
- 3 new tests; 107 passing tests.


### Setup response acknowledgements
- Corrected callback map using signal wrapper meta-object indexes: motor-signal read/status index7; motor-signal secret-key status index8; TopFlow read/status index9; TopFlow secret-key status index10.
- CMD 0x1C requires both marker blocks and checks payload length; success emits secret-key status 0, failure -1.
- CMD 0x3B/0x3C validates the TopFlow marker and payload length; success 0, failure -1.
- Added high-level motor-signal and generic TopFlow response decoders, plus no-DATA setup ACK validation.
- TopFlow XML metadata was unbound at this historical milestone; its Qt name-to-payload binding was resolved on 2026-12-04. See [Qt resource bindings](WINDOWS_V1_7_QT_RESOURCE_BINDINGS.md).
- Fresh clone now has 110 passing tests.


## Flipsky VESC UART/CAN V1.0 documents and parallel adapter — 2026-11-22

- Read the user's four Nextcloud files: VESC UART V1.0 (English and Chinese) and VESC CAN V1.0 (English and Chinese), document numbers `VESC-CM-UART-20250331-01` and `VESC-CM-CAN-20250331-01`, issue date 2025-04-15, firmware target VESC V3.00+.
- Compared UART 02/03/04 framing, 0x1021/initial-zero CRC, big-endian payloads and the VESC command table against pinned `vedderb/vesc_tool` sources.
- Compared the direct-CAN command IDs, basic scaling and extended-ID construction against Flipsky's C example and pinned `vedderb/bldc/comm/comm_can.c`.
- Recorded two document editorial ambiguities: stale English UART TOC entries and CAN bit-field prose that is less clear than the C identifier expression. The code expression and upstream firmware establish controller ID in bits 0..7 and command ID in bits 8..15.
- Added [FLIPSKY_VESC_PROTOCOL_V1.0.md](FLIPSKY_VESC_PROTOCOL_V1.0.md) and [PROTOCOL_FAMILY_MATRIX.md](PROTOCOL_FAMILY_MATRIX.md).
- Added independent offline modules `scripts/vesc_uart.py` and `scripts/vesc_can.py`, kept separate from FTESC modules.
- Added 16 VESC UART/CAN tests. Fresh REA clone: **148 tests passed, 0 failures**; `compileall` passed.
- Flipsky's official [FT ESC vs FSESC](https://flipsky.net/blogs/vesc-tool/differences-between-ft-esc-and-fsesc) article and its [20 November 2026 Gateway explainer](https://flipsky.net/blogs/vesc-tool/what-is-a-can-gateway) confirm the two families require different tools/gateways.
- Recalibrated the whole-product estimate to **72%**. The earlier 90–92% figures measured too narrow an offline-codec milestone and are no longer used as the project-completion score.

## Remaining blockers

1. The V1.7 TopFlow resource identity is resolved; exact device/SKU mapping and target firmware/configuration-marker compatibility remain open.
2. The V1.7 native CAN prefix is now proven as `10 | canId | INFO`. Gateway behavior and response correlation still need independent evidence; see [import-resolution proof](WINDOWS_V1_7_CAN_IMPORT_RESOLUTION_2026-12-05.md).
3. Firmware image-container/model compatibility, preflight/device validation, rollback/resume and remaining bootloader transitions remain open. The Windows V1.7 upload size/CRC footer and erase/write ACK/retry loop are independently resolved.
4. The private FTESC web client (serial and Bluetooth, log and replay) is merged and deployed, but has never been run against real hardware; there is no VESC screen.
5. Runtime BLE MTU, effective timing and recovery, full function-level V1.6 PE comparison and hardware validation remain open. Windows V1.7's final GATT call, write mode and notification request are now independently resolved; Android V1.6 retains its separately scoped mode/CCCD and parser evidence.


## VESC UART stream decoder — 2026-11-22

- Added `scripts/vesc_stream.py`, an incremental offline decoder for VESC 0x02/0x03/0x04 frames.
- Handles fragmented and concatenated frames, leading noise, CRC/terminator failures, configurable INFO-length limits and byte-wise resynchronization.
- Added 7 tests covering fragmentation, concatenation, noise, CRC recovery, medium/long frames, size limits and reset.
- The VESC/FSESC protocol work package moves from 80% to 85%; weighted total changes from 71.9% to 72.2%, still **72%** when rounded to a whole percent.
- The 7 new tests are committed but pending a fresh CI run; the previously verified baseline remains 148 passing tests.
- No serial/CAN/BLE interface was opened and no ESC command was transmitted.


### V1.7 BLE ingress connection refinement
- Decompiled FtescLowLevelFace constructor FUN_00483910 at connection site around 0x0048456D.
- Confirmed Qt signal/slot connection from BleUart::bleDataRx(QByteArray) (string at 0x0052DF35) to dataRx(QByteArray) (string at 0x0052DF4C).
- This proves byte-array ingress is connected to an application-level receiver. It does not yet prove how that receiver passes bytes into uartPackData or the exact stream parser.
- BLE reverse-engineering sub-workstream: 55% to 60%; whole-product score remains 72.2% (rounded 72%).
- Evidence: constructor assembly ev_48b77f16a200f240b408090beb0e346d37a46411cd19201282043055d8cc9e21; signal xref ev_9c95801b699f876f5f04a72012ccdab2c9a91c1aeafbdd3f494b31e38eb6fd9f; slot xref ev_499d842f955f91515d02843ae36178e872668e44098d657a6a0a195b717f9962; exact method-name inventory ev_63e64d98826b5c804fe70b6c398031928f0f6295d8c6b7c3d8c17038747f8103.


### BLE shared transport refinement — 2026-11-22

- Static callback `FUN_004828D0` (Qt method `bleDataRx`) calls the shared UART receive stream handler `FUN_0049CA30`. BLE therefore reuses the same AA/BB frame parser as UART.
- Shared send slot `FUN_00481850` routes the same framed byte array into `FUN_004050C0` when BLE is connected; `FUN_004050C0` slices at a fixed 20-byte stride and feeds an asynchronous queue.
- This advances only the BLE static reverse-engineering sub-workstream from 60% to 75%. Whole-product score remains **72.2%**; the UI/live transport work package remains 20% and hardware validation remains 0%.
- At this historical checkpoint the final Qt dispatch, write mode and CCCD value were unresolved. The [2026-12-05 Windows import proof](WINDOWS_V1_7_BLE_IMPORT_RESOLUTION_2026-12-05.md) closes those three gaps independently; negotiated ATT MTU remains unmeasured.
- See [BLE_TRANSPORT_SHARED_PARSER_AND_CHUNKING.md](BLE_TRANSPORT_SHARED_PARSER_AND_CHUNKING.md).


### CI verification update — 2026-11-22

- GitHub Actions run [#156](https://github.com/Estcool9/flipsky-esc-protocol-analysis/actions/runs/45012582295) completed successfully on commit `1e11a0d86585e58c64cfa7f89e32df17a2414b05`.
- Restore step: 25/25 compressed research payloads restored; parameter-catalog regeneration matched; profile regeneration matched (19 profiles, 1,135 ordered values, 17 omitted values).
- Offline test suite: **159 passed, 0 failed**; Python `compileall` passed.
- Fixed VESC stream resynchronization when a corrupt frame's `0x03` terminator is mistaken for the start of a medium frame. The decoder now searches for a later complete CRC- and terminator-valid candidate before preserving the apparent incomplete prefix.
- CI no longer compares the stale checked-in generated `profile-order-summary.json`; it validates the regenerated summary's profile/value/omission counts. The stale summary snapshot was removed.
- Reproducibility/tests/CI work package: 95% → 100%. New total: **79.9 / 110 = 72.64% ≈ 72.6%**.


### BLE GATT write-call narrowing — 2026-11-22

- Recovered the queue-pump indirect call at `0x00404FEC`: BLE service object in ECX, characteristic-like object, queued QByteArray and third argument integer `1`.
- **Historical interpretation superseded 2026-12-05:** `0x00B5A1D0` was treated as protected Enigma code. It is an unbound import-name RVA, naming Qt `writeCharacteristic(..., WriteMode)` through IAT `0x00F590E0`. The observed argument `1` therefore establishes `WriteWithoutResponse` in this exact Windows V1.7 client; see [the corrected proof](WINDOWS_V1_7_BLE_IMPORT_RESOLUTION_2026-12-05.md).
- BLE static sub-workstream advances 75% → 80%; the whole-product score remains 72.6%. These historical estimates are retained; the then-open write-mode question was resolved by the later import proof.
- Evidence: `ev_c6c574f4a7ccf94925be53eafce0df3c280bdcd98d789a023f7cbfe863da9949`, `ev_090dc82edec65beddd376fa5846a60d42657cb3321d854ee86984a3165050b51`, `ev_7a13690a90241ef5b49b36e0b1b571472b9aa6f90edb1f4d180a109a5eaaf10b`.


## V1.6 Android and Windows static comparison — 2026-11-22

- Four Nextcloud artifacts were transferred to CT 107 in read-only copies; source and destination SHA-256 values match. APK: `26404ff6467971ff7c0fedbe1f326c6b0ccb5722571b7309d9913818960b4d7e`; Windows 2026-09-12: `051d57a776782ae8daaeaa45179f9b568f7e89b4a78ab8dd8e558ecd3e53b968`; 2026-08-06: `94cfd851a5ccce38b8c42c9f154128e10fa2906ce9efc9cddfa39c4a00361a03`; 2025-10-14: `1dc93bd84f4dab1a3ee7b3946fa0522c78fc870227523d8d5fe6d6e187ea2b07`.
- APK inventory: 149 occurrences / 148 artifact nodes; no integrity contradictions. Both ARM64 and ARMv7 Flipsky native libraries and Qt5Bluetooth libraries were extracted and hash-verified.
- The APK manifest identifies Qt Android 5, version 1.6, minSdk 21, targetSdk 28. It declares `debuggable=true` and exported `com.ftesc.VForegroundService`; implementation remains unresolved.
- ARM64 Flipsky library symbol map identifies `BleUart` QML type, scan/connect/write/receive/descriptor callbacks, `FtescLowLevelFace` transport, UART packing, firmware/bootloader, setup table and CAN firmware identity functions.
- Qt Android bridge maps writeType 1 to Android WRITE_TYPE_DEFAULT and writeType 2 to WRITE_TYPE_NO_RESPONSE; requestMtu(512) is attempted, with fallback to MTU 23. Queued jobs use a 3-second timeout. These are backend semantics, not proof of app-selected runtime values.
- All three Windows V1.6 builds and V1.7 return the same targeted BLE/FTESC symbol markers. V1.6 2025-10-14 additionally returns a Qt Win32 private writeCharacteristic symbol in the same targeted scan; this is a string-level delta only.
- Windows import tables remain partial due ambiguous/non-contiguous mapping. V1.6 binary comparison sub-workstream: 0% → 25%; BLE static sub-workstream: 80% → 85%.
- Whole-product score remains **72.6%** (79.9 / 110); no UI/live transport or hardware validation has been added.
- See [ANDROID_V1_6_NATIVE_BLE_REVERSE_ENGINEERED.md](ANDROID_V1_6_NATIVE_BLE_REVERSE_ENGINEERED.md) and [LOCAL_QWEN_OPENWEBUI_AGENT_ARCHITECTURE.md](LOCAL_QWEN_OPENWEBUI_AGENT_ARCHITECTURE.md).


## Android V1.6 BLE transport closure — 2026-11-22

- Direct native app disassembly proves `BleUart::writeData` uses a fixed `0x14` (20-byte) stride and `QByteArray::mid` fragments.
- Direct call site `BleUart::sendNextPacket` places C++ `QLowEnergyService::WriteMode=1` in the third argument and calls `writeCharacteristic`; for Qt 5.15 this is `WriteWithoutResponse`.
- Direct service-state code resolves CCCD UUID `0x2902`, converts literal `0100` into bytes `01 00`, and writes that descriptor. This enables notifications, not indications.
- RX callback `BleUart::updateData` routes to `BleUart::dataRx` signal; `FtescLowLevelFace::bleDataRx` copies input and invokes `uartPackData::uartPackDataHandle(QByteArray)`, the shared FTESC stream parser. Exact QObject constructor connect edge is still open.
- Android/BLE static sub-workstream: 90% → 95% after ARM64 and ARMv7 independently confirm 20-byte chunking, WriteWithoutResponse and common parser routing. The Windows V1.7 final write target was still unresolved at this checkpoint; the 2026-12-05 original-import proof now establishes it independently, without using Android as a substitute.
- Whole-product score stays **72.6%** (79.9 / 110). Negotiated MTU, live notification behavior, retries/reconnect, app-version differences and hardware validation remain unverified.


## Android ARMv7 cross-ABI confirmation — 2026-11-22

- ARMv7 `BleUart::writeData` sets the chunk stride to `0x14` (20) and calls `QByteArray::mid` in a loop.
- ARMv7 `BleUart::sendNextPacket` sets C++ `WriteMode=1` and directly calls Qt `writeCharacteristic`; this is `WriteWithoutResponse`.
- ARMv7 `serviceStateChanged` constructs descriptor `0x2902`, calls `QByteArray::fromHex` and then `writeDescriptor`. A unique `0100` literal exists in the ARMv7 image, but its direct cross-reference to the method was not recovered; ARM64 already directly proves the `01 00` payload.
- ARMv7 `FtescLowLevelFace::bleDataRx` resolves to `QByteArray` copy then `uartPackData::uartPackDataHandle`, independently confirming the common parser route.
- Android/BLE static workstream: 90% → 95%. Exact Android QObject signal/slot connection, runtime MTU/link outcomes and hardware validation remain open. The Windows V1.7 write-edge gap listed here historically was independently closed on 2026-12-05.
- Whole-product score remains **72.6%** (79.9 / 110).


## V1.6 Android QML, ValueSetup and firmware resources — 2026-11-22

- Recovered all four application-owned Qt RCC collections from ARM64 `qInitResources_*` tables: QML (28 files), FTESC XML (24 files), firmware (31 resource entries) and icons (18 files). All 101 direct files were extracted, with zero decode errors.
- QML application map includes main BLE/connect, real-time telemetry, motor setup, signal input/calibration (UART/PPM/ADC/PAS), CAN master/slave and firmware update screens.
- `main.qml` instantiates `UartComm` and separate motor, signal and firmware `ValueSetups`; after ESC ID ACK, motor setup is requested then signal setup with 500 ms ACK wait intervals. Custom XML load/save is supported.
- `ValueSetters.qml` maps metadata types to double, integer, enum, long-enum and short-enum editor components.
- FTESC control setup resource grows 24 → 69 sequence entries from version 1.0 to 1.6. V1.6 motor official table has 94 metadata values but 93 ordered serialized values; `motor_rated_current` is not in `ValueSeque`. Do not serialize metadata-only fields automatically.
- Firmware resource group has 31 entries / 17 unique images, each 165,880 bytes. All 17 have a first vector word in SRAM and a reset vector `0x08009019`, consistent with a Cortex-M flash image near `0x08009000`; exact MCU/model and protection format remain unknown.
- Static firmware UI/API map: `qmlfirmwareList`, `qmlfirmwareData`, master-only update restriction, bootloader warning, erase-before-write call, 150 Kbyte error-message wording and result codes -1..-8. **Corrected 2026-12-05:** both file-selection paths converge on a native limit of 200,600 bytes; see the instruction-backed Android firmware state-machine report.
- Android static UI/resource reconstruction sub-workstream: **80%**. Remaining: resolve every QML/native binding, runtime editor behavior, full firmware image mapping/protection, Qt signal-slot edge and compare against Windows desktop.
- Overall weighted product estimate unchanged: **72.6%** (79.9 / 110). No desktop UI implementation or hardware validation is claimed.
- Detailed report: [ANDROID_V1_6_QML_VALUESETUPS_AND_FIRMWARE_RESOURCES.md](ANDROID_V1_6_QML_VALUESETUPS_AND_FIRMWARE_RESOURCES.md).
- No APK/native code execution, handset access, BLE/GATT operation, UART/CAN transmission or firmware flashing was performed.


### ValueSetup serializer cross-check — 2026-11-22

- Compared the embedded V1.6 ControlSetup and MotorSetup official XML metadata against the repository's existing typed serializer branches.
- All 69 control and 93 ordered official motor entries have supported `valType`/`valueTET` combinations; no missing required `valueTET`/scale metadata or unsupported pair was observed.
- Observed type pairs: Control `(2,1)=7, (4,1)=19, (1,9)=33, (2,3)=1, (1,7)=3, (6,1)=3, (7,1)=3`; Motor `(4,1)=9, (1,9)=61, (2,5)=1, (1,7)=13, (2,1)=9`.
- In both V1.6 files, Values XML child order differs from ValueSeque; the existing encoder's explicit `ValueSeque`-ordered design is therefore essential. This is metadata compatibility evidence, not a live ESC round-trip.


### Latest repository CI — 2026-11-22

- GitHub Actions [run #195](https://github.com/Estcool9/flipsky-esc-protocol-analysis/actions/runs/45018768452) completed successfully on `5d6f2940999ddc2b59b5b33a9f79a3eb1b0af713`.
- **159 tests passed, 0 failed**; deterministic catalog/profile restore and regeneration and Python `compileall` passed.
- The Android resource reconstruction was documentation-only; the whole-project score remains **72.6%** (79.9 / 110).


## Native V1.6 ValueSetup codec and firmware authorization/write pipeline — 2026-11-22

- Native ValueSetups::configValueStreamXml explicitly compares XML ValueSeque, clears the native list at object+0x28, reads each child seque and appends the ID to QList<QString>. Clustering is parsed into a different list at +0x30.
- valueArralize appends the caller-selected big-endian U32 marker and iterates the ValueSeque list; valueDeArralize validates the marker then iterates the same list. This closes the native XML-order → wire-order proof.
- The nine valueTET dispatch cases and both directions were mapped: integer, scaled integer and DA32. **The broad IEEE-754 and negative-zero claims from this checkpoint are superseded by the [5 December DA32 proof](DA32_NATIVE_CONTRACT_2026-12-05.md):** DA32 is constructed arithmetically, encodes −0 as +0, and preserves a received −0 sign. The strict offline codec supports zero and finite normal binary32 values; special/subnormal classes are explicitly rejected. Integer byte order and scaled ties-away-from-zero results remain unchanged.
- **Historical ACK interpretation superseded 2026-12-05:** the Android V1.6 preflight sends TEA-derived data through CMD `0x22`, but its response is `writeEncryptSuccess(bool)`, not `ftescMotorSignalSecretKeyCheckAck(int)`. The callback stores the boolean and quits; the caller checks timer activity without re-reading it. The integer ACK-equals-zero rule belongs to configuration CMD `0x1C`. See [the corrected Android state machine](ANDROID_V1_6_FIRMWARE_STATE_MACHINE_2026-12-05.md); no device-acceptance conclusion or key material is added.
- Separate firmware erase 0x16 waits up to 20 s for its response; write 0x18 applies a repeating 256-byte XOR lookup transform and sends 240-byte max chunks. A per-block helper makes three total attempts, retrying on -10 and returning -20 after exhaustion. The XOR table and TEA key values are intentionally not reproduced.
- Android V1.6 firmware static reverse-engineering sub-workstream: 75%. Exact device-side challenge semantics, key provisioning/model compatibility, complete write/ACK schema, integrity/recovery and hardware behavior remain open. Firmware package score in the weighted product table remains 55%; overall project estimate remains 72.6% (79.9 / 110).
- Detailed report: [ANDROID_V1_6_NATIVE_VALUESETUP_FIRMWARE_CODEC.md](ANDROID_V1_6_NATIVE_VALUESETUP_FIRMWARE_CODEC.md).
- GitHub Actions [run #199](https://github.com/Estcool9/flipsky-esc-protocol-analysis/actions/runs/45022553516) passed 162 tests, 0 failures; catalog/profile regeneration and Python compileall passed. Follow-on doc commit [run #200](https://github.com/Estcool9/flipsky-esc-protocol-analysis/actions/runs/45022704143) is also green.
- No APK execution, handset, BLE/GATT, UART/CAN, ESC or bootloader operation was performed.


## Windows V1.6/V1.7 static comparison — 2026-11-22

- Ghidra 12.2 targeted string inventories now cover all three Windows V1.6 builds (2025-10-14, 2026-08-06, 2026-09-12) and V1.7 (2026-10-29); the same BLE UART, FTESC firmware erase/write/bootloader, CAN, uartPackData and Qt BLE writeCharacteristic marker families appear in all four.
- V1.7 additionally exposes the strings `isBootloader:`, `Switch to Firmware Update: bootloader target selected:` and `Warning: Bootloader CAN ID` in the targeted search. These are UI/state labels, not yet proven state transitions.
- Rizin cross-checks the `uartPackData` string-loading stubs at V1.6 `0x004b74bc` and V1.7 `0x004bdd7c`; each calls a six-byte Ghidra-recognized indirect thunk. The real transport function behind the global dispatch remains unresolved.
- This is a marker-level comparison only; the V1.6-to-V1.7 function-level diff remains open. No codec changes or tests were warranted from string metadata alone.
- Detailed evidence: [WINDOWS_V1_6_V1_7_STATIC_COMPARISON.md](WINDOWS_V1_6_V1_7_STATIC_COMPARISON.md).
- Weighted project progress remains **72.6% (79.9 / 110)**; no desktop, live transport, firmware recovery or hardware-validation milestone was completed.





## Windows V1.6 UART frame/parser comparison — 2026-11-22

- Recovered V1.6 Windows frame builder `FUN_00496010`, candidate parser `FUN_00496280` and incremental stream handler `FUN_00496480` in the 2026-09-12 PE.
- Mapped the class dispatcher and two receive wrappers: serial/device read loop `FUN_00480ED0`; QByteArray input wrapper `FUN_00482750`; `FUN_00481860` tail-jumps to the frame builder.
- Confirmed matching function roles with V1.7 `0x0049C5C0`, `0x0049C830` and `0x0049CA30`. See [WINDOWS_V1_6_UART_FRAME_PARSER.md](WINDOWS_V1_6_UART_FRAME_PARSER.md).
- Python decoder now checks the terminal byte before CRC to match native validation precedence; a regression test was added. The actual wire acceptance behavior was already aligned.
- The V1.6 per-instance max-payload initializer and exact Qt method-index/string-table mapping remain open. No transport or hardware test was performed; overall weighted progress remains **72.6%**.


## Windows V1.6 UartComm metadata and firmware dispatch — 2026-11-22

- Decoded the full V1.6 `UartComm` Qt metadata table: 50 methods, 19 signals and 31 slots/invokable methods, including exact firmware/CAN method names and handler indexes.
- Linked firmware request wrappers to the common `sendDataToESC(QByteArray&)` signal. Erase builds a four-byte big-endian argument; boot-mode sends an empty QByteArray; firmware-write passes the original QByteArray after a debug trace (observed XOR is not an in-place payload transform).
- Mapped firmware response/ACK signal names, but numeric command IDs, full ACK layouts, retry/timeouts and the downstream bootloader state machine remain open. See [WINDOWS_V1_6_UARTCOMM_QTMETAOBJECT.md](WINDOWS_V1_6_UARTCOMM_QTMETAOBJECT.md).
- V1.6 comparison sub-workstream advances from 45% to 55%; whole-product weighted progress remains **72.6% (79.9 / 110)**.


## V1.6 UartComm firmware/CAN request byte map — 2026-11-22

- Confirmed the actual INFO command byte emitted by firmware-related methods: `0x11` firmware-version request, `0x16` erase + 4-byte BE integer, `0x18` write + supplied block bytes, `0x13` boot-mode request, `0x21` UUID request, `0x22` MCU encryption helper output (protected/unresolved).
- Confirmed CAN discovery `ftescObtainIdOverCan` emits CMD `0x01` with no DATA after a 200-count throttle (unit unknown).
- Reconstructed `ftescIdentifyMotorOverCan` CMD `0x0F` DATA field order/widths and native conversions. Corrected the existing offline builder to truncate its fourth float argument toward zero, while its third float argument is scaled ×100 and rounded half-away-from-zero.
- V1.6 comparison sub-workstream advances **55% → 60%**; overall weighted project score remains **72.6% (79.9 / 110)**. Detailed report: [WINDOWS_V1_6_UARTCOMM_QTMETAOBJECT.md](WINDOWS_V1_6_UARTCOMM_QTMETAOBJECT.md).

### Latest GitHub Actions verification — run #298
- Head commit: `11f84a486cb468dd0e68ae9d46d9d4b687e84d07`.
- Job `verify`: success; **177 tests passed, 0 failed**. CMD1C wrong-marker, second-block preservation and exact-length failure tests passed; artifact restoration, catalog/profile regeneration and Python compileall passed.
- Run: https://github.com/Estcool9/flipsky-esc-protocol-analysis/actions/runs/45056404675


## V1.6 UART response dispatcher mapped to Qt signals — 2026-11-22

- Decompiled `uartPackHandle` / `FUN_004948d0`; mapped 19 recognized INFO command branches to the matching `UartComm` signal wrappers by reading their `QMetaObject::activate` method indexes.
- Confirmed firmware ACK links for version (`0x11`), erase (`0x16`), block-write (`0x18`), UUID (`0x21`) and MCU-encrypt status (`0x22`); CAN/ID-list responses (`0x01`, `0x1E`); motor-signal read/setup (`0x09`, `0x0A`, `0x1B`); PPM/ADC (`0x0D`, `0x0E`); motor-identification (`0x0F`); terminal/sample print (`0x14`, `0x24`); and IMU calibration (`0x29`).
- Exact Qt signal indexes and remaining schema gaps are recorded in [WINDOWS_V1_6_UART_RESPONSE_DISPATCH.md](WINDOWS_V1_6_UART_RESPONSE_DISPATCH.md). This is a command-to-signal map, not complete byte-level decoders for every response.
- V1.6 comparison sub-workstream advances **60% → 65%**. Whole-product weighted progress remains **72.6% (79.9 / 110)**.


## V1.6 separate motor/setup response codecs — 2026-11-22

- Recovered the V1.6 CMD `0x09` single-profile response with marker `0xD2C6EF10` and CMD `0x0A` single-profile response with marker `0x4879187D`.
- Confirmed both validate the expected marker, then traverse the configured ValueSeque and decode each property using the same native value families as the existing profile decoder; marker mismatch emits `Invalid SecretKey`.
- Added offline decoders `parse_v16_motor_setup_response()` and `parse_v16_motor_signal_setup_response()` plus tests for both markers, typed values and mismatch handling. Trailing bytes are preserved.
- GitHub Actions #266: **167 tests passed, 0 failed**, compileall and artifact/catalog/profile regeneration passed.
- V1.6 comparison sub-workstream advances **65% → 70%**; overall weighted progress remains **72.6% (79.9 / 110)**.


## V1.6 master/slave ID enumeration codec — 2026-11-22

- Confirmed official CMD `0x1E` response layout: D0 master MCU ID; D1 onward slave MCU IDs. The native Windows handler iterates each DATA byte into its `ftescGetIDResAck(QVector<int>,bool)` signal vector.
- Added `EscIdEnumerationResponse` / `parse_esc_id_enumeration_response()` with raw-byte preservation and tests for master/slave split, empty vector and command validation. The secondary Qt boolean remains uninterpreted.
- CMD `0x01` also constructs a raw ID byte vector in the Windows handler but is absent from the official V1.6 command table, so remains unclassified.
- V1.6 comparison sub-workstream: **70% → 75%**; overall weighted progress remains **72.6% (79.9 / 110)**.


## V1.6 ID response vectors — 2026-11-22

- CMD `0x1E` offline decoder exposes the documented master ID and slave ID list; raw bytes are retained and the secondary Qt boolean is not guessed.
- CMD `0x01` offline decoder preserves the native byte-vector as raw integer values only; its semantics are not documented in the official V1.6 command table.
- GitHub Actions run #284: **172 tests passed, 0 failed**, including both CMD01 preservation tests; artifact/catalog/profile regeneration and compileall passed.
- V1.6 comparison sub-workstream advances **75% → 78%**; overall weighted progress remains **72.6% (79.9 / 110)**.


## V1.6 native numeric-reader parity — 2026-11-22

- Inspected V1.6 byte readers `FUN_00496d80`, `FUN_00496dc0`, `FUN_00496e00`, `FUN_00496e50`, `FUN_00496ea0` and `FUN_00496f00`, plus signed scaled wrappers `FUN_00496f60` (S32/divisor) and `FUN_00496f90` (S16/divisor).
- Confirmed big-endian construction, caller-selected signedness and exact PPM/ADC/IMU scales; no numeric decoder code change was needed.
- Corrected CMD14 offline text parsing to stop at the first NUL like the native C-string path; CMD24 continues to preserve its full QByteArray. Added signed IMU regression coverage.
- Detailed report: [WINDOWS_V1_6_NUMERIC_READERS.md](WINDOWS_V1_6_NUMERIC_READERS.md).
- V1.6 static comparison advances **78% → 82%**; overall weighted progress remains **72.6% (79.9 / 110)**.


## V1.6 CMD1C combined profile status and exact length validation — 2026-11-22

- Recovered `FUN_00497800` as a QByteArray-size accessor returning the object length field at `this+0x0C`.
- In the V1.6 CMD1C branch, both marker-prefixed ValueSeque blocks are decoded when their profile objects are configured. Native length validation is `block1_size + block2_size == INFO_length - 9` (one command byte plus two four-byte markers).
- On a bad first/second marker or inconsistent total length, the native signal reports `secret_key_status = -1`; the offline decoder now returns this failure state, retaining the first decoded block when the second marker fails.
- Added three regressions; GitHub Actions #298 passes **177 tests, 0 failures**.
- V1.6 comparison sub-workstream advances **82% → 84%**; weighted whole-product score remains **72.6% (79.9 / 110)**.


## Windows V1.6 protected UUID/MCU helper — three-build static comparison — 2026-11-23

- Re-measured the SHA-256 of all three staged Windows V1.6 PE files on REA: 2025-10-14 `1dc93bd84f4dab1a3ee7b3946fa0522c78fc870227523d8d5fe6d6e187ea2b07`; 2026-08-06 `94cfd851a5ccce38b8c42c9f154128e10fa2906ce9efc9cddfa39c4a00361a03`; 2026-09-12 `051d57a776782ae8daaeaa45179f9b568f7e89b4a78ab8dd8e558ecd3e53b968`.
- `axt` shows exactly two references to the same indirect-call slot in each build: the `writeMcuEncrypt`/CMD22 caller and the UART `CMD21` UUID response dispatcher.
- The slot addresses are build-specific: `0x00B7C178` (2025-10-14), `0x00BD9318` (2026-08-06), `0x00C53318` (2026-09-12). Each slot resolves to a different protected target address; none is treated as a stable cross-version code address.
- Caller-side setup is structurally aligned: CMD22 tag, literal context values 0x10 and 1, and the original method argument pointer are placed before the indirect call. The CMD21 branch resets `this+0x28`, invokes the same slot, then forwards the output byte-array object to a Qt signal wrapper. In the 2026-09-12 binary wrapper method index 1 is `ftescGetUuidAck(QByteArray)`; the 2025 wrapper also uses index 1 but its signal name was not independently re-resolved here.
- This establishes the same static call-graph role across three builds, not the helper algorithm. UUID length/byte order and protected transform semantics remain unknown; Windows behavior is not equated with Android V1.6 TEA.
- Detailed evidence: [WINDOWS_V1_6_UUID_HELPER_CROSS_BUILD.md](WINDOWS_V1_6_UUID_HELPER_CROSS_BUILD.md).
- V1.6 static comparison advances **84% → 85%**; weighted whole-product progress remains **72.6% (79.9 / 110)**.
- Latest CI: run #299, **177 tests passed, 0 failed**, compileall and artifact/catalog/profile steps successful.


### Ghidra target-body validation — V1.6 shared helper — 2026-11-23

- Queried each resolved helper target independently through REA/Ghidra 12.2:
  - `0x0077DA60` (2025-10-14): one-byte recovered body; decompilation reports invalid control-flow/data, implausible I/O/access expressions and terminates at `halt_baddata()`.
  - `0x007DB110` (2026-08-06): one-byte recovered body; pseudocode is limited to an isolated register/memory expression, then `halt_baddata()`.
  - `0x00855110` (2026-09-12): one-byte recovered body; pseudocode contains implausible I/O and calculated memory accesses, then `halt_baddata()`.
- Decompiler text outside those one-byte extents is not treated as a valid native implementation. This documents an analysis/disassembly boundary failure; it does not identify Enigma or another specific protector.
- The helper algorithm stays unresolved; reliable facts remain the two caller roles and CMD21 output QByteArray handoff.
- CI #300: **177 tests passed, 0 failed**; compileall passed.

### Windows V1.6 VirtualProtect call-site comparison — 2026-11-23

- Resolved all statically identified calls to the `VirtualProtect` import stub in each of the three V1.6 builds. Each has the same six call sites and same broad roles:
  1. a paired call/restore around a six-byte region with new protection `0x40` (PAGE_EXECUTE_READWRITE); the caller passes eight fixed addresses inside the current build's `.enigma2` section;
  2. an unclassified indirect/wrapper call whose body boundary is not recovered;
  3. a paired call/restore around a four-byte destination in the dynamic import resolver; the resolver subsequently writes the address returned by `GetProcAddress` into that destination;
  4. a separate call with protection `0x04` (PAGE_READWRITE), not executable, and a size read from an object field at offset `+0x54`.
- These are concrete runtime-protection mechanisms in the packed/runtime support code, but none of the statically traced addresses is proven to be one of the three UUID helper targets in `.rdata`. The import-resolver destination comes from a descriptor field; no equality to the UUID target has been established.
- The helper target therefore remains unresolved. This narrows the protection hypothesis but does not resolve whether another runtime path remaps/reprotects that target.
- V1.6 comparison stays at **85%**; the whole-product weighted score stays **72.6% (79.9 / 110)**. Latest CI #301: **177 tests passed, 0 failed**.
