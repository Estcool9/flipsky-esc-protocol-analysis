# Windows V1.7 — profile selection, serial settings, setup commands

Static analysis only (REA / Ghidra 12.2 checkpoint), nothing executed or contacted. Image: extracted VFS application, SHA-256 `e0cb1d84b8e2ee836c0a52270e07ee8c6038f4710a5b950b6dfea1bb2394911c`.

## Parameter tables
- **Observed:** `FUN_00492570(_, major, minor)` walks `://ftesc` and matches the **directory name** split on "." against the two integers, then builds `MotorSetupValueTable_official.xml`, `ControlSetupValueTable.xml`, `TopFlowSetupValueTable.xml`, `FirmwareVersionInf.xml`.
- **Observed:** `ftesc/1.7/FirmwareVersionInf.xml` only holds one enum label, `1.7`.
- **Inference:** V1.7 loads the `1.7` official motor + non-beta control tables; `_beta` files appear unused. The call-site arguments and the CMD 0x11 reply handler were not re-traced.

## Serial port
- **Observed, re-checked:** `FUN_00480f60` sets data bits 8, parity none, stop bits 1, flow control none, opens read/write. No DTR/RTS import.
- **Inference:** default baud rate 115200 (passed in by the caller), consistent with the V1.6 protocol document.

## Setup commands
- **Observed:** reads `0x1C` (`FUN_00496bf0`, automatic read), `0x09`, `0x0A`, `0x3B`, `0x3C`; writes `0x07`, `0x1B`, `0x3A`.
- **Inference:** block `D2C6EF10` = motor table, block `4879187D` = control table (block order and combined profile string; response decoder not traced). Which button sends `0x1B` vs `0x07` is **unknown**.

## Keepalive and polling
- **Observed:** no sender found going through `FUN_00495910` emits `0x19` or `0x00`; one factory call with a variable command (`0x4a087a`) is unidentified.
- **Unknown:** whether controller firmware requires `0x19` (the V1.6 protocol document says it does for control). The later V1.7 ledger found no keepalive: the setpoint is re-sent every 50 ms.

## To settle on hardware
1. Does the controller answer one-shot `0x00`, or only the `0x1A` automatic report?
2. Does a `0x1C` reply match the version tables byte for byte?
3. Is `0x1B` echoed unchanged by a following `0x1C`?
