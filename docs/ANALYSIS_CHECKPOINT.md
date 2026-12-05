# Analysis checkpoint — 2026-12-05

## Current accepted snapshot — T1848Z, 5 December 2026

All **20 / 20 principal application images** have measured exports. The [T1848Z corpus](../analysis-data/decompilation-corpus-manifest-20261205T1848Z.json) contains **154,026 / 154,026 verified application body files (100% of the discovered provider inventory)**, with **zero application export failures**. Across 29 application-plus-wrapper observations, there are **184,229 / 184,616 verified files (99.790376%)** and **387 separate wrapper failures**. The 23,136 external rows remain outside that denominator.

The [four-entry Windows continuation](REMAINING_WINDOWS_EXPORT_CLOSURE_2026-12-05.md) preserves 7,178 earlier bodies and changes no denominator, provider profile or address inventory. The [independent review](../reports/REMAINING_WINDOWS_RETRY_INDEPENDENT_REVIEW_2026-12-05.md) reconciles the final measurements. The [quality delta](../analysis-data/pseudocode-warning-audit-delta-20261205T1848Z.json) adds four files and no diagnostic motifs; 41,327 application files still match a diagnostic rule.

This closes the four measured application export failures. Complete function discovery, original-source recovery and semantic equivalence remain unknown. Hardware validation has zero sessions. The historical readiness score remains **79.9 / 110 points = 72.6%**, as shown in the [generated project scorecard](PROJECT_PROGRESS.md). The [new CAN receive proof](WINDOWS_V1_7_CAN_RECEIVE_ASSOCIATION_2026-12-05.md) scopes host setup-ACK association without proving physical slave identity.


**Repository:** `Estcool9/flipsky-esc-protocol-analysis`  
**Historical replacement-readiness estimate: 72.6% displayed (79.9 / 110 = 72.636…%; 73% to a whole percent)** (weighted full open-source desktop replacement; 79.9 / 110 points; authoritative weights in [STATUS.md](STATUS.md)).
**Executable SHA-256 (V1.7):** `dba48a24cf8a65c16e752037ffa93407c0ebf9fa39883d03180db35bce557b38`  
**Executable SHA-256 (V1.6 2026-09-12 active):** `051d57a776782ae8daaeaa45179f9b568f7e89b4a78ab8dd8e558ecd3e53b968`

This is the authoritative hand-off note. Update it at every significant milestone. The latest V1.7 findings below supersede the earlier CAN-wrapper negative conclusion, the selected CAN/BLE protected-target interpretations, and the unknown firmware size/CRC-buffer consumer.

## Current milestone — 5 December 2026

