# Technical roadmap — open-source Flipsky client

## Current accepted snapshot — T1848Z, 5 December 2026

**Partial UI reconstruction now available:** the [five-build frameRealtime map](REALTIME_UI_STATIC_CONTRACT_2026-12-05.md) identifies 90 named fields and their supported setter tuples per build. The independent CFG/ABI reviews preserve explicit unknowns and distinguish UI properties from protocol limits. Parent/layout relationships, handlers, telemetry bindings and replacement-client implementation remain open.


All **20 / 20 principal application images** have measured exports. The [T1848Z corpus](../analysis-data/decompilation-corpus-manifest-20261205T1848Z.json) contains **154,026 / 154,026 verified application body files (100% of the discovered provider inventory)**, with **zero application export failures**. Across 29 application-plus-wrapper observations, there are **184,229 / 184,616 verified files (99.790376%)** and **387 separate wrapper failures**. The 23,136 external rows remain outside that denominator.

The [four-entry Windows continuation](REMAINING_WINDOWS_EXPORT_CLOSURE_2026-12-05.md) preserves 7,178 earlier bodies and changes no denominator, provider profile or address inventory. The [independent review](../reports/REMAINING_WINDOWS_RETRY_INDEPENDENT_REVIEW_2026-12-05.md) reconciles the final measurements. The [quality delta](../analysis-data/pseudocode-warning-audit-delta-20261205T1848Z.json) adds four files and no diagnostic motifs; 41,327 application files still match a diagnostic rule.

This closes the four measured application export failures. Complete function discovery, original-source recovery and semantic equivalence remain unknown. Hardware validation has zero sessions. Readiness on 24 December 2026 is **89.9% (94.2% excluding hardware)**, up from 72.6% on 5 December, as shown in the [generated project scorecard](PROJECT_PROGRESS.md). The [new CAN receive proof](WINDOWS_V1_7_CAN_RECEIVE_ASSOCIATION_2026-12-05.md) scopes host setup-ACK association without proving physical slave identity.


> Current progress presentation: [project dashboard, detailed scorecard and acceptance criteria](PROJECT_PROGRESS.md). Historical readiness estimates remain separate from measured native export coverage.

**Current resource/corpus update:** 2026-12-05. The dated milestones below retain their original scope; the percentage is the historical replacement-readiness estimate.
**Current readiness (24 December 2026): 89.9% (94.2% excluding hardware)**, see [PROJECT_PROGRESS.md](PROJECT_PROGRESS.md).

## Measured corpus work — 5 December 2026

- [x] Reverify all 15 distribution files and define 20 principal application images with explicit provenance.
- [x] Audit the bundled libraries, VFS files and macOS resources outside the principal-image denominator.
- [x] Complete a measured export inventory for all 20 principal images (100% of that explicit image cohort), retaining all discovery/semantic limitations; the initial 21 application deadlines fall to four after the two bounded retries.
- [x] Complete a first bounded retry in copied output directories: 11 additional verified bodies, 15 accepted replacements, two cancelled jobs and one unstarted job kept at baseline.
- [x] Close and measure the final selected retry: six of six accepted, six additional bodies, all 66,179 prior bodies preserved. See [final results](APPLICATION_DEADLINE_RETRY_RESULTS_2026-12-05.md).
- [ ] Investigate the four retained Windows application deadlines and wrapper failure classes from the [remaining-work ledger](../analysis-data/remaining-work-ledger-20261205T1442Z.json), without presenting untried 180-second cases as final failures.
- [x] Independently review retry accounting, with four adverse/valid fixtures and preservation of the historical denominator.
- [x] Audit ELF entry-section placement and overlapping pseudocode diagnostics separately from export success and semantic understanding.
- [x] Independently resolve the three Windows V1.6 UUID/MCU copy contracts and CAN prefix.
- [x] Correct DA32 zero/sign and supported-domain behavior, with native review and all 717 initializer encodings unchanged.
- [ ] Establish a classified semantic/function ownership ledger and source/behavior equivalence; exported bodies alone do not close this work.

The [reconstruction backlog](RECONSTRUCTION_REMAINING_WORK_2026-12-05.md) gives evidence requirements and acceptance criteria for the semantic, runtime and replacement work.

## Phase A — Artifact intake and static reverse engineering

