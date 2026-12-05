#!/usr/bin/env python3
"""Verify three V1.6 PE import/caller contracts using preserved static bytes.

Run on the REA host with pefile and capstone installed. No binary execution,
device access, decompiler launch or mutation of the input artifacts occurs.
The recorded instruction windows and imports are evidence for manual review;
this collector does not infer a complete program or cryptographic protocol.
"""

import argparse
import hashlib
import json
import re
import struct
from datetime import datetime, timezone
from pathlib import Path

import capstone
import pefile
from capstone import Cs, CS_ARCH_X86, CS_MODE_32


SPECIFICATIONS = [
    {
        "build": "20251014",
        "wrapper": "/data/analysis/pe/v1.6_20251014/Flipsky_ESC_Tool_V1.6_20251014.exe",
        "wrapper_sha256": "1dc93bd84f4dab1a3ee7b3946fa0522c78fc870227523d8d5fe6d6e187ea2b07",
        "target": "/data/analysis/extracted/evb-v1_6_20251014-20261204/restored/Flipsky_ESC_Tool_V1.6_20251014.analysis-restored.exe",
        "target_sha256": "05b95a5b6375b9ab0fb5bbcc7bae2a818ae86bd79850e89dc2a214eaac1143a5",
        "derivation": "metadata-restoration-for-static-analysis",
        "index": "/data/analysis/reports/windows-v1_6-20251014-restored-decompile-20261204/decompile-index.json",
        "slot": 0xB7C178, "write_mcu": 0x4933D0, "write_call": 0x493423,
        "dispatch": 0x4943B0, "uuid_call": 0x494AF4,
        "empty": 0x496330, "copy": 0x496340, "append_byte": 0x496360,
        "pop_byte": 0x4968A0, "uuid_signal": 0x4B51E0, "send_common": 0x492790,
    },
    {
        "build": "20260806",
        "wrapper": "/data/analysis/pe/v1.6_20260806/Flipsky_ESC_Tool_V1.6_20260806.exe",
        "wrapper_sha256": "94cfd851a5ccce38b8c42c9f154128e10fa2906ce9efc9cddfa39c4a00361a03",
        "target": "/data/analysis/extracted/evb-v1_6-20260806-20261204/vfs-main/files/Filpsky_ESC_Tool_V1.6_20260806.exe",
        "target_sha256": "2142b1e55b161e3638513b1ef2a2238c6d53e743bde199687c83afcc25329cef",
        "derivation": "exact-vfs-extraction",
        "index": "/data/analysis/reports/windows-v1_6-20260806-embedded-original-decompile-20261204/decompile-index.json",
        "slot": 0xBD9318, "write_mcu": 0x4938F0, "write_call": 0x493943,
        "dispatch": 0x4948D0, "uuid_call": 0x495014,
        "empty": 0x496850, "copy": 0x496860, "append_byte": 0x496880,
        "pop_byte": 0x496DC0, "uuid_signal": 0x4B5670, "send_common": 0x492AB0,
    },
    {
        "build": "20260912",
        "wrapper": "/data/analysis/pe/v1.6_20260912/Flipsky_ESC_Tool_V1.6_20260912.exe",
        "wrapper_sha256": "051d57a776782ae8daaeaa45179f9b568f7e89b4a78ab8dd8e558ecd3e53b968",
        "target": "/data/analysis/extracted/evb-v1_6-20260912-20261204/vfs-main/files/Flipsky_ESC_Tool_V1.6_20260912.exe",
        "target_sha256": "fa081ee4c8ae07025c27562b41cf66487312dc1cf2dbf2853d43f18d97244b61",
        "derivation": "exact-vfs-extraction",
        "index": "/data/analysis/reports/windows-v1_6-20260912-embedded-original-decompile-20261204/decompile-index.json",
        "slot": 0xC53318, "write_mcu": 0x4938F0, "write_call": 0x493943,
        "dispatch": 0x4948D0, "uuid_call": 0x495014,
        "empty": 0x496850, "copy": 0x496860, "append_byte": 0x496880,
        "pop_byte": 0x496DC0, "uuid_signal": 0x4B5670, "send_common": 0x492AB0,
    },
]


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def va_bytes(pe, address, length):
    require(address >= pe.OPTIONAL_HEADER.ImageBase, "Address below image base")
    value = pe.get_data(address - pe.OPTIONAL_HEADER.ImageBase, length)
    require(len(value) == length, "Truncated VA read")
    return value