- Explicit principal application-image universe: 20 images across 15 supplied distributions; wrappers and other dependencies are separate. At **14:42:21 UTC on 5 December**, all **20 / 20 principal application images have a measured export (100.0% of this image cohort)**, with **154,022 / 154,026 verified body files (99.997403%)** and four retained deadline failures. Across all **29 application-plus-wrapper observations**, the final snapshot contains **184,225 / 184,616 verified body files (99.788209%)**, 391 failures and 23,136 external rows. The two bounded retry campaigns add 17 verified bodies without changing the denominators. All six final selected attempts succeeded; the four remaining Windows application deadlines were outside that final selection. The nine wrappers retain 387 failures separately. All counted written files have hash-verified measurements, and the bounded native campaigns are closed. The offline suite passes 286 tests. See [measured progress](DECOMPILATION_PROGRESS.md) and [distribution scope](DISTRIBUTION_SCOPE_BEYOND_MAIN_IMAGES_2026-12-05.md). The historical 72.6% estimate is not a decompilation percentage. See [retry closure](APPLICATION_DEADLINE_RETRY_RESULTS_2026-12-05.md) and [remaining reconstruction work](RECONSTRUCTION_REMAINING_WORK_2026-12-05.md).
- V1.7 CAN prefix resolved: `0x10 | canId | INFO`. Two supposed protected function addresses were import hint/name RVAs; original `.text` and `.idata` bytes are preserved in the exact VFS application. See [reproducible proof](WINDOWS_V1_7_CAN_IMPORT_RESOLUTION_2026-12-05.md).
- V1.7 BLE independently resolved: IAT `0xF590E0` names `writeCharacteristic`, with argument `1` / `WriteWithoutResponse` at `0x404FEC`; RX FFF1's CCCD `0x2902` receives bytes `01 00`. Application slicing is at most 20 bytes. The old `0xB5A1D0` protected-code hypothesis was an import-name RVA error. See [the Windows BLE proof](WINDOWS_V1_7_BLE_IMPORT_RESOLUTION_2026-12-05.md); negotiated ATT MTU and live outcomes remain unknown.
- V1.7 firmware independently resolved: imported `QByteArray::append` at `0x485226` constructs `IMAGE || LEN_BE32 || CRC16_MODBUS(IMAGE)_BE16` before 240-byte chunking/XOR. Erase uses original size and waits 20 seconds once; write waits 2 seconds per attempt, with three total attempts only on timeout. Both ACK families convert nonzero data to true / `+1`, zero to false / `-1`. See [the Windows firmware proof](WINDOWS_V1_7_FIRMWARE_STREAM_2026-12-05.md); preflight/device-side validation, image compatibility and recovery remain open.
- Android V1.6 firmware trace establishes the common 200,600-byte limit, appended length/CRC trailer, boolean ACK families and timeout-only retry. It corrects the former integer firmware-ACK interpretation. See [state machine](ANDROID_V1_6_FIRMWARE_STATE_MACHINE_2026-12-05.md).
- All three Android Java-shell outputs are hash-reverified and compared; header SHA-1 inconsistencies remain explicit. See [DEX comparison](ANDROID_DEX_COMPARISON_2026-12-05.md).
- Current VESC source deltas and offline codec correction are recorded against immutable pins. See [comparison](VESC_UPSTREAM_DELTA_2026-12-05.md).
- Three Windows V1.6 builds independently resolve the UUID/MCU `QByteArray::replace` contracts and the CAN prefix; see [native proof](WINDOWS_V1_6_QBYTEARRAY_CONTRACTS_2026-12-05.md). The 12/16 constants are destination replacement lengths, not source-size rules.
- DA32's manual arithmetic and asymmetric zero-sign handling are independently verified on Windows V1.7 and Android V1.6; see [bounded codec contract](DA32_NATIVE_CONTRACT_2026-12-05.md). Its 717 catalog initializers retain their previous bytes.
- The [native export quality audit](NATIVE_EXPORT_QUALITY_2026-12-05.md) separates verified files, textual diagnostics, ELF section placement and semantic review. Its counts never reduce the provider denominator or certify warning-free bodies. The independently reviewed retry path preserves all prior successful files and rejects incomplete or mismatched replacements.
- The [final diagnostic audit](../reports/PSEUDOCODE_WARNING_FINAL_AUDIT_2026-12-05.md) reads 17 new bodies and reuses 184,208 prior diagnostics under preserved SHA identities. It records 41,327 application files with motifs, without converting them into a semantic correctness percentage.
- The 5 December [session journal](SESSION_2026-12-05.md) records bounded campaigns and subsequent measurements. Dated sections below retain their chronology and are superseded where explicitly corrected.

## Previous milestone: TopFlow Qt name-to-XML binding established (2026-12-04)