- [x] Inventory and SHA-256 verify the V1.7 PE32 executable.
- [x] Identify native x86 / Qt 5 / C++ / QML architecture and transport modules.
- [x] Inventory Ghidra 12.2 and Rizin 0.9.1 tools on REA.
- [x] Map key Qt meta-objects, signals/slots and static meta-call indexes.
- [x] Map the main UART receive and transmit paths.
- [x] Trace the UartComm transmit path and correct the older CMD 0x10 negative finding: the exact V1.7 original import table proves `QByteArray::prepend(canId)` then `prepend(0x10)`, producing `10 | canId | INFO`.
- [x] Add a generic bounded Zlib/XML resource scanner and regression tests.
- [ ] Finish QML resource tree and all remaining UI/property dynamic behaviour.
- [x] Inventory the complete Nextcloud Software tree and identify three dated V1.6 Windows builds plus Android BLE and macOS V1.6 packages.
- [x] Stage the three V1.6 Windows EXEs and BLE APK; verify SHA-256 before/after transfer.
- [x] Acquire all 15 supplied Windows/Android/macOS distributions, verify their full identities after transfer and record the duplicate root-level V1.7 occurrence.
- [x] Compare all nine Windows XML sets and all three Mac executables with per-build identities and explicit semantic limits.
- [x] Perform first-pass PE32 identity and BLE/FTESC marker comparison across all V1.6 EXEs and V1.7.
- [ ] Complete function-level V1.6-to-V1.7 comparison with per-build import provenance. The selected V1.7 CAN/BLE slots are resolved; their former protected-function interpretation was an import-name RVA error.

## Phase B — FTESC protocol reconstruction

- [x] Recover AA/BB UART framing, payload length semantics, CRC-16/MODBUS and DD terminator.
- [x] Implement frame decoding, encoder and incremental receive stream/resynchronization tests.
- [x] Map the majority of V1.7 request builders and response dispatch/ACK signals.
- [x] Implement offline request/response codecs for discovered control, identity, telemetry, setup and string operations.
- [x] Recover typed setup value serialization and response decoding for observed types.
- [x] Extract 19 unique ValueSetup resources and generate reproducible catalogs and ValueSeque order files.
- [x] Bind the V1.7 TopFlow Qt name to the recovered 62-parameter XML and publish all 24 named profile occurrences for the 19 existing XML bodies.
- [ ] Resolve exact model/SKU, target-firmware and configuration-marker selection for those named profiles.
- [ ] Validate all V1.7 command response layouts against passive captures.
- [ ] Resolve remaining V1.7 request-schema and unknown command cases.

## Phase C — CAN, BLE and gateway behaviour

- [x] Implement and test FTESC direct CAN V1.4 ID, CRC and periodic telemetry decoders.
- [x] Document the V1.4 PDF ambiguities around brake IDs, status cadence and 0x0D parser widths.
- [x] Map the V1.7 CAN target UI state, ID discovery and request call sites.
- [x] Trace the standard V1.7 UartComm helper calls with canId then 0x10; the older unchanged-INFO claim is superseded.
- [x] Prove `[0x10, slave_id, INFO]` through native Qt prepend calls on macOS V1.4, V1.5 and V1.6.
- [x] Prove the V1.7 native prefix `10 | canId | INFO` through the preserved import table and both prepend branches.
- [ ] Validate the subsequent Gateway/slave response path and correlation.
- [ ] Recover slave response correlation and error/time-out mapping.
- [x] Recover the V1.7 BLE UART service, TX and RX UUIDs from the native `BleUart` constructor.
- [x] Map BLE controller/service signal registration, service discovery, characteristic-change callback and missing-characteristic paths.
- [x] Confirm constructor connection from BleUart::bleDataRx(QByteArray) to app-level dataRx(QByteArray) receiver.
- [x] Locate the CCCD descriptor UUID `0x2902` lookup in the service-state handler.
- [x] Prove FFF0/FFF2/FFF1 roles, WriteWithoutResponse, CCCD 0100 and 20-byte application chunks on all three macOS artifacts; preserve V1.6's changed sendNextPacket path.
- [x] Resolve the Windows V1.7 native `writeData` / `sendNextPacket` → `QLowEnergyService::writeCharacteristic` import and its `WriteWithoutResponse` argument, independently of Android/macOS.
- [x] Resolve the Windows V1.7 RX FFF1 CCCD `0x2902` write of bytes `01 00`, and reverify the at-most-20-byte application slices. See [the original-import proof](WINDOWS_V1_7_BLE_IMPORT_RESOLUTION_2026-12-05.md).
- [ ] Measure negotiated ATT MTU, effective queue timing, notification outcomes, reconnect and error recovery with authorized captures; application slice size is not an MTU measurement.
- [ ] Implement the version-scoped FTESC BLE transport using the recovered GATT and framing contracts, then validate its behavior against captures.

## Phase D — VESC/FSESC parallel protocol profile

- [x] Read all four user-supplied Flipsky VESC UART/CAN V1.0 PDFs (English and Chinese).
- [x] Cross-check UART framing/CRC/command IDs against pinned VESC Tool source.
- [x] Cross-check direct CAN command IDs and identifier composition against pinned VESC firmware.
- [x] Add `scripts/vesc_uart.py` and tests for 02/03/04 framing and VESC CRC.
- [x] Add `scripts/vesc_can.py` and tests for VESC target/command ID layout and basic scaling.
- [x] Add `scripts/vesc_stream.py` for incremental VESC UART decoding, fragmentation, concatenation and resynchronization.
- [x] Add explicit adapter-family matrix: FTESC NON-VESC vs FSESC VESC.
- [ ] Expand VESC GET_VALUES response decoder and firmware-version compatibility profiles.
- [x] Verify VESC stream regressions and explicit capture-family integration in merged PR #1, followed by the 204-test corpus CI in merged PR #2.
- [ ] Add version negotiation and explicit user-selected protocol-profile UX; never infer protocol from brand alone.
- [ ] Decide whether the open-source app will implement only the documented Flipsky V3.00 profile or multiple VESC firmware generations.

