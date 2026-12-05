"""Reproduce V1.7 CAN-prefix import recovery from exact preserved PE artifacts.

Static reads only. Requires pefile and capstone on the analysis host; no sample
is loaded/executed and no REA/Ghidra session is changed. Inputs are hash-pinned.
The recorded code windows start on independently inspected instruction boundaries.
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
EMBEDDED_SHA = "e0cb1d84b8e2ee836c0a52270e07ee8c6038f4710a5b950b6dfea1bb2394911c"
EXTRACTION_SHA = "74b030e5fa9e8505269912a58f8bc428bb5ef56cbf0fb089798201018a2a5b3a"
INDEX_SHA = "e4edc32a7ff267f91f774ed52a9f70431506d941ab6c867c1ff3c8c836c4b723"
PROFILE_SHA = "b1b804f5100fed6b9b0f45e1166d71dc86deef3a141f64eea214faa2de0197f2"
IMPORTS = {
    0xF591AC: "_ZN10QByteArray6appendEc",
    0xF591C0: "_ZN10QByteArray7prependEc",
    0xF591F0: "_ZN11QMetaObject8activateEP7QObjectPKS_iPPv",
}
WINDOWS = {
    "diagnostic_prepend_pair": (0x49596E, "0fbe43108b4d088b35c091f500890424ffd683ec048b4d08c7042410000000ffd683ec04"),
    "ordinary_prepend_pair": (0x495EA0, "0fbe43108b4d088b35c091f500890424ffd6508b4d08c7042410000000ffd652e96cfaffff"),
    "send_signal": (0x4BBC20, "83ec2c8b442430c744241800000000c744240800000000c744240448f25100890c248944241c8d4424188944240cff15f091f50083c42cc20400"),
    "response_dispatch": (0x499A80, "80fb3d0f87e7010000ff24b5680e5300"),
    "response_default_return": (0x499C70, "8b8510ffffff8b1085d2742483faff740cf08328018b8510ffffff74138d65f45b5e5f5dc20400"),
}
FUNCTIONS = {
    "0x495910": "UartComm common send helper; two prepend branches",
    "0x4bbc20": "UartComm send signal, local signal index zero",
    "0x4972f0": "TopFlow setup-read command 0x3B",
    "0x49ce30": "QByteArray append-char thunk used by command construction",
    "0x4819c0": "FtescLowLevelFace send-to-frame wrapper",
    "0x49c5c0": "AA/BB outer frame builder",
    "0x481930": "FtescLowLevelFace INFO receive forwarding slot",
    "0x4997a0": "UartComm response dispatcher",
    "0x49c830": "AA/BB candidate parser preserving the full INFO bytes",
    "0x49ca30": "Incremental parser emitting collected INFO payloads",
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def pinned_read(path, expected, limit=64 * 1024 * 1024):
    if path.stat().st_size > limit:
        raise ValueError(f"input size exceeds bound: {path.name}")
    raw = path.read_bytes()
    if sha(raw) != expected:
        raise ValueError(f"SHA-256 mismatch: {path.name}")
    return raw


def analyze(wrapper, embedded, index_path, extraction_path):
    wrapper_bytes = pinned_read(wrapper, WRAPPER_SHA)
    app_bytes = pinned_read(embedded, EMBEDDED_SHA)
    index = json.loads(pinned_read(index_path, INDEX_SHA))
    extraction = json.loads(pinned_read(extraction_path, EXTRACTION_SHA))
    if index["target_sha256"] != EMBEDDED_SHA or index["analysis_profile_digest"] != PROFILE_SHA:
        raise ValueError("decompiler target/profile mismatch")
    if extraction["source"]["sha256"] != WRAPPER_SHA:
        raise ValueError("extraction source mismatch")
    matches = [row for row in extraction["extracted"] if row.get("sha256") == EMBEDDED_SHA]
    if len(matches) != 1 or matches[0]["size_bytes"] != len(app_bytes):
        raise ValueError("extracted image provenance mismatch")
    node = next(row for row in extraction["nodes"] if row.get("relative_path") == matches[0]["relative_path"])
    wp = pefile.PE(data=wrapper_bytes, fast_load=True)
    ap = pefile.PE(data=app_bytes, fast_load=True)
    if wp.OPTIONAL_HEADER.ImageBase != 0x400000 or ap.OPTIONAL_HEADER.ImageBase != 0x400000:
        raise ValueError("unexpected preferred image base")
    if wp.FILE_HEADER.Machine != 0x14C or ap.FILE_HEADER.Machine != 0x14C:
        raise ValueError("unexpected machine architecture")

    section_records = []
    for name in (b".text", b".idata"):
        ws = next(s for s in wp.sections if s.Name.rstrip(b"\0") == name)
        aps = next(s for s in ap.sections if s.Name.rstrip(b"\0") == name)
        shape = lambda s: (s.VirtualAddress, s.Misc_VirtualSize, s.PointerToRawData, s.SizeOfRawData)
        if shape(ws) != shape(aps) or ws.get_data() != aps.get_data():
            raise ValueError("wrapper/extracted section mismatch: " + name.decode())
        section_records.append({"name": name.decode(), "rva": hex(aps.VirtualAddress),
                                "virtual_size": aps.Misc_VirtualSize,
                                "file_offset": hex(aps.PointerToRawData), "raw_size": aps.SizeOfRawData,
                                "raw_sha256": sha(aps.get_data()), "byte_identical_in_wrapper": True})

    def rva_bytes(pe, blob, rva, size):
        candidates = []
        for sec in pe.sections:
            delta = rva - sec.VirtualAddress
            extent = min(sec.Misc_VirtualSize or sec.SizeOfRawData, sec.SizeOfRawData)
            if 0 <= delta and delta + size <= extent:
                off = sec.PointerToRawData + delta
                if off + size <= len(blob):
                    candidates.append(off)
        if len(set(candidates)) != 1:
            raise ValueError("unmapped/ambiguous file-backed RVA")
        off = candidates[0]
        return blob[off:off + size], off

    ap.parse_data_directories(directories=[pefile.DIRECTORY_ENTRY["IMAGE_DIRECTORY_ENTRY_IMPORT"]])
    imports = []
    for desc in ap.DIRECTORY_ENTRY_IMPORT:
        for item in desc.imports:
            if item.address not in IMPORTS:
                continue
            expected = IMPORTS[item.address]
            if item.name is None or item.name.decode("ascii") != expected or desc.dll.lower() != b"qt5core.dll":
                raise ValueError("unexpected import binding")
            raw, off = rva_bytes(ap, app_bytes, item.address - 0x400000, 4)
            import_name_rva = struct.unpack("<I", raw)[0]
            name_record, name_off = rva_bytes(ap, app_bytes, import_name_rva, len(expected) + 3)
            if name_record[2:-1].decode("ascii") != expected or name_record[-1:] != b"\0":
                raise ValueError("IAT does not point to expected hint/name RVA")
            wraw, woff = rva_bytes(wp, wrapper_bytes, item.address - 0x400000, 4)
            if raw != wraw or off != woff:
                raise ValueError("IAT changed between wrapper and extracted image")
            imports.append({"iat_va": hex(item.address), "iat_file_offset": hex(off),
                            "dll": desc.dll.decode("ascii"), "mangled_name": expected,
                            "unbound_iat_u32_is_rva": hex(import_name_rva),
                            "hint_name_va": hex(0x400000 + import_name_rva),
                            "hint_name_file_offset": hex(name_off),
                            "iat_bytes_hex": raw.hex(), "byte_identical_in_wrapper": True})
    if len(imports) != len(IMPORTS):
        raise ValueError("required imports missing")

    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    code = []
    for label, (va, expected_hex) in WINDOWS.items():
        expected = bytes.fromhex(expected_hex)
        raw, off = rva_bytes(ap, app_bytes, va - 0x400000, len(expected))
        wr, wo = rva_bytes(wp, wrapper_bytes, va - 0x400000, len(expected))
        if raw != expected or raw != wr or off != wo:
            raise ValueError("code window mismatch: " + label)
        instructions = list(md.disasm(raw, va))
        if sum(ins.size for ins in instructions) != len(raw):
            raise ValueError("disassembler did not consume complete aligned code window")
        code.append({"label": label, "start_va": hex(va), "file_offset": hex(off),
                     "size_bytes": len(raw), "bytes_hex": raw.hex(), "sha256": sha(raw),
                     "byte_identical_in_wrapper": True,
                     "instructions": [{"va": hex(i.address), "bytes_hex": i.bytes.hex(),
                                       "mnemonic": i.mnemonic, "operands": i.op_str} for i in instructions]})

    table, table_off = rva_bytes(ap, app_bytes, 0x530E68 - 0x400000, 62 * 4)
    wrapper_table, _ = rva_bytes(wp, wrapper_bytes, 0x530E68 - 0x400000, len(table))
    if table != wrapper_table:
        raise ValueError("response jump table differs from wrapper")
    targets = struct.unpack("<62I", table)
    if targets[0x10] != 0x499C70:
        raise ValueError("unexpected CMD10 dispatch target")

    rows = {row["address"]: row for row in index["functions"]}
    bodies = []
    for address, role in FUNCTIONS.items():
        row = rows[address]
        if row.get("status") != "written":
            raise ValueError("required pseudocode export unavailable")
        path = (index_path.parent / row["relative_path"]).resolve()
        if not path.is_relative_to(index_path.parent.resolve()):
            raise ValueError("pseudocode path leaves export")
        raw = pinned_read(path, row["sha256"], 2 * 1024 * 1024)
        bodies.append({"address": address, "role": role, "relative_path": row["relative_path"],
                       "sha256": sha(raw), "size_bytes": len(raw), "hash_matches_index": True})
    return {
        "schema_version": 1,
        "analysis_date": "2026-12-05",
        "method": "hash-pinned file comparison, original PE import parsing, bounded aligned x86 disassembly and export-file verification",
        "tool_versions": {"pefile": pefile.__version__, "capstone": capstone.__version__},
        "wrapper": {"path": str(wrapper), "sha256": WRAPPER_SHA, "size_bytes": len(wrapper_bytes),
                    "image_base": "0x400000", "import_directory_rva": hex(wp.OPTIONAL_HEADER.DATA_DIRECTORY[1].VirtualAddress)},
        "embedded_application": {"path": str(embedded), "sha256": EMBEDDED_SHA, "size_bytes": len(app_bytes),
                                 "image_base": "0x400000", "import_directory_rva": hex(ap.OPTIONAL_HEADER.DATA_DIRECTORY[1].VirtualAddress)},
        "extraction": {"manifest_path": str(extraction_path), "manifest_sha256": EXTRACTION_SHA,
                       "entry": matches[0], "stored_file_offset": node["offset"], "stored_size": node["stored_size"]},
        "decompilation": {"index_path": str(index_path), "index_sha256": INDEX_SHA,
                          "provider": index["provider"], "analysis_profile_digest": PROFILE_SHA,
                          "verified_selected_exports": bodies},
        "identical_sections": section_records,
        "imports": imports,
        "code_windows": code,
        "response_dispatch_table": {"va": "0x530e68", "file_offset": hex(table_off), "entries": 62,
                                    "sha256": sha(table), "byte_identical_in_wrapper": True,
                                    "command_0x10_target": hex(targets[0x10]), "default_target": "0x499c70",
                                    "targets_by_command": [hex(x) for x in targets]},
        "static_contract": {"condition": "UartComm byte at this+0x0C is nonzero",
                            "target_byte": "low byte of UartComm integer at this+0x10",
                            "operations": ["QByteArray::prepend(canId)", "QByteArray::prepend(0x10)"],
                            "resulting_info_order": ["0x10", "canId_u8", "original_INFO"],
                            "next": "FUN_004bbc20 -> QMetaObject::activate(UartComm, signal 0, QByteArray argument)"},
        "limitations": [
            "The two former protected-helper addresses were unbound import-name RVAs, not recovered runtime function addresses.",
            "Imported QByteArray prepend semantics follow the published Qt API; no packaged DLL function or sample was executed.",
            "Equal application sections and import bytes support this exact wrapper/extracted pair, not other versions.",
            "The dispatcher sends command 0x10 to cleanup/default; this bounded receive path does not prove gateway firmware routing, slave identity correlation or retries.",
            "No serial/CAN/BLE capture or hardware validation is claimed.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wrapper", type=Path, required=True)
    parser.add_argument("--embedded", type=Path, required=True)
    parser.add_argument("--index", type=Path, required=True)
    parser.add_argument("--extraction-manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        result = analyze(args.wrapper, args.embedded, args.index, args.extraction_manifest)
        result["script_sha256"] = sha(Path(__file__).read_bytes())
        text = json.dumps(result, indent=2, sort_keys=True) + "\n"
        if args.output:
            with args.output.open("x", encoding="utf-8") as out:
                out.write(text)
        else:
            print(text, end="")
    except (OSError, ValueError, KeyError, StopIteration, pefile.PEFormatError) as exc:
        parser.exit(2, "V1.7 CAN import proof failed: " + str(exc) + "\n")


if __name__ == "__main__":
    main()
