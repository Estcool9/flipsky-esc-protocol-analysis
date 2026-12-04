"""Bounded static binding of compiled Qt resource paths to payload hashes.

The caller supplies file offsets recovered from qRegisterResourceData arguments.
This tool never executes a sample and emits metadata only, not resource bodies.
Qt format reference: qt/qtbase f5bcf9b017a84c08983d8e8d00d7177ecd6bbd2e,
QResourceRoot::{findOffset,name,children,data} and qt_hash.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import struct
import zlib

MAX_INPUT_BYTES = 128 * 1024**2
MAX_NODES = 4096
MAX_NAME_UNITS = 1024
MAX_DEPTH = 32
MAX_PAYLOAD_BYTES = 4 * 1024**2
MAX_TOTAL_DECODED_BYTES = 64 * 1024**2


class ResourceFormatError(ValueError):
    pass


def name_hash(name: str) -> int:
    """Qt's stable resource hash over UTF-16 code units (not public qHash)."""
    units = name.encode("utf-16-be")
    result = 0
    for pos in range(0, len(units), 2):
        result = (result << 4) + int.from_bytes(units[pos:pos + 2], "big")
        result ^= (result & 0xF0000000) >> 23
        result &= 0x0FFFFFFF
    return result


def inspect(data: bytes, *, tree_offset: int, names_offset: int, data_offset: int,
            node_count: int, version: int = 3, max_payload_bytes: int = MAX_PAYLOAD_BYTES) -> dict:
    if version not in (1, 2, 3) or not 1 <= node_count <= MAX_NODES:
        raise ResourceFormatError("unsupported version or node count")
    if not 1 <= max_payload_bytes <= MAX_TOTAL_DECODED_BYTES:
        raise ResourceFormatError("invalid decoded-payload limit")
    if len(data) > MAX_INPUT_BYTES:
        raise ResourceFormatError("input-size limit exceeded")
    stride = 14 if version == 1 else 22
    def read(offset, length):
        if offset < 0 or length < 0 or offset + length > len(data):
            raise ResourceFormatError("range outside input")
        return data[offset:offset + length]
    tree = read(tree_offset, stride * node_count)
    read(names_offset, 6)
    read(data_offset, 4)
    nodes = []
    for index in range(node_count):
        raw = tree[index * stride:(index + 1) * stride]
        relative_name, flags = struct.unpack_from(">IH", raw)
        if flags & ~7 or (flags & 2 and flags != 2) or (flags & 5) == 5:
            raise ResourceFormatError("unsupported or inconsistent resource flags")
        node = {"index": index, "entry_offset": tree_offset + index * stride,
                "entry_hex": raw.hex(), "name_offset": relative_name, "flags": flags}
        if index:
            at = names_offset + relative_name
            units, expected_hash = struct.unpack(">HI", read(at, 6))
            if not 1 <= units <= MAX_NAME_UNITS:
                raise ResourceFormatError("name-length limit exceeded")
            try:
                name = read(at + 6, 2 * units).decode("utf-16-be")
            except UnicodeError as exc:
                raise ResourceFormatError("invalid UTF-16 resource name") from exc
            if name in (".", "..") or any(c in name for c in ("/", "\\", ":", "\0")):
                raise ResourceFormatError("resource name is not a single path component")
            if name_hash(name) != expected_hash:
                raise ResourceFormatError("resource-name hash mismatch")
            node.update(name=name, name_entry_offset=at, name_hash=expected_hash)
        else:
            node["name"] = ""
            if flags != 2:
                raise ResourceFormatError("root is not a directory")
        if flags & 2:
            count, first = struct.unpack_from(">II", raw, 6)
            if count > node_count or first + count > node_count:
                raise ResourceFormatError("directory children outside tree")
            node.update(child_count=count, first_child=first)
        else:
            country, language, relative_data = struct.unpack_from(">HHI", raw, 6)
            node.update(country=country, language=language, data_relative_offset=relative_data)
        if version >= 2:
            node["last_modified_raw"] = int.from_bytes(raw[14:22], "big")
        nodes.append(node)
    visited, files, decoded_total, data_end = set(), [], 0, data_offset
    def visit(index, parents, path):
        nonlocal decoded_total, data_end
        if len(parents) > MAX_DEPTH or index in visited:
            raise ResourceFormatError("cyclic/shared tree node or depth limit exceeded")
        visited.add(index)
        node = nodes[index]
        parts = path + ([node["name"]] if index else [])
        node["path"] = ":/" + "/".join(parts)
        node["parent_indices"] = parents
        if node["flags"] & 2:
            children = list(range(node["first_child"], node["first_child"] + node["child_count"]))
            hashes = [nodes[x].get("name_hash", -1) for x in children]
            if hashes != sorted(hashes):
                raise ResourceFormatError("children are not sorted by Qt resource-name hash")
            for child in children:
                visit(child, parents + [index], parts)
            return
        offset = data_offset + node["data_relative_offset"]
        stored_size = int.from_bytes(read(offset, 4), "big")
        if stored_size > max_payload_bytes + 65536:
            raise ResourceFormatError("stored-payload limit exceeded")
        payload = read(offset + 4, stored_size)
        if node["flags"] & 4:
            raise ResourceFormatError("Zstandard payload requires a separate decoder")
        stream_offset = None
        if node["flags"] & 1:
            if len(payload) < 4:
                raise ResourceFormatError("truncated qCompress prefix")
            declared = int.from_bytes(payload[:4], "big")
            if declared > max_payload_bytes:
                raise ResourceFormatError("declared expanded-payload limit exceeded")
            decoder = zlib.decompressobj()
            try:
                decoded = decoder.decompress(payload[4:], max_payload_bytes + 1)
            except zlib.error as exc:
                raise ResourceFormatError("invalid zlib payload") from exc
            if (len(decoded) > max_payload_bytes or not decoder.eof or decoder.unused_data
                    or decoder.unconsumed_tail or len(decoded) != declared):
                raise ResourceFormatError("qCompress size or stream-boundary mismatch")
            stream_offset = offset + 8
        else:
            decoded = payload
            if len(decoded) > max_payload_bytes:
                raise ResourceFormatError("expanded-payload limit exceeded")
        decoded_total += len(decoded)
        if decoded_total > MAX_TOTAL_DECODED_BYTES:
            raise ResourceFormatError("total expanded-payload limit exceeded")
        data_end = max(data_end, offset + 4 + stored_size)
        files.append({"path": node["path"], "tree_index": index, "parent_indices": parents,
                      "tree_entry_offset": node["entry_offset"], "name_entry_offset": node["name_entry_offset"],
                      "country": node["country"], "language": node["language"], "flags": node["flags"],
                      "data_relative_offset": node["data_relative_offset"], "record_offset": offset,
                      "payload_offset": offset + 4, "zlib_offset": stream_offset,
                      "stored_size": stored_size, "stored_sha256": hashlib.sha256(payload).hexdigest(),
                      "decoded_size": len(decoded), "decoded_sha256": hashlib.sha256(decoded).hexdigest()})
    visit(0, [], [])
    if len(visited) != node_count:
        raise ResourceFormatError("declared tree contains unreachable nodes")
    identities = [(f["path"], f["country"], f["language"]) for f in files]
    if len(set(identities)) != len(identities):
        raise ResourceFormatError("duplicate path and locale binding")
    return {"schema_version": 1, "source_sha256": hashlib.sha256(data).hexdigest(), "source_size": len(data),
            "format_version": version, "tree_offset": tree_offset, "names_offset": names_offset,
            "data_offset": data_offset, "node_stride": stride, "node_count": node_count,
            "tree_sha256": hashlib.sha256(tree).hexdigest(), "decoded_bytes_total": decoded_total,
            "observed_data_extent_end": data_end, "file_count": len(files),
            "unique_decoded_payload_count": len({f["decoded_sha256"] for f in files}),
            "nodes": nodes, "files": files,
            "limits": {"max_input_bytes": MAX_INPUT_BYTES, "max_nodes": MAX_NODES,
                       "max_depth": MAX_DEPTH, "max_name_utf16_units": MAX_NAME_UNITS,
                       "max_decoded_payload_bytes": max_payload_bytes,
                       "max_total_decoded_bytes": MAX_TOTAL_DECODED_BYTES},
            "method": "static Qt tree walk, validated UTF-16 names and stable name hashes, bounded qCompress decoding",
            "limitations": ["Array offsets and node count require independent registration evidence.",
                            "Paths belong to this exact binary; internal version directories do not identify separate distributed executables.",
                            "Payload identity does not validate device/SKU selection, firmware compatibility or live protocol behavior."]}


