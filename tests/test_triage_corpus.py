"""Small synthetic fixtures; no sample or derived executable code is run."""
import hashlib
import io
import json
from pathlib import Path
import stat
import struct
import tempfile
import unittest
import warnings
import zipfile

from scripts.triage_corpus import inspect_pe, inspect_apk, triage, zip_directory_bounds


def pe_fixture(is64=False):
    data = bytearray(0x800)
    data[:2] = b"MZ"
    struct.pack_into("<I", data, 60, 0x80)
    data[0x80:0x84] = b"PE\0\0"
    opt_size = 240 if is64 else 224
    struct.pack_into("<HHIIIHH", data, 0x84, 0x8664 if is64 else 0x14C, 1, 0, 0, 0, opt_size, 0x102)
    optional = 0x98
    struct.pack_into("<H", data, optional, 0x20B if is64 else 0x10B)
    struct.pack_into("<I", data, optional + 16, 0x1000)
    struct.pack_into("<Q" if is64 else "<I", data, optional + (24 if is64 else 28), 0x400000)
    struct.pack_into("<I", data, optional + 60, 0x200)
    directories = optional + (112 if is64 else 96)
    struct.pack_into("<I", data, directories - 4, 16)
    struct.pack_into("<II", data, directories + 8, 0x1100, 40)
    section = optional + opt_size
    data[section:section + 8] = b".rdata\0\0"
    struct.pack_into("<IIII", data, section + 8, 0x600, 0x1000, 0x600, 0x200)
    struct.pack_into("<I", data, section + 36, 0x40000040)
    struct.pack_into("<IIIII", data, 0x300, 0x1140, 0, 0, 0x1180, 0x1160)
    struct.pack_into("<QQQ" if is64 else "<III", data, 0x340, 0x1190, (1 << (63 if is64 else 31)) | 17, 0)
    data[0x380:0x38D] = b"KERNEL32.dll\0"
    named = struct.pack("<H", 4) + b"CreateFileW\0"
    data[0x390:0x390 + len(named)] = named
    return bytes(data) + b"trailing"


def apk_fixture(extra=()):
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, body in (
            ("AndroidManifest.xml", b"synthetic XML"),
            ("classes.dex", b"dex\n035\0" + b"fixture"),
            ("classes10.dex", b"dex\n035\0" + b"multi-dex fixture"),
            ("lib/arm64-v8a/libFilpsky_ESC_Tool.so", b"\x7fELF synthetic arm64"),
            ("lib/armeabi-v7a/libFlipsky_ESC_Tool.so", b"\x7fELF synthetic arm32"),
            ("lib/arm64-v8a/libQt5Core.so", b"\x7fELF synthetic dependency"),
            ("assets/android_rcc_bundle.rcc", b"qres fixture"),
            ("META-INF/MANIFEST.MF", b"irrelevant metadata"),
            *extra,
        ):
            archive.writestr(name, body)
    return output.getvalue()


def write_manifest(root, fixtures):
    rows = []
    for artifact_id, name, data in fixtures:
        (root / name).write_bytes(data)
        rows.append({"artifact_id": artifact_id, "local_path": name,
                     "sha256": hashlib.sha256(data).hexdigest(), "size_bytes": len(data)})
    manifest = root / "manifest.json"
    manifest.write_text(json.dumps({"artifacts": rows}))
    return manifest