def inspect(spec):
    wrapper_raw = Path(spec["wrapper"]).read_bytes()
    target_raw = Path(spec["target"]).read_bytes()
    require(sha256(wrapper_raw) == spec["wrapper_sha256"], "Wrapper identity mismatch")
    require(sha256(target_raw) == spec["target_sha256"], "Target identity mismatch")
    original, pe = pefile.PE(data=wrapper_raw), pefile.PE(data=target_raw)
    require(original.OPTIONAL_HEADER.ImageBase == pe.OPTIONAL_HEADER.ImageBase == 0x400000,
            "Unexpected image base")
    require(pe.FILE_HEADER.Machine == 0x14C, "Expected x86 PE")
    sections = []
    for name in (b".text", b".rdata", b".idata"):
        left = [s for s in original.sections if s.Name.rstrip(b"\0") == name]
        right = [s for s in pe.sections if s.Name.rstrip(b"\0") == name]
        require(len(left) == len(right) == 1, "Missing/ambiguous section")
        a, b = left[0], right[0]
        require(a.VirtualAddress == b.VirtualAddress, "Section RVA moved")
        require(a.get_data() == b.get_data(), "Retained section bytes changed")
        sections.append({"name": name.decode(), "rva": hex(a.VirtualAddress),
                         "bytes": len(a.get_data()), "sha256": sha256(a.get_data()),
                         "wrapper_equals_target": True})

    imports = {}
    for dll in pe.DIRECTORY_ENTRY_IMPORT:
        for imp in dll.imports:
            imports[imp.address] = {"iat_va": hex(imp.address), "dll": dll.dll.decode(),
                                    "name": imp.name.decode() if imp.name else None,
                                    "ordinal": imp.ordinal}
    slot = spec["slot"]
    require(imports[slot]["dll"] == "Qt5Core.dll", "Unexpected import DLL")
    require(imports[slot]["name"] == "_ZN10QByteArray7replaceEiiRKS_", "Wrong replace import")
    stored_rva = struct.unpack("<I", va_bytes(pe, slot, 4))[0]
    symbol = imports[slot]["name"].encode() + b"\0"
    require(pe.get_data(stored_rva + 2, len(symbol)) == symbol, "Hint/name record mismatch")
    require(original.get_data(stored_rva + 2, len(symbol)) == symbol,
            "Original wrapper hint/name differs")
    imports[slot].update(stored_unbound_hint_name_rva=hex(stored_rva),
                         hint_name_va=hex(stored_rva + 0x400000),
                         hint=struct.unpack("<H", pe.get_data(stored_rva, 2))[0])

    index_path = Path(spec["index"])
    index_raw = index_path.read_bytes()
    index = json.loads(index_raw)
    require(index["target_sha256"] == spec["target_sha256"], "Index target mismatch")
    rows = {int(x["address"], 16): x for x in index["functions"] if x["address"].startswith("0x")}
    decoder = Cs(CS_ARCH_X86, CS_MODE_32)
    exports, decoded = [], {}
    roles = ("write_mcu", "dispatch", "empty", "copy", "append_byte", "pop_byte", "uuid_signal", "send_common")
    for role in roles:
        address = spec[role]
        row = rows[address]
        require(row["status"] == "written", "Selected export not written")
        path = (index_path.parent / row["relative_path"]).resolve()
        require(path.is_relative_to(index_path.parent.resolve()), "Export path escape")
        body = path.read_bytes()
        require(sha256(body) == row["sha256"], "Pseudocode digest mismatch")
        exports.append({"role": role, "address": hex(address), "path": str(path),
                        "sha256": sha256(body), "bytes": len(body), "hash_matches_index": True})
        insns = []
        for extent in row["body"]["ranges"]:
            start, end = int(extent["start"], 16), int(extent["end"], 16) + 1
            native = va_bytes(pe, start, end - start)
            found = list(decoder.disasm(native, start))
            require(sum(i.size for i in found) == len(native), "Incomplete selected native range")
            insns.extend(found)
        decoded[role] = sorted(insns, key=lambda x: x.address)

    spans = {
        "write_mcu": [(spec["write_mcu"], spec["write_call"] + 0x26)],
        "dispatch": [(spec["dispatch"], spec["dispatch"] + 0x3F),
                     (spec["uuid_call"] - 0x2F, spec["uuid_call"] + 0x13)],
    }
    windows = []
    referenced_imports = {slot}
    for role in roles:
        groups = spans.get(role, [(spec[role], 0xFFFFFFFF)])
        for lo, hi in groups:
            selected = [x for x in decoded[role] if lo <= x.address < hi]
            require(selected, "Empty instruction window")
            output = []
            for x in selected:
                require(va_bytes(original, x.address, x.size) == bytes(x.bytes),
                        "Original caller bytes differ")
                # Include import pointers first loaded into a register and
                # subsequently called through that register (CAN prepend).
                for absolute in re.findall(r"\[(0x[0-9a-f]+)\]", x.op_str):
                    pointer = int(absolute, 16)
                    if pointer in imports:
                        referenced_imports.add(pointer)
                output.append({"va": hex(x.address), "bytes": bytes(x.bytes).hex(),
                               "mnemonic": x.mnemonic, "operands": x.op_str})
            windows.append({"role": role, "from_va": hex(selected[0].address),
                            "to_va_inclusive": hex(selected[-1].address + selected[-1].size - 1),
                            "instructions": output, "wrapper_bytes_equal": True})
    # Data-import access in the default constructor is a MOV, not a CALL.
    empty_load = decoded["empty"][0]
    require(empty_load.mnemonic == "mov" and len(empty_load.bytes) == 5,
            "Unexpected default-constructor instruction")
    data_slot = struct.unpack("<I", bytes(empty_load.bytes)[1:])[0]
    require(imports[data_slot]["name"] == "_ZN10QArrayData11shared_nullE", "Wrong empty-array data import")
    referenced_imports.add(data_slot)
    require(imports[slot - 4]["name"] == "_ZN10QByteArray7prependEc",
            "Wrong neighboring CAN prepend import")
    require(slot - 4 in referenced_imports, "CAN prepend import not referenced in collected windows")
    for address in (spec["write_call"], spec["uuid_call"]):
        require(va_bytes(pe, address, 6) == b"\xff\x15" + struct.pack("<I", slot),
                "Selected replace call is not the expected IAT call")

    jumps = [x for x in decoded["dispatch"] if x.mnemonic == "jmp" and "eax*4 + " in x.op_str]
    require(len(jumps) == 1, "Ambiguous dispatcher table")
    table_va = int(jumps[0].op_str.split(" + ")[1].rstrip("]"), 16)
    cmd21 = struct.unpack("<I", va_bytes(pe, table_va + 0x21 * 4, 4))[0]
    require(cmd21 == spec["uuid_call"] - 0x2F, "CMD21 branch target mismatch")
    raw_calls = []
    section = next(s for s in pe.sections if s.Name.rstrip(b"\0") == b".text")
    pattern = b"\xff\x15" + struct.pack("<I", slot)
    data, at = section.get_data(), 0
    while True:
        at = data.find(pattern, at)
        if at < 0:
            break
        raw_calls.append(hex(0x400000 + section.VirtualAddress + at))
        at += 1
    require(raw_calls == [hex(spec["write_call"]), hex(spec["uuid_call"])], "Unexpected raw call-pattern set")
    return {
        "build": spec["build"], "derivation": spec["derivation"],
        "wrapper": {"path": spec["wrapper"], "bytes": len(wrapper_raw), "sha256": sha256(wrapper_raw)},
        "target": {"path": spec["target"], "bytes": len(target_raw), "sha256": sha256(target_raw)},
        "index": {"path": str(index_path), "sha256": sha256(index_raw)},
        "retained_sections": sections,
        "imports": [imports[x] for x in sorted(referenced_imports)],
        "verified_exports": exports, "code_windows": windows,
        "cmd21_dispatch": {"jump_va": hex(jumps[0].address), "table_va": hex(table_va), "target_va": hex(cmd21)},
        "raw_replace_call_patterns_in_text": raw_calls,
        "raw_pattern_limit": "Byte-pattern scan; the two matches are decoded separately. Not a complete dynamic call graph.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = {
        "schema_version": 1,
        "observed_at_utc": datetime.now(timezone.utc).isoformat(),
        "collector_sha256": sha256(Path(__file__).read_bytes()),
        "tool_versions": {"pefile": pefile.__version__, "capstone": capstone.__version__},
        "builds": [inspect(s) for s in SPECIFICATIONS],
        "qt_api_reference": {
            "repository": "qt/qtbase", "commit": "40143c189b7c1bf3c2058b77d00ea5c4e3be8b28",
            "source": "src/corelib/text/qbytearray.cpp", "source_git_blob": "9a72df58d36777236f1ce4141235ddf90df83bc5",
            "header": "src/corelib/text/qbytearray.h", "header_git_blob": "f4c335ca93465e2021f8d0f53f29dabb76e0656e",
            "locators": ["QByteArray::replace(int, int, const QByteArray &)", "QByteArray::remove(int, int)",
                         "QByteArray::insert(int, const QByteArray &)", "QByteArray::QByteArray()"],
            "limit": "Official API/source interpretation; packaged Qt DLL identity and runtime dispatch are not verified here.",
        },
        "limitations": [
            "Static PE/import/instruction proof, not sample execution or controller evidence.",
            "The 20251014 derivative has restored metadata; its retained sections are checked byte-identical to the wrapper.",
            "The other two derivatives are exact extracted VFS applications, not metadata-restored images.",
            "Caller contracts do not establish upstream authorization generation, canonical device UUID length, or firmware acceptance.",
        ],
    }
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"output": str(args.output), "sha256": sha256(args.output.read_bytes()),
                      "builds": len(result["builds"]),
                      "verified_exports": sum(len(x["verified_exports"]) for x in result["builds"]),
                      "code_windows": sum(len(x["code_windows"]) for x in result["builds"])}))


if __name__ == "__main__":
    main()
