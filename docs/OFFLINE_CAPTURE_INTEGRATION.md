# Offline capture integration contract

The shared entry point is `scripts.esc_capture.CaptureDecoder`. It gives a future
application one frame shape while keeping FTESC and VESC command namespaces
separate. It decodes saved or supplied bytes; device discovery, transport I/O,
request scheduling and command semantics remain separate layers.

## Explicit family and stream ownership

Create one decoder per device, direction and byte stream. Select `ftesc` or `vesc`
from known device/protocol information. A command number or a CRC-valid frame
alone does not identify a device family. Do not mix TX and RX bytes, concatenate
captures across an unrecorded gap, or change a decoder's family after creation.

```python
from scripts.esc_capture import CaptureDecoder

# INFO length includes the command byte. This example bounds a saved FTESC stream.
decoder = CaptureDecoder("ftesc", max_payload=10_000)
with open("recording.bin", "rb") as capture:
    while chunk := capture.read(4096):
        for frame in decoder.feed(chunk):
            record = {
                "family": frame.family.value,
                "command": frame.command,
                "data_hex": frame.data.hex(),
                "info_hex": frame.info.hex(),
                "marker": frame.marker,
                "wire_length": frame.wire_length,
            }
            print(record)
print(decoder.stats)
```

Run the example from the repository root. `feed()` accepts `bytes`, `bytearray`
or a byte-oriented `memoryview`; a chunk may contain part of one frame or several
frames. Keep one decoder across successive BLE notifications or serial reads.
`reset()` clears both pending bytes and statistics for a new independent stream.

| Field | Contract |
|---|---|
| `family` | `ProtocolFamily.FTESC` or `ProtocolFamily.VESC`; preserve with every record |
| `command` | First INFO byte, interpreted only within this family and target version |
| `data` | Remaining INFO bytes, unchanged |
| `info` | Complete command byte plus DATA |
| `marker` | Actual start marker accepted by the selected framing codec |
| `wire_length` | Header + INFO + CRC + terminator, including the actual length-field width |
| `stats.frames` | Frames emitted since creation or `reset()` |
| `stats.discarded_bytes` | Bytes discarded as noise or invalid candidates |
| `stats.buffered_bytes` | Bytes still awaiting enough input to decide the current candidate |

The FTESC default maximum is 10,000 INFO bytes. The local VESC stream decoder's
default is 1 MiB, configurable up to the format's 24-bit length ceiling. These are
local capture-parser settings, not measured capabilities of every ESC or a claim
about the VESC Tool application's configured maximum. Use an explicit limit
when applying a known target profile. The low-level VESC capture codec currently
accepts any positive length representable by its marker, including short INFO
with a wider length field; it is not a strict emulator of every upstream parser
acceptance rule.

## Fragmentation and resynchronization

A complete, CRC-valid frame can appear inside another frame's payload. Ordinary
`feed()` therefore retains an incomplete candidate until it is complete or can
be rejected. It never abandons that candidate solely because a later substring
looks like another valid frame. This makes valid-frame decoding independent of
BLE/serial chunk boundaries.

The VESC terminator `0x03` also denotes a medium-length frame start. After damaged
input, it can resemble the beginning of a large incomplete frame and delay the
following intact frame. This ambiguity cannot be resolved from those bytes
alone. The low-level `VescStreamDecoder.resynchronize()` provides an explicit
recovery step after the caller establishes that the prefix has been abandoned,
for example at a known capture gap or an externally managed timeout:

```python
from scripts.vesc_stream import VescStreamDecoder

decoder = VescStreamDecoder(max_info_length=10_000)
frames = decoder.feed(saved_bytes)
# Only at a caller-established boundary; do not call after every read chunk.
if prefix_is_known_to_be_abandoned:
    frames += decoder.resynchronize()
```

That method seeks a later complete valid candidate, discards the preceding bytes
and emits the recovered frames. With no such candidate it retains the buffer.
It is a caller-requested heuristic, not evidence that the discarded prefix was
malformed. The common `CaptureDecoder` API remains conservative; use `reset()`
to start a new independently delimited segment.

## Evidence and module boundaries for the future application

Keep framing and stream state below target-specific command/response adapters.
`ftesc_requests`, `ftesc_responses`, `ftesc_setup_serializer`, `ftesc_can` and
`vesc_can` contain the current offline structures. Bind their use to a family,
version and documented evidence source. A valid frame only validates the framing
rules used by that decoder. It does not establish a command's side effects,
configuration compatibility or firmware-image compatibility.

Store capture provenance beside decoded records: source artifact/version,
transport, RX/TX direction, segment identity and timestamps if provided by the
recorder. These fields must come from the capture source; this decoder does not
invent them. Live transports and hardware validation remain work items.

## Checking pseudocode export integrity

```sh
python scripts/verify_decompile_index.py /path/to/export/decompile-index.json
```

The command returns JSON and exits with status 1 when it finds issues. It checks
written-file hashes, missing files, duplicate addresses, reused output paths,
invalid index structure and paths that resolve outside the export directory.
It does not publish function bodies. Target hash, provider and analysis-profile
metadata are reported from the index; the command does not independently hash
the target executable.

`status_counts` counts index rows, including duplicates flagged in `issues`.
`distinct_indexed_addresses` normalizes hexadecimal address notation while
preserving address-space qualifiers. `verified_written_files` counts distinct
resolved files; duplicate rows cannot inflate it. `verified_written_addresses`
is a separate count. `selected_in_latest_run` describes that run's selection and
may be smaller than the cumulative index after resumed/subset exports. It must
not be used as a completeness denominator. Semantic coverage remains `unknown`
and hardware coverage remains `not-measured`.

## Validation for this change

The regression suite covers both protocol namespaces, all three VESC wire-header
widths, fragmented/concatenated input, CRC rejection, pending-buffer reset and
valid frames containing complete embedded frames at every split position. Index
checks cover malformed JSON/schema, duplicate normalized addresses, reused files,
missing files, changed contents and an escaping symlink. ELF comparison uses
synthetic libraries whose code is never executed, including alias symbols,
undefined imports and GNU readelf's hexadecimal notation for large symbol sizes.