- Source identity remains V1.7 SHA `dba48a24cf8a65c16e752037ffa93407c0ebf9fa39883d03180db35bce557b38`.
- Static registration routines pass format version 3 and tree/name/data VAs `0x5e4d20`, `0x5e50c0`, `0x5e52e0`, corresponding to file offsets `0x1e2720`, `0x1e2ac0`, `0x1e2ce0`.
- A bounded, hash-validated walk resolves all 42 nodes and 32 named files. `:/ftesc/1.7/TopFlowSetupValueTable.xml` maps through node 10 to record `0x20fe77`, zlib `0x20fe7f`, and XML SHA `0e3f2d99e64222b9cfdcb6dbb7446ea21cae4824d8f90977220ca88a688bcf57`.
- That 100,744-byte XML has 62 ordered parameters, none omitted, and was already catalogued under the `encoder_setup` heuristic. Its resource identity is now resolved; the body also contains GPS/IMU/magnetometer/anchoring/thruster fields.
- An internal `ftesc/1.6/TopFlowSetupValueTable.xml` alias in this same V1.7 executable has identical bytes. It does not prove presence in a separate V1.6 binary.
- [Complete binding evidence and named-profile API data](WINDOWS_V1_7_QT_RESOURCE_BINDINGS.md). At this checkpoint CAN bytes were still open; the 5 December import proof resolves the outgoing prefix. Exact SKU, target firmware, configuration-marker compatibility, slave-response correlation and live behavior remain open.
- No sample execution, hardware access or active Ghidra session change was required.

## Previous milestone: V1.6 CMD 0x10 CAN wrapper confirmed in TX helper (2026-11-25)

- REA/Ghidra 12.2 decompiled `FUN_00492ab0` (V1.6 2026-09-12 common TX send helper).
- **CONFIRMED:** UartComm offset `+0x0C` = CAN-forward enable (byte). UartComm offset `+0x10` = CAN slave target ID (byte).
- **CONFIRMED:** When canForward active, V1.6 TX helper calls UUID helper `PTR_FUN_00c53314` twice — first with the slave ID (from `+0x10`), then with the value `0x10` (CMD byte). This is the inline CAN-forward wrapper insertion.
- **Historical conclusion, superseded:** the earlier claim that V1.7 did not insert a CAN envelope was incorrect. The 5 December import proof establishes its exact `10 | canId | INFO` prefix.
- 229 evidence records, 148 MB retained in Ghidra checkpoint.
- Evidence IDs: `ev_9407521b152a83ed0c9eb9e261cdfff4faea8a455c2c11d9a5c1fbe5020ed0ca` (analyze_function summary), pseudocode in `ev_8bdacaa9c6eb4c4e31b3c9da89f2389f5dd77756f2f86b4b36a1d7f7cd97ca07` context.
- Commit: `7464055983d5de47cf25ea54f1e884b118c0e2fe`

## Previous milestone: V1.7 TopFlow read path and CAN-forward TX helper traced (2026-11-25)

### Artifact staging and session preservation

- Verified the V1.7 executable on CT107 at /data/samples/Flipsky_ESC_Tool_V1.7_20261029.exe: 50,611,200 bytes, SHA-256 dba48a24cf8a65c16e752037ffa93407c0ebf9fa39883d03180db35bce557b38.
- Created a separate read-only analysis copy at /data/analysis/pe/v1.7_20261029/Flipsky_ESC_Tool_V1.7_20261029.exe; its SHA-256 and size match the expected artifact identity. The original /data/samples file was preserved.
- Before switching the live Ghidra target, exported the V1.6 investigation to /data/analysis/reports/evidence-v1.6-pre-v1.7-20261125.json (232 evidence records, 19,440,198 bytes), then closed V1.6 normally so its owned checkpoint was saved.
- Opened the staged V1.7 copy in REA/Ghidra 12.2. The active target hash is the expected V1.7 SHA-256.
- REA inspect_pe_resources rejects this custom PE with “PE section raw bytes overlap headers”; Ghidra itself loads the PE. The later 2026-12-04 bounded Qt tree parser resolves resource names and payloads independently of that PE parser.

### TopFlow table and controller selection

