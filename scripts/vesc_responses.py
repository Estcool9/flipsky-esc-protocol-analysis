"""Offline, read-only VESC response decoders and firmware-generation gate.

Input is the INFO of an already deframed VESC packet (command byte + DATA).
Nothing is sent. Never use these for FTESC data.
Policy and sources: docs/VESC_RESPONSES_2026-12-24.md.
"""
from __future__ import annotations

from dataclasses import dataclass
import struct


COMM_FW_VERSION = 0
COMM_GET_VALUES = 4
HW_TYPE_VESC = 0

# (major, minor) -> vedderb/bldc release-branch commit whose serializers were read.
SUPPORTED_GENERATIONS = {
    (6, 0): "b794314b408036d988933658e6b6e0573ea72760",
    (6, 2): "f7c2b34e1cff2234cae98be3abf0cd50e249558f",
    (6, 5): "a0d40e2c5a42c810888d8c379307e6b0a118a125",
    (6, 6): "94b305ec124b67b0161f2d3d85c4d5b35e48edc5",
    (7, 0): "7d0d5bdbda6eb5ef0a6b3a2cba266300267b9314",
}
_NO_HW_CRC = {(6, 0), (6, 2)}

_VALUES = struct.Struct(">BhhiiiihihiiiiiiBiBhhhiiB")


class VescResponseError(ValueError):
    """Malformed reply, or firmware that must be refused."""


@dataclass(frozen=True, slots=True)
class FwVersion:
    major: int
    minor: int
    hw_name: str
    uuid: bytes
    pairing_done: int
    test_version: int
    hw_type: int
    custom_config_count: int
    has_phase_filters: int
    qml_hw: int
    qml_app: int
    nrf_flags: int
    fw_name: str
    hw_crc: int | None


@dataclass(frozen=True, slots=True)
class VescValues:
    temp_fet_c: float
    temp_motor_c: float
    motor_current_a: float
    input_current_a: float
    id_a: float
    iq_a: float
    duty: float
    erpm: float
    input_voltage_v: float
    amp_hours: float
    amp_hours_charged: float
    watt_hours: float
    watt_hours_charged: float
    tachometer: int
    tachometer_abs: int
    fault_code: int
    pid_position: float
    controller_id: int
    temp_mos1_c: float
    temp_mos2_c: float
    temp_mos3_c: float
    vd_v: float
    vq_v: float
    status: int


def _cstring(data: bytes, start: int) -> tuple[str, int]:
    end = data.find(0, start)
    if end < 0:
        raise VescResponseError("unterminated string in FW_VERSION reply")
    try:
        return data[start:end].decode("ascii"), end + 1
    except UnicodeDecodeError as exc:
        raise VescResponseError("non-ASCII string in FW_VERSION reply") from exc


def decode_fw_version(info: bytes) -> FwVersion:
    """Parse the FW_VERSION layout. Parsing is not acceptance: see require_supported."""
    data = bytes(info)
    if len(data) < 3 or data[0] != COMM_FW_VERSION:
        raise VescResponseError("not a COMM_FW_VERSION reply")
    hw_name, pos = _cstring(data, 3)
    fixed = data[pos:pos + 20]  # uuid[12] + eight flag bytes
    if len(fixed) != 20:
        raise VescResponseError("truncated FW_VERSION reply")
    fw_name, pos = _cstring(data, pos + 20)
    tail = data[pos:]
    if len(tail) not in (0, 4):
        raise VescResponseError("unexpected FW_VERSION length")
    return FwVersion(
        data[1], data[2], hw_name, fixed[:12], *fixed[12:], fw_name,
        int.from_bytes(tail, "big") if tail else None,
    )


def require_supported(info: bytes) -> FwVersion:
    """Return the parsed reply only for a supported generation; otherwise raise."""
    fw = decode_fw_version(info)
    generation = (fw.major, fw.minor)
    if generation not in SUPPORTED_GENERATIONS:
        raise VescResponseError(f"unsupported firmware {fw.major}.{fw.minor:02d}")
    if fw.test_version != 0:
        raise VescResponseError(f"unsupported test firmware (test {fw.test_version})")
    if fw.hw_type != HW_TYPE_VESC:
        raise VescResponseError(f"not a motor controller (hw_type {fw.hw_type})")
    if (fw.hw_crc is None) != (generation in _NO_HW_CRC):
        raise VescResponseError("FW_VERSION layout does not match its generation")
    return fw


def decode_values(info: bytes) -> VescValues:
    """Decode a full COMM_GET_VALUES reply. Only valid after require_supported."""
    data = bytes(info)
    if len(data) != _VALUES.size or data[0] != COMM_GET_VALUES:
        raise VescResponseError(f"not a {_VALUES.size}-byte COMM_GET_VALUES reply")
    v = _VALUES.unpack(data)[1:]
    return VescValues(
        v[0] / 10, v[1] / 10,
        v[2] / 100, v[3] / 100, v[4] / 100, v[5] / 100,
        v[6] / 1000, float(v[7]), v[8] / 10,
        v[9] / 1e4, v[10] / 1e4, v[11] / 1e4, v[12] / 1e4,
        v[13], v[14], v[15],
        v[16] / 1e6, v[17],
        v[18] / 10, v[19] / 10, v[20] / 10,
        v[21] / 1000, v[22] / 1000,
        v[23],
    )
