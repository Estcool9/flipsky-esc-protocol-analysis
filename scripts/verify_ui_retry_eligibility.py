#!/usr/bin/env python3
"""Reverify published GUI retry-entry evidence using static files only.

Run as rea on the analysis host with pefile and Capstone available. Inputs are
the two minimal JSON evidence files. No target execution or native provider.
"""

import argparse
import hashlib
import json
from pathlib import Path
import struct

from capstone import Cs, CS_ARCH_X86, CS_MODE_32, CS_MODE_64
import pefile


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def check(condition, message):
    if not condition:
        raise ValueError(message)


def checked_file(path, expected):
    raw = Path(path).read_bytes()
    check(sha(raw) == expected, "File hash mismatch: " + str(path))
    return raw


def instructions(window, reader, mode):
    decoder = Cs(CS_ARCH_X86, mode)
    for row in window:
        va = int(row.get("va", row.get("address")), 16)
        expected = bytes.fromhex(row["bytes"])
        native = reader(va, len(expected))
        check(native == expected, "Instruction byte mismatch")
        decoded = list(decoder.disasm(native, va))
        check(len(decoded) == 1 and decoded[0].size == len(native), "Instruction boundary mismatch")
        check((decoded[0].mnemonic, decoded[0].op_str) == (row["mnemonic"], row["operands"]), "Disassembly mismatch")
    return len(window)


def verify_windows(row):
    raw = checked_file(row["target_path"], row["target_sha256"])
    pe = pefile.PE(data=raw)
    base = pe.OPTIONAL_HEADER.ImageBase
    check(base == 0x400000 and pe.FILE_HEADER.Machine == 0x14C, "Expected x86 PE")
    check(pe.FILE_HEADER.NumberOfSymbols == row["coff_symbol_count"] == 0, "COFF symbol evidence changed")
    reader = lambda address, size: pe.get_data(address - base, size)
    entry = int(row["entry_va"], 16)
    text = next(s for s in pe.sections if s.Name.rstrip(b"\0") == b".text")
    check(base + text.VirtualAddress <= entry < base + text.VirtualAddress + text.Misc_VirtualSize, "Entry outside text")
    check(text.Characteristics & 0x20000000, "Text section is not executable")
    index_path = Path(row["index_path"])
    index = json.loads(checked_file(index_path, row["index_sha256"]))
    check(index["target_sha256"] == row["target_sha256"], "Index target mismatch")
    exports = {x["address"]: x for x in index["functions"]}
    count = instructions(row["entry_instructions"], reader, CS_MODE_32)
    for site in row["call_sites"]:
        va = int(site["va"], 16)
        code = reader(va, 5)
        check(code[0] == 0xE8 and va + 5 + struct.unpack("<i", code[1:])[0] == entry, "Direct call target mismatch")
        check(bool(site["owners"]), "Call has no decoded owner")
        for owner in site["owners"]:
            exported = exports[owner["address"]]
            check(exported["status"] == "written", "Caller has no written export")
            path = (index_path.parent / exported["relative_path"]).resolve()
            check(path.is_relative_to(index_path.parent.resolve()), "Caller export path escapes")
            check(exported["sha256"] == owner["export_sha256"], "Caller export identity mismatch")
            checked_file(path, owner["export_sha256"])
            extent = owner["body_range"]
            check(extent in exported["body"]["ranges"], "Caller range changed")
            start, end = int(extent["start"], 16), int(extent["end"], 16)
            decoded = list(Cs(CS_ARCH_X86, CS_MODE_32).disasm(reader(start, end - start + 1), start))
            check(any(x.address == va and bytes(x.bytes) == code for x in decoded), "Call is not a decoded boundary")
            count += instructions(owner["window"], reader, CS_MODE_32)
    actual_imports = {imp.address: (dll.dll.decode(), imp.name.decode() if imp.name else None)
                      for dll in pe.DIRECTORY_ENTRY_IMPORT for imp in dll.imports}
    for slot, imported in row["gui_imports"].items():
        check(actual_imports[int(slot, 16)] == (imported["dll"], imported["name"]), "GUI import mismatch")
    for window in row.get("gui_windows", []):
        count += instructions(window["instructions"], reader, CS_MODE_32)
    count += instructions(row.get("object_name_branch", []), reader, CS_MODE_32)
    literals = row.get("object_name_literals", [row.get("object_name_literal")])
    for literal in literals:
        data = bytes.fromhex(literal["bytes"])
        check(reader(int(literal["va"], 16), len(data)) == data, "GUI literal mismatch")
        check(data.rstrip(b"\0") == b"frameRealtime", "Unexpected object name")
    wrapper = pefile.PE(data=checked_file(row["wrapper_path"], row["wrapper_sha256"]))
    check(wrapper.OPTIONAL_HEADER.ImageBase == base, "Wrapper base differs")
    for declared in row["retained_sections_equal"]:
        name = declared["name"].encode()
        a = next(s for s in pe.sections if s.Name.rstrip(b"\0") == name)
        b = next(s for s in wrapper.sections if s.Name.rstrip(b"\0") == name)
        check(a.VirtualAddress == b.VirtualAddress == int(declared["rva"], 16), "Section moved")
        check(a.get_data() == b.get_data() and sha(a.get_data()) == declared["sha256"], "Retained section changed")
    return {"target_sha256": row["target_sha256"], "entry_va": row["entry_va"],
            "instruction_records_verified": count, "direct_calls_verified": len(row["call_sites"])}


