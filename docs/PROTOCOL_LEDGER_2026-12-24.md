# FTESC protocol ledger, V1.7 (2026-12-24)

Binary: `Flipsky_ESC_Tool_V1.7_20261029.exe`, SHA-256 `e0cb1d84b8e2ee836c0a52270e07ee8c6038f4710a5b950b6dfea1bb2394911c`
(Ghidra 12.2, x86, base 0x400000). Static analysis only. Nothing was run, patched or sent to a device.
Addresses below are the request builder, or the response handler for response-only ids.

## 1. Commands

Send path: every builder goes through `0x495910`. Receive path: `0x481930`, dispatcher `0x4997a0`, jump table
`0x530e68` (62 entries, default `0x499c70`). All integers are big-endian. "-" means the reply is ignored.

| Id | Name | Layout (request / response) | Builder / handler |
|---|---|---|---|
| 00 | realtime data (response only) | id u8, error i8, Vbus s16/100, Ibatt s32/1e6, Imotor s32/1e6, erpm s32, duty s16/1e4, Tmos s16/100, Tmotor s16/100, cpu s16/1e4, encoder s32/1e6, optional roll, pitch, yaw s32/1e6 rad, PAS rpm s32 (parsed, never displayed) | - / 499a90 |
| 01 | CAN ids | none / one id per byte; 2000 ms | 4992f0 / 49af10 |
| 03 | duty | s32 ratio x1e5 | 496370 / - |
| 04 | current | s32 A x1e3 (0 = stop) | 496480 / - |
| 06 | brake current | s32 A x1e3 | 4968c0 / - |
| 07 | set motor setup | D2C6EF10 + motor values | 498d60 / - |
| 09 | get motor setup | none / D2C6EF10 + values | 497110 / 49b3b0 |
| 0A | get control setup | none / 4879187D + values | 497200 / 49aed1 |
| 0D | PPM signal | - / pulse width ms s32/1e6 | 498e70 / 49b550 |
| 0E | ADC signal | - / ADC1 V/1e6, ADC2 V/1e6, PAS rpm, PAS angle, motor erpm (/1), motor A/1e6 | 498f70 / 49b2c2 |
| 0F | identify motor over CAN | battery cells u8, CAN flag u8, rated A s16, per-cell cut-off V s16 x100, signal type u8 / string + u8 | 499180 / 49b435 |
| 10 | CAN forward | 10, canId, original INFO (single wrap) | 495910 / none |
| 11 | firmware version | none / major i8, minor i8, type u8 (AC = bootloader), name NUL, suffix i8 | 495ee0 / 49a730 |
| 13 | enter bootloader | none | 496280 / - |
| 14 | terminal text (response only) | text | - / 49aaf0 |
| 16 | erase firmware | size u32 / bool; 20 s | 495fe0 / 49aac0 |
| 18 | firmware block | up to 240 bytes XOR-masked, no index / bool; 2000 ms x3 | 4960e0 / 49aa90 |
| 1A | auto realtime | enable u8, rate u16 (UI: Hz, 50..1000) / ack | 4993f0 / 49aa80 |
| 1B | write motor+control setup | both blocks / ack without status | 498540 / 49b280 |
| 1C | read motor+control setup | none / both blocks; sizes must sum to len(INFO)-9 | 496bf0 / 49ab84 |
| 1D | restore / reset motor and control setup | none or CAN flag u8 / none | 497e20 / 49a6d1 |
| 1E | all ids (response only) | as 01 | - / 49a5c0 |
| 21 | MCU UUID | none / whole payload | 4969d0 / 49a4e3 |
| 22 | encryption check | 16 bytes / bool | 496ad0 / 49a4b1 |
| 23 | reboot | none | 498450 / - |
| 24 | samples text (response only) | text | - / 49a580 |
| 25 | d-axis current | s32 A x1e3 | 496590 / - |
| 26 | position | s32 deg x1e3 | 4967b0 / - |
| 27 | speed | s32 erpm | 4966a0 / - |
| 29 | IMU calibration | s32 x1000 / 9x s32/1e6 | 499070 / 49a382 |
| 3A | write TopFlow setup | 54464346 + values / ack | 498960 / 49a340 |
| 3B, 3C | read TopFlow (current, default) | none / 54464346 + values | 4972f0, 497900 / 499e83 |
| 3D | TopFlow restore ack (response only) | none | - / 499e00 |

