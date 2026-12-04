#!/usr/bin/env python3
"""Bounded, static PE/APK/UDIF inventory from a SHA-256 corpus manifest.

Uses only the Python standard library. Never loads or executes sample code,
mounts a disk image, or changes an original artifact. Optional APK extraction
writes selected application libraries/resources into a new derived directory.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import struct
import zipfile
import zlib

CHUNK = 64 * 1024
MAX_ARTIFACT_BYTES = 2 * 1024**3
MAX_ZIP_MEMBERS = 20_000
MAX_CENTRAL_DIRECTORY_BYTES = 16 * 1024**2
MAX_PE_SECTIONS = 256
MAX_IMPORT_DLLS = 256
MAX_IMPORT_SYMBOLS = 16_384
SHA256_RE = re.compile(r"[a-fA-F0-9]{64}\Z")
ID_RE = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9._-]{0,127}\Z")
MACHINES = {0x14C: "x86", 0x8664: "x86-64", 0x1C0: "ARM", 0x1C4: "ARMv7",
            0xAA64: "ARM64", 0x200: "IA64"}


def read_at(file, offset: int, count: int, size: int) -> bytes:
    if offset < 0 or count < 0 or offset + count > size:
        raise ValueError("range-outside-file")
    file.seek(offset)
    data = file.read(count)
    if len(data) != count:
        raise ValueError("short-read")
    return data


def hash_range(file, offset: int, count: int, size: int) -> str:
    if offset < 0 or count < 0 or offset + count > size:
        raise ValueError("range-outside-file")
    file.seek(offset)
    digest = hashlib.sha256()
    while count:
        part = file.read(min(CHUNK, count))
        if not part:
            raise ValueError("short-read")
        digest.update(part)
        count -= len(part)
    return digest.hexdigest()


def inspect_pe(file, size: int) -> dict:
    dos = read_at(file, 0, 64, size)
    pe = struct.unpack_from("<I", dos, 60)[0]
    header = read_at(file, pe, 24, size)
    if header[:4] != b"PE\0\0":
        raise ValueError("invalid-pe-signature")
    machine, count, timestamp, _, _, opt_size, characteristics = struct.unpack_from("<HHIIIHH", header, 4)
    if not 1 <= count <= MAX_PE_SECTIONS:
        raise ValueError("pe-section-count-outside-limit")
    optional = read_at(file, pe + 24, opt_size, size)
    if len(optional) < 2:
        raise ValueError("truncated-optional-header")
    magic = struct.unpack_from("<H", optional)[0]
    if magic not in (0x10B, 0x20B):
        raise ValueError("unsupported-pe-optional-header")
    is64 = magic == 0x20B
    directory_offset = 112 if is64 else 96
    if len(optional) < directory_offset:
        raise ValueError("truncated-optional-header")
    image_base = struct.unpack_from("<Q" if is64 else "<I", optional, 24 if is64 else 28)[0]
    headers_size = struct.unpack_from("<I", optional, 60)[0]
    directory_count = struct.unpack_from("<I", optional, directory_offset - 4)[0]
    issues = []
    if directory_count > (len(optional) - directory_offset) // 8:
        issues.append("truncated-data-directories")
    def directory(index):
        if index >= directory_count or directory_offset + (index + 1) * 8 > len(optional):
            return 0, 0
        return struct.unpack_from("<II", optional, directory_offset + index * 8)
    table = read_at(file, pe + 24 + opt_size, count * 40, size)
    sections, raw_end = [], min(headers_size, size)
    hash_budget = MAX_ARTIFACT_BYTES
    for number in range(count):
        row = table[number * 40:(number + 1) * 40]
        virtual_size, rva, raw_size, offset = struct.unpack_from("<IIII", row, 8)
        section = {"name": row[:8].rstrip(b"\0").decode("ascii", "replace"),
                   "name_hex": row[:8].hex(), "rva": rva, "virtual_size": virtual_size,
                   "raw_offset": offset, "raw_size": raw_size,
                   "characteristics": hex(struct.unpack_from("<I", row, 36)[0])}
        if offset + raw_size > size:
            section["hash_status"] = "range-outside-file"
            issues.append(f"section-{number}-outside-file")
        elif raw_size > hash_budget:
            section["hash_status"] = "section-hash-budget-exceeded"
            issues.append("section-hash-budget-exceeded")
        else:
            section["sha256_raw"] = hash_range(file, offset, raw_size, size)
            section["hash_status"] = "verified-read"
            hash_budget -= raw_size
            raw_end = max(raw_end, offset + raw_size)
        sections.append(section)
    def rva_offset(rva, length):
        candidates = set()
        if rva >= 0 and rva + length <= min(headers_size, size):
            candidates.add(rva)
        for section in sections:
            delta = rva - section["rva"]
            # Raw bytes can include padding or a large embedded container that
            # lies beyond the section's declared virtual extent. Mapping all
            # of them into RVA space creates false overlap with later sections.
            # Use declared, file-backed image bytes; zero virtual size falls
            # back to the raw extent without claiming Windows loader emulation.
            mapped_bytes = min(section["raw_size"], section["virtual_size"] or section["raw_size"])
            if 0 <= delta and delta + length <= mapped_bytes:
                offset = section["raw_offset"] + delta
                if offset + length <= size:
                    candidates.add(offset)
        if len(candidates) != 1:
            raise ValueError("unmapped-or-ambiguous-rva")
        return candidates.pop()
    def read_rva(rva, length):
        return read_at(file, rva_offset(rva, length), length, size)
    def cstring(rva):
        out = bytearray()
        for i in range(512):
            byte = read_rva(rva + i, 1)
            if byte == b"\0":
                return out.decode("ascii", "replace")
            out.extend(byte)
        raise ValueError("import-name-limit-exceeded")
    imports, symbol_count, complete = [], 0, True
    import_rva, import_size = directory(1)
    if bool(import_rva) != bool(import_size):
        issues.append("inconsistent-import-directory")
        complete = False
    elif import_rva:
        terminated = False
        for number in range(min(import_size // 20, MAX_IMPORT_DLLS)):
            try:
                values = struct.unpack("<IIIII", read_rva(import_rva + number * 20, 20))
                if not any(values):
                    terminated = True
                    break
                lookup, _, _, name, iat = values
                entry = {"dll": cstring(name), "symbols": [], "lookup_source": "ILT" if lookup else "IAT"}
                imports.append(entry)
                lookup = lookup or iat
                if not lookup:
                    raise ValueError("missing-import-lookup")
                width = 8 if is64 else 4
                while symbol_count < MAX_IMPORT_SYMBOLS:
                    value = int.from_bytes(read_rva(lookup + len(entry["symbols"]) * width, width), "little")
                    if value == 0:
                        break
                    if value & (1 << (width * 8 - 1)):
                        symbol = {"ordinal": value & 0xFFFF}
                    else:
                        symbol = {"name": cstring(value + 2), "hint": int.from_bytes(read_rva(value, 2), "little")}
                    entry["symbols"].append(symbol)
                    symbol_count += 1
                else:
                    raise ValueError("import-symbol-limit-exceeded")
            except (ValueError, struct.error) as exc:
                issues.append(f"import-{number}: {exc}")
                complete = False
                break
        if not terminated:
            issues.append("import-directory-not-terminated-within-bounds")
            complete = False
    return {"format": "PE32+" if is64 else "PE32", "machine": hex(machine),
            "architecture": MACHINES.get(machine, "unknown"), "coff_timestamp_raw": timestamp,
            "characteristics": hex(characteristics), "entry_point_rva": struct.unpack_from("<I", optional, 16)[0],
            "image_base": image_base, "size_of_headers": headers_size, "sections": sections,
            "unmapped_trailing_offset": raw_end, "unmapped_trailing_bytes": size - raw_end,
            "normal_imports": imports, "normal_imports_complete": complete,
            "normal_import_symbol_count": symbol_count,
            "certificate_table_declared": {"file_offset": directory(4)[0], "size": directory(4)[1]},
            "clr_header_declared": bool(directory(14)[0]), "issues": issues,
            "limitations": ["Normal import directory only; delayed, runtime-resolved or protected imports are not reconstructed.",
                            "RVA mapping is restricted to declared file-backed virtual extents; raw container bytes and zero-filled memory are not mapped.",
                            "Certificate bytes and the CLR directory declaration are not signature/runtime validation."]}


def zip_directory_bounds(file, size: int) -> dict:
    """Bound central-directory allocation before constructing ZipFile."""
    tail = read_at(file, max(0, size - 65_557), min(size, 65_557), size)
    position = len(tail)
    while True:
        position = tail.rfind(b"PK\x05\x06", 0, position)
        if position < 0:
            raise ValueError("missing-zip-end-record")
        if position + 22 <= len(tail):
            _, disk, directory_disk, disk_count, count, length, offset, comment = struct.unpack_from("<4s4H2IH", tail, position)
            if position + 22 + comment == len(tail):
                break
    if disk or directory_disk or disk_count != count:
        raise ValueError("multipart-zip-not-supported")
    end_offset = size - len(tail) + position
    if end_offset >= 20 and read_at(file, end_offset - 20, 4, size) == b"PK\x06\x07":
        raise ValueError("zip64-not-supported-by-bounded-triage")
    if count == 0xFFFF or length == 0xFFFFFFFF or offset == 0xFFFFFFFF:
        raise ValueError("zip64-not-supported-by-bounded-triage")
    if count > MAX_ZIP_MEMBERS or length > MAX_CENTRAL_DIRECTORY_BYTES:
        raise ValueError("zip-central-directory-limit-exceeded")
    if offset + length > size:
        raise ValueError("zip-central-directory-outside-file")
    return {"declared_entries": count, "size_bytes": length, "offset": offset}


def safe_member_path(name: str) -> bool:
    stripped = name[:-1] if name.endswith("/") else name
    return bool(stripped) and len(name) <= 1024 and not any(x in name for x in ("\\", "\0", ":")) and all(
        part not in ("", ".", "..") for part in stripped.split("/"))


def member_category(name: str) -> tuple[str, str | None, bool]:
    parts = PurePosixPath(name).parts
    if name.endswith(".dex"):
        return "dex", None, False
    if len(parts) == 3 and parts[0] == "lib" and parts[2].endswith(".so"):
        application = parts[2].lower().startswith(("libflipsky", "libfilpsky"))
        return "native_library", parts[1], application
    if name in ("AndroidManifest.xml", "resources.arsc") or (parts and parts[0] in ("assets", "res") and
        (name.endswith((".rcc", ".qrc", ".qml", ".xml", ".json", ".js")) or parts[:2] == ("res", "raw"))):
        return "resource", None, True
    return "other", None, False


def inspect_apk(file, size: int, *, max_member_bytes: int, max_expanded_bytes: int,
                extract_to: Path | None = None) -> dict:
    central = zip_directory_bounds(file, size)
    entries, issues = [], []
    budget = max_expanded_bytes
    with zipfile.ZipFile(file) as archive:
        members = archive.infolist()
        if len(members) > MAX_ZIP_MEMBERS:
            raise ValueError("zip-member-limit-exceeded")
        if len(members) != central["declared_entries"]:
            issues.append("central-directory-entry-count-mismatch")
        duplicates = Counter(member.filename for member in members)
        for member in members:
            name = member.filename
            category, abi, extractable = member_category(name)
            mode = member.external_attr >> 16
            row = {"name": name, "size_bytes": member.file_size,
                   "compressed_bytes": member.compress_size, "crc32": f"{member.CRC:08x}",
                   "compression_method": member.compress_type, "category": category,
                   "hash_status": "not-selected", "extract_status": "not-requested"}
            if abi:
                row["abi"] = abi
                row["application_name_match"] = extractable
            entries.append(row)
            if not safe_member_path(getattr(member, "orig_filename", name)):
                row["hash_status"] = "unsafe-path"
            elif duplicates[name] > 1:
                row["hash_status"] = "duplicate-member-name"
            elif stat.S_ISLNK(mode) or stat.S_IFMT(mode) not in (0, stat.S_IFREG, stat.S_IFDIR):
                row["hash_status"] = "nonregular-member"
            elif member.flag_bits & 1:
                row["hash_status"] = "encrypted-member"
            elif member.is_dir():
                row["category"] = "directory"
                continue
            elif category == "other":
                continue
            elif member.file_size > max_member_bytes or member.file_size > budget:
                row["hash_status"] = "expanded-size-limit-exceeded"
            elif member.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):
                row["hash_status"] = "unsupported-compression-method"
            else:
                output = None
                created = None
                try:
                    if extract_to is not None and extractable:
                        destination = extract_to.joinpath(*PurePosixPath(name).parts)
                        if not destination.resolve().is_relative_to(extract_to.resolve()):
                            raise ValueError("extraction-path-outside-root")
                        destination.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
                        output = destination.open("xb")
                        created = destination
                    digest, total = hashlib.sha256(), 0
                    with archive.open(member) as source:
                        while part := source.read(min(CHUNK, max_member_bytes - total + 1, budget + 1)):
                            total += len(part)
                            budget -= len(part)
                            if total > max_member_bytes or budget < 0:
                                raise ValueError("expanded-size-limit-exceeded")
                            digest.update(part)
                            if output is not None:
                                output.write(part)
                    if total != member.file_size:
                        raise ValueError("expanded-size-mismatch")
                    row["sha256"] = digest.hexdigest()
                    row["hash_status"] = "verified-read"
                    if output is not None:
                        output.close()
                        output = None
                        row["extract_status"] = "written"
                        row["extracted_relative_path"] = name
                except (OSError, ValueError, RuntimeError, zipfile.BadZipFile, NotImplementedError, zlib.error, EOFError) as exc:
                    row["hash_status"] = f"read-or-extraction-error: {exc}"
                    if output is not None:
                        output.close()
                    if created is not None:
                        created.unlink(missing_ok=True)
                if row["hash_status"] == "verified-read":
                    continue
            issues.append({"member": name, "issue": row["hash_status"]})
    return {"central_directory": central, "entry_count": len(entries),
            "android_manifest_present": any(x["name"] == "AndroidManifest.xml" for x in entries),
            "expanded_bytes_read": max_expanded_bytes - budget,
            "native_abis": sorted({x["abi"] for x in entries if "abi" in x}),
            "entries": entries, "issues": issues,
            "limitations": ["DEX and resources are inventoried/hashed, not decompiled or interpreted.",
                            "ZIP64, encrypted entries and compression methods other than stored/deflate are not expanded.",
                            "Application native extraction is limited to libflipsky*/libfilpsky* names; other native libraries are hashed only."]}


def load_manifest(path: Path) -> tuple[list[dict], str]:
    raw = path.read_bytes()
    document = json.loads(raw)
    rows = document.get("artifacts") if isinstance(document, dict) else document
    if not isinstance(rows, list) or not rows:
        raise ValueError("manifest-must-contain-artifacts-list")
    seen = set()
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("artifact_id"), str) or not ID_RE.fullmatch(row["artifact_id"]):
            raise ValueError("invalid-artifact-id")
        if row["artifact_id"] in seen:
            raise ValueError("duplicate-artifact-id")
        seen.add(row["artifact_id"])
        if not isinstance(row.get("local_path"), str) or not row["local_path"]:
            raise ValueError("missing-local-path")
        if not isinstance(row.get("sha256"), str) or not SHA256_RE.fullmatch(row["sha256"]):
            raise ValueError("invalid-expected-sha256")
        if isinstance(row.get("size_bytes"), bool) or not isinstance(row.get("size_bytes"), int) or row["size_bytes"] < 0:
            raise ValueError("invalid-expected-size")
    return rows, hashlib.sha256(raw).hexdigest()


def triage(manifest: Path, *, extract_dir: Path | None = None,
           max_member_bytes: int = 128 * 1024**2, max_expanded_bytes: int = 512 * 1024**2) -> dict:
    if max_member_bytes < 1 or max_expanded_bytes < 1:
        raise ValueError("expansion-limits-must-be-positive")
    manifest = manifest.resolve()
    rows, manifest_sha = load_manifest(manifest)
    if extract_dir is not None:
        extract_dir = extract_dir.resolve()
        extract_dir.mkdir(parents=True, exist_ok=False, mode=0o700)
    artifacts = []
    for expected in rows:
        source = Path(expected["local_path"])
        if not source.is_absolute():
            source = manifest.parent / source
        result = {"artifact_id": expected["artifact_id"], "local_path": str(source.resolve()),
                  "expected_sha256": expected["sha256"].lower(), "expected_size_bytes": expected["size_bytes"],
                  "kind": "unknown", "issues": []}
        artifacts.append(result)
        try:
            initial = source.stat()
            if not stat.S_ISREG(initial.st_mode) or initial.st_size > MAX_ARTIFACT_BYTES:
                raise ValueError("input-not-regular-or-exceeds-size-limit")
            with source.open("rb") as file:
                before = os.fstat(file.fileno())
                size = before.st_size
                if not stat.S_ISREG(before.st_mode) or size > MAX_ARTIFACT_BYTES:
                    raise ValueError("input-not-regular-or-exceeds-size-limit")
                result["size_bytes"] = size
                result["sha256"] = hash_range(file, 0, size, size)
                result["sha256_matches_manifest"] = result["sha256"] == result["expected_sha256"]
                result["size_matches_manifest"] = size == result["expected_size_bytes"]
                for key in ("sha256_matches_manifest", "size_matches_manifest"):
                    if not result[key]:
                        result["issues"].append(key + "=false")
                first = read_at(file, 0, min(16, size), size)
                result["magic_hex"] = first.hex()
                footer = read_at(file, size - 512, 512, size) if size >= 512 else b""
                if first[:2] == b"MZ":
                    result["kind"] = "pe"
                    result["pe"] = inspect_pe(file, size)
                    result["issues"].extend(result["pe"]["issues"])
                elif first[:4] in (b"PK\x03\x04", b"PK\x05\x06"):
                    result["kind"] = "apk_zip"
                    destination = None
                    if extract_dir is not None and not result["issues"]:
                        destination = extract_dir / expected["artifact_id"]
                        destination.mkdir(mode=0o700)
                    result["apk"] = inspect_apk(file, size, max_member_bytes=max_member_bytes,
                                                max_expanded_bytes=max_expanded_bytes, extract_to=destination)
                    result["issues"].extend(result["apk"]["issues"])
                    if not result["apk"]["android_manifest_present"]:
                        result["kind"] = "zip"
                elif footer[:4] == b"koly":
                    result["kind"] = "dmg_udif"
                    result["udif"] = {"trailer_offset": size - 512, "trailer_size": 512,
                                      "signature_hex": footer[:4].hex(), "trailer_sha256": hashlib.sha256(footer).hexdigest(),
                                      "filesystem_contents": "not-inspected", "image_mounted": False}
                else:
                    result["issues"].append("unsupported-or-unrecognized-magic")
                after = os.fstat(file.fileno())
                if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
                    result["issues"].append("source-changed-during-inspection")
        except (OSError, ValueError, struct.error, zipfile.BadZipFile) as exc:
            result["issues"].append(f"inspection-error: {exc}")
        result["status"] = "ok" if not result["issues"] else "issues"
    return {"schema_version": 1, "source_manifest_sha256": manifest_sha,
            "tool_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "method": "static-stdlib-no-sample-execution", "limits": {
                "max_artifact_bytes": MAX_ARTIFACT_BYTES, "max_zip_members": MAX_ZIP_MEMBERS,
                "max_central_directory_bytes": MAX_CENTRAL_DIRECTORY_BYTES,
                "max_expanded_member_bytes": max_member_bytes, "max_expanded_bytes_per_apk": max_expanded_bytes,
                "max_pe_sections": MAX_PE_SECTIONS, "max_import_dlls": MAX_IMPORT_DLLS,
                "max_import_symbols": MAX_IMPORT_SYMBOLS},
            "extraction_root": str(extract_dir) if extract_dir else None,
            "summary": {"artifact_count": len(artifacts), "kinds": dict(sorted(Counter(x["kind"] for x in artifacts).items())),
                        "with_issues": sum(bool(x["issues"]) for x in artifacts)}, "artifacts": artifacts}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--output", type=Path, help="New JSON file; an existing file is never overwritten")
    parser.add_argument("--extract-dir", type=Path, help="New directory for selected APK libraries/resources")
    parser.add_argument("--max-member-bytes", type=int, default=128 * 1024**2)
    parser.add_argument("--max-expanded-bytes", type=int, default=512 * 1024**2)
    args = parser.parse_args()
    try:
        result = triage(args.manifest, extract_dir=args.extract_dir,
                        max_member_bytes=args.max_member_bytes, max_expanded_bytes=args.max_expanded_bytes)
        serialized = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
        if args.output:
            with args.output.open("x", encoding="utf-8") as output:
                output.write(serialized)
        else:
            print(serialized, end="")
        return 1 if result["summary"]["with_issues"] else 0
    except (OSError, ValueError) as exc:
        print(json.dumps({"error": str(exc), "method": "static-stdlib-no-sample-execution"}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
