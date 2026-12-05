# Windows V1.6: UUID, MCU payload and CAN byte-array contracts

## Result and scope

The three Windows V1.6 builds dated **2025-10-14, 2026-08-06 and
2026-09-12** use ordinary imported Qt byte-array operations at the slots
previously described as protected UUID/MCU helpers. Their preserved native
instructions establish these local contracts:

| Path | Observed operation | Byte-level result under the referenced Qt API |
|---|---|---|
| CMD `0x22` request helper | Initialize an empty array, append `0x22`, then `replace(1, 16, argument)` | `22 || entire_argument` before the common send helper |
| CMD `0x21` response branch | Copy INFO, remove its first command byte, initialize another empty array, then `replace(0, 12, DATA)` | The entire remaining DATA is passed to the signal wrapper |
| Common sender with CAN forwarding enabled | `prepend(canId)` followed by `prepend(0x10)` on the same INFO array | `10 || canId_u8 || original_INFO` |

The constants **16 and 12 are lengths to remove from the destination**, not
limits on the replacement array. At these call sites the destination has,
respectively, one byte or zero bytes. There is therefore no 16-byte request
argument check or 12-byte UUID truncation in the inspected helpers.

This establishes local construction and signal-passing behavior. It does
not establish upstream authorization generation, the canonical UUID size
of a controller, acceptance of an arbitrary CMD22 payload, gateway response
correlation, or a successful device transaction.

## Reproducible evidence

- [Collector](../scripts/inspect_v16_qbytearray_contracts.py)
- [Native proof](../analysis-data/windows-v1_6-qbytearray-contracts-20261205.json)
- Proof SHA-256: `f7b47fbd2770876c7d86940ad48d57433ca8b82de7a90c258dfa9a0b9de437b3`

The collector runs as `rea`, using PE parsing, Capstone and existing
decompiler exports. It verifies all six input image hashes, the complete
retained `.text`, `.rdata` and `.idata` sections in each wrapper/application
pair, 24 existing pseudocode files, 27 instruction windows and each CMD21
jump-table entry. It does not execute the samples or start Ghidra/JADX.

The 2025-10-14 image is a **metadata-restored analysis derivative**. Its
retained sections are byte-identical to the distributed wrapper; it is not
described as an exact recovered original executable. The two 2026 images
are exact VFS-extracted applications. These provenance categories remain
separate in the proof and application-image universe.

| Build | Distributed wrapper SHA-256 | Application/analysis image SHA-256 |
|---|---|---|
| 2025-10-14 | `1dc93bd84f4dab1a3ee7b3946fa0522c78fc870227523d8d5fe6d6e187ea2b07` | `05b95a5b6375b9ab0fb5bbcc7bae2a818ae86bd79850e89dc2a214eaac1143a5` |
| 2026-08-06 | `94cfd851a5ccce38b8c42c9f154128e10fa2906ce9efc9cddfa39c4a00361a03` | `2142b1e55b161e3638513b1ef2a2238c6d53e743bde199687c83afcc25329cef` |
| 2026-09-12 | `051d57a776782ae8daaeaa45179f9b568f7e89b4a78ab8dd8e558ecd3e53b968` | `fa081ee4c8ae07025c27562b41cf66487312dc1cf2dbf2853d43f18d97244b61` |

## Why the previous helper interpretation failed

The import is `Qt5Core.dll!_ZN10QByteArray7replaceEiiRKS_`, corresponding to
`QByteArray::replace(int, int, QByteArray const&)`.

| Build | IAT slot VA | Stored unbound hint/name RVA | Actual hint/name record VA | CMD22 call VA | CMD21 call VA |
|---|---|---|---|---|---|
| 2025-10-14 | `0xB7C178` | `0x77DA60` | `0xB7DA60` | `0x493423` | `0x494AF4` |
| 2026-08-06 | `0xBD9318` | `0x7DB110` | `0xBDB110` | `0x493943` | `0x495014` |
| 2026-09-12 | `0xC53318` | `0x855110` | `0xC55110` | `0x493943` | `0x495014` |

The image base is `0x400000`. The earlier investigation treated each stored
RVA as an absolute function address, then attempted to decompile data at
that mistaken location. Its one-byte bodies and invalid-instruction output
were not evidence of an encryption algorithm or a virtualized helper.
The original slot bytes and hint/name strings are now verified directly.

The byte pattern for an indirect call through each replace slot occurs at
the two listed sites in that image's `.text`; both are independently decoded.
That bounded byte-pattern observation is not a complete dynamic call graph.

The earlier cross-build caller topology remains useful. Its interpretation
as a shared protected transformation is superseded by this import proof.
This correction does not classify every wrapper/loader routine or explain
all runtime patching elsewhere in the files.

## CMD22 construction

