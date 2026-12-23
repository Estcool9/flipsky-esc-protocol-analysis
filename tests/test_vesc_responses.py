"""Vectors are hand-built from vedderb/bldc 94b305ec124b67b0161f2d3d85c4d5b35e48edc5
(release_6_06), not captured from hardware. Line numbers refer to comm/commands.c.
Integers are big-endian (util/buffer.c:24-46).
"""
import unittest

from scripts.vesc_responses import (
    SUPPORTED_GENERATIONS,
    VescResponseError,
    decode_fw_version,
    decode_values,
    require_supported,
)


def fw_reply(major=6, minor=6, test=0, hw_type=0, crc=bytes.fromhex("12345678")):
    return (
        bytes((0, major, minor))        # commands.c:234-236
        + b"60\0"                       # :238-239 HW_NAME, NUL terminated
        + bytes(range(1, 13))           # :241-242 STM32 UUID
        + bytes((1, test))              # :250-251 pairing_done, test version
        + bytes((hw_type,))             # :253 (datatypes.h:29 HW_TYPE_VESC = 0)
        + bytes((2, 1, 0, 0, 3))        # :255-286 custom cfgs, filters, QML hw/app, nrf
        + b"\0"                         # :288-289 FW_NAME
        + crc                           # :291 hw CRC (absent in 6.00/6.02)
    )


VALUES = bytes.fromhex(
    "04"            # commands.c:388 packet id
    "0163" "ff9c"   # :397-402 temp FET 35.5, temp motor -10.0 (x10)
    "000004d2"      # :404 motor current 12.34 (x100)
    "fffffe0c"      # :407 input current -5.00
    "00000064"      # :410 id 1.00
    "000000c8"      # :413 iq 2.00
    "01f4"          # :416 duty 0.500 (x1000)
    "ffffcfc7"      # :419 ERPM -12345 (x1)
    "01f8"          # :422 input voltage 50.4 (x10)
    "00002710"      # :425 Ah 1.0 (x1e4)
    "00004e20"      # :428 Ah charged 2.0
    "00007530"      # :431 Wh 3.0
    "00009c40"      # :434 Wh charged 4.0
    "ffffffff"      # :437 tachometer -1
    "00000007"      # :440 tachometer abs 7
    "05"            # :443 fault code
    "0aba9500"      # :446 PID position 180.0 (x1e6)
    "2a"            # :455 controller id 42
    "012c" "0136" "0140"  # :463-465 MOSFET temps 30, 31, 32 (x10)
    "000005dc"      # :469 vd 1.5 (x1000)
    "fffff63c"      # :472 vq -2.5
    "03"            # :475-478 status bits
)


class FwVersionTests(unittest.TestCase):
    def test_decode(self):
        fw = require_supported(fw_reply())
        self.assertEqual((fw.major, fw.minor, fw.hw_name, fw.fw_name), (6, 6, "60", ""))
        self.assertEqual(fw.uuid, bytes(range(1, 13)))
        self.assertEqual((fw.pairing_done, fw.test_version, fw.hw_type), (1, 0, 0))
        self.assertEqual(
            (fw.custom_config_count, fw.has_phase_filters, fw.qml_hw, fw.qml_app,
             fw.nrf_flags),
            (2, 1, 0, 0, 3),
        )
        self.assertEqual(fw.hw_crc, 0x12345678)

    def test_every_supported_generation(self):
        for major, minor in SUPPORTED_GENERATIONS:
            crc = b"" if (major, minor) in ((6, 0), (6, 2)) else b"\0\0\0\1"
            with self.subTest(generation=(major, minor)):
                require_supported(fw_reply(major, minor, crc=crc))

    def test_refusals(self):
        cases = {
            "old": fw_reply(5, 3),
            "gap": fw_reply(6, 4),
            "dev 7.01": fw_reply(7, 1, test=1),
            "future": fw_reply(8, 0),
            "test build": fw_reply(6, 6, test=1),
            "BMS": fw_reply(hw_type=1),
            "custom module": fw_reply(hw_type=2),
            "crc missing": fw_reply(crc=b""),
            "crc unexpected": fw_reply(6, 2),
            "trailing byte": fw_reply() + b"\0",
            "truncated": fw_reply()[:10],
            "no NUL": b"\x00\x06\x0660",
            "non-ASCII": fw_reply().replace(b"60\0", b"\xff\0"),
            "wrong command": b"\x04" + fw_reply()[1:],
            "empty": b"",
        }
        for name, reply in cases.items():
            with self.subTest(name), self.assertRaises(VescResponseError):
                require_supported(reply)

    def test_parsing_is_not_acceptance(self):
        self.assertEqual(decode_fw_version(fw_reply(8, 0)).major, 8)


class ValuesTests(unittest.TestCase):
    def test_decode(self):
        v = decode_values(VALUES)
        self.assertEqual(
            tuple(getattr(v, name) for name in v.__slots__),
            (35.5, -10.0, 12.34, -5.0, 1.0, 2.0, 0.5, -12345.0, 50.4,
             1.0, 2.0, 3.0, 4.0, -1, 7, 5, 180.0, 42, 30.0, 31.0, 32.0,
             1.5, -2.5, 3),
        )

    def test_wrong_length_or_command_rejected(self):
        for bad in (b"", VALUES[:-1], VALUES + b"\0", b"\x32" + VALUES[1:]):
            with self.subTest(length=len(bad)), self.assertRaises(VescResponseError):
                decode_values(bad)


if __name__ == "__main__":
    unittest.main()
