import unittest

from scripts.ftesc_firmware import (
    FIRMWARE_BLOCK_SIZE,
    MAX_NATIVE_IMAGE_SIZE,
    build_erase_info,
    build_firmware_upload_stream,
    build_write_info,
    firmware_image_crc16,
    iter_firmware_write_frames,
    iter_firmware_write_info,
    transform_firmware_block,
)
from scripts.ftesc_frame import decode_frame


class FirmwareBlockCodecTests(unittest.TestCase):
    def test_erase_info_uses_uint32_big_endian_size(self):
        self.assertEqual(build_erase_info(0x12345), bytes.fromhex("16 00 01 23 45"))

    def test_erase_info_rejects_native_size_overflow(self):
        with self.assertRaises(ValueError):
            build_erase_info(MAX_NATIVE_IMAGE_SIZE + 1)

    def test_first_byte_uses_d0_mask(self):
        self.assertEqual(transform_firmware_block(b"\x00"), b"\xD0")

    def test_second_byte_uses_first_table_byte(self):
        self.assertEqual(transform_firmware_block(b"\x00\x00"), bytes.fromhex("D0 C6"))

    def test_xor_transform_is_symmetric(self):
        data = bytes(range(FIRMWARE_BLOCK_SIZE))
        self.assertEqual(transform_firmware_block(transform_firmware_block(data)), data)

    def test_block_transform_rejects_more_than_240_bytes(self):
        with self.assertRaises(ValueError):
            transform_firmware_block(bytes(FIRMWARE_BLOCK_SIZE + 1))

    def test_write_info_prepends_command_and_transforms_block(self):
        self.assertEqual(build_write_info(b"\x00\x00"), bytes.fromhex("18 D0 C6"))

    def test_image_is_split_into_240_byte_blocks(self):
        image = bytes((i & 0xFF) for i in range(FIRMWARE_BLOCK_SIZE + 1))
        infos = list(iter_firmware_write_info(image))
        self.assertEqual([len(item) for item in infos], [241, 8])
        self.assertEqual(infos[0][0], 0x18)
        self.assertEqual(infos[1][0], 0x18)
        # The XOR sequence resets at the start of each block.
        self.assertEqual(infos[1][1], image[-1] ^ 0xD0)

    def test_write_frame_decodes_to_expected_info(self):
        frame = next(iter_firmware_write_frames(b"\x01\x02"))
        decoded = decode_frame(frame)
        self.assertEqual(decoded.payload, build_write_info(build_firmware_upload_stream(b"\x01\x02")))

    def test_empty_image_rejected(self):
        with self.assertRaises(ValueError):
            list(iter_firmware_write_info(b""))

    def test_crc16_image_helper_uses_modbus(self):
        self.assertEqual(firmware_image_crc16(b"123456789"), 0x4B37)

    def test_native_size_crc_footer_is_a_suffix(self):
        # Native CRC tables independently verified against all 256 entries.
        self.assertEqual(
            build_firmware_upload_stream(b"123456789"),
            b"123456789" + bytes.fromhex("00 00 00 09 4B 37"),
        )

    def test_footer_boundary_vectors_from_native_tables(self):
        # Golden inputs/footers are in windows-v1_7-firmware-stream-proof-20261205.json.
        cases = (
            (234, "000000ea033f", [240]),
            (235, "000000eb1043", [240, 1]),
            (240, "000000f00f41", [240, 6]),
            (241, "000000f130cf", [240, 7]),
        )
        for size, footer_hex, block_sizes in cases:
            with self.subTest(size=size):
                infos = list(iter_firmware_write_info(bytes(size)))
                self.assertEqual([len(info) - 1 for info in infos], block_sizes)
                self.assertTrue(all(info[0] == 0x18 for info in infos))
                raw_blocks = [transform_firmware_block(info[1:]) for info in infos]
                self.assertEqual(b"".join(raw_blocks), bytes(size) + bytes.fromhex(footer_hex))
        # With 235 bytes the final CRC byte starts a new block: XOR restarts at D0.
        self.assertEqual(list(iter_firmware_write_info(bytes(235)))[1], bytes.fromhex("18 93"))

    def test_maximum_bound_excludes_footer(self):
        stream = build_firmware_upload_stream(bytes(MAX_NATIVE_IMAGE_SIZE))
        self.assertEqual(len(stream), MAX_NATIVE_IMAGE_SIZE + 6)
        self.assertEqual(stream[-6:], bytes.fromhex("00 03 0F 98 4B 17"))
        self.assertEqual(build_erase_info(MAX_NATIVE_IMAGE_SIZE), bytes.fromhex("16 00 03 0F 98"))
        with self.assertRaises(ValueError):
            build_firmware_upload_stream(bytes(MAX_NATIVE_IMAGE_SIZE + 1))


if __name__ == "__main__":
    unittest.main()