The request helpers are `0x4933D0` in the 2025 build and `0x4938F0` in the
two 2026 builds. After the existing cooldown check, each helper:

1. Initializes a local byte array through the imported `QArrayData::shared_null`.
2. Calls the local byte appender with `0x22`; its final import is `QByteArray::append(char)`.
3. Places the caller's byte-array argument at `[esp+8]`, integer 16 at `[esp+4]`,
   integer 1 at `[esp]`, and the local output array in ECX.
4. Calls the verified `replace` IAT slot.
5. Passes a shared copy of the resulting array to the common sender.

The [pinned Qt source](https://github.com/qt/qtbase/blob/40143c189b7c1bf3c2058b77d00ea5c4e3be8b28/src/corelib/text/qbytearray.cpp)
implements this overload using the complete replacement array. Its fallback
removes the destination interval and inserts the replacement. `remove(1,16)`
has no bytes to remove from a one-byte destination; insertion at position 1
then appends the entire supplied argument. Embedded zero bytes are retained.

For example, the synthetic three-byte argument `a1 00 b2` yields INFO
`22 a1 00 b2` in this local helper. That example illustrates the API contract;
it is not a claim that a controller accepts a three-byte authorization value.
Any upstream preparation or downstream requirement must be traced separately.

## CMD21 response handling

The dispatcher starts at `0x4943B0` in the 2025 build and `0x4948D0` in the
two 2026 builds. It copies the incoming INFO array, then uses a local U8
reader that returns its first byte and invokes `QByteArray::remove(0,1)`.
The remaining local array is therefore DATA when the CMD21 branch runs.

The jump tables are at `0x529444` and `0x52A454` respectively. Their entries
for `0x21` point to `0x494AC5` and `0x494FE5`. Each branch clears the existing
UUID cooldown field, initializes an empty destination, and calls
`replace(0,12,DATA)` before passing that destination to its signal wrapper.

The empty destination has no bytes to remove. The replacement operation
copies the complete DATA array, preserving its length and embedded NULs.
The signal wrappers are `0x4B51E0` and `0x4B5670`; their Qt activation index
is 1. The September meta-object report independently names that signal
`ftescGetUuidAck(QByteArray)`. This proof does not transfer the name to another
build merely because the numerical index agrees.

The existing offline `parse_uuid_response()` already returns all DATA bytes,
so its output behavior needs no change. Its evidence description is updated.
A canonical device UUID length, UUID field interpretation and the firmware
authorization algorithm remain outside this local-copy result.

## CAN prefix across all three builds

| Build | Common sender | Prepend IAT slot | First call | Second call |
|---|---|---|---|---|
| 2025-10-14 | `0x492790` | `0xB7C174` | `0x4927B1` | `0x4927BF` |
| 2026-08-06 | `0x492AB0` | `0xBD9314` | `0x492CA4` | `0x492CB2` |
| 2026-09-12 | `0x492AB0` | `0xC53314` | `0x492CA4` | `0x492CB2` |

Each slot names `QByteArray::prepend(char)`. The import pointer is first
loaded into a register and then called through that register; the collector
records these memory references as well as direct IAT calls.

When the byte at `this+0x0C` enables forwarding, the sender loads the target
byte at `this+0x10`, prepends it to the supplied INFO, then prepends `0x10`.
The first operation therefore ends up after the second in the final array.
The 2026 builds add debug-formatting work around the send path; that does not
change the two observed prepend operations. UART framing occurs later in
the shared transport pipeline.

This corroborates the separately proven V1.7 prefix with independent
evidence from each V1.6 image. Gateway implementation, slave response
correlation and hardware behavior still need their own evidence.

## Limits and reproduction

The Qt source pin interprets the recovered public API; it does not by itself
authenticate any packaged Qt DLL or prove its runtime dispatch. The source
and header Git blobs are recorded in the JSON. No cryptographic key material
is needed for these copy/prepend findings.

```bash
python3 scripts/inspect_v16_qbytearray_contracts.py \
  --output /data/analysis/reports/windows-v1_6-qbytearray-contracts-20261205.json
```

The input paths and full hashes are explicit in the script. It rejects a
changed artifact, changed retained section, missing expected import, invalid
selected index/export, incomplete selected instruction range, changed call
instruction or unexpected CMD21 branch target. Current proof files record
generated pseudocode hashes, but no raw decompiled bodies are published.


## Shipped Qt dependency follow-up

The [QtCore dependency audit](QTCORE_DEPENDENCY_IDENTITY_2026-12-05.md)
resolves the selected delivered QtCore versions to 5.14.2. The selected
QByteArray bodies and QLowEnergyService source/header used to interpret these
imports are unchanged between the pinned 5.14.2 and 5.15.2 sources. This
supports the API interpretation without claiming that every packaged Qt
component is an unmodified upstream build or identifying a runtime-loaded
library.