- Case-sensitive literal search found ftesc/1.7/TopFlowSetupValueTable.xml at 0x52ed00, /TopFlowSetupValueTable.xml at 0x530557, and the UTF-16 name at 0x5e52a5. Xrefs from the first two resolve to 0x488048 and 0x492aa6 respectively.
- FUN_00488010 selects ftesc/1.7/TopFlowSetupValueTable.xml when its second argument equals 1; other values select the combined MotorSetupValueTable_official.xml + ControlSetupValueTable.xml path.
- FUN_00487fc0 maps selector 1 to the controller name TopFlowMainController.
- Read Setup handler FUN_0048c700 reads the selector from object offset +0x40. Selector 1 follows the manual read setup path; other values follow the automatic realtime-data ACK path.
- FUN_004880c0 is a target-communication preflight: it returns 0 if the device/target field at +0x1c is absent; otherwise it logs “Prepare config target communication”, the target and reason, and returns 1.
- FUN_004891d0's automatic setup dispatcher reads the same +0x40 selector; selector 1 dispatches FUN_004972f0, otherwise it dispatches FUN_00496bf0.
- FUN_004972f0 is explicitly logged as “Send TopFlow setup read command”. It clears/guards pending TopFlow factory-restore/read state, calls FUN_0049ce30(0x3B), logs canForward and canId, then calls FUN_00495910. This identifies INFO command 0x3B as the TopFlow setup-read request path in this binary.
- Selector value 1 is confirmed to choose the TopFlow controller/table and manual setup path. Its exact product/SKU meaning is still unknown; the actual XML name-to-payload binding was resolved on 2026-12-04 as recorded above.

### V1.7 CAN-forward wrapper: correction to the earlier negative finding

- Re-analysis of FUN_00495910 shows that when the UartComm CAN-forward flag at this+0x0C is non-zero, the function calls PTR_FUN_00f591c0 first with the CAN target ID at this+0x10 and then with literal 0x10 before calling FUN_004bbc20(param_1).
- This branch is present on the shared V1.7 TX helper used by the TopFlow 0x3B request. The function has 29 callers. The debug branch recognizes command-byte ranges 0x1B–0x1D and 0x3A–0x3D; 0x3B is in the latter range.
- The previous conclusion that V1.7 FUN_00495910 simply passed the QByteArray unchanged was too broad and is superseded by this direct re-analysis. The helper calls are visible in pseudocode; do not keep the old “no CAN wrapper in the V1.7 common helper” conclusion.
- **Historical interpretation superseded 2026-12-05:** the raw values `0x00B5AADC` and `0x00B5AC7C` were treated as protected function addresses. They are unbound import-name RVAs. IAT `0x00F591C0` names `QByteArray::prepend(char)` and `0x00F591F0` names `QMetaObject::activate`. The resulting prefix is therefore `10 | canId | INFO`; a wire capture and slave-response correlation remain unverified. See [the original-import proof](WINDOWS_V1_7_CAN_IMPORT_RESOLUTION_2026-12-05.md).

### Bounded Qt/RCC and raw-resource scan (2026-11-25)

- Rizin recognizes the V1.7 file as PE32 x86. Its parsed .rdata section maps raw file offsets 0x11DA00–0xB28E00 (size 0xA0B200); no .rsrc section is listed and `rz-bin -U` returns an empty standard PE resource list.
- A bounded read-only zlib scan of .rdata tested signatures 78 01, 78 5E, 78 9C and 78 DA: 1,197 candidate headers, 41 complete streams, 36 unique decompressed payloads, and 19 valid XML roots. Those 19 XML documents are ValueSetups resources; none contains the literal filename TopFlowSetupValueTable. This did not establish resource absence: the later Qt tree binding identifies one of those bodies as TopFlow.
- The same signature scan over the remaining file regions found 2,648 candidate headers and zero complete streams. This only rules out the tested zlib signatures in those regions; it does not rule out Enigma-protected, transformed or differently encoded resources.
- Raw byte search finds additional XML-declaration candidates at file offsets 0xD8E14A, 0xDA0A20 and 0x22A50CF. Their surrounding bytes are garbled/non-UTF-8 and do not parse as XML; treat them as protected or otherwise undecoded candidates, not extracted resources.
- Rizin strings include qResourceFeatureZlib and qRegisterResourceData at VAs 0xF5A81A and 0xF5A836. Ghidra reports no xrefs for those strings, so their presence alone does not prove the resource-registration routine or specific table bytes.
- V1.7 Evidence bundle exported to `/data/analysis/reports/evidence-v1.7-topflow-can-20261125-final.json`: 308 records, 32,692,246 bytes, 0 unknowns, SHA-256 `3b94f6ae5e3ab59b9031c517ab33c4e642f876e612490bc7c23aa1f0fce25413`.

