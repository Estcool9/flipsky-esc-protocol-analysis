import unittest

from scripts.ftesc_android_firmware import (
    AndroidFirmwareStreamError, MAX_IMAGE_SIZE, build_transfer_stream,
    decode_transfer_stream, iter_transfer_chunks,
)


class AndroidFirmwareStreamTests(unittest.TestCase):
    def test_known_crc_vector_is_appended_after_the_image(self):
        image = b"123456789"
        stream = build_transfer_stream(image)
        self.assertEqual(stream, image + bytes.fromhex("00000009 4b37"))
        decoded = decode_transfer_stream(stream)
        self.assertEqual((decoded.image, decoded.image_size, decoded.image_crc16), (image, 9, 0x4B37))

    def test_trailer_can_share_or_cross_the_last_image_chunk(self):
        for size, lengths in ((234, [240]), (235, [240, 1]), (239, [240, 5]), (240, [240, 6]), (241, [240, 7])):
            with self.subTest(size=size):
                image = bytes(range(251))[:size]
                chunks = list(iter_transfer_chunks(image))
                self.assertEqual([len(c) for c in chunks], lengths)
                self.assertEqual(decode_transfer_stream(b"".join(chunks)).image, image)

    def test_native_bound_applies_to_image_before_trailer(self):
        image = b"\x55" * MAX_IMAGE_SIZE
        stream = build_transfer_stream(image)
        self.assertEqual(len(stream), MAX_IMAGE_SIZE + 6)
        self.assertEqual(decode_transfer_stream(stream).image_size, MAX_IMAGE_SIZE)
        with self.assertRaises(AndroidFirmwareStreamError):
            build_transfer_stream(image + b"\x55")

    def test_empty_representation_is_not_claimed_to_be_valid_firmware(self):
        self.assertEqual(build_transfer_stream(b""), bytes.fromhex("00000000 ffff"))
        self.assertEqual(list(iter_transfer_chunks(b"")), [bytes.fromhex("00000000 ffff")])

    def test_truncated_length_crc_and_image_corruption_are_rejected(self):
        valid = build_transfer_stream(b"example")
        variants = [valid[:5], valid[:-3] + bytes([valid[-3] ^ 1]) + valid[-2:], valid[:-1] + bytes([valid[-1] ^ 1]), b"E" + valid[1:]]
        for bad in variants:
            with self.subTest(stream=bad.hex()):
                with self.assertRaises(AndroidFirmwareStreamError):
                    decode_transfer_stream(bad)

    def test_bytes_like_and_invalid_types_are_distinct(self):
        self.assertEqual(build_transfer_stream(memoryview(b"abc")), build_transfer_stream(bytearray(b"abc")))
        for bad in (3, True, "abc", None):
            with self.subTest(value=bad):
                with self.assertRaises(AndroidFirmwareStreamError):
                    build_transfer_stream(bad)


if __name__ == "__main__":
    unittest.main()