## Phase E — Firmware update and security state machine

- [x] Record the V1.7 UUID/TEA preflight trace and its remaining key-direction/device-validation questions; keep Android findings scoped separately.
- [x] Recover the 240-byte block payload builder and XOR transform.
- [x] Implement offline firmware erase/write and block helpers; these do not perform authorization or transport.
- [x] Resolve the Windows V1.7 image suffix `LEN_BE32 || CRC16_MODBUS(IMAGE)_BE16`, appended before 240-byte chunking and XOR; erase uses the original size.
- [x] Resolve Windows V1.7 erase/write boolean ACK mapping, the 20-second erase wait and 2-second block wait, with three total attempts only on timeout. See [the independent Windows proof](WINDOWS_V1_7_FIRMWARE_STREAM_2026-12-05.md).
- [ ] Complete the remaining bootloader entry, preflight/device-validation, failure recovery and resume transitions.
- [ ] Identify the firmware image container/model mapping and device-side integrity/authentication checks; the client upload size/CRC footer is now resolved.
- [ ] Complete static analysis of device-side firmware challenge semantics, key provisioning, full write/ACK frame fields, integrity checks and recovery; keep TEA/XOR secrets out of public artifacts.
- [ ] Validate against an authorized firmware image in a safe, isolated test plan; do not flash during protocol discovery.
- [ ] Add safe recovery/abort states to the replacement application before any firmware UI is enabled.

## Phase F — Open-source application implementation

> 24 December 2026: the private FTESC web client (serial and Bluetooth, log and replay) is merged and deployed, but has never been run against real hardware; there is no VESC screen. The unchecked items below are the earlier open-source desktop plan.

- [x] Define a separate protocol-adapter boundary and document family selection rules.
- [ ] Build desktop app shell and project structure (Qt/PySide or another explicitly chosen stack).
- [ ] Implement serial-port discovery and connection state as a read-only first milestone.
- [ ] Implement passive receive/telemetry display with raw-frame logging and replay.
- [ ] Implement configuration views backed by FTESC ValueSetup metadata and explicit ValueSeque ordering.
- [ ] Implement CAN topology / slave list after gateway routing is resolved.
- [ ] Implement BLE against each supported build's established write mode, CCCD request, application slicing and stream parser; validate runtime MTU, notification/reassembly and recovery behavior separately.
- [ ] Implement firmware update UI only after the full state machine and recovery path are validated.
- [ ] Match the essential Flipsky ESC Tool V1.7 functionality without copying proprietary UI assets or source.

## Phase G — Reproducibility and validation

- [x] Use content hashes and manifests for binary/resource identity.
- [x] Restore large data artifacts from gzip/Base64 payloads.
- [x] Regenerate parameter and profile catalogs deterministically.
- [x] Add GitHub Actions for artifact restore, regeneration compare, unit tests and compileall.
- [x] Maintain tests for FTESC framing, stream recovery, requests, responses, setup serializer, firmware blocks, direct CAN, generic XML scanning and VESC UART/CAN.
- [x] Fresh REA clone test run: **148 passed, 0 failed** (earlier baseline).
- [x] GitHub Actions run #156: 159 passed, 0 failed, 25/25 research payloads restored, parameter catalog/profile exports regenerated deterministically, and Python compileall passed.
- [x] GitHub Actions run #199 after native ValueSetup boundary tests: 162 passed, 0 failed; catalog/profile regeneration and Python compileall passed. Documentation follow-on run #200 also green.
- [ ] Add protocol capture replay fixtures from authorized passive traces.
- [ ] Build a benign fake-ESC simulator for read-only responses.
- [ ] Perform a staged bench test with a known ESC model, firmware and mechanically safe configuration.
- [ ] Document hardware validation for each model/version; do not extrapolate between SKUs.

## Future generic reverse-engineering workflow

- [x] Add [RE_WORKFLOW.md](RE_WORKFLOW.md) covering intake, triage, Ghidra/Rizin, Qt metadata, bounded extraction, evidence discipline, tests and GitHub hygiene.
- [x] Add a generic compressed XML scanner for future Qt/resource-heavy programs.
- [ ] Add a reusable blank project-template generator for artifact inventory, evidence ledger and checkpoint files.
- [x] Add [NEXTCLOUD_SOFTWARE_INVENTORY.md](NEXTCLOUD_SOFTWARE_INVENTORY.md) and [TOOLING_AUDIT.md](TOOLING_AUDIT.md) for source/tool tracking.

## Current blockers