### Evidence anchors

- TopFlow string search: ev_8af1e4554c4ea676dc76a0ef18e14f0ef77a04d6c76e5242cb4802ee51b2d4f3.
- TopFlow selector helper FUN_00488010: ev_235d3fba5a5d3ea3a0063220e75e6dcf0ce439b7948bf7a6c176853bae419996.
- TopFlow controller-name helper FUN_00487fc0: ev_a82cc7b9bf1948d1816ecf5567a313c838d888e60a92b01e7a317d3f3a080e2f.
- Read Setup handler FUN_0048c700: ev_3c9d8b16b9747ab4221f94a6c1b0a053881cc6edb97777dc54e20dea8c07b554.
- Manual preflight FUN_004880c0: ev_e2339b727737a8cf52ceb8d17ddf62e09389d75d6b92163a67a1e95d688a4b60.
- Automatic TopFlow request FUN_004972f0: ev_3459543a9785d2fb17b4791c0aa3d262101352745b8df0e697175642abe9b634.
- V1.7 TX helper FUN_00495910: ev_5577ccc5290ab681440823555f6ab93ba5406f09896f8c684001c6f96e6b6b4b.
- Historical invalid-decompilation attempts at raw import-name RVAs `0x00b5aadc` and `0x00b5ac7c`: ev_f1e0c84aed38e694a28b7b208a1650f038ce257411ee5d7d2b28186525799143 and ev_8accd59be9997c704d43f6deae64be031d3ad4dec78ae3a9964b4ab8ef4cc14a. These records are preserved as analysis history, not evidence of protected native helper bodies.

Detailed report: [V1.7 TopFlow selection and CAN-forward trace](V1_7_TOPFLOW_CAN_FORWARD_TRACE.md).

### Next probes

1. **Closed for this V1.7 pair on 2026-12-05:** resolve the selected imports and exact serialized CAN envelope. The former protected-helper premise was incorrect; remaining work concerns gateway behavior and slave-response correlation.
2. Use the confirmed named TopFlow profile to resolve configuration-marker/response schema details and map product/SKU selector values.
3. Trace TopFlow response parsing, ACK correlation and slave response routing.
4. Continue the V1.7 CMD 0x02 and remaining firmware preflight/bootloader/recovery paths. The later Windows proof independently resolves the upload footer and erase/write ACK/retry loop.

## Previous milestone: 177 passing tests, V1.6/V1.7 cross-build comparison

- Fresh REA clone: 177 tests passed, zero failures; compileall passed. CI run #301.
- Flipsky VESC V1.0 UART/CAN codecs added and tested.
- Full bounded XML scan found 19 unique ValueSetup resources; catalog now has 1,152 rows, 286 distinct XML IDs, 1,135 ValueSeque entries and 17 omissions.
- The initial V1.7 negative finding on CMD 0x10 was superseded on 2026-11-25: FUN_00495910 calls its CAN helper with canId then 0x10 when canForward is active. The subsequent claim that Enigma obscured those bytes was superseded on 2026-12-05: original imports prove the outgoing `10 | canId | INFO` prefix. See the latest milestone and CAN_FORWARDING_STATE.md.
- V1.6/V1.7 static marker comparison published, three-build UUID helper trace, VirtualProtect call mapping.
- At this earlier milestone TopFlow metadata was unbound. The 2026-12-04 result resolves its resource identity, and the 2026-12-05 proofs resolve selected V1.7 CAN/BLE imports and the firmware footer/ACK/retry path. Remaining bootloader/recovery states, live transport behavior and the desktop client remain incomplete.

## Outer framing and CRC

