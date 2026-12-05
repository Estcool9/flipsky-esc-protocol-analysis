# Progress log

## 2026-12-04 — TopFlow resource binding and cross-platform profile evidence

- Traversed the V1.7 Qt resource tree with independent registration-argument evidence: 42 nodes, 32 named files, 27 distinct payloads and no structural/decompression errors. The TopFlow path resolves to the already extracted 62-parameter XML, SHA `0e3f2d99e64222b9cfdcb6dbb7446ea21cae4824d8f90977220ca88a688bcf57`. Earlier filename searches inside XML did not prove resource absence.
- Published 24 named profile occurrences mapped to all 19 existing XML/catalog identities. Verified every occurrence against the restored XML and ordered catalog, including source SHA, XML size/hash and ordered/omitted counts. The internal `/1.6/` TopFlow path belongs to this same V1.7 executable.
- Scanned all nine Windows releases with verified input identities: 94 profile occurrences, 24 distinct XML bodies and 17 ordered ID/type schemas. All three V1.6 editions share 14 XML bodies; V1.7 retains them and adds five. The schema-2 metadata projection preserves repeated enum labels, unknown fields, attributes and element order; a middle enum-label change cannot disappear from the fingerprint.
- Extracted and identified the three Mac application executables without mounting or executing them. Native instructions prove each CAN wrapper `[0x10, id, INFO]` and BLE FFF0/FFF2/FFF1 roles, WriteWithoutResponse, CCCD 0100 and 20-byte chunks. V1.6 introduces a sendNextPacket path and a six-value ADC signal reader; the dispatch opcode edge remains separately unresolved.
- Compared Mac and Windows XML hash sets: 7/9 identical for V1.4, 11/12 for V1.5, 14/14 for V1.6 against Windows 2025-10-14. Equal labels or profile counts are insufficient to infer platform parity.
- Extended the source-indexed protocol matrix to 25 claims, 16 sources and nine scopes. Corrected stale unchanged-INFO wording for the V1.7 CAN helper without claiming its final bytes from the Mac evidence.
- Integration validation: 220 offline tests passed, zero skipped; compilation and diff checks passed; all 26 compressed payloads restored successfully. Independent review fixed Mac cache/source binding, plist identity checks, archive path aliases and non-profile XML reparsing. See [the resource integration review](../reports/RESOURCE_INTEGRATION_REVIEW_2026-12-04.md).

Detailed evidence: [Windows profile corpus](WINDOWS_PROFILE_CORPUS_2026-12-04.md), [Mac comparison](MACOS_V1_4_V1_5_V1_6_STATIC_COMPARISON.md), [TopFlow binding](WINDOWS_V1_7_QT_RESOURCE_BINDINGS.md). These results resolve resource identities and bounded static behavior; SKU, target firmware, final Windows helper semantics and live hardware remain distinct unknowns.

## 2026-12-04 — Verified acquisition and static triage of every supplied ESC Tool release

- Acquired all 15 distributions in the Flipsky ESC Tool subtree (nine Windows, three Android, three macOS; 679,786,643 bytes) through authenticated downloads, exact-size checks and SHA-256 receipts. All transferred copies were independently hashed on REA.
- Acquired the additional root-level V1.7 occurrence and proved its size/full SHA-256 identical to the V1.7 subtree artifact. There are 16 verified source occurrences and 15 distinct distribution files; no filename/size-only deduplication.
- Added `triage_corpus.py` and 11 targeted tests for bounded PE/APK/UDIF inspection and selective APK extraction. Real intake exposed a virtual-address mapping bug: `.enigma1` raw data was incorrectly treated as entirely mapped. The corrected reader separates declared virtual extents from stored raw bytes and still rejects real virtual overlap.
- Corrected full-corpus run: exit 0, 15 matching hashes/sizes, zero inventory issues. Every Windows image exposes 200 normal imports under the static mapping. Three APK inventories identify eight application libraries across their ABIs; those libraries/resources were extracted without executing them.
- Published the acquisition manifest, duplicate receipt, complete compressed inventory and its SHA-256/tool/source-manifest provenance. Earlier “not staged” observations are explicitly marked historical.
- Combined offline validation: 204 tests pass locally, no skipped tests; Python compilation and diff checks pass. The earlier capture/VESC PR #1 was merged after its Python 3.11 CI gate succeeded.