1. **TopFlow:** Qt name-to-XML binding is complete for V1.7. Exact SKU, target firmware and marker behavior remain open.
2. **CAN target path:** the V1.7 prefix bytes are now statically proven through original Qt imports. Gateway behavior, response correlation and runtime validation remain open. See [the Windows proof](WINDOWS_V1_7_CAN_IMPORT_RESOLUTION_2026-12-05.md).
3. **Firmware update:** Windows V1.7's upload suffix and erase/write ACK/retry path are resolved. Preflight/device-side validation, image-container compatibility and recovery remain incomplete.
4. **Client:** the private FTESC web client (serial and Bluetooth, log and replay) is merged and deployed, but has never been run against real hardware; there is no VESC screen.
5. **BLE:** Windows V1.7's final write import, `WriteWithoutResponse` mode, RX CCCD `01 00` request and 20-byte application slicing are independently established. Android V1.6 and the three Mac artifacts retain their own evidence. Negotiated ATT MTU, effective timing, retry/reconnect and live outcomes remain unverified.
6. **Hardware:** no live controller validation has occurred.
7. **V1.6 binary comparison / Android BLE cross-check:** all four artifacts are staged and hash-verified; Android QML/FTESC/firmware resource collections are extracted; both Android ABIs prove 20-byte chunking, WriteWithoutResponse and shared parser routing. Windows marker-level comparison is complete, but full function-level PE diffs remain open. The selected V1.7 import proofs do not establish another build's behavior.

## Safety boundary

All current protocol encoders and decoders are offline. No UART, CAN or BLE interface has been opened. No ESC control command or firmware update was transmitted.


## 2026-11-22 — BLE shared parser / transmit chunker static closure

- [x] Confirmed the native `bleDataRx` callback calls the common AA/BB receive stream handler `FUN_0049CA30`.
- [x] Confirmed the shared lower-level sender routes the same framed byte array into the BLE branch when BLE is connected.
- [x] Recovered the BLE branch's fixed 20-byte application chunk stride and asynchronous queue pump.
- [x] The then-open Windows V1.7 final `writeCharacteristic` call, write mode and CCCD value were resolved on 2026-12-05 through the original import table; negotiated ATT MTU and passive trace remain outstanding.
- Static BLE workstream: 60% → 80%; whole-product score remains 72.6%.


## 2026-11-22 — CI closure and VESC stream resynchronization

- [x] Fix the ambiguous-prefix case where a corrupted frame terminator `0x03` can be parsed as a medium-frame start and mask the following valid frame.
- [x] Validate later candidate frames only after full declared length, CRC and end-marker checks; retain incomplete input when no later valid candidate exists.
- [x] Pass GitHub Actions run #156: 159 unit tests, deterministic source restores/catalog/profile generation and compileall.
- [x] Raise reproducibility/tests/CI work package from 95% to 100%.
- New weighted progress: **79.9 / 110 = 72.64% ≈ 72.6% (73% rounded)**.


### BLE final-write narrowing — 2026-11-22

- [x] Identify an indirect call candidate at `0x00404FEC` with arguments shaped like `QLowEnergyService::writeCharacteristic(characteristic, QByteArray, WriteMode)`.
- [x] **Historical premise superseded 2026-12-05:** `0x00B5A1D0` is an unbound import-name RVA, not the protected function previously assumed. IAT `0x00F590E0` resolves the Qt call and argument `1` establishes `WriteWithoutResponse`; see [the Windows BLE proof](WINDOWS_V1_7_BLE_IMPORT_RESOLUTION_2026-12-05.md).
- Static BLE workstream: 75% → 80%; this does not increase the whole-product score because no live transport or desktop feature was implemented.


## 2026-11-22 — V1.6 Android native BLE and Windows cross-version pass

- [x] Stage V1.6 Android BLE APK and three V1.6 Windows EXEs through Gateway SSH into CT 107; verify identical pre-/post-transfer SHA-256; leave Nextcloud originals untouched.
- [x] Inventory APK (149 occurrences / 148 nodes, no integrity contradictions) and extract Android ARM64/ARMv7 Flipsky native and Qt5Bluetooth libraries.
- [x] Inspect Qt Android Bluetooth Java bridge: characteristic write-type mapping, async I/O queue, 3-second timeout, MTU 512 request with 23-byte fallback, and CCCD notification bit handling.
- [x] Recover Flipsky ARM64 symbol map for BleUart, FtescLowLevelFace, UartComm, frameFwUpdate, ftescValueTable and firmware/CAN functions.
- [x] Compare targeted PE32 identity/marker strings across V1.6 builds and V1.7.
- [ ] Decompile application-level Android BLE method bodies and compare ARM64/ARMv7 behavior.
- [x] Decode Android application-owned Qt QML/FTESC/firmware/icon RCC resources; recover screens, setup tables and firmware UI flow.
- [x] Recover app-selected BLE write mode, CCCD notifications and shared parser on both Android ABIs.
- [ ] Resolve the exact Qt signal/slot connection edge and all remaining QML/native UI bindings.
- [ ] Complete function-level Windows V1.6/V1.7 diffs. The import-workflow limitation recorded at this checkpoint was later overcome for the selected V1.7 CAN/BLE calls through its exact original PE; other builds require their own checks.
- BLE static sub-workstream: 80% → 95% (Android V1.6 ARM64/ARMv7 exact write mode and shared parser); V1.6 EXE marker comparison: 0% → 25%; whole-product score remains **72.6%**.
- Detailed reports: [ANDROID_V1_6_NATIVE_BLE_REVERSE_ENGINEERED.md](ANDROID_V1_6_NATIVE_BLE_REVERSE_ENGINEERED.md), [BLE_TRANSPORT_SHARED_PARSER_AND_CHUNKING.md](BLE_TRANSPORT_SHARED_PARSER_AND_CHUNKING.md).