- Short: `AA | LEN8 | PAYLOAD | CRC16_BE | DD`.
- Extended: `BB | LEN16_BE | PAYLOAD | CRC16_BE | DD`.
- Sender uses AA for payload lengths 1–255, BB above 255.
- Receiver rejects empty AA payloads and BB lengths <=254.
- Constructor at `0x0049C460` initializes max payload at `this+0x20` to `0x2710` = 10,000.
- CRC-16/MODBUS: reflected polynomial A001, init FFFF, xorout 0000; payload only; serialized big-endian.
- Tables at `0x005310C0` and `0x005311C0` match generated split MODBUS tables; standard vector 123456789 gives 4B37.

## Code path (V1.6)

- Receive: `0x00481030` → `0x0049CA30` (`uartPackDataHandle`) → `0x0049C830` (frame parser), call at `0x0049CC8D`.
- Transmit: wrapper `0x004819C0` → `0x0049C5C0` (frame builder).
- Common TX send helper: `FUN_00492ab0` (25 callers). Checks `+0x0C`, inserts CMD 0x10 wrapper when active, then calls frame builder.
- Numeric readers: 16-bit big-endian at `0x0049D3B0`; 32-bit big-endian at `0x0049D450`.

## Component ownership

The meta-object string table near `0x00F24080` names the helper object `uartPackData` and lists:

0. `sendDataToESC`
1. `uartPackDataFromESC`
2. `uartPackDataHandle`
3. `uartPackDataTimerSl`

The handler dispatch is `0x0049CA30`; it calls `0x0049C830`. The framing/parser helper is the `uartPackData` object. Keep `UartComm` distinct.

## Whole-product workstream estimate

| Work package | Weight (points) | Progress | Weighted (points) |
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
| **Total** | **110** | | **79.9 / 110 = 72.64% (72.6%)** |

Reconciliation note (2026-11-25): an earlier version of this table showed CAN/gateway at 65% and CI at 95% on a 100-point scale (the two changes offset, giving the same total). STATUS.md is the authoritative scoring source (weights sum to 110), so this table mirrors it. The then-open condition of verifying emitted V1.7 CAN-forward bytes was satisfied by the 2026-12-05 import proof; this historical table is not recalculated by the editorial correction.

## Next tasks

1. Use the confirmed V1.7 TopFlow resource binding and retained selector evidence to resolve the remaining model/firmware and configuration-marker questions.
2. Resolve CAN gateway/slave response routing, correlation and runtime errors; the normal V1.7 transmit helper's exact outgoing prefix is now proven.
3. Complete firmware image-container/model mapping, preflight/device validation, bootloader transitions and recovery/resume; the Windows V1.7 size/CRC footer and erase/write ACK/retry loop are now proven statically.
4. Implement the desktop UI shell and safe read-only serial session/telemetry workflow.
5. Implement the supported-build BLE transport using the recovered UUIDs, application slicing, write mode and notification request; measure negotiated ATT MTU, effective timing and successful link behavior separately.
6. Add authorized passive capture replay and controlled bench validation before enabling any writes or firmware operations.

## Tooling and constraints

- Ghidra 12.2 available in REA; the current live target is V1.7 at /data/analysis/pe/v1.7_20261029/. The V1.6 2026-09-12 target was normally closed after exporting its Evidence bundle; its owned checkpoint is retained.
- V1.7 is staged and opened in REA at `/data/analysis/pe/v1.7_20261029/Flipsky_ESC_Tool_V1.7_20261029.exe`; size 50,611,200 and SHA-256 matches the inventory. Original `/data/samples/Flipsky_ESC_Tool_V1.7_20261029.exe` was preserved. Nextcloud source share: `https://nextcloud.est1.dev/s/TijZe4XHNjkw4FQ`.
- Original EXE remains on REA (50,611,200 bytes); its identity is recorded in `docs/ARTIFACT_INVENTORY.md`.
- All 19 unique XML resources and derived catalogs are published as gzip/base64; restore with `python scripts/restore_payloads.py --root .`.
- No firmware image or passive serial capture was obtained in this session.
- No packets were sent to physical ESC hardware.
- REA regex risk: `case_sensitive: false` on `rea-search_strings` for large PE causes Ghidra timeout. Always use `case_sensitive: true` and `mode: "literal"` on large PEs.
