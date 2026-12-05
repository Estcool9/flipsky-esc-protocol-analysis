# Independent review: Android V1.6 firmware client

**Date:** 2026-12-05. **Review result:** no blocking defect found in the scoped static findings or offline stream codec. No executable, firmware transfer or hardware operation was run.

## Independent checks

The reviewer separately read the existing ELF and retained exports on the analysis host, as user `rea`. The library SHA-256 is `7fba6a69f3719b70dfb7eee87c97e41aad2d8f48d1feec7058a0e5975a5ea2fc`; the index SHA-256 is `2f705f4d242115b33f05f351b6972ed7745e0ef489b8624fe6e825219b5497ff`. The QML digest also matches the submitted evidence.

All **20 selected native-export digests** and **20 instruction windows** were independently checked. The verifier derived file offsets from the ELF `PT_LOAD` headers, checked every window hash, decoded the bytes with Capstone, and compared the instructions and indexed direct-call names with `analysis-data/android-v1_6-firmware-evidence-20261205.json`. These are selected evidence checks, not a count of all application behavior.

The six existing `test_ftesc_android_firmware.py` tests passed independently. They cover the known CRC vector, footer placement, block boundaries, the original-image bound, empty representation, corruption and accepted input types. No redundant tests were added.

## Authorization and setup ACK are separate

The ELF relocation at **ELF VA `0x887e38` / indexed VA `0x987e38`** resolves to `_ZN8UartComm19writeEncryptSuccessEb`. This independently ties the firmware caller's signal operand to the boolean signal.

The reviewed connection chain is `0x333d6c → 0x335f4c → 0x3360c8`; the slot object's dispatch at `0x336144` handles operation 1 through `0x336218 → 0x336248 → 0x3362bc`. The callback stores the supplied boolean and calls `QEventLoop::quit` without a boolean-dependent branch. The normal caller path at `0x333b40–0x333bd8` tests `QTimer::isActive`; timeout yields -7, while an active timer reaches `firmwareWriteToFtesc`.

The retained dispatcher separately places `writeEncryptSuccess(first_byte != 0)` in CMD **0x22**, and `ftescMotorSignalSecretKeyCheckAck(int)` in the combined setup-read CMD **0x1C**. The setup slot sets its flag on integer 0 and clears it on -1. Those are different response families.

The evidence supports the bounded conclusion that the inspected firmware caller progresses on a timely callback without consulting the callback's stored result. It does not show device acceptance, a successful flash, or a hardware authorization outcome. The collector's literal stack-offset reference scan is supporting evidence, not a general alias-analysis proof; the explicit callback and post-wait branches supply the decisive local control-flow evidence.

## Stream and model scope

The instruction arguments confirm appending the six-byte **original size in BE32, then CRC16/MODBUS in BE16** after the original image, followed by slicing the combined stream into at most 240 bytes. The codec preserves the 200,600-byte original-image limit and keeps the separate CMD 0x18 transform outside its API. Empty-byte representation is explicitly not described as valid firmware.

The JSON model's 19 transitions describe the normal QML modes 0/1 with confirmation true for this exact ARM64 build. They do not purport to enumerate the runtime, all native invocations, the bootloader, or other builds. No percentage of semantic completion follows from the transition count.

One nonblocking precision was sent to the author: the implementation consumes the selected chunk from its local buffer after the helper returns and **before** checking success. The prose already states this accurately; the failure transition can mention it too so that the machine-readable model is equally precise.