Native export queues, Java reconstruction and cross-version XML/macOS findings continue in separate measured reports. Intake completion does not close semantic reconstruction, packed-container contents or hardware validation.


## 2026-12-04 — Autonomous multi-version continuation: integration and VESC review

Three actual collaborative agents split native decompilation, VESC comparison and code review. Their outputs are reviewed and integrated centrally; the older OpenTerminal working tree with an uncommitted checkpoint edit remains untouched.

### Completed and verified in this change

- Added the common offline `CaptureDecoder` interface while preserving the explicit FTESC/VESC family on every frame. Fixed VESC total-wire-length accounting, including noncanonical wider headers.
- Reproduced a stream bug: a CRC-valid frame inside an incomplete outer frame could be emitted and corrupt the valid outer message. Ordinary input now retains incomplete candidates; ambiguous recovery requires an explicit caller-established boundary.
- Hardened `verify_decompile_index.py` against malformed JSON/schema, duplicate normalized addresses, reused files, missing/hash-mismatched outputs and paths escaping the export. Counts describe indexed outputs, never semantic completeness.
- Corrected `compare_elf_symbols.py` for GNU readelf's hexadecimal notation for large symbol sizes; exact-name matches remain candidates rather than proof of semantic equivalence.
- Reconciled VESC documentation with the existing Windows/Android evidence. The new machine-readable matrix has 22 scoped claims, 14 sources and seven opcode collisions. The VESC commits remain pinned; `configparams.cpp` was added with its exact blob identity.
- Validation: 193 tests passed, zero skipped; compileall and diff checks passed; 25 payloads restored; five regenerated catalog/profile files are byte-identical (19 profiles, 1,135 ordered values, 17 omitted values). Commands and limits are in [the integration review](../reports/INTEGRATION_REVIEW_2026-12-04.md).

### Acquisition and decompilation checkpoint

The authenticated Nextcloud inventory contains 15 application distributions: nine Windows, three Android and three macOS. The first additional copies (Windows V1.1, V1.2, V1.3 and macOS V1.4) were downloaded with exact-size checks, SHA-256 receipts and transferred to the REA incoming directory. The remaining acquisition and per-version triage are a separate ongoing work item; original Nextcloud bytes have not been replaced.

The previous CLI workers had produced `provider_unavailable` because `GHIDRA_INSTALL_DIR` was missing. The worker environment now supplies the installed Ghidra and JDK paths. A resumed V1.7 batch progressed from 1,365 written outputs to 1,876, with one explicit decompiler failure; V1.6 August produced an initial 512 outputs. These are transient batch observations, not final corpus totals. A following measured manifest will record independent inventory denominators, failures, untouched addresses, export hashes and final process status.

No binary sample was executed and no device command was sent. The historical replacement-readiness percentage is not raised on the basis of raw export counts.


## 2026-11-25 — OpenWebUI single LFM3 background sub-agent configured

### OpenWebUI configuration

- OpenWebUI 0.13.5 on Docker host 192.168.10.52; container returned healthy after the configuration restart.
- Enabled background sub-agents and constrained the deployment to one foreground and one background worker at a time.
- Limits: 16 tool-call rounds per worker and 6,000 characters returned to the parent.
- Configured one LFM3 target (`local.lfm3:latest`) on the saved Qwen3.8/Qwen3.6 parent models. Enabled the Sub-agents builtin category.
- Parent prompts now set `delegate_task.model_id` to the single model ID exposed by that parent's Sub-agents list and use `background=true`. The target is dynamic, so replacing the one model in Workspace → Models does not require editing the prompt. The worker prompt requires tool-first behavior, evidence and no recursive delegation, hardware writes or GitHub commits.
- Qwen parent metadata/system prompts were persisted directly in OpenWebUI's model rows; this does not create a Workspace model-history revision. Exact state and database backups are documented.
- Database backups were taken before configuration changes; paths and exact settings are documented in [OPENWEBUI_SUBAGENT_SETUP](OPENWEBUI_SUBAGENT_SETUP.md).

