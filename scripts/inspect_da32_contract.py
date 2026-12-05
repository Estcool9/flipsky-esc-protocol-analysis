"""Collect bounded Windows/Android DA32 evidence from existing exact artifacts.

Static file reads only. Requires pefile and capstone. No target execution,
hardware access, Ghidra session or new native autoanalysis is performed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import struct

import capstone
import pefile

PINS = {
    "wrapper": "dba48a24cf8a65c16e752037ffa93407c0ebf9fa39883d03180db35bce557b38",
    "windows_pe": "e0cb1d84b8e2ee836c0a52270e07ee8c6038f4710a5b950b6dfea1bb2394911c",
    "windows_index": "e4edc32a7ff267f91f774ed52a9f70431506d941ab6c867c1ff3c8c836c4b723",
    "android_elf": "7fba6a69f3719b70dfb7eee87c97e41aad2d8f48d1feec7058a0e5975a5ea2fc",
    "android_index": "2f705f4d242115b33f05f351b6972ed7745e0ef489b8624fe6e825219b5497ff",
}
PROFILES = {
    "windows": "b1b804f5100fed6b9b0f45e1166d71dc86deef3a141f64eea214faa2de0197f2",
    "android": "6ad470d97abeee2ee20271a9343b98b6e3f48331a6ea9f26503f91e9fac8fbbf",
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def collect(args):
    blobs = {}
    for key, expected in PINS.items():
        path = getattr(args, key)
        if path.stat().st_size > 64 * 1024 * 1024:
            raise ValueError("input exceeds bounded file size")
        blobs[key] = path.read_bytes()
        if sha(blobs[key]) != expected:
            raise ValueError("input identity mismatch: " + key)
    wp = pefile.PE(data=blobs["wrapper"], fast_load=True)
    pe = pefile.PE(data=blobs["windows_pe"], fast_load=True)
    if pe.OPTIONAL_HEADER.ImageBase != 0x400000 or wp.OPTIONAL_HEADER.ImageBase != 0x400000:
        raise ValueError("unexpected preferred PE base")
    sections = []
    for name in (b".text", b".rdata", b".idata"):
        ws = next(s for s in wp.sections if s.Name.rstrip(b"\0") == name)
        ps = next(s for s in pe.sections if s.Name.rstrip(b"\0") == name)
        if ws.get_data() != ps.get_data() or ws.VirtualAddress != ps.VirtualAddress:
            raise ValueError("wrapper/original section mismatch")
        sections.append({"name": name.decode(), "sha256": sha(ps.get_data()),
                         "size_bytes": len(ps.get_data()), "identical_in_wrapper": True})

    ab = blobs["android_elf"]
    if ab[:6] != b"\x7fELF\x02\x01":
        raise ValueError("expected little-endian ELF64")
    phoff = struct.unpack_from("<Q", ab, 32)[0]
    phsize, phnum = struct.unpack_from("<HH", ab, 54)
    segments = [struct.unpack_from("<IIQQQQQQ", ab, phoff + i * phsize) for i in range(phnum)]
    shoff = struct.unpack_from("<Q", ab, 40)[0]
    shsize, shnum = struct.unpack_from("<HH", ab, 58)
    elf_sections = [struct.unpack_from("<IIQQQQIIQQ", ab, shoff + i * shsize) for i in range(shnum)]
    anchors = []
    wanted = {"valueDecomposeDA32": 0x34DF5C, "valueComposeDA32": 0x34E4E8}
    for section in elf_sections:
        if section[1] != 11:
            continue
        strings = elf_sections[section[6]]
        string_data = ab[strings[4]:strings[4] + strings[5]]
        for offset in range(section[4], section[4] + section[5], section[9]):
            no, _, _, _, value, size = struct.unpack_from("<IBBHQQ", ab, offset)
            name = string_data[no:string_data.index(b"\0", no)].decode("utf-8")
            for token, address in wanted.items():
                if token in name and value:
                    if value + 0x100000 != address:
                        raise ValueError("Android ELF/Ghidra bias mismatch")
                    anchors.append({"symbol": name, "elf_va": hex(value),
                                    "ghidra_va": hex(address), "size_bytes": size})
    if len(anchors) != 2:
        raise ValueError("required ELF anchors missing or duplicated")

    def at(platform, address, length):
        if platform == "windows":
            offset = pe.get_offset_from_rva(address - 0x400000)
            data = blobs["windows_pe"][offset:offset + length]
        else:
            va = address - 0x100000
            offsets = [s[2] + va - s[3] for s in segments
                       if s[0] == 1 and s[3] <= va and va + length <= s[3] + s[5]]
            if len(offsets) != 1:
                raise ValueError("ambiguous ELF window")
            offset = offsets[0]
            data = ab[offset:offset + length]
        if len(data) != length:
            raise ValueError("incomplete window")
        return data, offset

    rows = {}
    exports = []
    addresses = {"windows": [0x49D270, 0x49D570, 0x4A0790, 0x4A0B70, 0x4C1CA0, 0x4C29DC],
                 "android": [0x34DF5C, 0x34E4E8, 0x3519B4, 0x351E70]}
    for platform, selected in addresses.items():
        index_path = getattr(args, platform + "_index")
        index = json.loads(blobs[platform + "_index"])
        if index["analysis_profile_digest"] != PROFILES[platform]:
            raise ValueError("unexpected analysis profile")
        if index["target_sha256"] != PINS["windows_pe" if platform == "windows" else "android_elf"]:
            raise ValueError("index target mismatch")
        rows[platform] = {int(r["address"], 16): r for r in index["functions"] if r["address"].startswith("0x")}
        for address in selected:
            row = rows[platform][address]
            if row["status"] != "written":
                raise ValueError("existing export unavailable")
            path = (index_path.parent / row["relative_path"]).resolve()
            if not path.is_relative_to(index_path.parent.resolve()):
                raise ValueError("export path outside root")
            data = path.read_bytes()
            if sha(data) != row["sha256"]:
                raise ValueError("export digest mismatch")
            exports.append({"platform": platform, "address": hex(address), "name": row["name"],
                            "relative_path": row["relative_path"], "sha256": sha(data), "size_bytes": len(data)})

    decoders = {"windows": capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32),
                "android": capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)}
    windows = []

    def window(platform, label, start, end):
        data, offset = at(platform, start, end - start)
        instructions = list(decoders[platform].disasm(data, start))
        if sum(i.size for i in instructions) != len(data):
            raise ValueError("incomplete aligned instruction window")
        windows.append({"platform": platform, "id": label, "start_va": hex(start),
                        "end_va_exclusive": hex(end), "file_offset": hex(offset),
                        "sha256": sha(data), "bytes_hex": data.hex(),
                        "instructions": [{"va": hex(i.address), "mnemonic": i.mnemonic,
                                          "operands": i.op_str} for i in instructions]})

    for platform, label, start, end in [
        ("windows", "encode_formula", 0x49D278, 0x49D319),
        ("windows", "decode_formula", 0x49D574, 0x49D5D4),
        ("windows", "frexp_import_thunk", 0x4C29DC, 0x4C29E2),
        ("android", "encode_formula", 0x34DF80, 0x34E038),
        ("android", "decode_formula", 0x34E51C, 0x34E5D8),
        ("android", "frexpf_plt", 0x1F3390, 0x1F33A0),
        ("android", "ldexpf_plt", 0x1F6310, 0x1F6320),
    ]:
        window(platform, label, start, end)
    for platform, address, target, label in [
        ("windows", 0x4A0790, 0x49D270, "type9_encoder_binding"),
        ("windows", 0x4A0B70, 0x49D570, "type9_decoder_binding"),
        ("android", 0x3519B4, 0x1EE170, "type9_encoder_binding"),
        ("android", 0x351E70, 0x1F8AD0, "type9_decoder_binding"),
    ]:
        row = rows[platform][address]
        end = int(row["body"]["ranges"][-1]["end"], 16) + 1
        data, _ = at(platform, address, end - address)
        instructions = list(decoders[platform].disasm(data, address))
        hits = [n for n, i in enumerate(instructions)
                if i.mnemonic in ("call", "jmp", "bl", "b") and i.op_str.lstrip("#") == hex(target)]
        if len(hits) != 1:
            raise ValueError("DA32 binding call is missing or ambiguous")
        n = hits[0]
        subset = instructions[max(0, n - 14):n + 4]
        window(platform, label, subset[0].address, subset[-1].address + subset[-1].size)

    row = rows["windows"][0x4C1CA0]
    end = int(row["body"]["ranges"][-1]["end"], 16) + 1
    raw, _ = at("windows", 0x4C1CA0, end - 0x4C1CA0)
    instructions = list(decoders["windows"].disasm(raw, 0x4C1CA0))
    n = next(i for i, ins in enumerate(instructions) if ins.mnemonic == "fscale")
    selected = instructions[max(0, n - 4):n + 4]
    window("windows", "ldexp_fscale_core", selected[0].address, selected[-1].address + selected[-1].size)

    pe.parse_data_directories(directories=[1])
    imports = []
    for descriptor in pe.DIRECTORY_ENTRY_IMPORT:
        for item in descriptor.imports:
            if item.address == 0xF59F88:
                if item.name != b"frexp" or descriptor.dll.lower() != b"msvcrt.dll":
                    raise ValueError("unexpected frexp import")
                imports.append({"platform": "windows", "iat_va": hex(item.address),
                                "dll": descriptor.dll.decode(), "name": item.name.decode()})
    # Resolve the Android math PLT slots using ELF dynamic relocation records.
    relocations = {}
    for section in elf_sections:
        if section[1] != 4:
            continue
        syms = elf_sections[section[6]]
        strings = elf_sections[syms[6]]
        names = ab[strings[4]:strings[4] + strings[5]]
        for off in range(section[4], section[4] + section[5], section[9]):
            target, info, _ = struct.unpack_from("<QQq", ab, off)
            no = struct.unpack_from("<I", ab, syms[4] + (info >> 32) * syms[9])[0]
            relocations[target] = names[no:names.index(b"\0", no)].decode("utf-8")
    for va, expected in ((0x1F3390, "frexpf"), (0x1F6310, "ldexpf")):
        data, _ = at("android", va, 16)
        adrp, ldr, _, _ = struct.unpack("<4I", data)
        imm = ((adrp >> 5) & 0x7FFFF) << 2 | ((adrp >> 29) & 3)
        if imm & (1 << 20):
            imm -= 1 << 21
        got_va = (va & ~0xFFF) + (imm << 12) + (((ldr >> 10) & 0xFFF) * 8)
        if relocations.get(got_va - 0x100000) != expected:
            raise ValueError("Android math PLT relocation mismatch")
        imports.append({"platform": "android", "plt_ghidra_va": hex(va),
                        "got_elf_va": hex(got_va - 0x100000), "symbol": expected})
    constants = []
    for va, expected in ((0x5312C0, 0.5), (0x5312C4, 8388608.0), (0x5312C8, 2.0**-24)):
        data, offset = at("windows", va, 4)
        if struct.unpack("<f", data)[0] != expected:
            raise ValueError("unexpected arithmetic constant")
        constants.append({"va": hex(va), "file_offset": hex(offset), "bytes_hex": data.hex(), "value": expected})
    return {"schema_version": 1, "date": "2026-12-05", "inputs": {
                k: {"path": str(getattr(args, k)), "sha256": v, "size_bytes": len(blobs[k])} for k, v in PINS.items()},
            "analysis_profiles": PROFILES, "android_ghidra_bias": "0x100000", "android_symbols": anchors,
            "identical_windows_sections": sections, "verified_exports": exports,
            "windows": windows, "math_bindings": imports, "constants": constants,
            "observations": {"value_type": 1, "value_tet": 9,
                "encode_sign_condition": "frexp mantissa strictly less than zero",
                "encode_negative_zero": "positive zero",
                "decode_nonzero_formula": "ldexp(sign*(0.5 + fraction/2^24), exponent-126), narrowed to binary32",
                "decode_zero_condition": "exponent==0 and fraction==0; sign applied separately",
                "normal_finite_bits": "same layout as IEEE binary32",
                "special_classes": "not a generic IEEE decoder; strict codec excludes subnormal and exponent-255 words"},
            "limitations": ["No executable, device or native-analysis session was used.",
                "No target-process FPU mode was observed; rounding and underflow predictions are separated into an analysis-only model.",
                "Native NaN/infinity encoding is not established by this proof.",
                "Equal helper formulas do not establish equivalence of complete applications or hardware."]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in PINS:
        parser.add_argument("--" + key.replace("_", "-"), type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = collect(args)
    result["script_sha256"] = sha(Path(__file__).read_bytes())
    with args.output.open("x", encoding="utf-8") as out:
        json.dump(result, out, indent=2, sort_keys=True)
        out.write("\n")


if __name__ == "__main__":
    main()
