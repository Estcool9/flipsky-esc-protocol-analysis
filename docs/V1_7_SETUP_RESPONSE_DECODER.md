# V1.7 typed setup-response decoding

> **DA32 correction — 2026-12-05:** Type `valueTET=9` is a manual four-byte DA32 codec, with IEEE binary32 bits for finite normal values. Native encoding canonicalizes −0 to +0; subnormal and exponent-255 classes do not have generic IEEE semantics. The offline configuration codec now supports finite normal values and zero explicitly, rejecting the other classes. See [the Windows/Android DA32 proof and catalog impact](DA32_NATIVE_CONTRACT_2026-12-05.md). Older percentage/row counts below remain their dated checkpoints.

**Binary:** `Flipsky_ESC_Tool_V1.7_20261029.exe`  
**Marker validator / block iterator:** `FUN_004A10C0`  
**Per-value decoder:** `FUN_004A0B70`  
**Value metadata lookup:** `FUN_004EBE20`  
**Analysis date:** 2026-11-22

## 1. Native response decode path

The setup response parser uses the same ordered ValueSetup metadata as the request serializer:

1. `FUN_004A10C0` reads a 32-bit big-endian marker using `FUN_0049D4B0`.
2. It compares the marker with the expected value supplied by the caller.
3. On a match, it iterates the ValueSetup vector at object offset `+0x18` in its existing order.
4. For each vector entry it calls `FUN_004A0B70`.
5. `FUN_004A0B70` resolves the parameter's metadata with `FUN_004EBE20`, reads the correct number/type of bytes, scales or converts the value, and updates the corresponding ValueSetup value if it changed.
6. On a marker mismatch, the native code logs `Invalid SecretKey` and returns failure.

The parameter ID is not sent in the response block. The XML `ValueSeque` order and local metadata determine how the byte stream is interpreted.

## 2. Marker validation is not the firmware TEA handshake

The strings “Invalid SecretKey” are used for a failed 32-bit setup marker check. The setup markers are fixed constants:
- motor setup: `0xD2C6EF10`;
- optional motor-signal block: `0x4879187D`;
- TopFlow: `0x54464346`.

This marker validation is distinct from firmware authorization, which uses a UUID-derived 16-byte TEA key and CMD 0x21/0x22.

## 3. Native read-type map

| Outer `valType` | `valueTET` | Native reader | Decoded representation |
|---:|---:|---|---|
| 1 | 7 | `FUN_0049D540(valDouScl)` | signed int16 ÷ scale |
| 1 | 8 | `FUN_0049D510(valDouScl)` | signed int32 ÷ scale |
| 1 | 9 | `FUN_0049D570()` | DA32 BE; finite normal/zero domain validated by the offline decoder |
| 2 | 1 | `FUN_0049D370()` | unsigned byte |
| 2 | 2 | `FUN_0049D330()` | signed byte |
| 2 | 3 | `FUN_0049D400()` | unsigned int16 BE |
| 2 | 4 | `FUN_0049D3B0()` | signed int16 BE |
| 2 | 5 | `FUN_0049D4B0()` | unsigned int32 BE |
| 2 | 6 | `FUN_0049D450()` | signed int32 bit pattern |
| 4, 6, 7 | any observed | `FUN_0049D330()` | signed byte |

The current XML catalog has no `(valType=2,valueTET=2)` rows; the native decoder nevertheless implements it. Outer types 4, 6 and 7 currently use only small nonnegative values (0–3) in the extracted resources, although the native reader treats the byte as signed.

## 4. Offline decoder

Added to `scripts/ftesc_setup_serializer.py`:
- `decode_profile_block(data, marker, profile_order, metadata_by_id, offset=0)`;
- `DecodedSetupBlock`, which returns decoded values and `next_offset`.

The decoder:
- validates the 32-bit marker;
- consumes values in the exact `ValueSeque` order;
- uses `valType`, `valueTET` and `valDouScl` from the selected XML resource;
- returns `value_dou` for floating entries and `value_int` for integer/byte entries;
- allows a caller to decode an optional second block from the returned `next_offset`.

The offline encoder was also refined: `valType=2,valueTET=2` and outer types 4/6/7 use signed-byte range validation, matching the native reader.

## 5. Response paths covered

- CMD 0x1B motor-signal response: first marker `0xD2C6EF10`, optional second marker `0x4879187D`.
- CMD 0x3A / 0x3D TopFlow response: marker `0x54464346`; the parser path is known, but the TopFlow XML schema is still missing.
- The motor setup read response also uses the marker-driven ValueSetup decode path.

The decoder is generic and can decode any supported ValueSetup table once the matching metadata/order list is supplied. The exact resource-to-SKU mapping remains open.

## 6. Verification

Four tests cover all observed primitive decode types, signed bytes, marker mismatch/truncation and sequential decoding of two marker blocks. The full public clone suite now has **104 passing tests** and `compileall` succeeds.

No hardware was connected and no setup response was captured.


## 7. High-level response wrappers

The response dispatcher confirms:
- CMD 0x1B is a no-DATA status response routed to `ftescMotorSignalReadAck(QString,bool)`.
- CMD 0x1C requires both motor/signal marker blocks, validates the total payload length, emits `ftescMotorSignalSecretKeyCheckAck(0)` on success (or -1 on failure), and emits `ftescMotorSignalReadAck(QString,bool)`.
- CMD 0x1D, 0x3A and 0x3D are no-DATA TopFlow status responses routed to `ftescTopFlowSetupReadAck(QString,bool)`.
- CMD 0x3B and 0x3C decode the TopFlow marker block, validate payload length, emit `ftescTopFlowSecretKeyCheckAck(0)` on success (or -1 on failure), and emit `ftescTopFlowSetupReadAck(QString,bool)`.

The offline wrappers are `parse_setup_write_ack()`, `parse_motor_signal_setup_response()` and `parse_topflow_setup_response()` in `scripts/ftesc_responses.py`. The TopFlow decoder is ready for use when its XML metadata is recovered.