### LFM3 tool-call check and caveats

- A harmless direct Ollama API tool-call probe succeeded with `think:false` in 1.35 seconds.
- With a tool-first system prompt and default thinking, the same probe succeeded in 5.62 seconds (62 generated tokens). This is a direct Ollama probe, not a full OpenWebUI delegation test.
- Latest `ollama ps` showed LFM3 using 100% CPU, context 4096. Ollama runs in Proxmox CT 102; the Proxmox host has no NVIDIA device nodes or `nvidia-smi`, and CT 102's optional GPU bind mounts resolve to mode-000 device nodes (`nvidia-smi`: GPU access blocked by OS). The connected Ollama endpoint is CPU-only in practice, so the RTX 2060 is not available to this OpenWebUI connection. No GPU/LXC passthrough changes were made.
- OpenWebUI logs contain repeated `InvalidToken. Stored OAuth client data is invalid` errors for MCP OAuth clients. Affected connectors need reauthorization; no secret key or tokens were changed.

### Project score

- Overall reverse-engineering project score remains **72.6% (73% rounded)**. This infrastructure configuration adds no protocol coverage and does not change the score.
- No ESC hardware was contacted; no firmware was flashed.

### Commits

- `21d9cb3c1b943a2332fff717783f4a229e0b8bdd` — added [OPENWEBUI_SUBAGENT_SETUP](OPENWEBUI_SUBAGENT_SETUP.md).
- `7977e3c9c32fb1e98c875d964c59fc94482d5834` — linked the setup guide from README.
- `586d5b1757cddefa3cffd0167588f05e11683235` — clarified the CPU-only Ollama/GPU access diagnosis.
- `aff4809de835b54f83539d4c6f028e1016d92614` — documented the model-history caveat.
- `2e493478598ccbd96215c9718efdfdd61d697eb8` — made the worker model ID dynamically swappable per parent.

---

## 2026-11-25 — V1.7 TopFlow read selector and CAN-forward TX helper traced

**Binary:** V1.7 2026-10-29 (`dba48a24…`), REA 6.10.1 / Ghidra 12.2.

### Artifact and preservation

- V1.7 source at CT107 `/data/samples/Flipsky_ESC_Tool_V1.7_20261029.exe`: 50,611,200 bytes; SHA-256 `dba48a24cf8a65c16e752037ffa93407c0ebf9fa39883d03180db35bce557b38`.
- Read-only working copy staged at `/data/analysis/pe/v1.7_20261029/Flipsky_ESC_Tool_V1.7_20261029.exe`; hash/size verified, original preserved.
- V1.6 retained Evidence exported to `/data/analysis/reports/evidence-v1.6-pre-v1.7-20261125.json` (232 records, 19,440,198 bytes), then V1.6 was closed normally before opening V1.7.

### TopFlow selection and request

- String inventory confirms `ftesc/1.7/TopFlowSetupValueTable.xml` at `0x52ed00`; `FUN_00488010` selects this path when its selector argument is 1. Other values select the combined Motor/Control setup table path.
- `FUN_00487fc0` maps selector 1 to `TopFlowMainController`.
- `FUN_0048c700` is the Read Setup event path; it reads object offset `+0x40`. Value 1 selects manual setup; other values use the automatic realtime-data ACK path.
- `FUN_004891d0` dispatches automatic setup reads using the same selector: 1 -> `FUN_004972f0`; other -> `FUN_00496bf0`.
- `FUN_004972f0` logs `Send TopFlow setup read command`, calls the command factory with `0x3B`, applies a pending-response/factory-restore guard, and sends through `FUN_00495910`.
- The exact product/SKU meaning of selector 1 and the actual TopFlow XML bytes remain unknown.

### V1.7 CAN-forward correction

