"""Analysis-only arithmetic model of the recovered DA32 helper formulas.

Predictions assume nearest-even binary32 conversion and gradual underflow.
They are not observations from executing either application. The configuration
codec intentionally does not use this model for special/subnormal wire classes.
Native encoding of NaN/infinity is not modeled because frexp and float-to-int
corner behavior has not been established for the packaged runtime.
"""
from __future__ import annotations

import math
import struct


def _f32(value: float) -> float:
    try:
        return struct.unpack(">f", struct.pack(">f", value))[0]
    except OverflowError:
        return math.copysign(math.inf, value)


def encode_reference(value: float) -> int:
    """Return predicted DA32 word for a finite input narrowed to binary32."""
    value = _f32(float(value))
    if not math.isfinite(value):
        raise ValueError("reference encoder requires a finite binary32 input")
    mantissa, exponent = math.frexp(value)
    fraction = 0
    if abs(mantissa) >= 0.5:
        fraction = math.trunc((abs(mantissa) - 0.5) * 2 * 8388608.0) & 0x7FFFFF
        exponent += 126
    word = ((exponent & 0xFF) << 23) | fraction
    if mantissa < 0:
        word |= 0x80000000
    return word


def decode_reference(word: int) -> float:
    """Return a formula prediction, including unsupported native corner classes."""
    if isinstance(word, bool) or not isinstance(word, int) or not 0 <= word <= 0xFFFFFFFF:
        raise ValueError("word must fit uint32")
    exponent = (word >> 23) & 0xFF
    fraction = word & 0x7FFFFF
    mantissa = 0.0
    if exponent or fraction:
        mantissa = _f32(fraction / 16777216.0 + 0.5)
        exponent -= 126
    if word & 0x80000000:
        mantissa = -mantissa
    return _f32(math.ldexp(mantissa, exponent))
