"""Reproduce Windows V1.7 firmware footer and ACK evidence by static reads.

Requires pefile and capstone. Hash-pinned original PE files and existing Ghidra
exports are read only. No sample is executed and no analysis session is changed.
Code windows intentionally exclude the authentication/key-material region.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import struct

import capstone
import pefile


WRAPPER_SHA = "dba48a24cf8a65c16e752037ffa93407c0ebf9fa39883d03180db35bce557b38"
APPLICATION_SHA = "e0cb1d84b8e2ee836c0a52270e07ee8c6038f4710a5b950b6dfea1bb2394911c"
INDEX_SHA = "e4edc32a7ff267f91f774ed52a9f70431506d941ab6c867c1ff3c8c836c4b723"
EXTRACTION_SHA = "74b030e5fa9e8505269912a58f8bc428bb5ef56cbf0fb089798201018a2a5b3a"
PROFILE_SHA = "b1b804f5100fed6b9b0f45e1166d71dc86deef3a141f64eea214faa2de0197f2"

IMPORTS = {
    0xF59194: "_ZN10QArrayData11shared_nullE",
    0xF591A8: "_ZN10QByteArray6appendERKS_",
    0xF591AC: "_ZN10QByteArray6appendEc",
    0xF591B8: "_ZN10QByteArray6removeEii",
    0xF591D0: "_ZN10QEventLoop4execE6QFlagsINS_17ProcessEventsFlagEE",
    0xF591D4: "_ZN10QEventLoop4quitEv",
    0xF591F0: "_ZN11QMetaObject8activateEP7QObjectPKS_iPPv",
    0xF592E0: "_ZN6QTimer5startEi",
    0xF59304: "_ZN7QObject10disconnectERKN11QMetaObject10ConnectionE",
    0xF5930C: "_ZN7QObject11connectImplEPKS_PPvS1_S3_PN9QtPrivate15QSlotObjectBaseEN2Qt14ConnectionTypeEPKiPK11QMetaObject",
    0xF5945C: "_ZNK10QByteArray3midEii",
}

# Exclusive end addresses are on inspected x86 instruction boundaries.
WINDOWS = {
    "erase_uses_original_size": (0x4851AD, 0x4851D3),
    "crc_size_footer_append": (0x4851D3, 0x48522C),
    "chunk_240_and_three_attempts": (0x48522C, 0x485293),
    "block_wait_and_retry": (0x485293, 0x4853DC),
    "consume_before_result_and_progress": (0x4853DC, 0x485414),
    "final_progress_one": (0x4854E9, 0x48550A),
    "empty_array_init": (0x49CE00, 0x49CE08),
    "append_u16_be": (0x49CF00, 0x49CF4C),
    "append_i32_be": (0x49CFB0, 0x49D017),
    "crc_implementation": (0x49C7A0, 0x49C7F8),
    "erase_wait_20_seconds": (0x484CD0, 0x484D87),
    "erase_result_requires_one": (0x484DE6, 0x484E0C),
    "erase_bool_callback": (0x4807B0, 0x4807E3),
    "write_bool_callback": (0x480800, 0x480833),
    "erase_signal_four": (0x4BBD30, 0x4BBD72),
    "write_signal_six": (0x4BBD80, 0x4BBDC2),
    "response_jump_table": (0x499A80, 0x499A90),
    "response_0x16_nonzero_bool": (0x49AAC0, 0x49AAE6),
    "response_0x18_nonzero_bool": (0x49AA90, 0x49AAB6),
    "pop_u8_empty_is_zero": (0x49D330, 0x49D365),
    "caller_upper_size_bound": (0x4866BA, 0x4866CF),
}

FUNCTIONS = {
    "0x485130": "erase, append footer, chunk, wait and progress orchestrator",
    "0x484c50": "erase request and boolean-response wait",
    "0x49c7a0": "whole-image CRC",
    "0x49ce00": "initialize empty QByteArray",
    "0x49cf00": "append uint16 big endian",
    "0x49cfb0": "append int32 big endian",
    "0x495fe0": "CMD16 erase builder",
    "0x4960e0": "CMD18 block builder",
    "0x49d330": "pop byte used for CMD18 response",
    "0x4bbd30": "UartComm local signal index4",
    "0x4bbd80": "UartComm local signal index6",
    "0x4997a0": "response dispatcher",
    "0x486570": "firmwareUpdatePro caller (hash only; body not reproduced)",
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pinned_read(path, expected, limit=64 * 1024 * 1024):
    if path.stat().st_size > limit:
        raise ValueError(f"input exceeds bound: {path.name}")
    raw = path.read_bytes()
    if sha(raw) != expected:
        raise ValueError(f"SHA-256 mismatch: {path.name}")
    return raw


def analyze(wrapper, application, index_path, extraction_path):
    wb = pinned_read(wrapper, WRAPPER_SHA)
    ab = pinned_read(application, APPLICATION_SHA)
    index = json.loads(pinned_read(index_path, INDEX_SHA))
    extraction = json.loads(pinned_read(extraction_path, EXTRACTION_SHA))
    if index["target_sha256"] != APPLICATION_SHA or index["analysis_profile_digest"] != PROFILE_SHA:
        raise ValueError("decompiler target/profile mismatch")
    if extraction["source"]["sha256"] != WRAPPER_SHA:
        raise ValueError("extraction source mismatch")
    matches = [r for r in extraction["extracted"] if r.get("sha256") == APPLICATION_SHA]
    if len(matches) != 1 or matches[0]["size_bytes"] != len(ab):
        raise ValueError("exact VFS application provenance mismatch")
    wp = pefile.PE(data=wb, fast_load=True)
    ap = pefile.PE(data=ab, fast_load=True)
    for pe in (wp, ap):
        if pe.OPTIONAL_HEADER.ImageBase != 0x400000 or pe.FILE_HEADER.Machine != 0x14C:
            raise ValueError("unexpected architecture/image base")

    def at(pe, blob, va, size):
        rva = va - 0x400000
        offsets = []
        for sec in pe.sections:
            delta = rva - sec.VirtualAddress
            extent = min(sec.Misc_VirtualSize or sec.SizeOfRawData, sec.SizeOfRawData)
            if 0 <= delta and delta + size <= extent:
                off = sec.PointerToRawData + delta
                if off + size <= len(blob):
                    offsets.append(off)
        if len(set(offsets)) != 1:
            raise ValueError("ambiguous/unmapped file-backed VA")
        off = offsets[0]
        return blob[off:off + size], off

    sections = []
    for name in (b".text", b".idata"):
        ws = next(s for s in wp.sections if s.Name.rstrip(b"\0") == name)
        aps = next(s for s in ap.sections if s.Name.rstrip(b"\0") == name)
        if ws.get_data() != aps.get_data():
            raise ValueError("wrapper/application section mismatch")
        sections.append({"name": name.decode(), "sha256": sha(aps.get_data()),
                         "size_bytes": len(aps.get_data()), "identical_in_wrapper": True})

    ap.parse_data_directories(directories=[pefile.DIRECTORY_ENTRY["IMAGE_DIRECTORY_ENTRY_IMPORT"]])
    imports = []
    for desc in ap.DIRECTORY_ENTRY_IMPORT:
        for item in desc.imports:
            if item.address not in IMPORTS:
                continue
            name = IMPORTS[item.address]
            if item.name != name.encode("ascii") or desc.dll.lower() != b"qt5core.dll":
                raise ValueError("unexpected imported symbol")
            slot, off = at(ap, ab, item.address, 4)
            name_rva = struct.unpack("<I", slot)[0]
            record, name_off = at(ap, ab, 0x400000 + name_rva, len(name) + 3)
            if record[2:] != name.encode("ascii") + b"\0":
                raise ValueError("IAT does not contain expected hint/name RVA")
            imports.append({"iat_va": hex(item.address), "file_offset": hex(off),
                            "dll": desc.dll.decode(), "mangled_name": name,
                            "unbound_iat_rva": hex(name_rva), "hint_name_file_offset": hex(name_off)})
    if len(imports) != len(IMPORTS):
        raise ValueError("missing required imports")

    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    windows = []
    for label, (start, end) in WINDOWS.items():
        raw, off = at(ap, ab, start, end - start)
        wr, woff = at(wp, wb, start, end - start)
        if raw != wr or off != woff:
            raise ValueError("wrapper/application code mismatch")
        instructions = list(md.disasm(raw, start))
        if sum(i.size for i in instructions) != len(raw):
            raise ValueError("incomplete aligned code window: " + label)
        windows.append({"label": label, "start_va": hex(start), "end_va_exclusive": hex(end),
                        "file_offset": hex(off), "size_bytes": len(raw), "sha256": sha(raw),
                        "bytes_hex": raw.hex(), "identical_in_wrapper": True,
                        "instructions": [{"va": hex(i.address), "bytes_hex": i.bytes.hex(),
                                          "mnemonic": i.mnemonic, "operands": i.op_str} for i in instructions]})

    lo, lo_off = at(ap, ab, 0x5311C0, 256)
    hi, hi_off = at(ap, ab, 0x5310C0, 256)
    ref = []
    for value in range(256):
        crc = value
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
        ref.append(crc)
    if any(lo[i] != ref[i] & 255 or hi[i] != ref[i] >> 8 for i in range(256)):
        raise ValueError("native CRC tables do not match reflected 0xA001")

    def native_crc(data):
        low = high = 255
        for value in data:
            slot = low ^ value
            low, high = high ^ lo[slot], hi[slot]
        return high << 8 | low

    vectors = []
    for label, data in [("ASCII 123456789", b"123456789")] + [(f"{n} zero bytes", bytes(n)) for n in (234, 235, 240, 241, 200600)]:
        crc = native_crc(data)
        stream_size = len(data) + 6
        vectors.append({"input": label, "input_size": len(data), "input_sha256": sha(data),
                        "crc16_hex": f"{crc:04x}",
                        "footer_hex": (len(data).to_bytes(4, "big") + crc.to_bytes(2, "big")).hex(),
                        "upload_stream_size": stream_size, "block_count": (stream_size + 239) // 240,
                        "last_block_data_size": stream_size % 240 or 240})
    if vectors[0]["crc16_hex"] != "4b37":
        raise ValueError("CRC check value mismatch")

    table, table_off = at(ap, ab, 0x530E68, 62 * 4)
    targets = struct.unpack("<62I", table)
    if targets[0x16] != 0x49AAC0 or targets[0x18] != 0x49AA90:
        raise ValueError("firmware response dispatch targets changed")
    rows = {r["address"]: r for r in index["functions"]}
    exports = []
    for address, role in FUNCTIONS.items():
        row = rows[address]
        if row.get("status") != "written":
            raise ValueError("required existing export missing")
        path = (index_path.parent / row["relative_path"]).resolve()
        if not path.is_relative_to(index_path.parent.resolve()):
            raise ValueError("export path leaves root")
        raw = pinned_read(path, row["sha256"], 2 * 1024 * 1024)
        exports.append({"address": address, "role": role, "relative_path": row["relative_path"],
                        "sha256": sha(raw), "size_bytes": len(raw)})
    return {
        "schema_version": 1, "analysis_date": "2026-12-05",
        "method": "read-only PE import resolution, bounded aligned x86 inspection, native CRC table verification and existing export checks",
        "tool_versions": {"pefile": pefile.__version__, "capstone": capstone.__version__},
        "wrapper": {"path": str(wrapper), "sha256": WRAPPER_SHA, "size_bytes": len(wb)},
        "application": {"path": str(application), "sha256": APPLICATION_SHA, "size_bytes": len(ab), "image_base": "0x400000"},
        "extraction": {"path": str(extraction_path), "sha256": EXTRACTION_SHA, "entry": matches[0]},
        "decompilation": {"index_path": str(index_path), "index_sha256": INDEX_SHA,
                          "analysis_profile_digest": PROFILE_SHA, "verified_exports": exports},
        "identical_sections": sections, "imports": imports, "code_windows": windows,
        "response_dispatch": {"table_va": "0x530e68", "file_offset": hex(table_off), "table_sha256": sha(table),
                              "command_0x16_target": hex(targets[0x16]), "command_0x18_target": hex(targets[0x18])},
        "crc": {"width": 16, "initial": "0xffff", "reflected_polynomial": "0xa001", "xorout": 0,
                "check_123456789": "0x4b37", "all_256_table_entries_match": True,
                "low_table": {"va": "0x5311c0", "file_offset": hex(lo_off), "sha256": sha(lo)},
                "high_table": {"va": "0x5310c0", "file_offset": hex(hi_off), "sha256": sha(hi)}},
        "synthetic_vectors": vectors,
        "static_contract": {
            "erase_size": "original N, before six-byte footer",
            "upload_stream": ["original IMAGE", "N_BE32", "CRC16_MODBUS(IMAGE)_BE16"],
            "stream_size": "N + 6", "chunk_data_limit": 240,
            "erase_response": "CMD0x16 first data byte nonzero -> bool -> +1; zero -> -1; timeout leaves -10",
            "write_response": "CMD0x18 popU8 nonzero -> bool -> +1; zero -> -1; timeout leaves -10",
            "erase_wait_ms": 20000, "block_wait_ms": 2000, "block_attempt_limit": 3,
            "retry_condition": "only -10 timeout; exhausted timeout -> -20; false ACK exits without retry",
            "consumption_order": "remove local chunk and increment consumed bytes before comparing result to +1",
            "progress": "consumed upload bytes / original N; final notification explicitly 1.0"},
        "limitations": [
            "No serial/BLE/CAN transport, bootloader, firmware flash or target execution was used.",
            "This proves the Windows V1.7 client byte construction and control flow, not bootloader acceptance or physical compatibility.",
            "Qt append semantics are inferred from the imported API contract; packaged Qt DLL code was not executed.",
            "Authentication code/key material and image-container compatibility are outside this bounded investigation.",
            "The two callback entry points are code windows referenced by callers; the existing main-image index does not enumerate them as separate functions.",
            "Missing ACK/data, duplicate blocks and transport races require runtime evidence; CMD16 reads a first byte without a local length guard in the inspected branch.",
            "No Android result is used as evidence for this Windows proof.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wrapper", type=Path, required=True)
    parser.add_argument("--application", type=Path, required=True)
    parser.add_argument("--index", type=Path, required=True)
    parser.add_argument("--extraction-manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        result = analyze(args.wrapper, args.application, args.index, args.extraction_manifest)
        result["script_sha256"] = sha(Path(__file__).read_bytes())
        output = json.dumps(result, indent=2, sort_keys=True) + "\n"
        if args.output:
            with args.output.open("x", encoding="utf-8") as out:
                out.write(output)
        else:
            print(output, end="")
    except (OSError, ValueError, KeyError, StopIteration, pefile.PEFormatError) as exc:
        parser.exit(2, "Windows V1.7 firmware proof failed: " + str(exc) + "\n")


if __name__ == "__main__":
    main()