def integer(value):
    return int(value, 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    parser.add_argument("--expected-sha256", required=True)
    parser.add_argument("--tree-offset", type=integer, required=True)
    parser.add_argument("--names-offset", type=integer, required=True)
    parser.add_argument("--data-offset", type=integer, required=True)
    parser.add_argument("--node-count", type=int, required=True)
    parser.add_argument("--version", type=int, default=3)
    parser.add_argument("--registration-evidence", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists() or args.binary.stat().st_size > MAX_INPUT_BYTES:
        parser.error("output exists or input exceeds size limit")
    raw = args.binary.read_bytes()
    if hashlib.sha256(raw).hexdigest() != args.expected_sha256.lower():
        parser.error("input SHA-256 mismatch")
    try:
        result = inspect(raw, tree_offset=args.tree_offset, names_offset=args.names_offset,
                         data_offset=args.data_offset, node_count=args.node_count, version=args.version)
    except ResourceFormatError as exc:
        parser.error(str(exc))
    result["tool_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    if args.registration_evidence:
        result["registration_evidence"] = {"name": args.registration_evidence.name,
            "sha256": hashlib.sha256(args.registration_evidence.read_bytes()).hexdigest()}
    with args.output.open("x", encoding="utf-8") as out:
        json.dump(result, out, ensure_ascii=False, indent=2)
        out.write("\n")
    print(json.dumps({"nodes": result["node_count"], "files": result["file_count"],
                      "unique_payloads": result["unique_decoded_payload_count"]}))


if __name__ == "__main__":
    main()