def verify_macos(row):
    raw = checked_file(row["target_path"], row["target_sha256"])
    magic, cpu, _, _, ncmds, cmdbytes, _, _ = struct.unpack_from("<8I", raw)
    check(magic == 0xFEEDFACF and cpu == 0x1000007, "Expected x86-64 Mach-O")
    sections, symtab, starts_data, text_base = [], None, None, None
    at = 32
    for _ in range(ncmds):
        command, size = struct.unpack_from("<II", raw, at)
        if command == 0x19:
            segment = raw[at + 8:at + 24].rstrip(b"\0").decode()
            vm, _, _, _, _, initial, nsects, _ = struct.unpack_from("<4Q4I", raw, at + 24)
            if segment == "__TEXT":
                text_base = vm
            for n in range(nsects):
                off = at + 72 + 80 * n
                name = raw[off:off + 16].rstrip(b"\0").decode()
                seg = raw[off + 16:off + 32].rstrip(b"\0").decode()
                addr, length, fileoff, _, _, _, flags = struct.unpack_from("<QQ5I", raw, off + 32)
                sections.append({"ordinal": len(sections) + 1, "segment": seg, "section": name,
                                 "address": addr, "size": length, "file_offset": fileoff,
                                 "flags": hex(flags), "segment_init_protection": initial})
        elif command == 2:
            symtab = struct.unpack_from("<4I", raw, at + 8)
        elif command == 0x26:
            starts_data = struct.unpack_from("<2I", raw, at + 8)
        at += size
    check(at == 32 + cmdbytes, "Load-command extent mismatch")
    entry = int(row["entry_va"], 16)
    section = next(s for s in sections if s["address"] <= entry < s["address"] + s["size"])
    check(section == row["section"] and section["segment_init_protection"] & 4, "Mach-O text section mismatch")
    symoff, nsyms, stroff, strsize = symtab
    for declared in row["symbols"]:
        offset = declared["nlist_offset"]
        check(symoff <= offset < symoff + nsyms * 16 and (offset - symoff) % 16 == 0, "Invalid nlist offset")
        si, typ, sect, desc, value = struct.unpack_from("<IBBHQ", raw, offset)
        name = raw[stroff + si:raw.index(b"\0", stroff + si, stroff + strsize)].decode()
        check((name, hex(value), hex(typ), sect, desc) == (declared["name"], declared["value"], declared["type"], declared["section_ordinal"], declared["desc"]), "Mach-O symbol changed")
        check(value == entry and sect == section["ordinal"], "Symbol does not name this entry")
    offset, size = starts_data
    check(list(starts_data) == row["LC_FUNCTION_STARTS"]["command"], "Function-start command changed")
    end, current, starts = offset + size, text_base, []
    while offset < end:
        delta, shift = 0, 0
        while True:
            check(offset < end and shift <= 63, "Malformed ULEB128 function start")
            value = raw[offset]
            offset += 1
            delta |= (value & 127) << shift
            shift += 7
            if not value & 128:
                break
        if delta == 0:
            break
        current += delta
        starts.append(current)
    check(entry in starts and len(starts) == row["LC_FUNCTION_STARTS"]["count"], "Declared entry missing")
    check(hex(max(x for x in starts if x < entry)) == row["LC_FUNCTION_STARTS"]["previous"], "Previous start changed")
    check(hex(min(x for x in starts if x > entry)) == row["LC_FUNCTION_STARTS"]["next"], "Next start changed")
    reader = lambda address, size: raw[section["file_offset"] + address - section["address"]:section["file_offset"] + address - section["address"] + size]
    count = instructions(row["instructions"], reader, CS_MODE_64)
    index = json.loads(checked_file(row["index_path"], row["index_sha256"]))
    selected = next(x for x in index["functions"] if x["address"] == row["entry_va"])
    check(all(selected[k] == value for k, value in row["selected_row"].items()), "Selected failure row changed")
    return {"target_sha256": row["target_sha256"], "entry_va": row["entry_va"],
            "instruction_records_verified": count, "symbol_and_function_start_verified": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mac-proof", type=Path, required=True)
    parser.add_argument("--windows-proof", type=Path, required=True)
    args = parser.parse_args()
    mac_raw, win_raw = args.mac_proof.read_bytes(), args.windows_proof.read_bytes()
    result = {"target_execution": False, "provider_invocations": 0,
              "script_sha256": sha(Path(__file__).read_bytes()),
              "mac_proof_sha256": sha(mac_raw), "windows_proof_sha256": sha(win_raw),
              "macos": verify_macos(json.loads(mac_raw)),
              "windows": [verify_windows(row) for row in json.loads(win_raw)["targets"]]}
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
