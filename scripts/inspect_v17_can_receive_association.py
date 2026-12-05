#!/usr/bin/env python3
"""Read-only, bounded proof of V1.7 setup response association and Qt wiring.

Requires pefile and capstone. No target execution, provider session, or device I/O.
Outputs metadata, byte windows and conclusions; it does not export source bodies.
"""
import argparse
import hashlib
import json
import pathlib
import struct
from datetime import datetime, timezone

import capstone
import pefile

EXPECTED_IMAGE = "e0cb1d84b8e2ee836c0a52270e07ee8c6038f4710a5b950b6dfea1bb2394911c"
EXPECTED_INDEX = "e4edc32a7ff267f91f774ed52a9f70431506d941ab6c867c1ff3c8c836c4b723"
FUNCTIONS = [
    "0x480c80", "0x481930", "0x482550", "0x483910", "0x48ce90",
    "0x4934b0", "0x493b80", "0x4954d0", "0x495510", "0x495520",
    "0x496bf0", "0x4997a0", "0x4a10c0", "0x4bbe60", "0x4bbeb0",
]
WINDOWS = [
    ("receive_slot_passes_to_shared_uartcomm", 0x481930, 0x48195b),
    ("dispatch_entry_reads_first_info_byte", 0x4997a0, 0x4997d4),
    ("bounded_dispatch", 0x499a80, 0x499a90),
    ("default_cleanup", 0x499c70, 0x499c97),
    ("motor_setup_clears_counter_then_checks_marker", 0x49ab84, 0x49abf2),
    ("topflow_setup_clears_counter_then_checks_marker", 0x499e83, 0x499ed0),
    ("motor_request_pending_guard", 0x496bf0, 0x496c06),
    ("motor_request_sets_counter_and_command", 0x496ce0, 0x496cfd),
    ("selected_target_setter", 0x4954d0, 0x495501),
    ("motor_ack_signal_7", 0x4bbe60, 0x4bbeaa),
    ("topflow_ack_signal_9", 0x4bbeb0, 0x4bbefa),
    ("motor_write_ack_uses_same_signal_7", 0x49b280, 0x49b2bd),
    ("wait_timer_construct_and_unmodified_duration", 0x4934b0, 0x4934f5),
    ("wait_requested_signal_directly_to_quit", 0x493556, 0x493587),
    ("wait_timer_to_quit_and_exec", 0x4935b0, 0x4935e7),
    ("selection_read_and_200ms_wait", 0x48d4e9, 0x48d54d),
    ("connect_import_load_and_save", 0x483b96, 0x483bdf),
    ("connect_import_restore_to_edi", 0x483c08, 0x483c1a),
    ("six_primary_receive_and_send_connections", 0x483cad, 0x483deb),
]
IMPORTS = {
    0xf591d0: "_ZN10QEventLoop4execE6QFlagsINS_17ProcessEventsFlagEE",
    0xf591d8: "_ZN10QEventLoopC1EP7QObject",
    0xf591f0: "_ZN11QMetaObject8activateEP7QObjectPKS_iPPv",
    0xf592e0: "_ZN6QTimer5startEi",
    0xf592ec: "_ZN6QTimerC1EP7QObject",
    0xf59304: "_ZN7QObject10disconnectERKN11QMetaObject10ConnectionE",
    0xf5933c: "_ZN7QObject7connectEPKS_PKcS1_S3_N2Qt14ConnectionTypeE",
}
STRINGS = {
    0x52dd7c: "1uartPackDataFromESC(QByteArray&)",
    0x52dda0: "2uartPackDataFromESC(QByteArray&)",
    0x52ddc4: "1uartCommSendToFtesc(QByteArray&)",
    0x52dd5e: "2sendDataToESC(QByteArray&)",
    0x52dde8: "1firmwareVerRec(FTESC_FIRMWARE_NUMBER)",
    0x52de10: "2ftescFirmwareVerRec(FTESC_FIRMWARE_NUMBER)",
    0x52de3c: "1ftescMotorSignalSetupReceviedSlot(QString,bool)",
    0x52de70: "2ftescMotorSignalReadAck(QString,bool)",
    0x52de98: "2ftescTopFlowSetupReadAck(QString,bool)",
    0x52dec0: "1ValueSecretKeyCheckedSlot(int)",
    0x52dee0: "2ftescMotorSignalSecretKeyCheckAck(int)",
    0x52f84c: "2ftescMotorSignalReadAck(QString,bool)",
    0x5305ff: "1quit()",
    0x530607: "2timeout()",
    0x530690: "2ValueReceivedFromESC()",
}
TYPE_NAMES = {1: "bool", 2: "int", 10: "QString", 12: "QByteArray", 43: "void"}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", required=True, type=pathlib.Path)
    parser.add_argument("--index", required=True, type=pathlib.Path)
    args = parser.parse_args()
    binary = args.binary.read_bytes()
    require(sha(binary) == EXPECTED_IMAGE, "Unexpected original application hash")
    index_bytes = args.index.read_bytes()
    require(sha(index_bytes) == EXPECTED_INDEX, "Unexpected frozen decompile index hash")
    index = json.loads(index_bytes)
    require(index["target_sha256"] == EXPECTED_IMAGE, "Index target mismatch")
    pe = pefile.PE(data=binary)
    base = pe.OPTIONAL_HEADER.ImageBase
    require(base == 0x400000 and pe.FILE_HEADER.Machine == 0x14c, "Unexpected PE coordinates")
    cs = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)

    def read(va, size):
        data = pe.get_data(va - base, size)
        require(len(data) == size, f"Unmapped range at {va:#x}")
        return data

    def cstring(va):
        data = read(va, 256).split(b"\0", 1)[0]
        return data.decode("ascii")

    source_files = []
    by_address = {row["address"]: row for row in index["functions"]}
    for address in FUNCTIONS:
        row = by_address[address]
        require(row["status"] == "written", f"No written body: {address}")
        path = args.index.parent / row["relative_path"]
        data = path.read_bytes()
        require(sha(data) == row["sha256"], f"Export identity mismatch: {address}")
        source_files.append({
            "address": address, "relative_path": row["relative_path"], "bytes": len(data),
            "sha256": sha(data), "provider_name": row["name"], "body": row["body"],
        })

    windows = []
    for label, start, end in WINDOWS:
        data = read(start, end - start)
        insns = list(cs.disasm(data, start))
        require(sum(i.size for i in insns) == len(data), f"Partial/invalid window: {label}")
        windows.append({
            "label": label, "start": hex(start), "end_exclusive": hex(end),
            "file_offset": hex(pe.get_offset_from_rva(start - base)),
            "bytes": len(data), "sha256": sha(data),
            "instructions": [{
                "address": hex(i.address), "bytes": i.bytes.hex(),
                "mnemonic": i.mnemonic, "operands": i.op_str,
            } for i in insns],
        })

    # Exact caller/callee duration transfer: third argument 200 is loaded,
    # copied unchanged to the QTimer::start(int) argument, and called via IAT.
    duration_bytes = {
        0x48d532: "c7442408c8000000",
        0x48d541: "e86a5f0000",
        0x4934e0: "8b4510",
        0x4934e3: "83ec04",
        0x4934e6: "804de401",
        0x4934ea: "89f9",
        0x4934ec: "890424",
        0x4934ef: "ff15e092f500",
    }
    for va, expected_hex in duration_bytes.items():
        expected = bytes.fromhex(expected_hex)
        require(read(va, len(expected)) == expected, f"Unexpected duration transfer at {va:#x}")

    imports = []
    imported = {item.address: (entry.dll.decode(), item.name.decode() if item.name else None)
                for entry in pe.DIRECTORY_ENTRY_IMPORT for item in entry.imports}
    for slot, expected in IMPORTS.items():
        dll, name = imported[slot]
        require(name == expected and dll.lower() == "qt5core.dll", f"Unexpected import at {slot:#x}")
        imports.append({"iat_va": hex(slot), "dll": dll, "symbol": name})

    strings = []
    for va, expected in STRINGS.items():
        actual = cstring(va)
        require(actual == expected, f"Unexpected string at {va:#x}")
        strings.append({"va": hex(va), "value": actual})

    def meta(class_name, data_va, strings_va, selected):
        header = struct.unpack("<14I", read(data_va, 56))
        require(header[0] == 8, "Unexpected Qt metadata revision")

        def string(number):
            entry = strings_va + number * 16
            size = struct.unpack("<I", read(entry + 4, 4))[0]
            offset = struct.unpack("<i", read(entry + 12, 4))[0]
            return read(entry + offset, size).decode()

        require(string(header[1]) == class_name, "Unexpected Qt class string")
        methods = []
        for number in selected:
            record_va = data_va + (header[5] + number * 5) * 4
            record = struct.unpack("<5I", read(record_va, 20))
            parameter_words = struct.unpack("<" + str(1 + 2 * record[1]) + "I",
                                           read(data_va + record[2] * 4, 4 * (1 + 2 * record[1])))
            types = []
            for value in parameter_words[1:1 + record[1]]:
                types.append(string(value & 0x7fffffff) if value & 0x80000000
                             else TYPE_NAMES.get(value, f"Qt_metatype_{value}"))
            methods.append({
                "local_index": number, "name": string(record[0]), "argc": record[1],
                "record_va": hex(record_va), "record_words": list(record),
                "flags": hex(record[4]), "parameter_words": list(parameter_words),
                "argument_types_qt5_interpretation": types,
                "argument_names": [string(i) for i in parameter_words[1 + record[1]:]],
            })
        return {"class": class_name, "metadata_va": hex(data_va), "strings_va": hex(strings_va),
                "header_words": list(header), "selected_methods": methods}

    metadata = [
        meta("UartComm", 0xf22b40, 0xf232a0, [0, 7, 8, 9, 10, 13, 19, 21]),
        meta("FtescLowLevelFace", 0xf20d60, 0xf215c0, [16, 17, 18, 21, 22]),
        meta("uartPackData", 0xf23fc0, 0xf24080, [0, 1, 2, 3]),
    ]
    uart_methods = {m["local_index"]: m for m in metadata[0]["selected_methods"]}
    for number, name in [(7, "ftescMotorSignalReadAck"), (9, "ftescTopFlowSetupReadAck")]:
        method = uart_methods[number]
        require(method["name"] == name and method["argc"] == 2, "Unexpected ACK signature")
        require(method["parameter_words"][:3] == [43, 10, 1], "Unexpected ACK argument types")

    table_data = read(0x530e68, 62 * 4)
    table = struct.unpack("<62I", table_data)
    expected_routes = {0x10: 0x499c70, 0x1b: 0x49b280, 0x1c: 0x49ab84,
                       0x3b: 0x499e83, 0x3c: 0x499e83}
    require(all(table[cmd] == target for cmd, target in expected_routes.items()),
            "Unexpected response routes")
    connections = [
        {"call_va": "0x483cd6", "sender_field": "FtescLowLevelFace+0x1c",
         "signal": STRINGS[0x52dda0], "receiver": "FtescLowLevelFace this",
         "slot": STRINGS[0x52dd7c]},
        {"call_va": "0x483d0b", "sender_field": "FtescLowLevelFace+0x20",
         "signal": STRINGS[0x52dd5e], "receiver": "FtescLowLevelFace this",
         "slot": STRINGS[0x52ddc4]},
        {"call_va": "0x483d40", "sender_field": "FtescLowLevelFace+0x20",
         "signal": STRINGS[0x52de10], "receiver": "FtescLowLevelFace this",
         "slot": STRINGS[0x52dde8]},
        {"call_va": "0x483d75", "sender_field": "FtescLowLevelFace+0x20",
         "signal": STRINGS[0x52de70], "receiver": "FtescLowLevelFace this",
         "slot": STRINGS[0x52de3c]},
        {"call_va": "0x483daa", "sender_field": "FtescLowLevelFace+0x20",
         "signal": STRINGS[0x52de98], "receiver": "FtescLowLevelFace this",
         "slot": STRINGS[0x52de3c]},
        {"call_va": "0x483ddf", "sender_field": "FtescLowLevelFace+0x20",
         "signal": STRINGS[0x52dee0], "receiver": "FtescLowLevelFace this",
         "slot": STRINGS[0x52dec0]},
    ]
    result = {
        "schema_version": 1,
        "analysis": "windows-v1.7-setup-response-association",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "kind": "static-byte-and-metadata-proof",
        "image": {"path": str(args.binary), "sha256": sha(binary), "bytes": len(binary),
                  "image_base": hex(base), "architecture": "x86"},
        "frozen_index": {"path": str(args.index), "sha256": sha(index_bytes),
                         "analysis_profile_digest": index["analysis_profile_digest"]},
        "source_files": source_files,
        "imports": imports,
        "qt_metadata": metadata,
        "literal_strings": strings,
        "dispatch_table": {"va": "0x530e68", "bytes": len(table_data), "sha256": sha(table_data),
                           "entries": [hex(x) for x in table],
                           "selected_routes": {hex(k): hex(v) for k, v in expected_routes.items()}},
        "instruction_windows": windows,
        "timer_duration_transfer": {
            "caller_duration_store_va": "0x48d532",
            "caller_argument_slot": "[esp+8], third explicit argument",
            "caller_duration_value": 200,
            "helper_call_va": "0x48d541",
            "callee_argument_load_va": "0x4934e0",
            "callee_argument_slot": "[ebp+0x10]",
            "value_register": "eax",
            "value_changed_between_load_and_api_store": False,
            "qtimer_this_register": "ecx from edi, constructed at 0x4934da",
            "api_argument_store_va": "0x4934ec",
            "api_argument_slot": "[esp]",
            "api_call_va": "0x4934ef",
            "api_iat_va": "0xf592e0",
            "api": "QTimer::start(int)",
            "duration_unit_basis": "milliseconds in the QTimer::start(int) API interpretation",
            "runtime_timer_duration_measured": False,
            "exact_instruction_bytes_checked": {hex(k): v for k, v in duration_bytes.items()},
        },
        "connection_interpretation": {
            "legacy_prefixes": {"2": "signal", "1": "slot"},
            "x86_stack": {"esp": "hidden Connection return storage", "esp+4": "sender",
                          "esp+8": "signal", "esp+0xc": "receiver",
                          "esp+0x10": "slot", "esp+0x14": "connection type"},
            "calls": connections,
        },
        "bounded_conclusions": [
            "The selected V1.7 primary receive path forwards INFO into one UartComm object.",
            "CMD0x10 reaches cleanup; no forwarded envelope is decoded by this dispatcher case.",
            "CMD0x1C clears UartComm+0x2c before marker validation and uses configuration objects at +0x18/+0x1c.",
            "CMD0x3B/0x3C clears UartComm+0x44 before marker validation and uses configuration object +0x20.",
            "Selected setup ACK signals contain QString and bool, with no explicit CAN target or request token.",
            "The selected helper connects its requested signal directly to event-loop quit, without argument filtering.",
            "The selected CAN UI path selects a target, requests CMD0x1C, then waits on the shared ACK signal with 200 ms timer.",
            "This is evidence of contextual/serialized host association, not proof of response origin.",
        ],
        "not_proven": [
            "No whole-program absence of correlation is claimed.",
            "No gateway firmware source, late-response behavior, queue exclusivity or live CAN source identity is proven.",
            "Telemetry/enumeration have their own identifying fields; conclusions are scoped to setup response paths.",
            "Malformed/late-response misassociation is a risk for future tests, not an observed hardware bug.",
            "No full software semantic completion or readiness score increase follows from this proof.",
        ],
        "verification": {"source_files_hashed": len(source_files), "aligned_windows": len(windows),
                         "instructions": sum(len(w["instructions"]) for w in windows),
                         "sample_executed": False, "hardware_commands_sent": False,
                         "provider_session_changed": False},
    }
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
