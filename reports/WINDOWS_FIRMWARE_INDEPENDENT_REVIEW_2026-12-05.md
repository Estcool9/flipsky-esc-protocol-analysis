# Independent review: Windows V1.7 firmware stream correction

**Date:** 2026-12-05. **Result:** no blocking defect found. The native evidence supports the footer correction, ACK interpretation and timeout-only retry description. The offline codec change is ready for integration within its documented scope.

## Independent native verification

The reviewer separately read the original PE, wrapper, extraction manifest and existing native-export index as user `rea`. The checker did **not** import or execute the submitted evidence collector. It independently parsed PE sections/imports with pefile, decoded code bytes with Capstone and calculated CRC vectors with a bitwise implementation.

Results:

- All four input identities match the submitted proof.
- All **13 selected native exports** match their index hashes.
- All **11 selected import bindings** match the original PE's import directory and raw IAT hint/name RVAs.
- All **21 code windows** match the native file offsets, bytes, SHA-256 values and independently decoded instructions.
- The complete `.text`, `.rdata` and `.idata` sections match between the original application and the exact distributed wrapper.
- All **256 low/high CRC-table entries** match reflected polynomial 0xA001.
- All **six synthetic vectors** match a separate bitwise CRC calculation, including the 200,600-byte maximum-size example.
- The response-dispatch table maps CMD 0x16 and 0x18 to the recorded native branches.

The verified input and locator detail remains in [the submitted evidence](../analysis-data/windows-v1_7-firmware-stream-proof-20261205.json). These are selected static checks, not a count of total application semantics.

## Decisive semantic checks

At **0x485226**, ECX comes from `[EBP+8]`, the original image object, while the first explicit stack argument is the footer local at `EBP−0x60`. IAT **0xF591A8** resolves to `QByteArray::append(QByteArray const&)`. The footer was built from the saved original image length and its original CRC. The subsequent size read and 240-byte slicing operate on the mutated image. This supports `IMAGE || N_BE32 || CRC_BE16`, appended before block encoding.

The response dispatcher converts the first erase/write data byte into a boolean. On Qt invoke operation 1, each callback stores **+1** for true or **−1** for false and quits its event loop. The per-block attempt counter starts at three. The branch at **0x4853C5** retries only result **−10**; counter exhaustion replaces it with **−20**. A negative received ACK is therefore not a retry condition in this path. This reasoning is based on the Windows instructions, not on the Android implementation.

The report accurately notes that the local chunk is removed before the result comparison, and that consumed-byte progress includes the footer while the denominator is original N. It also keeps the authentication preflight and device acceptance outside this bounded result.

## Codec and API review

All **14 existing firmware tests** in the submitted revision passed independently. The boundary vectors exercise a trailer that shares a block, crosses a block boundary, or requires an extra final block; they also check per-block XOR restart and the unchanged original-image upper bound.

Comparison with the repository's previous codec confirms:

- `build_write_info(block)` still encodes one selected raw block.
- The block XOR transform, erase command encoding and existing CRC helper behavior are unchanged.
- Whole-image iterators preserve their signatures and generator behavior, while deliberately correcting their output to include the six metadata bytes.
- Their previous rejection of an empty image remains an explicitly documented API policy, separate from native lower-bound evidence.
- Repository search found no other implementation caller of the whole-image iterators beyond their tests and documentation.

The test expectation changes follow the recovered stream contract; they do not merely accommodate an unexplained output change. No extra redundant tests were added during review.

A nonblocking documentation suggestion was sent to the author: cite the pinned Qt 5.15.2 `QByteArray` implementation/API alongside the Qt5Core import rather than a Qt 6 documentation URL. No native evidence or codec correction depends on that editorial choice.

No executable, device, Bluetooth connection, serial port or firmware transfer was used during this review. A passing static/offline review does not establish a successful bootloader update or hardware compatibility.