## 2026-11-22 — Android V1.6 exact BLE mode and CCCD

- [x] Recover 20-byte chunk stride in `BleUart::writeData`.
- [x] Recover direct `QLowEnergyService::writeCharacteristic` call in `BleUart::sendNextPacket`; C++ `WriteMode=1` maps to Qt 5.15 `WriteWithoutResponse`.
- [x] Recover literal CCCD payload `0100` written to descriptor UUID `0x2902`; it selects notifications, not indications.
- [x] Resolve BLE receive event to `BleUart::dataRx` signal and the `FtescLowLevelFace::bleDataRx` slot body to `uartPackData::uartPackDataHandle`, the shared FTESC stream parser.
- [ ] Resolve the exact QObject signal/slot connect call site.
- [ ] Determine negotiated ATT MTU and runtime behavior from an authorized passive capture/device; no runtime BLE operation has been performed.
- [x] The Windows V1.7 write-mode question was resolved independently on 2026-12-05 from its original IAT and native argument flow; Android corroboration was not used as proof of that edge.
- Android/BLE static sub-workstream: 85% → 95% after ARMv7 independently confirms the 20-byte chunk stride, direct WriteWithoutResponse call and common FTESC parser route. Whole-project score remains 72.6%.


## 2026-11-22 — Android ARMv7 BLE path matches ARM64

- [x] Confirm ARMv7 `BleUart::writeData` sets 20-byte (`0x14`) slices.
- [x] Confirm ARMv7 `BleUart::sendNextPacket` directly calls Qt `writeCharacteristic` with C++ `WriteMode=1` (`WriteWithoutResponse`).
- [x] Confirm ARMv7 CCCD method uses descriptor UUID `0x2902`, `QByteArray::fromHex` and `writeDescriptor`; a single `0100` string literal is present, but a direct cross-reference was not recovered.
- [x] Confirm ARMv7 `FtescLowLevelFace::bleDataRx` invokes `uartPackData::uartPackDataHandle` after copying the input QByteArray.
- [ ] Resolve Qt constructor signal/slot connection, negotiated MTU and runtime behavior.
- Android/BLE static sub-workstream: 90% → 95%; whole-product score remains 72.6%.


## 2026-11-22 — V1.6 Android application resources and UI flow

- [x] Parse the four native Qt RCC version-3 tables registered by `qInitResources_qml`, `qInitResources_ftesc`, `qInitResources_ftescFw` and `qInitResources_ftescIcon`.
- [x] Extract 28 QML files, 24 XML resources, 31 firmware resource entries and 18 icon files (101 files total, zero extraction errors).
- [x] Map the QML app objects: UartComm, motor/signal/firmware ValueSetups, BleUart, startup scan/reconnect, ESC ID → motor setup → signal setup read order and CAN master/slave selection.
- [x] Enumerate FTESC ControlSetup ValueSeque sizes across embedded versions 1.0–1.6 (24, 24, 26, 36, 46, 67, 69).
- [x] Confirm V1.6 official motor profile 94 metadata Values / 93 ValueSeque entries, with motor_rated_current omitted from serialization.
- [x] Deduplicate firmware resources by SHA-256: 31 entries, 17 unique files, 165,880 bytes each; vector-table shape consistent with Cortex-M raw images.
- [x] Recover firmware QML result codes, master-only restriction, bootloader warning, custom BIN path and native firmware-list/data API names.
- [ ] Resolve all remaining QML/native method bindings, full firmware image/model mapping and cryptographic/integrity scheme.
- Android application UI/resource static sub-workstream: 0% → 80%. Whole-product weighted score remains **72.6%** (79.9 / 110).
- Detailed report: [ANDROID_V1_6_QML_VALUESETUPS_AND_FIRMWARE_RESOURCES.md](ANDROID_V1_6_QML_VALUESETUPS_AND_FIRMWARE_RESOURCES.md).


## 2026-11-22 — CI confirmation after Android resource documentation

- [x] GitHub Actions run #195: 159 passed, 0 failed; profile/catalog regeneration and compileall passed.
- [x] Corrected README/STATUS/ROADMAP to distinguish the V1.6 Android embedded firmware images from the still-unresolved V1.7 firmware update image/container.
- Overall weighted project score remains 72.6%.


## 2026-11-22 — Native ValueSetup ordering and firmware state-machine evidence

