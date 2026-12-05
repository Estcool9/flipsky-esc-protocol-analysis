# Android V1.6 firmware update: client state machine and stream trailer

**Checkpoint:** 5 December 2026. **Method:** read-only QML, retained Ghidra export and direct AArch64 instruction review. **Hardware validation:** none.

## Findings that change the previous interpretation

For the exact Android V1.6 ARM64 build, the client accepts an image of at most **200,600 bytes**, appends a **six-byte size/CRC trailer**, and sends the combined stream in chunks of at most **240 bytes**. The size guard is shared by the bundled and custom-file paths. The old 150 Kbyte statement describes a UI message, not the native bound.

The firmware authorization reply is **CMD 0x22 → `writeEncryptSuccess(bool)`**, derived from whether the reply's first data byte is nonzero. The previous report incorrectly associated this firmware path with the integer setup-secret signal and its zero-success convention. The firmware callback stores the boolean and quits the event loop; the inspected caller checks whether the timer remains active and does not read that stored boolean before proceeding. This is a recovered **client-side control-flow condition**, not proof of device-side authorization acceptance or a successful update.

The full evidence is [android-v1_6-firmware-evidence-20261205.json](../analysis-data/android-v1_6-firmware-evidence-20261205.json). It verifies 20 existing native exports and records 20 bounded instruction windows with file offsets and hashes. [The state model](../analysis-data/android-v1_6-firmware-state-model-20261205.json) separates observations, derived byte layouts and unresolved device behavior.

## Artifact identity and address systems

| Artifact | SHA-256 |
|---|---|
| Android V1.6 BLE APK | `26404ff6467971ff7c0fedbe1f326c6b0ccb5722571b7309d9913818960b4d7e` |
| `libFilpsky_ESC_Tool_V1.6_20251014_arm64-v8a.so` | `7fba6a69f3719b70dfb7eee87c97e41aad2d8f48d1feec7058a0e5975a5ea2fc` |
| Extracted `FirmwareUpdate.qml` | `d530458be25182927880336041b344bae08fb1702a487e2a22e1f1a6c36775af` |

The library is 8,998,672 bytes and the QML file is 34,134 bytes. The existing APK/member relationship is retained from the corpus manifest; this collector independently hashes the library and QML, not a new APK extraction.

The current Ghidra export uses a **0x100000 analysis bias** relative to the ELF symbol values used in older reports. The collector reads `.dynsym` and verifies three coordinate anchors. No address is silently substituted:

| Function | ELF symbol coordinate / earlier reports | Current indexed Ghidra address |
|---|---:|---:|
| `firmwareUpdatePro` | `0x23316c` | `0x33316c` |
| `firmwareWriteToFtesc` | `0x2310b4` | `0x3310b4` |
| `writeEncryptSuccess` | `0x28117c` | `0x38117c` |

All addresses below use the current indexed Ghidra coordinate. The JSON also retains the ELF coordinate and file offset. Native exports reside under `/data/analysis/reports/android-v1_6-arm64-decompile-20261204/`; their index identifies Ghidra 12.2 and analysis profile `6ad470d97abeee2ee20271a9343b98b6e3f48331a6ea9f26503f91e9fac8fbbf`.

## 1. QML entry conditions and boot transition

The QML sets `esc_status_type` from `onFtescFirmwareVerRecType`. Status **0xAC** enables flashing and disables boot entry; **0xEF** disables flashing and enables boot entry. These are client UI labels and gates, not an independent hardware-state measurement.

The explicit boot-entry action checks the connection and rejects the CAN-forwarding selection before showing its confirmation. On confirmation, it calls `enterBootMode`, disconnects, waits 500 ms, shows the reconnect notice and waits another 200 ms. The native method at `0x33108c` delegates to `UartComm::ftescJPMBootMode` at `0x34a860` (CMD 0x13).

The CAN-master guard is located in that **boot-entry button**. The inspected flash-confirmation handler and native `firmwareUpdatePro` do not independently establish a universal master-only gate for every upload path. The earlier broad UI statement should be read with this narrower scope.

The flash dialog sets confirmation true, schedules a zero-interval timer, temporarily disables the other firmware-selection tab and the flash button, then calls `firmwareUpdatePro(mode, status, confirmed, bundledName, customFile)`. This review models the normal QML modes **0 and 1 with confirmation true**. Arbitrary native invocation with other modes or false confirmation is outside the reconstructed normal path.

