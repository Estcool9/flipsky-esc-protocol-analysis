"""Read-only, family-tagged frame decoding for a future common ESC application.

No transport discovery, hardware I/O, command transmission or automatic family
fallback. A valid frame is not proof of device identity or command semantics.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from scripts.ftesc_stream import FrameStreamDecoder
from scripts.vesc_stream import VescStreamDecoder


class ProtocolFamily(str, Enum):
    FTESC = "ftesc"
    VESC = "vesc"


@dataclass(frozen=True, slots=True)
class CaptureFrame:
    family: ProtocolFamily
    command: int
    data: bytes
    marker: int
    wire_length: int

    @property
    def info(self) -> bytes:
        return bytes((self.command,)) + self.data


@dataclass(frozen=True, slots=True)
class CaptureStats:
    frames: int
    discarded_bytes: int
    buffered_bytes: int


class CaptureDecoder:
    """A stream instance bound to one explicitly chosen protocol family."""

    def __init__(self, family: ProtocolFamily | str, *, max_payload: int | None = None):
        self._family = ProtocolFamily(family)
        if max_payload is not None and (isinstance(max_payload, bool) or not isinstance(max_payload, int)):
            raise ValueError("max_payload must be an integer")
        if self.family is ProtocolFamily.FTESC:
            self._decoder = FrameStreamDecoder(**({} if max_payload is None else {"max_payload": max_payload}))
        else:
            self._decoder = VescStreamDecoder(**({} if max_payload is None else {"max_info_length": max_payload}))

    @property
    def family(self) -> ProtocolFamily:
        return self._family

    def feed(self, chunk: bytes | bytearray | memoryview) -> list[CaptureFrame]:
        frames = self._decoder.feed(chunk)
        if self.family is ProtocolFamily.FTESC:
            return [CaptureFrame(self.family, f.payload[0], f.payload[1:], f.marker, f.consumed)
                    for f in frames]
        # VescFrame.encoded_length is the INFO field length, not the wire size.
        # Use the actual marker, since captures can use a longer length field.
        return [CaptureFrame(self.family, f.info[0], f.info[1:], f.start_marker,
                             f.encoded_length + {0x02: 2, 0x03: 3, 0x04: 4}[f.start_marker] + 3)
                for f in frames]

    @property
    def stats(self) -> CaptureStats:
        s = self._decoder.stats() if self.family is ProtocolFamily.FTESC else self._decoder.stats
        return CaptureStats(s.frames, s.discarded_bytes, s.buffered_bytes)

    def reset(self) -> None:
        self._decoder.reset()
