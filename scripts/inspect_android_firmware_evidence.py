#!/usr/bin/env python3
"""Read-only evidence collector for the exact Android V1.6 ARM64 firmware path.

Requires Capstone on the analysis host. Reads an ELF, existing decompile index
and extracted QML; never loads or executes the target. Outputs hashes, selected
instruction windows and derived CRC checks, not keys or full application bodies.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import struct


TARGET_SHA256 = "7fba6a69f3719b70dfb7eee87c97e41aad2d8f48d1feec7058a0e5975a5ea2fc"
QML_SHA256 = "d530458be25182927880336041b344bae08fb1702a487e2a22e1f1a6c36775af"
GHIDRA_BIAS = 0x100000
FUNCTIONS = [
    0x33316C, 0x3310B4, 0x330BF0, 0x330EA4, 0x331628, 0x334CFC,
    0x334CB0, 0x335320, 0x3362BC, 0x333CA0, 0x333D6C, 0x335EE4,
    0x34A558, 0x34A640, 0x34A860, 0x349380, 0x33428C,
    0x34DC18, 0x34DCCC, 0x34C734,
]
WINDOWS = [
    ("common_size_gate", 0x333640, 0x40),
    ("uuid_timer", 0x333774, 0x20),
    ("authorization_timer", 0x333A34, 0x20),
    ("authorization_result_gate", 0x333B40, 0xA0),
    ("authorization_dispatch", 0x349480, 0x38),
    ("authorization_bool_initialization", 0x3339FC, 0x24),
    ("authorization_callback_binding", 0x333A64, 0x40),
    ("authorization_callback", 0x3362BC, 0x44),
    ("uuid_reply_copy", 0x335EE4, 0x68),
    ("uuid_padding", 0x333880, 0x34),
    ("erase_timer", 0x330EF4, 0x20),
    ("block_timer", 0x334D4C, 0x20),
    ("original_size_crc_and_append", 0x3311CC, 0x7C),
    ("chunk_size_and_slice", 0x33126C, 0x70),
    ("consume_and_progress", 0x3312E4, 0xAC),
    ("writer_erase_argument", 0x33112C, 0x38),
    ("erase_method_forward_argument", 0x330BF0, 0x58),
    ("erase_info_builder", 0x34A558, 0x80),
    ("u16_byte_order", 0x34DC18, 0x68),
    ("i32_byte_order", 0x34DCCC, 0x88),
]


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def collect(library: Path, index_path: Path, qml_path: Path) -> dict:
    from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM, __version__ as capstone_version

    binary = library.read_bytes()
    if sha256(binary) != TARGET_SHA256:
        raise ValueError("library identity differs from the analyzed Android V1.6 artifact")
    if binary[:6] != b"\x7fELF\x02\x01":
        raise ValueError("expected a little-endian ELF64 image")
    index_bytes = index_path.read_bytes()
    index = json.loads(index_bytes)
    if index["target_sha256"] != TARGET_SHA256:
        raise ValueError("decompile index belongs to a different target")
    qml_bytes = qml_path.read_bytes()
    if sha256(qml_bytes) != QML_SHA256:
        raise ValueError("FirmwareUpdate.qml identity differs from the reviewed extraction")

    phoff = struct.unpack_from("<Q", binary, 32)[0]
    phentsize, phnum = struct.unpack_from("<HH", binary, 54)
    segments = []
    for i in range(phnum):
        header = struct.unpack_from("<IIQQQQQQ", binary, phoff + i * phentsize)
        if header[0] == 1:
            segments.append({"file_offset": header[2], "elf_va": header[3], "file_size": header[5], "memory_size": header[6], "flags": header[1]})

    shoff = struct.unpack_from("<Q", binary, 40)[0]
    shentsize, shnum = struct.unpack_from("<HH", binary, 58)
    sections = [struct.unpack_from("<IIQQQQIIQQ", binary, shoff + i * shentsize) for i in range(shnum)]
    expected_symbols = {
        "_ZN17FtescLowLevelFace17firmwareUpdateProEiib7QStringS0_": 0x33316C,
        "_ZN17FtescLowLevelFace20firmwareWriteToFtescER10QByteArray": 0x3310B4,
        "_ZN8UartComm19writeEncryptSuccessEb": 0x38117C,
    }
    coordinate_symbols = []
    for section in sections:
        if section[1] != 11:
            continue
        strings = sections[section[6]]
        string_data = binary[strings[4]:strings[4] + strings[5]]
        for offset in range(section[4], section[4] + section[5], section[9]):
            name_offset, _, _, _, value, size = struct.unpack_from("<IBBHQQ", binary, offset)
            name = string_data[name_offset:string_data.find(b"\0", name_offset)].decode("utf-8")
            if name in expected_symbols:
                if value + GHIDRA_BIAS != expected_symbols[name]:
                    raise ValueError(f"ELF/Ghidra coordinate mismatch: {name}")
                coordinate_symbols.append({"mangled_symbol": name, "elf_value": hex(value), "elf_size": size, "ghidra_address": hex(expected_symbols[name])})
    if len(coordinate_symbols) != len(expected_symbols):
        raise ValueError("required ELF coordinate anchor symbol is missing or duplicated")

    def at_ghidra(address: int, length: int) -> tuple[bytes, int]:
        elf_va = address - GHIDRA_BIAS
        for segment in segments:
            delta = elf_va - segment["elf_va"]
            if 0 <= delta and delta + length <= segment["file_size"]:
                offset = segment["file_offset"] + delta
                return binary[offset:offset + length], offset
        raise ValueError(f"window is not wholly file backed: {address:#x}+{length}")

    rows = {int(row["address"], 16): row for row in index["functions"] if row["address"].startswith("0x")}
    functions = []
    for address in FUNCTIONS:
        row = rows[address]
        if row["status"] != "written" or not row["relative_path"]:
            raise ValueError(f"selected native export is unavailable: {address:#x}")
        path = index_path.parent / row["relative_path"]
        data = path.read_bytes()
        if sha256(data) != row["sha256"]:
            raise ValueError(f"selected native export digest mismatch: {path}")
        functions.append({"ghidra_address": row["address"], "elf_symbol_coordinate": hex(address - GHIDRA_BIAS), "name": row["name"], "relative_path": row["relative_path"], "sha256": row["sha256"], "size_bytes": len(data), "body": row["body"]})

    disassembler = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    windows = []
    for name, address, length in WINDOWS:
        data, offset = at_ghidra(address, length)
        instructions = []
        for instruction in disassembler.disasm(data, address):
            record = {"address": hex(instruction.address), "mnemonic": instruction.mnemonic, "operands": instruction.op_str}
            if instruction.mnemonic == "bl":
                target = int(instruction.op_str.lstrip("#"), 16)
                record["callee_index_name"] = rows.get(target, {}).get("name")
            instructions.append(record)
        if len(instructions) * 4 != length:
            raise ValueError(f"incomplete AArch64 instruction window: {name}")
        windows.append({"id": name, "ghidra_start": hex(address), "elf_va_start": hex(address - GHIDRA_BIAS), "file_offset": offset, "size_bytes": length, "sha256": sha256(data), "instructions": instructions})

    # CRC tables, not encryption material: compare all entries, emit only hashes.
    low, _ = at_ghidra(0x395F21, 256)
    high, _ = at_ghidra(0x396021, 256)
    table = []
    for value in range(256):
        crc = value
        for _ in range(8):
            crc = (crc >> 1) ^ (0xA001 if crc & 1 else 0)
        table.append(crc)
    matches = all(low[i] == table[i] & 255 and high[i] == table[i] >> 8 for i in range(256))
    crc = 0xFFFF
    for value in b"123456789":
        index_byte = (crc & 255) ^ value
        crc = (high[index_byte] << 8) | ((crc >> 8) ^ low[index_byte])
    if not matches or crc != 0x4B37:
        raise ValueError("native CRC tables do not match the reviewed MODBUS algorithm")

    # Report references to the observed local boolean only; no key-region dump.
    data, _ = at_ghidra(0x33316C, 0xB34)
    bool_refs = [{"address": hex(i.address), "mnemonic": i.mnemonic, "operands": i.op_str} for i in disassembler.disasm(data, 0x33316C) if "#0x174" in i.op_str]
    qml_patterns = ["firmwareUpdatePro(", "onFtescFirmwareVerRecType(", "onSendUpdateFwStatus(", "enterBootMode()", "obtainCanForwardSendFlag()", "delayWithTimeout(", "case -5:", "esc_status_type == 0XAC", "esc_status_type == 0XEF"]
    qml_lines = qml_bytes.decode("utf-8").splitlines()
    return {
        "schema_version": 1,
        "date": "2026-12-05",
        "scope": "Android V1.6 BLE APK ARM64; static client behavior only",
        "library": {"path": str(library), "sha256": TARGET_SHA256, "size_bytes": len(binary)},
        "container": {"sha256": "26404ff6467971ff7c0fedbe1f326c6b0ccb5722571b7309d9913818960b4d7e", "relationship": "APK member digest verified in corpus manifest; not re-extracted by this collector"},
        "coordinate_system": {"ghidra_bias_from_elf": GHIDRA_BIAS, "rule": "Ghidra address = ELF symbol value + 0x100000 for this indexed image", "verified_symbols": coordinate_symbols, "load_segments": segments},
        "index": {"path": str(index_path), "sha256": sha256(index_bytes), "provider": index["provider"], "analysis_profile_digest": index["analysis_profile_digest"]},
        "qml": {"path": str(qml_path), "sha256": QML_SHA256, "size_bytes": len(qml_bytes), "anchors": {pattern: [i + 1 for i, line in enumerate(qml_lines) if pattern in line] for pattern in qml_patterns}},
        "functions": functions,
        "instruction_windows": windows,
        "crc_table_check": {"low_table_sha256": sha256(low), "high_table_sha256": sha256(high), "matches_reflected_0xa001_all_256_entries": matches, "initial": 65535, "check_123456789": hex(crc)},
        "authorization_local_bool_operand_references": bool_refs,
        "tools": {"collector": "inspect_android_firmware_evidence.py", "capstone": capstone_version},
        "limitations": ["No executable or device was run; no transfer was performed.", "The retained decompiler output is not original source and has incomplete C++ call prototypes; selected arguments were checked from instructions.", "Instruction windows are selected evidence, not proof of global source equivalence.", "No key bytes, XOR-table bytes, firmware images or full application function bodies are emitted.", "This report does not transfer Android facts to Windows V1.7 or another binary digest."],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--library", type=Path, required=True)
    parser.add_argument("--index", type=Path, required=True)
    parser.add_argument("--qml", type=Path, required=True)
    args = parser.parse_args()
    result = collect(args.library, args.index, args.qml)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