- `FUN_00495910` reads the command byte from the QByteArray. When UartComm `+0x0C` (canForward) is active, it calls protected helper `PTR_FUN_00f591c0` with UartComm `+0x10` (canId), then with literal `0x10`, before forwarding through `FUN_004bbc20`.
- The TopFlow 0x3B request explicitly uses this shared helper; 0x3B is in the diagnostic setup-command range 0x3A–0x3D.
- This supersedes the earlier negative conclusion that V1.7 `FUN_00495910` simply forwarded the QByteArray unchanged. The two helper invocations are directly observed; the helper target is Enigma-protected (`0x00b5aadc`) and the lower send target (`0x00b5ac7c`) is also undecodable, so the emitted byte sequence is not yet proven by disassembly or capture.

### Bounded Qt/RCC scan

- Rizin PE inspection found no standard PE resource entries (`rz-bin -U` empty). The parsed .rdata file-offset range is 0x11DA00–0xB28E00.
- A bounded scan of .rdata for common zlib headers found 41 complete streams (36 unique payloads), of which 19 parsed as XML. They are the existing ValueSetups resources; no TopFlow table payload was recovered.
- The same scan of other PE regions found 2,648 candidate header positions but no complete zlib streams. Three raw `<?xml` candidates in .enigma1 are garbled and not parseable; they remain unclassified.
- qResourceFeatureZlib and qRegisterResourceData name strings occur in .idata, but their Ghidra xref lists are empty; they are not proof of a live registration call.
- Full V1.7 Evidence export: `/data/analysis/reports/evidence-v1.7-topflow-can-20261125-final.json`, 308 records, 32,692,246 bytes, 0 unknowns, SHA-256 `3b94f6ae5e3ab59b9031c517ab33c4e642f876e612490bc7c23aa1f0fce25413`.

### Progress

- Overall project estimate remains 72.6% (73% rounded); this scan did not recover the TopFlow payload or implement new functionality.

### Evidence IDs

- TopFlow string search: `ev_8af1e4554c4ea676dc76a0ef18e14f0ef77a04d6c76e5242cb4802ee51b2d4f3`.
- Selector-to-table helper: `ev_235d3fba5a5d3ea3a0063220e75e6dcf0ce439b7948bf7a6c176853bae419996`.
- Read Setup handler: `ev_3c9d8b16b9747ab4221f94a6c1b0a053881cc6edb97777dc54e20dea8c07b554`.
- TopFlow send command: `ev_3459543a9785d2fb17b4791c0aa3d262101352745b8df0e697175642abe9b634`.
- Shared TX helper: `ev_5577ccc5290ab681440823555f6ab93ba5406f09896f8c684001c6f96e6b6b4b`.

### Progress

- Overall weighted estimate unchanged: **72.6% (73% rounded)**. This is a new reverse-engineering finding, not implementation or hardware validation.
- No test suite was run and no ESC hardware was contacted; no UART/CAN/BLE command was transmitted.

---

## 2026-11-25 — V1.6 CMD 0x10 CAN-forward wrapper confirmed in TX helper

**Binary:** V1.6 2026-09-12 (`051d57a7…`), Ghidra 12.2 via REA 6.10.1, checkpoint active.

### Facts (DIRECT CODE EVIDENCE)

- `FUN_00492ab0` decompiled fully (REA evidence `ev_9407521b152a83ed0c9eb9e261cdfff4faea8a455c2c11d9a5c1fbe5020ed0ca`).
- **UartComm `+0x0C`** = CAN-forward enable flag (byte, non-zero = active). Confirmed by pseudocode branch `if (*(char *)(in_ECX + 0x0C) != '\0')`.
- **UartComm `+0x10`** = CAN slave target ID (byte/char). Confirmed by `PTR_FUN_00c53314((int)*(char *)(in_ECX + 0x10))`.
- When canForward is active, the UUID helper pointer `PTR_FUN_00c53314` is called twice: once with the slave ID, once with the literal `0x10`. This is the **inline CMD 0x10 wrapper insertion** mechanism in V1.6.
- After the CAN wrapper calls, the standard UART frame builder (`PTR_FUN_00c535b0(param_1)`) is called with the original payload.
- String `"Sending to ESC:"` is embedded in this function (confirmed via pseudocode).
- Function has 25 callers, 11 direct callees, 14 computed call sites. Callees include `0x4b55f0` (cleanup) and 10 functions in the `0x854f08–0x856b18` range (Enigma/Qt virtual).