- [x] Prove configValueStreamXml reads ValueSeque/seque into native QList at ValueSetups+0x28; Clustering goes to a separate list.
- [x] Prove valueArralize and valueDeArralize use that same list for ordered serialization and marker-validated response parsing.
- [x] Map all nine native valueTET dispatch cases, big-endian integer encodings and ties-away-from-zero scaled rounding. The DA32 finite-normal/zero contract was corrected independently on 5 December; its other wire classes remain outside the strict codec domain.
- [x] Historical checkpoint: add negative-halfway and an assumed IEEE negative-zero test; CI #199 passed 162 tests. The negative-zero expectation was incorrect and is superseded by the 5 December native DA32 proof and corrected tests.
- [x] Map Android V1.6 TEA preflight, 0x22 request, erase 0x16 response wait, write 0x18 XOR transform, 240-byte blocks and three total attempts. **Historical correction, 2026-12-05:** the former firmware ACK=0 validity claim was incorrect; CMD0x22 emits a boolean and the caller checks timer activity, while the integer ACK=0 rule belongs to configuration CMD0x1C. See [the independent Android state machine](ANDROID_V1_6_FIRMWARE_STATE_MACHINE_2026-12-05.md).
- [ ] Recover device-side key/challenge selection, entire firmware frame/ACK schema, integrity/authentication and recovery/resume.
- [ ] Compare equivalent auth/erase/write paths in Windows V1.6/V1.7 to establish version parity or differences.
- Firmware static reverse-engineering sub-workstream: 75%; weighted firmware package stays 55%, overall weighted score remains 72.6% (79.9 / 110).
- Detailed report: [ANDROID_V1_6_NATIVE_VALUESETUP_FIRMWARE_CODEC.md](ANDROID_V1_6_NATIVE_VALUESETUP_FIRMWARE_CODEC.md).


## 2026-11-22 — Windows V1.6/V1.7 static marker comparison

- [x] Run the same Ghidra 12.2 marker search on all three staged Windows V1.6 PE builds and the V1.7 PE.
- [x] Record common BLE UART, FTESC erase/write/bootloader, CAN, uartPackData and Qt BLE writeCharacteristic markers with per-build addresses and SHA-256.
- [x] Cross-check the latest V1.6 and V1.7 uartPackData string-loading stubs with Rizin and decompile their generic indirect thunks with Ghidra.
- [ ] Continue from the Qt static-metacall tables into actual V1.6 firmware/BLE function bodies; the stubs and generic thunks are not the transport implementation.
- [x] The Windows V1.7 BLE target and arguments were resolved through the original PE IAT on 2026-12-05; preserve the distinction from the independently proven Android V1.6 path and unexamined Windows builds.
- Detailed report: [WINDOWS_V1_6_V1_7_STATIC_COMPARISON.md](WINDOWS_V1_6_V1_7_STATIC_COMPARISON.md).
- Overall weighted progress remains **72.6%**; marker-only comparison does not complete a functional replacement milestone.


## 2026-11-22 — Windows V1.6 UART frame/parser function-level pass

- [x] Decompile V1.6 Windows outer frame builder, AA/BB candidate parser and incremental stream handler.
- [x] Identify serial/device read loop and the direct QByteArray parser wrapper in `FtescLowLevelFace`.
- [x] Match V1.6 function roles to the V1.7 frame builder/parser/stream-handler roles.
- [x] Align Python frame error precedence with the native terminator-before-CRC order and add a regression test.
- [ ] Resolve the V1.6 per-instance maximum payload initializer and exact Qt method-index/string-table mapping.
- [ ] Complete the full V1.6/V1.7 function-level diff, including firmware and each build's BLE implementation. The selected V1.7 write-call import is now resolved; the earlier protected-target description is superseded for that call.
- Detailed report: [WINDOWS_V1_6_UART_FRAME_PARSER.md](WINDOWS_V1_6_UART_FRAME_PARSER.md).
- The V1.6 comparison sub-workstream moves from 25% to 45%; overall weighted project progress remains **72.6%**.


## 2026-11-22 — Windows V1.6 UartComm metadata and firmware send path

- [x] Decode the full V1.6 `UartComm` QMetaObject (50 methods / 19 signals) and resolve exact method names by relative string-pool offsets.
- [x] Map firmware-related slot indexes to static handler addresses and ACK signal names.
- [x] Trace firmware erase/write/boot-mode wrappers into the common `sendDataToESC(QByteArray&)` Qt signal.
- [x] Confirm the erase argument is serialized as four big-endian bytes and boot-mode sends an empty QByteArray.
- [ ] Trace the numeric INFO command IDs and incoming response dispatcher for erase/write/UUID/encryption ACKs.
- [ ] Resolve the `writeMcuEncrypt` helper and firmware key/challenge selection without publishing key material.
- [ ] Complete transfer block, ACK, retry/timeout, and recovery/resume state transitions.
- Detailed report: [WINDOWS_V1_6_UARTCOMM_QTMETAOBJECT.md](WINDOWS_V1_6_UARTCOMM_QTMETAOBJECT.md).
- V1.6 comparison sub-workstream: 45% → 55%; overall weighted project progress remains **72.6%**.


