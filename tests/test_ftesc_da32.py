import math
import struct
import unittest

from scripts.ftesc_da32 import Da32Error, decode_da32, encode_da32
from scripts.model_da32_reference import decode_reference, encode_reference


class Da32ContractTests(unittest.TestCase):
    def test_native_encode_canonicalizes_both_zero_signs(self):
        self.assertEqual(encode_da32(0.0), bytes(4))
        self.assertEqual(encode_da32(-0.0), bytes(4))
        self.assertEqual(encode_reference(-0.0), 0)

    def test_received_negative_zero_keeps_its_sign(self):
        self.assertEqual(math.copysign(1, decode_da32(bytes.fromhex("80000000"))), -1)
        self.assertEqual(math.copysign(1, decode_reference(0x80000000)), -1)

    def test_finite_normal_boundaries_and_signs(self):
        for word in (0x00800000, 0x80800000, 0x3FC00000, 0xBFC00000, 0x7F7FFFFF, 0xFF7FFFFF):
            raw = word.to_bytes(4, "big")
            value = struct.unpack(">f", raw)[0]
            with self.subTest(word=hex(word)):
                self.assertEqual(encode_da32(value), raw)
                self.assertEqual(decode_da32(raw), value)
                self.assertEqual(encode_reference(value), word)
                self.assertEqual(decode_reference(word), value)

    def test_encoder_rejects_nonfinite_overflow_and_subnormals(self):
        for value in (math.inf, -math.inf, math.nan, 1e39, -1e39, 2.0**-149, -(2.0**-149)):
            with self.subTest(value=value), self.assertRaises(Da32Error):
                encode_da32(value)

    def test_decoder_rejects_unsupported_wire_classes(self):
        for word in (1, 0x007FFFFF, 0x80000001, 0x7F800000, 0xFF800000, 0x7FC00000):
            with self.subTest(word=hex(word)), self.assertRaises(Da32Error):
                decode_da32(word.to_bytes(4, "big"))

    def test_formula_predictions_are_not_generic_ieee_special_values(self):
        # Derived from the recorded mantissa/exponent arithmetic, not target execution.
        self.assertEqual(encode_reference(2.0**-149), 0x75000000)
        self.assertEqual(struct.pack(">f", decode_reference(1)).hex(), "00400000")
        self.assertEqual(struct.pack(">f", decode_reference(0x007FFFFF)).hex(), "00800000")
        self.assertEqual(decode_reference(0x7FC00000), math.inf)
        self.assertEqual(decode_reference(0xFFC00000), -math.inf)

    def test_decoder_input_contract(self):
        self.assertEqual(decode_da32(memoryview(bytes.fromhex("3fc00000"))), 1.5)
        for data in (b"", b"\0" * 3, b"\0" * 5, 4, None):
            with self.subTest(data=data), self.assertRaises(Da32Error):
                decode_da32(data)


if __name__ == "__main__":
    unittest.main()
