# Independent review of the DA32 correction

**Date:** 2026-12-05. **Verdict:** no blocker identified in the bounded
normal/zero codec, its configuration integration, or the reported catalog
impact. The reviewed native scope is Windows V1.7 and Android V1.6 ARM64.
This verdict does not extend to other builds' special-value behavior or to
hardware compatibility.

The [review record](../analysis-data/da32-independent-review-20261205.json)
pins the inspected files and observations. The author's
[contract report](DA32_NATIVE_CONTRACT_2026-12-05.md) and
[native evidence](../analysis-data/da32-contract-proof-20261205.json)
retain the original provenance and interpretation.

## Native checks performed independently

The reviewer used a [separate verifier](../scripts/verify_da32_native_evidence.py)
with independent PE/ELF parsing, without importing the author's collector.
It ran as `rea` against the existing exact files; no Ghidra/JADX analysis,
application execution, transport write or device operation was performed.

- Rehashed all five proof inputs and confirmed both analysis-profile/target
  mappings and all ten retained export files.
- Compared all three Windows sections (`.text`, `.rdata`, `.idata`) between
  wrapper and exact VFS main.
- Reproduced all 12 instruction windows, including file offsets, bytes,
  hashes and complete instruction sequences.
- Resolved Windows `msvcrt.dll!frexp` from the import directory at IAT
  `0xF59F88`; resolved Android `frexpf` and `ldexpf` from ELF relocations.
- Checked the three Windows arithmetic constants and the Android masks
  initialized immediately before the recorded decoder window.

Additional reads close the caller and byte-order links:

| Link | Independent observation |
|---|---|
| Windows type-9 encoding | `cmp edx, 9` at `0x4A0905` branches to `0x4A0A10`, whose call at `0x4A0A19` targets `0x49D270` |
| Windows type-9 decoding | `cmp eax, 9` at `0x4A0E16` branches to `0x4A0F50`, whose call at `0x4A0F53` targets `0x49D570` |
| Android type-9 encoding | PLT `0x1EE170` → ELF GOT `0x880700` → `valueDecomposeDA32(double)`, ELF definition `0x24DF5C` |
| Android type-9 decoding | PLT `0x1F8AD0` → ELF GOT `0x885BB0` → `valueComposeDA32()`, ELF definition `0x24E4E8` |
| Windows U32 bytes | Writer `0x49D080` and reader `0x49D4B0` implement big-endian order |
| Android U32 bytes | Indexed writer `0x34DDA0` and reader `0x34E38C` implement big-endian order |

Android indexed addresses are ELF addresses plus `0x100000`; the table
labels the coordinate system where they differ. Complete additional range
and export digests are retained in the review record.

## Contract and code review

The observed sign comparison is strict: the encoder sets the sign only
for a mantissa below zero. Both signed zero inputs therefore encode as
`00000000`. The decoder applies the received sign separately, so a received
`80000000` retains negative zero.

For nonzero exponent/fraction fields, the decoder computes
`ldexp(sign × (0.5 + fraction / 2^24), exponent − 126)`, narrowed to binary32.
This is the normal IEEE value for exponents 1–254; it is not the generic
IEEE interpretation for exponent-zero nonzero fractions or exponent 255.

The production API correctly limits support to zero and finite normal
binary32 values after narrowing. It rejects the unsupported classes and
the serializer translates errors to `SetupValueError`. The separately
named reference model and its vectors state their rounding/underflow
assumptions and are not represented as native execution. Runtime FPU modes
and native NaN/infinity encoding remain unknown.

## Offline validation and catalog impact

The reviewer reran **27 existing DA32/serializer tests**, all passing. No
new redundant tests were added. The author's larger **74-test** execution
is separate and was not rerun by this review.

The catalog was independently rehashed and traversed without importing
`audit_da32_catalog.py`: SHA-256
`e5c9642782a6befe1d50d1be12995b20c661b068e43d62b26ea3066b99448bdf`.
Of its 1,152 profile rows, 717 are DA32 rows: **695 finite normal
initializers and 22 positive zeros** after binary32 narrowing. All 717
produce the same initializer bytes as the previous codec, and all agree
with an independent reconstruction of the native normal/zero arithmetic.
The reported endpoint classifications and the separate model-vector file
were also reproduced.

These are repeated profile-row counts, not unique parameters or supported
hardware. Agreement at initializers/endpoints does not establish support
for every real value in an interval. Tests validate the offline
implementation; the static native observations provide the separate
evidence for the contract.

No correction or integration blocker was requested. No central repository
file or progress percentage was changed by this review.