Evidence: QML anchors in the JSON; resource lines 486, 593–665, 701–768; native exports `0x33316c`, `0x33108c`, `0x34a860`.

## 2. Source selection and common size guard

`firmwareUpdatePro` first checks the connection, returning **-1** when unavailable, and then status 0xAC, returning **-2** otherwise. Mode 0 reads `:/ftescFw/<selected name>`. Mode 1 checks a `.bin` filename and opens the custom file. Invalid extension yields **-3**; file-open failure yields **-4**.

The paths join before the image-size comparison. The instructions at `0x333654–0x333664` build **0x30F99 = 200,601**, compare the image size against it, and branch to the accepted path only when smaller. Rejection returns **-5**. Thus the maximum accepted image length is **200,600**, before any trailer is added. No positive-length guard is present in this inspected size gate; this does not establish that an empty file is useful firmware.

The QML's -5 message says 150 Kbyte. Its wording does not describe the implemented threshold. The 165,880-byte bundled images recorded in the resource inventory fit the native bound without needing a separate size exemption.

Evidence: native `0x33316c`; instruction window `common_size_gate`; QML -5 case. This supersedes the custom-only 150 Kbyte interpretation in the earlier [resource report](ANDROID_V1_6_QML_VALUESETUPS_AND_FIRMWARE_RESOURCES.md).

## 3. UUID and authorization response: two distinct ACK families

The normal path requests UUID data (CMD 0x21), starts a single-shot **2,000 ms** timer and waits on `ftescGetUuidAck`. Callback `0x335ee4` copies 12 bytes from that response into the input buffer and quits the event loop. On timely completion, four following bytes are set to **01 01 01 01**. This identifies the 16-byte application-side TEA input as the first 12 UUID-response bytes followed by those four bytes. Device-side interpretation and validation are still unknown. No key material is reproduced.

The encrypted buffer is sent through `writeMcuEncrypt` (CMD 0x22), followed by another **2,000 ms** wait. Its actual reply path is:

| Stage | Recovered behavior | Evidence |
|---|---|---|
| Dispatch | Read the first CMD 0x22 data byte and convert nonzero to `true` | `UartComm::uartPackHandle`, `0x349480–0x3494b0` |
| Signal | Emit `writeEncryptSuccess(bool)` | Same instruction window and signal identity |
| Callback | Store that boolean, then quit unconditionally | `0x3362bc–0x3362fc` |
| Caller after wait | Test `QTimer::isActive`; timeout returns -7; timely completion reaches firmware writing | `0x333b40–0x333bd8` |

Within this method, the stored boolean local has only an initialization store and address-taking reference; no value read appears after the callback. Both pseudocode and direct instruction review support the timer-only progression. This is not a claim that the bootloader will accept or execute a rejected update. A replacement should represent a received response and its positive/negative result separately, while retaining this observed behavior in the comparison record.

The separate signal `ftescMotorSignalSecretKeyCheckAck(int)` is emitted on the **combined setup-read CMD 0x1C path**. Its slot sets a state flag on 0 and clears it on -1; other values are not shown to clear that flag. That setup signal is not the firmware CMD 0x22 reply. The earlier report's firmware `ACK == 0` claim is superseded.

Evidence: `uuid_timer`, `uuid_reply_copy`, `uuid_padding`, `authorization_timer`, `authorization_dispatch`, `authorization_callback_binding`, `authorization_callback`, `authorization_result_gate`; native setup slot `0x33428c` and dispatcher `0x349380`.

## 4. Erase, stream construction and transfer

### Erase uses the original image size

The writer obtains original image length **N**, passes N to `eraseFirmware`, and the builder emits CMD **0x16** followed by its U32 serialization. The call arguments are present in instructions even though the retained decompiler omits several C++ arguments. The erase wait is **20,000 ms**. Its boolean callback maps true to **1** and false to **-1**; no response leaves the default **-10**. Only result 1 continues to stream preparation.

Evidence: `writer_erase_argument`, `erase_method_forward_argument`, `erase_info_builder`, `erase_timer`; native `0x330ea4` and `0x334cb0`.

