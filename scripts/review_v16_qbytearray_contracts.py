#!/usr/bin/env python3
"""Independent, read-only review of the V1.6 QByteArray proof from raw PE files.

This reviewer deliberately does not import the collector or pefile. It parses
the required PE32 headers, section maps and import tables with struct, then
independently disassembles each recorded instruction with Capstone. Run as rea.
It prints bounded review metadata, not complete pseudocode or payloads.
"""

import hashlib
import json
import struct
from pathlib import Path

from capstone import Cs, CS_ARCH_X86, CS_MODE_32


def sha(data):
    return hashlib.sha256(data).hexdigest()


class Image:
    def __init__(self, path, parse_imports=True):
        self.raw = Path(path).read_bytes()
        pe = struct.unpack_from("<I", self.raw, 0x3C)[0]
        assert self.raw[:2] == b"MZ" and self.raw[pe:pe + 4] == b"PE\0\0"
        machine, count = struct.unpack_from("<HH", self.raw, pe + 4)
        optsize = struct.unpack_from("<H", self.raw, pe + 20)[0]
        opt = pe + 24
        assert machine == 0x14C and struct.unpack_from("<H", self.raw, opt)[0] == 0x10B
        self.base = struct.unpack_from("<I", self.raw, opt + 28)[0]
        assert self.base == 0x400000
        self.headers = struct.unpack_from("<I", self.raw, opt + 60)[0]
        self.sections = {}
        for n in range(count):
            at = opt + optsize + n * 40
            name = self.raw[at:at + 8].rstrip(b"\0").decode()
            rva, size, offset = struct.unpack_from("<III", self.raw, at + 12)
            self.sections[name] = (rva, size, offset)
        self.imports = {}
        if not parse_imports:
            return
        imp_rva = struct.unpack_from("<I", self.raw, opt + 104)[0]
        for n in range(512):
            fields = struct.unpack("<5I", self.rva(imp_rva + n * 20, 20))
            if not any(fields):
                break
            original, _, _, name, first = fields
            dll = self.cstr(name)
            for i in range(16384):
                value = struct.unpack("<I", self.rva((original or first) + i * 4, 4))[0]
                if value == 0:
                    break
                self.imports[self.base + first + i * 4] = (
                    dll, None if value & 0x80000000 else self.cstr(value + 2), value)

    def rva(self, address, length):
        matches = [(r, size, off) for r, size, off in self.sections.values()
                   if r <= address and address + length <= r + size]
        if address + length <= self.headers:
            return self.raw[address:address + length]
        assert len(matches) == 1, (hex(address), length, matches)
        r, _, off = matches[0]
        result = self.raw[off + address - r:off + address - r + length]
        assert len(result) == length
        return result

    def va(self, address, length):
        return self.rva(address - self.base, length)

    def cstr(self, address):
        out = bytearray()
        for i in range(1024):
            b = self.rva(address + i, 1)
            if b == b"\0":
                return out.decode("ascii")
            out.extend(b)
        raise AssertionError("Unterminated PE import name")


proof_path = Path("/data/analysis/reports/windows-v1_6-qbytearray-contracts-20261205.json")
proof_raw = proof_path.read_bytes()
proof = json.loads(proof_raw)
decoder = Cs(CS_ARCH_X86, CS_MODE_32)
results = []
for build in proof["builds"]:
    original = Image(build["wrapper"]["path"], parse_imports=False)
    image = Image(build["target"]["path"])
    assert sha(original.raw) == build["wrapper"]["sha256"]
    assert sha(image.raw) == build["target"]["sha256"]
    for section in build["retained_sections"]:
        name = section["name"]
        rva, length, _ = original.sections[name]
        assert image.sections[name][:2] == (rva, length)
        assert original.rva(rva, length) == image.rva(rva, length)
        assert sha(image.rva(rva, length)) == section["sha256"]
    index_path = Path(build["index"]["path"])
    index_raw = index_path.read_bytes()
    assert sha(index_raw) == build["index"]["sha256"]
    index = json.loads(index_raw)
    assert index["target_sha256"] == sha(image.raw)
    rows = {r["address"]: r for r in index["functions"]}
    for exported in build["verified_exports"]:
        row = rows[exported["address"]]
        path = (index_path.parent / row["relative_path"]).resolve()
        assert path == Path(exported["path"]).resolve()
        assert path.is_relative_to(index_path.parent.resolve())
        assert row["status"] == "written"
        assert sha(path.read_bytes()) == row["sha256"] == exported["sha256"]
    insns = {}
    for window in build["code_windows"]:
        for recorded in window["instructions"]:
            address = int(recorded["va"], 16)
            raw = bytes.fromhex(recorded["bytes"])
            assert raw == image.va(address, len(raw)) == original.va(address, len(raw))
            decoded = list(decoder.disasm(raw, address))
            assert len(decoded) == 1 and decoded[0].size == len(raw)
            assert (decoded[0].mnemonic, decoded[0].op_str) == (recorded["mnemonic"], recorded["operands"])
            insns[address] = recorded
    for recorded in build["imports"]:
        slot = int(recorded["iat_va"], 16)
        dll, name, _ = image.imports[slot]
        assert (dll, name) == (recorded["dll"], recorded["name"])
    slots = {"20251014": 0xB7C178, "20260806": 0xBD9318, "20260912": 0xC53318}
    replace = slots[build["build"]]
    prepend = replace - 4
    assert image.imports[replace][:2] == ("Qt5Core.dll", "_ZN10QByteArray7replaceEiiRKS_")
    assert image.imports[prepend][:2] == ("Qt5Core.dll", "_ZN10QByteArray7prependEc")
    for slot in (replace, prepend):
        name_rva = struct.unpack("<I", image.va(slot, 4))[0]
        assert name_rva == image.imports[slot][2]
        assert original.cstr(name_rva + 2) == image.imports[slot][1]
    call_addresses = [a for a, i in insns.items() if bytes.fromhex(i["bytes"]) == b"\xff\x15" + struct.pack("<I", replace)]
    assert list(map(hex, sorted(call_addresses))) == build["raw_replace_call_patterns_in_text"]
    route = build["cmd21_dispatch"]
    branch = struct.unpack("<I", image.va(int(route["table_va"], 16) + 0x21 * 4, 4))[0]
    assert hex(branch) == route["target_va"] and branch == call_addresses[1] - 0x2F
    send = next(w for w in build["code_windows"] if w["role"] == "send_common")
    load = [i for i in send["instructions"] if i["mnemonic"] == "mov" and i["operands"].endswith("dword ptr [" + hex(prepend) + "]")]
    assert len(load) == 1
    register = load[0]["operands"].split(",")[0]
    indirect = [i for i in send["instructions"] if i["mnemonic"] == "call" and i["operands"] == register]
    assert len(indirect) == 2
    results.append({
        "build": build["build"], "derivation": build["derivation"],
        "verified_image_hashes": 2, "verified_sections": 3,
        "verified_index_hashes": 1, "verified_exports": len(build["verified_exports"]),
        "verified_instruction_windows": len(build["code_windows"]),
        "verified_instructions": len(insns),
        "replace_slot_va": hex(replace), "prepend_slot_va": hex(prepend),
        "prepend_name": image.imports[prepend][1], "prepend_load": load[0],
        "prepend_calls": indirect, "cmd21_branch_va": hex(branch),
        "replace_call_vas": list(map(hex, sorted(call_addresses))),
    })
print(json.dumps({"proof_sha256": sha(proof_raw), "review_method": "manual PE32 mapping/import parser + independent Capstone verification; no collector import or binary execution", "builds": results}, indent=2))
