"""Reproduce the Windows V1.7 BLE import, write-mode and CCCD evidence.

Read-only analysis of hash-pinned files. Requires pefile and capstone; does not
execute a sample, connect a device or change a native REA session.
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
INDEX_SHA = "e4edc32a7ff267f91f774ed52a9f70431506d941ab6c867c1ff3c8c836c4b723"
EXTRACTION_SHA = "74b030e5fa9e8505269912a58f8bc428bb5ef56cbf0fb089798201018a2a5b3a"
PROFILE_SHA = "b1b804f5100fed6b9b0f45e1166d71dc86deef3a141f64eea214faa2de0197f2"

IMPORTS = {
    0xF590B8: ("Qt5Bluetooth.dll", "_ZN14QBluetoothUuidC1ENS_14DescriptorTypeE"),
    0xF590BC: ("Qt5Bluetooth.dll", "_ZN14QBluetoothUuidC1ERK5QUuid"),
    0xF590D8: ("Qt5Bluetooth.dll", "_ZN17QLowEnergyService15writeDescriptorERK20QLowEnergyDescriptorRK10QByteArray"),
    0xF590E0: ("Qt5Bluetooth.dll", "_ZN17QLowEnergyService19writeCharacteristicERK24QLowEnergyCharacteristicRK10QByteArrayNS_9WriteModeE"),
    0xF59114: ("Qt5Bluetooth.dll", "_ZN20QLowEnergyDescriptoraSERKS_"),
    0xF59138: ("Qt5Bluetooth.dll", "_ZNK17QLowEnergyService14characteristicERK14QBluetoothUuid"),
    0xF59154: ("Qt5Bluetooth.dll", "_ZNK20QLowEnergyDescriptor7isValidEv"),
    0xF5915C: ("Qt5Bluetooth.dll", "_ZNK24QLowEnergyCharacteristic10descriptorERK14QBluetoothUuid"),
    0xF59164: ("Qt5Bluetooth.dll", "_ZNK24QLowEnergyCharacteristic7isValidEv"),
    0xF591BC: ("Qt5Core.dll", "_ZN10QByteArray7fromHexERKS_"),
    0xF591C8: ("Qt5Core.dll", "_ZN10QByteArrayC1EPKci"),
    0xF592BC: ("Qt5Core.dll", "_ZN5QUuidC1ERK7QString"),
    0xF592D4: ("Qt5Core.dll", "_ZN6QTimer14singleShotImplEiN2Qt9TimerTypeEPK7QObjectPN9QtPrivate15QSlotObjectBaseE"),
    0xF5935C: ("Qt5Core.dll", "_ZN7QString15fromUtf8_helperEPKci"),
    0xF5945C: ("Qt5Core.dll", "_ZNK10QByteArray3midEii"),
}

# Each start/end was selected from instruction boundaries decoded from its
# enclosing function. These are bounded observations, not whole-function dumps.
WINDOWS = {
    "cccd_literal_fromhex_write": [
        "0x401d10",
        "8b761089d9c7442404ffffffffc70424e0005200ff15c891f5008d45d483ec08895c2404890424ff15bc91f5008d45d489f1894424048b45a0890424ff15d890f500"
    ],
    "chunk_source_and_initial_offset": [
        "0x4050c9",
        "8b7508894dd48b068b400485c07e7631db8d7de4eb19"
    ],
    "chunk_stride_slice_and_enqueue": [
        "0x4050ee",
        "8b0683c3143b58047d5689f9c744240814000000895c2404893424ff155c94f50083ec0cb93870f500893c24e871830e008b45e483ec048b1085d275b5"
    ],
    "queue_callback_reentry": [
        "0x405180",
        "8b4424048b54240885c0741683f801750f8b4a08e9e7fcffff"
    ],
    "rx_cccd_lookup_and_validity": [
        "0x401c50",
        "c70424022900008d4dd4ff15b890f5008d45d483ec0489d9894424048d45ac890424ff155c91f5008d461483ec08891c248945a089c1ff151491f50083ec0489d9ff151091f5008d55d489d18b55a4ffd28b4da0ff155491f50084c07562"
    ],
    "rx_uuid_member": [
        "0x4052bd",
        "8d45e4c744240824000000c7442404f0065200890424ffd68b43308b55e48945e4895330"
    ],
    "service_rx_tx_characteristics": [
        "0x40193f",
        "8b41108d51308d5dc48b3dbc92f50089142489d98945a4ffd7a1bc90f50083ec048d4dd4891c24894598ffd08d45d483ec048d4dac894424048b45a4890424a13891f50089459cffd0a1c890f5008d4dd483ec088945a4ffd0a16491f5008d4dac8945a0ffd084c00f84a30100008b461089d98945948d462c890424ffd783ec048d4dd48b5598891c24ffd28b45948d7db88d55d483ec048954240489f98904248b459cffd08d4dd48b45a483ec08ffd089f98b45a0ffd084c00f8551020000"
    ],
    "service_uuid_member": [
        "0x40523a",
        "c744240824000000c7442404a00652008904248b355c93f500ffd68b43288b55dc8945dc895328"
    ],
    "tx_characteristic_lookup": [
        "0x404ea5",
        "8b41108d7dc88d75d889cb8945b48d412c89f9890424ff15bc92f50083ec0489f1893c24ff15bc90f5008b45b483ec048d4dbc89742404890424ff153891f500"
    ],
    "tx_uuid_member": [
        "0x405280",
        "8d45e0c744240824000000c7442404c8065200890424ffd68b432c8b55e08945e089532c"
    ],
    "tx_write_and_queue_timer": [
        "0x404fcd",
        "8d45bc83ec048b4b10c6053470f50001c74424080100000089742404890424ff15e090f50083ec0cc704240c000000e84fc90b00c70001000000c74004805140008958088944240c895c2408c744240400000000c7042403000000ff15d492f500"
    ]
}

LITERALS = {
    "notification_hex": (0x5200E0, b"0100\0"),
    "service_uuid": (0x5206A0, b"0000fff0-0000-1000-8000-00805f9b34fb\0"),
    "tx_uuid": (0x5206C8, b"0000fff2-0000-1000-8000-00805f9b34fb\0"),
    "rx_uuid": (0x5206F0, b"0000fff1-0000-1000-8000-00805f9b34fb\0"),
}
FUNCTIONS = {
    "0x4051c0": "BleUart constructor UUID members",
    "0x4050c0": "20-byte application chunking and queue insertion",
    "0x404e80": "Queued characteristic write and timer scheduling",
    "0x401920": "Service-state RX/TX lookup and RX CCCD write",
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read_pinned(path, digest, size_limit=64 * 1024 * 1024):
    if path.stat().st_size > size_limit:
        raise ValueError(f"input exceeds size bound: {path.name}")
    data = path.read_bytes()
    if sha(data) != digest:
        raise ValueError(f"SHA-256 mismatch: {path.name}")
    return data


def file_backed(pe, blob, rva, size):
    offsets = []
    for section in pe.sections:
        delta = rva - section.VirtualAddress
        extent = min(section.Misc_VirtualSize or section.SizeOfRawData, section.SizeOfRawData)
        if 0 <= delta and delta + size <= extent:
            offset = section.PointerToRawData + delta
            if offset + size <= len(blob):
                offsets.append(offset)
    if len(set(offsets)) != 1:
        raise ValueError("unmapped or ambiguous file-backed RVA")
    offset = offsets[0]
    return blob[offset:offset + size], offset


def analyze(wrapper, embedded, index_path, extraction_path):
    wb = read_pinned(wrapper, WRAPPER_SHA)
    ab = read_pinned(embedded, EMBEDDED_SHA)
    index = json.loads(read_pinned(index_path, INDEX_SHA))
    extraction = json.loads(read_pinned(extraction_path, EXTRACTION_SHA))
    if index["target_sha256"] != EMBEDDED_SHA or index["analysis_profile_digest"] != PROFILE_SHA:
        raise ValueError("decompiler target/profile mismatch")
    if extraction["source"]["sha256"] != WRAPPER_SHA:
        raise ValueError("extraction source mismatch")
    matches = [r for r in extraction["extracted"] if r.get("sha256") == EMBEDDED_SHA]
    if len(matches) != 1 or matches[0]["size_bytes"] != len(ab):
        raise ValueError("extracted member provenance mismatch")
    node = next(r for r in extraction["nodes"] if r.get("relative_path") == matches[0]["relative_path"])
    wp = pefile.PE(data=wb, fast_load=True)
    ap = pefile.PE(data=ab, fast_load=True)
    for pe in (wp, ap):
        if pe.OPTIONAL_HEADER.ImageBase != 0x400000 or pe.FILE_HEADER.Machine != 0x14C:
            raise ValueError("unexpected PE image base or architecture")

    sections = []
    for name in (b".text", b".rdata", b".idata"):
        ws = next(s for s in wp.sections if s.Name.rstrip(b"\0") == name)
        aps = next(s for s in ap.sections if s.Name.rstrip(b"\0") == name)
        shape = lambda s: (s.VirtualAddress, s.Misc_VirtualSize, s.PointerToRawData, s.SizeOfRawData)
        if shape(ws) != shape(aps) or ws.get_data() != aps.get_data():
            raise ValueError("wrapper/member section mismatch: " + name.decode())
        sections.append({
            "name": name.decode(), "rva": hex(aps.VirtualAddress),
            "virtual_size": aps.Misc_VirtualSize, "file_offset": hex(aps.PointerToRawData),
            "raw_size": aps.SizeOfRawData, "raw_sha256": sha(aps.get_data()),
            "byte_identical_in_wrapper": True,
        })

    ap.parse_data_directories(directories=[pefile.DIRECTORY_ENTRY["IMAGE_DIRECTORY_ENTRY_IMPORT"]])
    selected_imports = []
    for descriptor in ap.DIRECTORY_ENTRY_IMPORT:
        for item in descriptor.imports:
            if item.address not in IMPORTS:
                continue
            dll, name = IMPORTS[item.address]
            if descriptor.dll.decode("ascii") != dll or item.name is None or item.name.decode("ascii") != name:
                raise ValueError("unexpected import binding")
            raw, offset = file_backed(ap, ab, item.address - 0x400000, 4)
            rva = struct.unpack("<I", raw)[0]
            hint_name, name_offset = file_backed(ap, ab, rva, len(name) + 3)
            if hint_name[2:] != name.encode("ascii") + b"\0":
                raise ValueError("unexpected import-name RVA contents")
            wr, wo = file_backed(wp, wb, item.address - 0x400000, 4)
            if wr != raw or wo != offset:
                raise ValueError("wrapper/member IAT mismatch")
            selected_imports.append({
                "iat_va": hex(item.address), "iat_file_offset": hex(offset),
                "dll": dll, "mangled_name": name,
                "unbound_iat_u32_is_rva": hex(rva), "hint_name_va": hex(0x400000 + rva),
                "hint_name_file_offset": hex(name_offset), "iat_bytes_hex": raw.hex(),
                "byte_identical_in_wrapper": True,
            })
    if len(selected_imports) != len(IMPORTS):
        raise ValueError("required import is missing")

    decoder = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    windows = []
    for label, (start_hex, expected_hex) in WINDOWS.items():
        start = int(start_hex, 16)
        expected = bytes.fromhex(expected_hex)
        raw, offset = file_backed(ap, ab, start - 0x400000, len(expected))
        wr, wo = file_backed(wp, wb, start - 0x400000, len(expected))
        if raw != expected or wr != raw or wo != offset:
            raise ValueError("code window mismatch: " + label)
        instructions = list(decoder.disasm(raw, start))
        if sum(i.size for i in instructions) != len(raw):
            raise ValueError("window is not completely decoded: " + label)
        windows.append({
            "id": label, "start_va": hex(start), "file_offset": hex(offset),
            "size_bytes": len(raw), "bytes_hex": raw.hex(), "sha256": sha(raw),
            "byte_identical_in_wrapper": True,
            "instructions": [
                {"va": hex(i.address), "bytes_hex": i.bytes.hex(),
                 "mnemonic": i.mnemonic, "operands": i.op_str} for i in instructions
            ],
        })

    literals = []
    for label, (va, expected) in LITERALS.items():
        raw, offset = file_backed(ap, ab, va - 0x400000, len(expected))
        wr, wo = file_backed(wp, wb, va - 0x400000, len(expected))
        if raw != expected or wr != raw or wo != offset:
            raise ValueError("literal mismatch: " + label)
        literals.append({
            "id": label, "va": hex(va), "file_offset": hex(offset),
            "ascii_without_nul": raw[:-1].decode("ascii"), "bytes_hex": raw.hex(),
            "sha256": sha(raw), "byte_identical_in_wrapper": True,
        })

    rows = {r["address"]: r for r in index["functions"]}
    functions = []
    for address, role in FUNCTIONS.items():
        row = rows[address]
        if row.get("status") != "written":
            raise ValueError("selected export is unavailable")
        path = (index_path.parent / row["relative_path"]).resolve()
        if not path.is_relative_to(index_path.parent.resolve()):
            raise ValueError("export path leaves its directory")
        body = read_pinned(path, row["sha256"], 2 * 1024 * 1024)
        functions.append({
            "address": address, "role": role, "relative_path": row["relative_path"],
            "sha256": sha(body), "size_bytes": len(body), "hash_matches_index": True,
        })

    return {
        "schema_version": 1, "analysis_date": "2026-12-05",
        "scope": "exact Windows V1.7 wrapper and its VFS-extracted original PE; static client behavior",
        "method": "hash-pinned PE import resolution, full section equality, bounded aligned x86 instruction windows and selected export-file hashes",
        "tool_versions": {"pefile": pefile.__version__, "capstone": capstone.__version__},
        "wrapper": {"path": str(wrapper), "sha256": WRAPPER_SHA, "size_bytes": len(wb),
                    "image_base": "0x400000", "import_directory_rva": hex(wp.OPTIONAL_HEADER.DATA_DIRECTORY[1].VirtualAddress)},
        "embedded_application": {"path": str(embedded), "sha256": EMBEDDED_SHA, "size_bytes": len(ab),
                                 "image_base": "0x400000", "import_directory_rva": hex(ap.OPTIONAL_HEADER.DATA_DIRECTORY[1].VirtualAddress)},
        "extraction": {"manifest_path": str(extraction_path), "manifest_sha256": EXTRACTION_SHA,
                       "entry": matches[0], "stored_file_offset": node["offset"], "stored_size": node["stored_size"]},
        "decompilation": {"index_path": str(index_path), "index_sha256": INDEX_SHA,
                          "provider": index["provider"], "analysis_profile_digest": PROFILE_SHA,
                          "verified_selected_exports": functions},
        "identical_sections": sections, "imports": selected_imports,
        "code_windows": windows, "literals": literals,
        "static_contract": {
            "service_uuid": "0000fff0-0000-1000-8000-00805f9b34fb",
            "application_to_device_uuid": "0000fff2-0000-1000-8000-00805f9b34fb",
            "device_to_application_uuid": "0000fff1-0000-1000-8000-00805f9b34fb",
            "write_call_va": "0x404fec", "write_iat_va": "0xf590e0",
            "write_mode_argument": 1, "qt_api_write_mode": "WriteWithoutResponse",
            "cccd_uuid": "0x2902", "cccd_payload_hex": "0100",
            "cccd_write_call_va": "0x401d4c", "cccd_write_iat_va": "0xf590d8",
            "cccd_descriptor_origin": "RX characteristic from BleUart member +0x30; stored descriptor member +0x14",
            "application_chunk_bytes": 20,
            "queue_timer_call_va": "0x405028", "queue_timer_first_argument": 3,
            "queue_functor_operation_1_target": "0x404e80",
        },
        "api_references": [
            {"repository": "qt/qtconnectivity", "ref": "v5.15.2",
             "path": "src/bluetooth/qlowenergyservice.h", "blob_sha": "a271547195339c2d3c474d749a808faff578cb0a",
             "claim": "WriteWithResponse=0, WriteWithoutResponse=1; this is a public API interpretation, not a packaged DLL build identification."},
            {"repository": "qt/qtconnectivity", "ref": "v5.15.2",
             "path": "src/bluetooth/doc/snippets/doc_src_qtbluetooth.cpp", "blob_sha": "a2c4d8b1d507a50938967ace9118565a20139fba",
             "claim": "The official notification-enable example writes QByteArray::fromHex(0100) to ClientCharacteristicConfiguration."},
        ],
        "limitations": [
            "The former 0xB5A1D0 protected-code target is an unbound import-name RVA; no runtime-loaded function address is observed.",
            "Public Qt API semantics interpret the recovered import and enum; the packaged Qt DLL implementation was not executed or proved identical to a specific upstream build.",
            "The full equal sections justify the exact wrapper/original pair only; other versions are not covered.",
            "20 bytes is the application slice length, not an observed negotiated ATT MTU.",
            "Descriptor writes are requested by the client; notification receipt or write success is not demonstrated.",
            "Queue timer arguments and callback code do not establish effective scheduling latency, reconnect behavior or retry policy.",
            "No Bluetooth operation, firmware transfer, executable execution or hardware validation was performed.",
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
        parser.exit(2, "V1.7 BLE import proof failed: " + str(exc) + "\n")


if __name__ == "__main__":
    main()
