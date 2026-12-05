"""Offline Android V1.6 firmware transfer-stream layout, before block transform.

Scope: APK SHA-256 26404ff6467971ff7c0fedbe1f326c6b0ccb5722571b7309d9913818960b4d7e,
ARM64 library SHA-256 7fba6a69f3719b70dfb7eee87c97e41aad2d8f48d1feec7058a0e5975a5ea2fc.
See docs/ANDROID_V1_6_FIRMWARE_STATE_MACHINE_2026-12-05.md.

The native client appends image size and image CRC to the original image, then
splits the combined stream into 240-byte chunks. This module models those bytes
only: no authorization, XOR table, UART command, transport or hardware access.
It does not validate executable content, image authenticity or device suitability.
"""
from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass

from scripts.ftesc_frame import crc16_modbus


MAX_IMAGE_SIZE = 200_600
CHUNK_SIZE = 240
TRAILER_SIZE = 6


class AndroidFirmwareStreamError(ValueError):
    """The offline stream is malformed or outside the observed client bound."""


@dataclass(frozen=True, slots=True)
class AndroidFirmwareStream:
    image: bytes
    image_size: int
    image_crc16: int


def _bytes(value: bytes | bytearray | memoryview) -> bytes:
    if not isinstance(value, (bytes, bytearray, memoryview)):
        raise AndroidFirmwareStreamError("image/stream must be bytes-like")
    return bytes(value)


def build_transfer_stream(image: bytes | bytearray | memoryview) -> bytes:
    """Return image || size_BE32 || CRC16_MODBUS_BE for this Android build.

    An empty buffer is representable because the inspected size guard has no
    lower bound. That does not make an empty file a valid firmware image.
    The native size gate applies before adding the six-byte trailer.
    """
    data = _bytes(image)
    if len(data) > MAX_IMAGE_SIZE:
        raise AndroidFirmwareStreamError(f"image exceeds Android V1.6 native bound {MAX_IMAGE_SIZE}")
    return data + len(data).to_bytes(4, "big") + crc16_modbus(data).to_bytes(2, "big")


def decode_transfer_stream(stream: bytes | bytearray | memoryview) -> AndroidFirmwareStream:
    """Validate the offline length/CRC trailer without interpreting image bytes."""
    data = _bytes(stream)
    if len(data) < TRAILER_SIZE:
        raise AndroidFirmwareStreamError("truncated six-byte firmware trailer")
    image = data[:-TRAILER_SIZE]
    size = int.from_bytes(data[-TRAILER_SIZE:-2], "big")
    crc = int.from_bytes(data[-2:], "big")
    if size != len(image):
        raise AndroidFirmwareStreamError("trailer size does not match image length")
    if size > MAX_IMAGE_SIZE:
        raise AndroidFirmwareStreamError(f"image exceeds Android V1.6 native bound {MAX_IMAGE_SIZE}")
    if crc16_modbus(image) != crc:
        raise AndroidFirmwareStreamError("image CRC does not match trailer")
    return AndroidFirmwareStream(image=image, image_size=size, image_crc16=crc)


def iter_transfer_chunks(image: bytes | bytearray | memoryview) -> Iterator[bytes]:
    """Yield raw pre-transform chunks; the trailer may span chunk boundaries."""
    data = build_transfer_stream(image)
    for offset in range(0, len(data), CHUNK_SIZE):
        yield data[offset:offset + CHUNK_SIZE]