### The size and CRC are a trailer

After erase succeeds, the writer computes CRC over the **original N image bytes**, serializes N as I32 and the CRC as U16, and calls `QByteArray::append` with the image as receiver and that six-byte buffer as argument. The resulting pre-transform stream is:

`IMAGE[N] || N_BE32 || CRC16_MODBUS(IMAGE)_BE16`

The size is nonnegative within the observed bound, so I32 and U32 have the same four-byte representation here. Direct instruction review of both numeric serializers confirms high byte first. The collector also compares **all 256 entries of both native split CRC tables** with the reflected 0xA001 algorithm: they match, initial value is 0xFFFF, and `123456789` produces 0x4B37.

This resolves the size/CRC buffer's consumer for **this Android build**. It does not resolve or modify the separately scoped Windows V1.7 stream interpretation.

### Chunk boundaries include the trailer

The writer slices the combined stream into at most 240 bytes. It does not reserve a separate final command for the trailer; that trailer can share a block with image bytes or cross a block boundary. For synthetic examples:

| Image size N | Stream length N+6 | Chunk lengths |
|---:|---:|---|
| 234 | 240 | 240 |
| 235 | 241 | 240, 1 |
| 239 | 245 | 240, 5 |
| 240 | 246 | 240, 6 |

CMD 0x18's native byte transform is a subsequent layer. The new offline module deliberately models only the pre-transform stream; no authorization data, XOR table or transport operation is included.

Evidence: `original_size_crc_and_append`, `u16_byte_order`, `i32_byte_order`, `chunk_size_and_slice`, CRC-table check and native `0x3310b4`.

## 5. Retry and result semantics

The block-response dispatcher reads the first CMD 0x18 data byte as a boolean. Callback `0x335320` maps true to **1**, false to **-1**. The wait helper at `0x334cfc` has a **2,000 ms** timer and default timeout result **-10**.

Helper `0x331628` retries **only -10**, with **three total attempts**. It immediately returns a positive or negative received response. Three timeouts produce **-20**. A negative acknowledgement is therefore not the same as a timeout and does not consume three retransmissions in this recovered path.

The writer removes the selected chunk from its local buffer after the helper returns, then examines the result. Result 1 advances; other results stop. No resume checkpoint is established by this routine. The completed-byte counter includes the six trailer bytes, while the progress denominator remains N. For N > 0, the last in-loop value can therefore exceed 1 before the final completion event resets progress to exactly 1. This is uploader progress, unrelated to the repository's project-completion percentage.

`firmwareUpdatePro` returns **-8** when the erase/write routine fails and **1** when it succeeds. On 1, QML waits 5,000 ms and disconnects, asking the user to reconnect. That client success follows the last accepted block response; no device readback, rollback or image authenticity verification is established here.

## 6. Reproducible outputs and limits

`scripts/inspect_android_firmware_evidence.py` hashes the exact inputs, verifies the selected native-export digests, checks ELF/Ghidra coordinate anchors, records instruction windows and verifies the native CRC tables. Run it on the existing analysis host with Capstone:

```bash
python3 scripts/inspect_android_firmware_evidence.py \
  --library /path/to/libFilpsky_ESC_Tool_V1.6_20251014_arm64-v8a.so \
  --index /path/to/android-v1_6-arm64-decompile-20261204/decompile-index.json \
  --qml /path/to/FirmwareUpdate.qml \
  > analysis-data/android-v1_6-firmware-evidence-20261205.json
```

`scripts/ftesc_android_firmware.py` independently builds and checks the raw size/CRC trailer and splits the resulting stream. Six tests cover the known CRC vector, trailer placement, chunk boundaries, the 200,600-byte bound, empty representation, corruption and input types. All six pass. It uses the repository's existing CRC primitive and contains no embedded key or firmware bytes.

The native client evidence is stronger than the previous resource-only interpretation, but these remain open: hardware/SKU-to-image binding, exact bootloader flash layout, device authorization behavior, update authenticity, late/duplicate response correlation, interruption recovery, any rollback, and physical-device outcomes. Ghidra's retained pseudocode has incomplete C++ prototypes; instruction checks are supplied for the disputed fields and gates. This work does not claim complete application decompilation or raise hardware validation above zero.
