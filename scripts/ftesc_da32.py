"""Bounded DA32 codec for the observed FTESC configuration type valueTET=9.

Windows V1.7 and Android V1.6 construct this representation arithmetically.
It matches IEEE binary32 bits for finite normal values, but is not a complete
IEEE binary32 codec. Encoding either signed zero produces positive zero.
The strict API rejects subnormal encodings and exponent-255 encodings rather
than assigning them an incorrect IEEE interpretation. See the DA32 report.
"""
from __future__ import annotations

import math
import struct


class Da32Error(ValueError):
    """Value or wire class outside the established DA32 codec domain."""


def encode_da32(value: float) -> bytes:
    """Encode a finite normal binary32 value or canonical positive zero.

    Classification follows narrowing to binary32, as in the native helpers.
    Inputs that narrow to zero therefore encode as zero. This offline model
    uses the normal Python binary32 conversion; target-process FPU modes have
    not been measured. Subnormal results remain outside its supported domain.
    """
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise Da32Error("DA32 value must be a finite number") from exc
    if not math.isfinite(number):
        raise Da32Error("DA32 value must be finite; NaN and infinity are unsupported")
    try:
        raw = struct.pack(">f", number)
    except (OverflowError, struct.error) as exc:
        raise Da32Error("DA32 value exceeds the finite binary32 range") from exc
    word = int.from_bytes(raw, "big")
    exponent = (word >> 23) & 0xFF
    fraction = word & 0x7FFFFF
    if exponent == 0:
        if fraction:
            raise Da32Error("DA32 subnormal input is outside the established codec domain")
        return b"\x00\x00\x00\x00"
    if exponent == 0xFF:
        raise Da32Error("DA32 nonfinite encoding is outside the established codec domain")
    return raw


def decode_da32(data: bytes | bytearray | memoryview) -> float:
    """Decode exactly four DA32 bytes within the finite-normal/zero domain.

    The native readers preserve a received zero sign. This differs from their
    encoders, which choose a sign bit only for a strictly negative mantissa.
    """
    if not isinstance(data, (bytes, bytearray, memoryview)):
        raise Da32Error("DA32 input must be bytes-like")
    raw = bytes(data)
    if len(raw) != 4:
        raise Da32Error("DA32 requires exactly four bytes")
    word = int.from_bytes(raw, "big")
    exponent = (word >> 23) & 0xFF
    fraction = word & 0x7FFFFF
    if exponent == 0 and fraction:
        raise Da32Error("DA32 subnormal wire class is outside the established codec domain")
    if exponent == 0xFF:
        raise Da32Error("DA32 exponent-255 wire class is outside the established codec domain")
    return struct.unpack(">f", raw)[0]