### Hypotheses

- The two calls to `PTR_FUN_00c53314` with `slave_id` then `0x10` likely build the prefix `[0x10][slave_id]` before the actual payload bytes, matching the public FTESC V1.6 UART protocol CMD 0x10 format (`CMD | CAN_ID | nested_payload`). This is a STRONG INFERENCE based on the argument order and the known protocol spec; the exact byte sequence is not directly readable from the Enigma-protected helper.

### Unknowns

- Exact byte-level output of `PTR_FUN_00c53314` (Enigma-protected, 1-byte Ghidra body, unresolvable statically).
- Whether V1.7 performs CMD 0x10 insertion through a path not yet traced (separate signal, BLE path, or gateway-specific slot).
- Slave response routing in both V1.6 and V1.7.

### Architectural difference V1.6 vs V1.7 (CONFIRMED)

- V1.6 `FUN_00492ab0`: inserts CMD 0x10 wrapper inline **before** calling the frame builder.
- V1.7 `FUN_00495910`: passes QByteArray unmodified to the frame builder signal. No CMD 0x10 insertion observed in the normal transmit chain.

### Progress update

- CAN/gateway workstream: **65%** (up from 60%). The V1.6 insertion mechanism is now confirmed. V1.7 alternate path and slave response routing remain.
- Overall weighted estimate: **73%** (up from 72%).

### Commits

- `7464055983d5de47cf25ea54f1e884b118c0e2fe` — `docs/CAN_FORWARDING_STATE.md` updated with V1.6 TX helper analysis.
- `6e4c3673133cca4176134c3769a3b911ce857175` — `docs/ANALYSIS_CHECKPOINT.md` updated.

---

## 2026-11-22 — Project baseline

- Identified the Windows executable as PE32 x86, native, with no CLR/.NET header.
- Verified its SHA-256: `dba48a24cf8a65c16e752037ffa93407c0ebf9fa39883d03180db35bce557b38`.
- Observed unusual `.enigma1` and `.enigma2` sections; a protected/packed build is plausible, but the exact protector is not confirmed.
- Recovered and validated 13 Zlib-compressed XML resources.
- Built a reproducible catalog with 736 profile rows, 222 unique parameter IDs and 13 profile/resource variants.
- Identified Qt 5, C++, QML, QtSerialPort and QtBluetooth components.
- Mapped the first UART signal/slot connections in the FtescLowLevelFace initialization path.
- Published the project reports, analysis scripts, catalogs and all 13 extracted XML resources to GitHub. Larger text files are stored as gzip/base64 payloads; [the restoration guide](PAYLOAD_FORMAT.md) explains how to reconstruct them.

## 2026-12-05 — verified native cohorts, CAN import resolution and firmware-state correction

- Reverified the 15 acquired distributions and all 67,108 previously recorded pseudocode bodies; retained every failed export. Resumed two interrupted restored Windows exports and established an explicit 20-image application cohort separate from wrappers. See [session journal](SESSION_2026-12-05.md) and [generated dashboard](DECOMPILATION_PROGRESS.md).
- Resolved Windows V1.7 CAN prefix through exact preserved imports and instruction arguments; corrected the former RVA-as-code interpretation. See [CAN proof](WINDOWS_V1_7_CAN_IMPORT_RESOLUTION_2026-12-05.md).
- Reconstructed Android V1.6 firmware trailer, size gate, result mapping and timeout retry; corrected the firmware/configuration ACK confusion with an independent binary review. See [state machine](ANDROID_V1_6_FIRMWARE_STATE_MACHINE_2026-12-05.md).
- Reverified and compared all three Android DEX/Java output sets with explicit integrity anomalies and source/container identities. See [DEX comparison](ANDROID_DEX_COMPARISON_2026-12-05.md).
- Rechecked current VESC source pins, BLE chunking and configuration behavior, and corrected the offline CAN position encoder. The historical 72.6% readiness estimate remains separate from measured export fractions and unmeasured semantic completeness.
