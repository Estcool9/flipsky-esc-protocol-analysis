#!/usr/bin/env python3
"""Audit two exact VESC source snapshots, offline, without vendoring sources.

This bounded source-text audit checks Git blob identities, simple integer enums,
and selected function bodies. It is not a C/C++ compiler, preprocessor, call-graph
analysis, proof of whole-program equivalence, or a hardware test. Unknown syntax,
ambiguous selectors, missing files and digest mismatches fail explicitly.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re


COMMITS = {
    "vesc_tool": {
        "previous": "04614bf50909b78f23716af694bf19ab9745e7df",
        "current": "0f5324fce4a67e146379db37f7c19729574e8981",
    },
    "bldc": {
        "previous": "6fda11c299a475d5e6a6d1c5f5efd2539643d70b",
        "current": "636576dbf16f93e3a5f6e12f5d2e3cf38dead899",
    },
}

# Expected Git blob SHA-1s returned by the GitHub connector for exact commits.
FILES = {
    "vesc_tool/packet.cpp": ("ce2d626f19367d2132c2beaca4f6a0c5a3b065a2", "ce2d626f19367d2132c2beaca4f6a0c5a3b065a2"),
    "vesc_tool/packet.h": ("9f4110cec159a4bbe61aef516963b129b2bea6e5", "9f4110cec159a4bbe61aef516963b129b2bea6e5"),
    "vesc_tool/commands.cpp": ("7dac973739b4864a209909baeae63b53b52d1b33", "fcc6e079dc54b09f38fe55370feb843a63e34e70"),
    "vesc_tool/datatypes.h": ("43714d017f799639817e5daaa672accfd38cdf78", "70abc184cceb291b7317133e48486563ff0e7a64"),
    "vesc_tool/bleuart.cpp": ("9007b7634dcc46d35fac8a0895820cf706dc58af", "6543f8da586f2db7f707f089af849eac3de6eaf0"),
    "vesc_tool/configparams.cpp": ("1d556cc22ef805daed5349db3fa7dc783d27258d", "0d5e0443f53356064151a32a7eef564a4cd938d3"),
    "vesc_tool/vbytearray.cpp": ("074ddb5ac64d1658848702592aa054ee8fb702d9", "3788cdec2ab4798e3287ef4844d6318b35b24e58"),
    "bldc/datatypes.h": ("a2e16325690a26bca3cebed90ffdd77136c8bf43", "ac10d52596da41b99349e3210cf141655dec87db"),
    "bldc/comm/commands.c": ("28e1b3bf8ce47cfc7ed17c3565b46a9c6fb6da2f", "fc20fb221a0ed7a63875e6f15e5f9d1ff1e59ce3"),
    "bldc/comm/comm_can.c": ("49cf723839a26ffa34bc1de1d5f67506b3d49f90", "424848693458e938e787038a3662d3c34ed5777a"),
    "bldc/documentation/comm_can.md": ("7a5b38c46af758d4098f3e7101a4f1d414614140", "7a5b38c46af758d4098f3e7101a4f1d414614140"),
}

FUNCTIONS = {
    "vesc_tool/packet.cpp": ["Packet::sendPacket", "Packet::crc16", "Packet::processData", "Packet::try_decode_packet"],
    "vesc_tool/commands.cpp": [
        "Commands::setDutyCycle", "Commands::setCurrent", "Commands::setCurrentBrake",
        "Commands::setRpm", "Commands::setPos", "Commands::emitData",
        "Commands::eraseNewApp", "Commands::writeNewAppData", "Commands::writeNewAppDataLzo",
        "Commands::setMcconf", "Commands::setMcconfAck", "Commands::setAppConf",
        "Commands::setAppConfAck", "Commands::setAppConfNoStore", "Commands::lispSendReplCmd",
    ],
    "vesc_tool/configparams.cpp": [
        "ConfigParams::serialize", "ConfigParams::deSerialize", "ConfigParams::getSignature",
        "ConfigParams::setParamsXML", "ConfigParams::storeReference", "ConfigParams::recordWrite",
        "ConfigParams::confirmWrite", "ConfigParams::checkDifference",
    ],
    "vesc_tool/bleuart.cpp": ["BleUart::writeData", "BleUart::serviceStateChanged", "BleUart::startConnect", "BleUart::updateConnectionPriority"],
    "vesc_tool/vbytearray.cpp": ["VByteArray::vbPopFrontString", "VByteArray::vbAppendDouble32", "VByteArray::vbAppendInt32"],
    "bldc/comm/comm_can.c": ["comm_can_set_duty", "comm_can_set_current", "comm_can_set_current_brake", "comm_can_set_rpm", "comm_can_set_pos"],
    "bldc/comm/commands.c": ["commands_set_battery_cut"],
}


class AuditError(ValueError):
    """The supplied snapshot cannot support the requested audit."""


def git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def mask_non_code(source: str) -> str:
    """Mask ordinary C comments/string/char literals, preserving offsets/lines."""
    if re.search(r'\bR"', source):
        raise AuditError("raw C++ strings are unsupported by this bounded scanner")
    pattern = r'//[^\n]*|/\*[\s\S]*?\*/|"(?:\\[\s\S]|[^"\\])*"|\'(?:\\[\s\S]|[^\'\\])*\''
    return re.sub(pattern, lambda m: "".join("\n" if c == "\n" else " " for c in m[0]), source)


def function_record(source: str, name: str) -> dict | None:
    masked = mask_non_code(source)
    pattern = r"(?m)^[ \t]*[A-Za-z_][^;{}\n]*?\b" + re.escape(name) + r"\s*\([^;{}]*?\)\s*(?:const\s*)?\{"
    matches = list(re.finditer(pattern, masked))
    if not matches:
        return None
    if len(matches) != 1:
        raise AuditError(f"ambiguous function selector: {name}")
    match = matches[0]
    depth = 1
    cursor = match.end()
    while cursor < len(masked) and depth:
        depth += (masked[cursor] == "{") - (masked[cursor] == "}")
        cursor += 1
    if depth:
        raise AuditError(f"unterminated function: {name}")
    data = source[match.start():cursor].encode("utf-8")
    return {
        "start_line": source.count("\n", 0, match.start()) + 1,
        "end_line": source.count("\n", 0, cursor) + 1,
        "size_bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
    }


def enum_values(source: str, name: str) -> dict[str, int]:
    masked = mask_non_code(source)
    matches = list(re.finditer(r"\btypedef\s+enum\s*\{([^{}]*)\}\s*" + re.escape(name) + r"\s*;", masked))
    if len(matches) != 1:
        raise AuditError(f"missing or ambiguous enum: {name}")
    value = -1
    values = {}
    for item in matches[0][1].split(","):
        if not item.strip():
            continue
        match = re.fullmatch(r"\s*([A-Za-z_]\w*)\s*(?:=\s*(-?(?:0[xX][0-9A-Fa-f]+|[0-9]+)))?\s*", item)
        if not match:
            raise AuditError(f"unsupported enum expression in {name}: {item.strip()}")
        value = int(match[2], 0) if match[2] is not None else value + 1
        if match[1] in values:
            raise AuditError(f"duplicate enum entry: {match[1]}")
        values[match[1]] = value
    return values


def value_delta(previous: dict, current: dict) -> dict:
    return {
        "added": {k: current[k] for k in sorted(current.keys() - previous.keys())},
        "removed": {k: previous[k] for k in sorted(previous.keys() - current.keys())},
        "changed": {k: {"previous": previous[k], "current": current[k]} for k in sorted(previous.keys() & current.keys()) if previous[k] != current[k]},
    }


def audit(previous_root: Path, current_root: Path) -> dict:
    roots = {"previous": previous_root, "current": current_root}
    texts = {}
    file_records = []
    for path, hashes in sorted(FILES.items()):
        project, repo_path = path.split("/", 1)
        record = {"path": path}
        for side, expected in zip(("previous", "current"), hashes):
            data = (roots[side] / path).read_bytes()
            actual = git_blob_sha(data)
            if actual != expected:
                raise AuditError(f"{side} {path}: expected Git blob {expected}, got {actual}")
            texts[side, path] = data.decode("utf-8")
            record[side] = {
                "size_bytes": len(data), "git_blob_sha1": actual,
                "sha256": hashlib.sha256(data).hexdigest(),
                "url": f"https://github.com/vedderb/{project}/blob/{COMMITS[project][side]}/{repo_path}",
            }
        record["bytes_equal"] = record["previous"]["sha256"] == record["current"]["sha256"]
        file_records.append(record)

    functions = []
    for path, names in sorted(FUNCTIONS.items()):
        for name in names:
            prev = function_record(texts["previous", path], name)
            curr = function_record(texts["current", path], name)
            if prev is None and curr is None:
                raise AuditError(f"function absent in both snapshots: {name}")
            state = "added" if prev is None else "removed" if curr is None else "unchanged" if prev["sha256"] == curr["sha256"] else "changed"
            functions.append({"path": path, "name": name, "previous": prev, "current": curr, "source_body_state": state})

    enums = []
    maps = {}
    for project in COMMITS:
        path = project + "/datatypes.h"
        for name in ("COMM_PACKET_ID", "CAN_PACKET_ID", "mc_fault_code"):
            prev = enum_values(texts["previous", path], name)
            curr = enum_values(texts["current", path], name)
            maps[project, name] = curr
            enums.append({"path": path, "name": name, "previous_count": len(prev), "current_count": len(curr), "current_values": curr, "delta": value_delta(prev, curr)})

    return {
        "schema_version": 1,
        "audit_date": "2026-12-05",
        "commits": COMMITS,
        "scope": "11 selected files per snapshot; source-text identity and bounded extraction, not whole-project or runtime equivalence",
        "summary": {
            "file_pairs": len(file_records),
            "byte_identical_file_pairs": sum(r["bytes_equal"] for r in file_records),
            "selected_functions": len(functions),
            "function_states": {state: sum(f["source_body_state"] == state for f in functions) for state in ("unchanged", "changed", "added", "removed")},
        },
        "files": file_records,
        "functions": functions,
        "enums": enums,
        "current_tool_vs_firmware_enum_deltas": {name: value_delta(maps["vesc_tool", name], maps["bldc", name]) for name in ("COMM_PACKET_ID", "CAN_PACKET_ID", "mc_fault_code")},
        "limitations": [
            "No compiler, preprocessor, executable, controller or transport was run.",
            "Equal selected source bodies do not prove equal transitive callees, flags, builds or behavior.",
            "Missing or ambiguous syntax is an audit error; absence in a selected body is not whole-program absence.",
            "The full upstream source trees and shipped binaries were not compared.",
            "Git commit selection is explicit; these results do not describe future moving master heads.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--previous-root", required=True, type=Path, help="directory containing previous vesc_tool/ and bldc/")
    parser.add_argument("--current-root", required=True, type=Path, help="directory containing current vesc_tool/ and bldc/")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        result = audit(args.previous_root, args.current_root)
    except (OSError, UnicodeError, AuditError) as error:
        parser.exit(2, f"audit failed: {error}\n")
    output = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output, encoding="utf-8")
    else:
        print(output, end="")


if __name__ == "__main__":
    main()