class CorpusTriageTests(unittest.TestCase):
    def test_pe32_and_pe32plus_sections_names_and_ordinals(self):
        for is64 in (False, True):
            with self.subTest(is64=is64):
                sample = pe_fixture(is64)
                report = inspect_pe(io.BytesIO(sample), len(sample))
                self.assertEqual(report["format"], "PE32+" if is64 else "PE32")
                self.assertEqual(report["issues"], [])
                self.assertEqual(report["sections"][0]["sha256_raw"], hashlib.sha256(sample[0x200:0x800]).hexdigest())
                self.assertEqual(report["unmapped_trailing_bytes"], len(b"trailing"))
                self.assertEqual(report["normal_imports"], [{"dll": "KERNEL32.dll", "lookup_source": "ILT", "symbols": [
                    {"name": "CreateFileW", "hint": 4}, {"ordinal": 17}]}])
                self.assertTrue(report["normal_imports_complete"])

    def test_pe_invalid_rva_preserves_partial_inventory(self):
        sample = bytearray(pe_fixture())
        struct.pack_into("<I", sample, 0x30C, 0xFFFFFF)
        report = inspect_pe(io.BytesIO(sample), len(sample))
        self.assertFalse(report["normal_imports_complete"])
        self.assertTrue(report["issues"])
        self.assertEqual(len(report["sections"]), 1)
        with self.assertRaises(ValueError):
            inspect_pe(io.BytesIO(sample[:100]), 100)

    def test_large_raw_container_does_not_shadow_another_virtual_section(self):
        # A section stores more bytes on disk than in the declared image.
        sample = bytearray(pe_fixture())
        sample.extend(bytes(0x4800 - len(sample)))
        struct.pack_into("<H", sample, 0x86, 2)
        struct.pack_into("<I", sample, 0x178 + 12, 0x3000)
        struct.pack_into("<II", sample, 0x98 + 96 + 8, 0x3100, 40)
        struct.pack_into("<IIIII", sample, 0x300, 0x3140, 0, 0, 0x3180, 0x3160)
        struct.pack_into("<I", sample, 0x340, 0x3190)
        packed = 0x178 + 40
        sample[packed:packed + 8] = b".packed\0"
        struct.pack_into("<IIII", sample, packed + 8, 0x1000, 0x1000, 0x4000, 0x800)
        struct.pack_into("<I", sample, packed + 36, 0x40000040)
        report = inspect_pe(io.BytesIO(sample), len(sample))
        self.assertEqual(report["issues"], [])
        self.assertTrue(report["normal_imports_complete"])
        self.assertEqual(report["normal_imports"][0]["symbols"][0]["name"], "CreateFileW")
        # Actual overlap in virtual extents must still remain unresolved.
        struct.pack_into("<I", sample, packed + 8, 0x4000)
        ambiguous = inspect_pe(io.BytesIO(sample), len(sample))
        self.assertFalse(ambiguous["normal_imports_complete"])
        self.assertIn("import-0: unmapped-or-ambiguous-rva", ambiguous["issues"])

    def test_mixed_manifest_integrity_and_selective_extraction(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            dmg = b"synthetic disk data" + b"koly" + bytes(508)
            manifest = write_manifest(root, [("win", "tool.exe", pe_fixture()),
                                             ("android", "tool.apk", apk_fixture()), ("mac", "tool.dmg", dmg)])
            derived = root / "derived"
            report = triage(manifest, extract_dir=derived)
            self.assertEqual(report["summary"], {"artifact_count": 3, "kinds": {"apk_zip": 1, "dmg_udif": 1, "pe": 1}, "with_issues": 0})
            android = report["artifacts"][1]["apk"]
            self.assertEqual(android["native_abis"], ["arm64-v8a", "armeabi-v7a"])
            dex = next(x for x in android["entries"] if x["category"] == "dex")
            self.assertEqual(len([x for x in android["entries"] if x["category"] == "dex"]), 2)
            self.assertEqual(dex["sha256"], hashlib.sha256(b"dex\n035\0fixture").hexdigest())
            self.assertFalse((derived / "android/classes.dex").exists())
            self.assertFalse((derived / "android/lib/arm64-v8a/libQt5Core.so").exists())
            app = derived / "android/lib/arm64-v8a/libFilpsky_ESC_Tool.so"
            self.assertEqual(app.read_bytes(), b"\x7fELF synthetic arm64")
            self.assertEqual((derived / "android/assets/android_rcc_bundle.rcc").read_bytes(), b"qres fixture")
            self.assertFalse(report["artifacts"][2]["udif"]["image_mounted"])
            self.assertEqual(report["artifacts"][2]["udif"]["trailer_offset"], len(dmg) - 512)
            with self.assertRaises(FileExistsError):
                triage(manifest, extract_dir=derived)
            self.assertEqual(app.read_bytes(), b"\x7fELF synthetic arm64")

    def test_sha_mismatch_prevents_extraction(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            manifest = write_manifest(root, [("android", "tool.apk", apk_fixture())])
            rows = json.loads(manifest.read_text())
            rows["artifacts"][0]["sha256"] = "0" * 64
            manifest.write_text(json.dumps(rows))
            report = triage(manifest, extract_dir=root / "derived")
            self.assertFalse(report["artifacts"][0]["sha256_matches_manifest"])
            self.assertEqual(report["summary"]["with_issues"], 1)
            self.assertEqual(list((root / "derived").iterdir()), [])

    def test_unsafe_duplicate_and_symlink_members_are_not_extracted(self):
        link = zipfile.ZipInfo("assets/link.xml")
        link.create_system = 3
        link.external_attr = (stat.S_IFLNK | 0o777) << 16
        extras = [("assets/../../outside.xml", b"bad"), ("/assets/absolute.xml", b"bad"),
                  ("assets/duplicate.xml", b"first"), ("assets/duplicate.xml", b"second"),
                  (link, b"../../outside.xml")]
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            sample = apk_fixture(extras)
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            report = inspect_apk(io.BytesIO(sample), len(sample), max_member_bytes=1024,
                                 max_expanded_bytes=4096, extract_to=root / "derived")
            kinds = {x["issue"] for x in report["issues"]}
            self.assertTrue({"unsafe-path", "duplicate-member-name", "nonregular-member"} <= kinds)
            self.assertFalse((root / "outside.xml").exists())
            self.assertFalse((root / "derived/assets/duplicate.xml").exists())
            self.assertFalse((root / "derived/assets/link.xml").exists())

    def test_expansion_bounds_and_existing_file_preservation(self):
        sample = apk_fixture()
        report = inspect_apk(io.BytesIO(sample), len(sample), max_member_bytes=4, max_expanded_bytes=8)
        self.assertEqual(report["expanded_bytes_read"], 0)
        self.assertIn("expanded-size-limit-exceeded", {x["issue"] for x in report["issues"]})
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            existing = root / "AndroidManifest.xml"
            existing.write_bytes(b"keep")
            report = inspect_apk(io.BytesIO(sample), len(sample), max_member_bytes=1024,
                                 max_expanded_bytes=4096, extract_to=root)
            self.assertEqual(existing.read_bytes(), b"keep")
            self.assertTrue(report["issues"])

    def test_existing_symlink_parent_cannot_create_outside_directory(self):
        sample = apk_fixture([("assets/sub/new.xml", b"fixture")])
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            outside, derived = root / "outside", root / "derived"
            outside.mkdir()
            derived.mkdir()
            (derived / "assets").symlink_to(outside, target_is_directory=True)
            report = inspect_apk(io.BytesIO(sample), len(sample), max_member_bytes=1024,
                                 max_expanded_bytes=4096, extract_to=derived)
            self.assertEqual(list(outside.iterdir()), [])
            self.assertTrue(any("extraction-path-outside-root" in x["issue"] for x in report["issues"]))

    def test_zip64_locator_cannot_bypass_central_directory_bound(self):
        locator = b"PK\x06\x07" + bytes(16)
        end = struct.pack("<4s4H2IH", b"PK\x05\x06", 0, 0, 0, 0, 0, 0, 0)
        sample = locator + end
        with self.assertRaisesRegex(ValueError, "zip64"):
            zip_directory_bounds(io.BytesIO(sample), len(sample))

    def test_bad_zip_crc_removes_only_new_partial_output(self):
        output = io.BytesIO()
        with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_STORED) as archive:
            archive.writestr("assets/fail.rcc", b"x" * 100_000)
        sample = bytearray(output.getvalue())
        name_length, extra_length = struct.unpack_from("<HH", sample, 26)
        data_start = 30 + name_length + extra_length
        sample[data_start + 99_999] ^= 0x80
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            report = inspect_apk(io.BytesIO(sample), len(sample), max_member_bytes=128_000,
                                 max_expanded_bytes=256_000, extract_to=root)
            self.assertTrue(report["issues"])
            self.assertNotIn("sha256", report["entries"][0])
            self.assertFalse((root / "assets/fail.rcc").exists())

    def test_invalid_manifest_is_rejected_before_derivation(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            manifest = write_manifest(root, [("android", "tool.apk", apk_fixture())])
            document = json.loads(manifest.read_text())
            document["artifacts"].append(document["artifacts"][0])
            manifest.write_text(json.dumps(document))
            with self.assertRaisesRegex(ValueError, "duplicate-artifact-id"):
                triage(manifest, extract_dir=root / "derived")
            self.assertFalse((root / "derived").exists())


if __name__ == "__main__":
    unittest.main()
