import unittest

from scripts.esc_capture import CaptureDecoder, ProtocolFamily
from scripts.ftesc_frame import encode_frame as ft
from scripts.vesc_uart import encode_frame as vesc


class CaptureAdapterTests(unittest.TestCase):
    def test_namespace_collision_retains_family(self):
        a = CaptureDecoder("ftesc").feed(ft(b"\x00\x01"))[0]
        b = CaptureDecoder("vesc").feed(vesc(b"\x00\x01"))[0]
        self.assertEqual(a.command, b.command)
        self.assertEqual(a.info, b.info)
        self.assertNotEqual(a.family, b.family)
        self.assertNotEqual(a, b)
        self.assertEqual(a.marker, 0xAA)
        self.assertEqual(b.marker, 0x02)

    def test_fragmentation_and_concatenation(self):
        for family, build in (("ftesc", ft), ("vesc", vesc)):
            with self.subTest(family=family):
                decoder = CaptureDecoder(family)
                a, b = build(b"\x00hello"), build(b"\x01world")
                self.assertEqual(decoder.feed(a[:3]), [])
                self.assertEqual(decoder.stats.buffered_bytes, 3)
                got = decoder.feed(a[3:] + b)
                self.assertEqual([x.info for x in got], [b"\x00hello", b"\x01world"])
                self.assertEqual([x.wire_length for x in got], [len(a), len(b)])
                self.assertEqual(decoder.stats.frames, 2)

    def test_long_frame(self):
        for family, build in (("ftesc", ft), ("vesc", vesc)):
            data = b"\x01" + b"x" * 256
            frame = build(data)
            got = CaptureDecoder(family).feed(frame)
            self.assertEqual(got[0].info, data)
            self.assertEqual(got[0].wire_length, len(frame))

    def test_vesc_three_byte_length_has_correct_wire_size(self):
        info = b"\x01" + bytes(65535)
        frame = vesc(info)
        got = CaptureDecoder("vesc").feed(frame)[0]
        self.assertEqual(got.marker, 0x04)
        self.assertEqual(got.wire_length, len(frame))
        self.assertEqual(got.info, info)

    def test_embedded_frame_is_payload_regardless_of_fragmentation(self):
        for family, build in (("ftesc", ft), ("vesc", vesc)):
            info = b"\x04" + build(b"\x05nested") + b"after"
            frame = build(info)
            for split in range(1, len(frame)):
                with self.subTest(family=family, split=split):
                    decoder = CaptureDecoder(family)
                    self.assertEqual(decoder.feed(frame[:split]), [])
                    self.assertEqual([f.info for f in decoder.feed(frame[split:])], [info])

    def test_no_autodetection_or_fallback(self):
        with self.assertRaises(ValueError):
            CaptureDecoder("auto")
        # These synthetic frames have no embedded valid frames of the other family.
        self.assertEqual(CaptureDecoder("ftesc").feed(vesc(b"\x00")), [])
        self.assertEqual(CaptureDecoder("vesc").feed(ft(b"\x00")), [])

    def test_bad_crc_not_delivered(self):
        for family, build in (("ftesc", ft), ("vesc", vesc)):
            frame = bytearray(build(b"\x01test"))
            frame[-2] ^= 0x80
            d = CaptureDecoder(family)
            self.assertEqual(d.feed(frame), [])
            self.assertEqual(d.stats.frames, 0)

    def test_reset_clears_state(self):
        for family, build in (("ftesc", ft), ("vesc", vesc)):
            d = CaptureDecoder(family)
            d.feed(build(b"\x00"))
            d.feed(build(b"\x01")[:2])
            d.reset()
            self.assertEqual((d.stats.frames, d.stats.buffered_bytes, d.stats.discarded_bytes), (0, 0, 0))

    def test_limit_and_family_are_explicit(self):
        for family in ProtocolFamily:
            with self.assertRaises(ValueError):
                CaptureDecoder(family, max_payload=True)
            with self.assertRaises(ValueError):
                CaptureDecoder(family, max_payload=0)
            decoder = CaptureDecoder(family, max_payload=16)
            with self.assertRaises(AttributeError):
                decoder.family = ProtocolFamily.VESC