## 2026-11-22 — V1.6 firmware/CAN request-byte parity

- [x] Trace the command byte emitted by `ftescObtainFwVerSlot`, `ftescEraseFirmware`, `ftescWriteFirmware`, `ftescJPMBootMode`, `ftescObtainUuid` and `ftescObtainIdOverCan`.
- [x] Recover the V1.6 `ftescIdentifyMotorOverCan` CMD 0x0F DATA order and primitive writers.
- [x] Correct CMD 0x0F Python parity: arg4 truncates toward zero; arg3×100 rounds nearest/ties-away-from-zero.
- [x] Verify regression tests in GitHub Actions run #252: 164 passed, 0 failed.
- [ ] Trace incoming response dispatch and ACK layouts for ID/CAN discovery and firmware erase/write/UUID/encryption.
- [ ] Resolve the protected `writeMcuEncrypt` helper and firmware challenge/key provisioning without publishing secrets.
- Detailed report: [WINDOWS_V1_6_UARTCOMM_QTMETAOBJECT.md](WINDOWS_V1_6_UARTCOMM_QTMETAOBJECT.md).
- V1.6 comparison sub-workstream: 55% → 60%; overall weighted project progress remains **72.6%**.


## 2026-11-22 — V1.6 UART response command-to-signal mapping

- [x] Decompile the V1.6 `uartPackHandle` response dispatcher and inventory its command branches.
- [x] Resolve Qt signal wrapper indexes for firmware ACKs, UUID/encryption status, ID/CAN lists, telemetry, PPM/ADC, motor identification, setup reads, terminal/sample output and IMU calibration.
- [x] Record remaining response field-schema gaps without guessing payload layouts.
- [ ] Complete byte-level response decoders for the outstanding V1.6 response commands and compare against V1.7.
- Detailed report: [WINDOWS_V1_6_UART_RESPONSE_DISPATCH.md](WINDOWS_V1_6_UART_RESPONSE_DISPATCH.md).
- V1.6 comparison sub-workstream: 60% → 65%; whole-product weighted progress remains **72.6%**.


## 2026-11-22 — V1.6 separate CMD09/CMD0A setup responses

- [x] Confirm the CMD09 `0xD2C6EF10` and CMD0A `0x4879187D` marker checks and metadata-driven ValueSeque traversal.
- [x] Reuse the existing profile block decoder for V1.6 one-block responses while preserving unconsumed tail bytes.
- [x] Add unit tests for valid CMD09/CMD0A blocks and wrong marker rejection; GitHub Actions #266 passes (167 tests).
- [ ] Complete typed field names/units for the remaining PPM/ADC/IMU/motor-identification response APIs.
- Detailed report: [WINDOWS_V1_6_UART_RESPONSE_DISPATCH.md](WINDOWS_V1_6_UART_RESPONSE_DISPATCH.md).
- V1.6 comparison sub-workstream: 65% → 70%; overall weighted project progress remains **72.6%**.


## 2026-11-22 — V1.6 CMD1E ESC ID enumeration

- [x] Correlate the Windows response vector to the official V1.6 CMD1E definition (master ID first, then slave IDs).
- [x] Add an offline decoder with raw-vector preservation and tests for master/slave split and empty responses.
- [ ] Resolve the undocumented Windows CMD01 ID-vector semantics and the secondary Qt success boolean.
- Detailed report: [WINDOWS_V1_6_UART_RESPONSE_DISPATCH.md](WINDOWS_V1_6_UART_RESPONSE_DISPATCH.md).
- V1.6 comparison sub-workstream: 70% → 75%; overall weighted progress remains **72.6%**.


## 2026-11-22 — V1.6 CMD01 raw ID vector

- [x] Preserve the CMD01 DATA byte vector in an offline decoder without guessing its undocumented meaning.
- [x] Keep CMD1E as the separate documented master/slave ID enumeration response.
- [x] Verify raw vector, empty response and opcode validation tests in GitHub Actions #284 (172 tests passed).
- [ ] Resolve CMD01's command semantics and the secondary boolean argument of `ftescGetIDResAck` only with stronger native or official evidence.
- Detailed report: [WINDOWS_V1_6_UART_RESPONSE_DISPATCH.md](WINDOWS_V1_6_UART_RESPONSE_DISPATCH.md).
- V1.6 comparison sub-workstream: 75% → 78%; overall weighted project progress remains **72.6%**.


## 2026-11-22 — V1.6 numeric readers and native response parity