`00 02 19 1E` are never built by V1.7. `0x02` and `0x19` (keepalive in the V1.6 document) have no handling.
Readers return 0 or empty on short data; there is no error reply or NAK. Pending guards last 1000 ms.

## 2. Behaviour of the official tool

- Control timer: the active setpoint is **re-sent every 50 ms** (`0x40b830`); no separate keepalive.
- It drives only when `input_signal_type` is 0 (`OFF`).
- Any non-zero telemetry error sends current 0 (`0x4115c0`).
- Telemetry is requested with `1A 01 <rate>`, not with a one-shot `00`.

## 3. Setup values and tables

- `valueTET` 7/8: `wire = round(internal x valDouScl)`; `evalScl` only scales the display (XML parser `0x4a4140`,
  serializer `0x4a0790`, decoder `0x4a0b70`). Ten motor settings differ: four battery cut-off voltages (x100),
  `motor_foc_h_s_v/_h_v_i/_h_v_m` (x10), `motor_foc_v_o_0/1/2` (x10000). Earlier code used `evalScl`; it is fixed.
- `valueTET` 9: raw float32.
- Markers: `D2C6EF10` motor, `4879187D` control, `54464346` TopFlow. Order: XML `ValueSeque`.
- V1.7 always loads the three non-beta 1.7 tables; another firmware version only triggers a warning.
- Serial: 8N1, no flow control; 115200 baud by default.

## 4. CAN and firmware update

- CAN replies are not wrapped on reception and carry no identifier: nothing ties a late reply to its target.
- Update: `0x486570` / `0x485130`. Bootloader check, size at most `0x30F98`, `21`, `22`, `16`, then `18` blocks with a
  `len u32 + CRC16` footer. The boolean returned by `22` is **never tested**. No model or signature check on the host,
  no abort, resume or final verification.

## 5. Unknown

Read in a second static pass (Qt parameter names and widget bindings):

- `0x29` returns nine s32/1e6: IMU roll, pitch, yaw, accelerometer X, Y, Z and gyroscope X, Y, Z offsets.
- The 2 ADC tab shows only ADC1/ADC2; the PAS tab uses all six `0x0E` values.
- The only caller of `0x1D` (Restore Factory Setup, non-TopFlow) passes flag 0.

The last `0x00` value is PAS rpm in the [V1.6 protocol](FTESC_UART_PROTOCOL_V1.6.md).

Still unknown: the `0x0F` signal type
(always 0 there), firmware effect of `0x1D` with flag 1, real units and values, device-side behaviour.

## 6. Needs hardware

Current-limited supply, motor unloaded and clamped, passive UART capture.

1. Motor timeout: stop sending the setpoint and time the stop; then pull the cable.
2. Does a one-shot `00` get a reply?
3. Capture `1A` at 50 and 200 Hz.
4. Read `1C` and compare scaled values with the official tool; change one cut-off by 0.1 V and diff.
5. Check the `1C` length against the table sizes.
6. Write the block back unchanged, then one harmless field, then an out-of-range harmless value.
7. CAN with two controllers: discovery, forwarded `11`/`1C`, late replies, slave unpowered.
8. Bootloader on a sacrificial board with a recovery programmer: wrong `22`, then erase/write.
9. Same board: wrong-model image and interrupted transfer.
10. BLE notification fragmentation and write size.
11. Move one ADC/PPM/IMU input at a time.