- [x] Decompile the one-, two- and four-byte V1.6 big-endian readers and their signed scaled wrappers.
- [x] Cross-check PPM, ADC and IMU response widths/scales against the Windows response dispatcher.
- [x] Confirm CMD14 terminal text is NUL-terminated and CMD24 sample output preserves its QByteArray length.
- [x] Align `parse_text_response()` and add CMD14/CMD24 plus signed IMU regression tests.
- [x] Verify GitHub Actions #295: **174 tests passed, 0 failed**, artifact/catalog/profile regeneration and compileall passed.
- [ ] Finish field semantics for CMD01, ADC/IMU labels, motor-signal response variants and undocumented setup status booleans.
- [ ] Continue firmware ACK/retry/timeout and protected MCU-encryption call-path reconstruction.
- Detailed report: [WINDOWS_V1_6_NUMERIC_READERS.md](WINDOWS_V1_6_NUMERIC_READERS.md).
- V1.6 comparison sub-workstream: 78% → 82%; whole-product weighted score remains **72.6%**.


## 2026-11-22 — V1.6 CMD1C combined motor/setup response status

- [x] Confirm `FUN_00497800` returns a decoded QByteArray length, not a data-stream field.
- [x] Recover CMD1C's two marker checks and the exact length equation: first-block length + second-block length = INFO length − 9.
- [x] Match native failure signaling (`secret_key_status=-1`) for a wrong marker or inconsistent total length.
- [x] Update the offline decoder to preserve the first valid block when the second marker fails.
- [x] Verify 3 new regressions in GitHub Actions #298: **177 tests passed, 0 failed**.
- [ ] Continue response-payload semantics for CMD01, CMD0D/0E field names, CMD0F and CMD29; continue the firmware ACK/retry/timeout chain.
- Detailed report: [WINDOWS_V1_6_UART_RESPONSE_DISPATCH.md](WINDOWS_V1_6_UART_RESPONSE_DISPATCH.md).
- V1.6 comparison sub-workstream: 82% → 84%; overall project progress remains **72.6%**.


## 2026-11-23 — V1.6 CMD21/CMD22 shared helper compared across three PE builds

- [x] Re-measure SHA-256 values for the staged V1.6 2025-10-14, 2026-08-06 and 2026-09-12 Windows PE files.
- [x] Resolve the indirect-call slot in each binary and enumerate its typed/static references with Rizin `axt`.
- [x] Confirm exactly two static call sites per build: outbound `writeMcuEncrypt`/CMD22 and incoming CMD21 response dispatch.
- [x] Compare the caller-side context setup and record the build-specific slot/target addresses without reusing VAs across builds.
- [x] Trace the CMD21 output QByteArray into the Qt signal wrapper; retain the older build's exact signal string as unresolved.
- [x] Correct ARTIFACT_INVENTORY: all three V1.6 Windows binaries are staged on REA and now have recorded SHA-256 values.
- [ ] Resolve the actual protected helper bodies, exact argument ABI, UUID byte order/length and whether CMD21 transforms or simply copies the payload.
- [ ] Continue the firmware ACK/retry/timeout state machine and the Windows-versus-Android device-side differences.
- Detailed report: [WINDOWS_V1_6_UUID_HELPER_CROSS_BUILD.md](WINDOWS_V1_6_UUID_HELPER_CROSS_BUILD.md).
- V1.6 comparison sub-workstream: 84% → 85%; whole-product weighted score remains **72.6%**.


## 2026-11-23 — Ghidra validation of shared CMD21/CMD22 helper targets

- [x] Query each indirect-call target directly through Ghidra 12.2.
- [x] Record the one-byte body extents and `bad instruction data` / `halt_baddata()` outcomes.
- [x] Keep provider output classified as invalid, not as a recovered algorithm.
- [ ] Recover a meaningful target body only from a provider view or unpacked/mapped source that yields valid instruction boundaries; retain the three-build call-site map meanwhile.
- [ ] Continue the device-side UUID/TEA relationship and firmware ACK/retry/timeout reconstruction without conflating the Windows helper with Android TEA.
- Latest CI run #300: **177 tests passed, 0 failed**; artifact restoration, catalog/profile generation and compileall passed.
- V1.6 comparison sub-workstream remains **85%**; whole-product weighted progress remains **72.6%**.


## 2026-11-23 — V1.6 VirtualProtect map and UUID-target hypothesis narrowed

- [x] Enumerate static VirtualProtect call references in all three Windows V1.6 PE builds.
- [x] Pair the six-byte PAGE_EXECUTE_READWRITE patcher calls with the eight explicit `.enigma2` addresses in the September build.
- [x] Trace the four-byte RWX import resolver through LoadLibraryA/GetProcAddress and its descriptor-relative pointer slot.
- [x] Distinguish the separate PAGE_READWRITE (`0x04`) region operation from executable permission changes.
- [x] Document the still-unclassified wrapper call and preserve its uncertainty.
- [x] Establish that none of the recovered protection operations is statically linked to the three UUID helper target VAs; leave runtime/unpacked behavior unresolved.
- [ ] Find a valid instruction source or runtime mapping for the UUID helper targets without relying on their one-byte Ghidra bodies.
- [ ] Continue firmware authorization/ACK/retry/timeout reconstruction and separate Android TEA evidence from Windows V1.6.
- Latest CI run #301: **177 tests passed, 0 failed**; artifact restore, catalog/profile rebuild and compileall passed.
- V1.6 comparison remains **85%**; whole-product weighted score remains **72.6%**.
