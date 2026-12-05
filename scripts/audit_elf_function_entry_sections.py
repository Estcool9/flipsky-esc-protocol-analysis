"""Read ELF headers and existing native indexes to qualify function-entry coverage.

No provider, target executable, disassembler or network connection is started.
Section flags are reported separately from load-segment execution permissions.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import struct
import subprocess


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def elf_layout(path):
    raw = Path(path).read_bytes()
    if raw[:4] != b"\x7fELF" or raw[4] not in (1, 2) or raw[5] not in (1, 2):
        raise ValueError("Unsupported ELF identity")
    bits = 32 if raw[4] == 1 else 64
    endian = "<" if raw[5] == 1 else ">"
    header = struct.unpack_from(endian + ("HHIIIIIHHHHHH" if bits == 32 else "HHIQQQIHHHHHH"), raw, 16)
    kind, machine, _, entry, phoff, shoff, _, _, phentsize, phnum, shentsize, shnum, shstrndx = header
    if not (0 < shnum < 65535 and 0 <= shstrndx < shnum and 0 < phnum < 1024):
        raise ValueError("Extended or unexpected ELF header counts need review")
    section_format = endian + ("IIIIIIIIII" if bits == 32 else "IIQQQQIIQQ")
    program_format = endian + ("IIIIIIII" if bits == 32 else "IIQQQQQQ")
    if shentsize < struct.calcsize(section_format) or phentsize < struct.calcsize(program_format):
        raise ValueError("ELF header stride is too small")
    if shoff + shnum * shentsize > len(raw) or phoff + phnum * phentsize > len(raw):
        raise ValueError("ELF header table exceeds file bounds")
    headers = [struct.unpack_from(section_format, raw, shoff + i * shentsize) for i in range(shnum)]
    names_header = headers[shstrndx]
    names_offset, names_size = names_header[4:6]
    if names_offset + names_size > len(raw):
        raise ValueError("Section-name table exceeds file bounds")
    names = raw[names_offset:names_offset + names_size]
    sections = []
    for i, row in enumerate(headers):
        name_offset, section_type, flags, address, offset, size, _, _, _, _ = row
        if name_offset >= len(names):
            raise ValueError("Invalid ELF section name offset")
        end = names.find(b"\0", name_offset)
        if end < 0:
            raise ValueError("Unterminated ELF section name")
        sections.append({"index": i, "name": names[name_offset:end].decode("utf-8", errors="replace"),
                         "type": section_type, "flags": flags, "address": address,
                         "file_offset": offset, "size": size, "allocated": bool(flags & 2),
                         "executable_section_flag": bool(flags & 4)})
    loads = []
    for i in range(phnum):
        row = struct.unpack_from(program_format, raw, phoff + i * phentsize)
        if bits == 32:
            ptype, offset, address, _, file_size, memory_size, flags, _ = row
        else:
            ptype, flags, offset, address, _, file_size, memory_size, _ = row
        if ptype == 1:
            loads.append({"index": i, "type": "PT_LOAD", "address": address, "file_offset": offset,
                          "file_size": file_size, "memory_size": memory_size, "flags": flags,
                          "readable_segment_flag": bool(flags & 4),
                          "writable_segment_flag": bool(flags & 2),
                          "executable_segment_flag": bool(flags & 1)})
    return {"elf_bits": bits, "elf_type": kind, "elf_machine": machine,
            "entry_point": entry, "sections": sections, "load_segments": loads}


def address_mapping(path, index, machine):
    """Infer and document a constant analysis load slide from defined symbols.

    Ghidra Listing addresses are byte offsets, without ELF Thumb tags. The low
    st_value bit is removed only for ARM32 ELF function symbols, never silently
    from a provider address. Thunks and overloads do not get to pick the slide.
    """
    result = subprocess.run(["readelf", "-Ws", str(path)], capture_output=True, text=True, timeout=30)
    if result.returncode:
        raise ValueError("readelf symbol inventory failed")
    symbols = []
    for line in result.stdout.splitlines():
        parts = line.split()
        if len(parts) < 8 or parts[3] != "FUNC" or not parts[6].isdigit():
            continue
        symbols.append({"name": parts[7], "value": int(parts[1], 16), "size_text": parts[2],
                        "section_index": int(parts[6])})
    demangled = subprocess.run(["c++filt", "-n"], input="\n".join(s["name"] for s in symbols) + "\n",
                               capture_output=True, text=True, timeout=30)
    names = demangled.stdout.splitlines()
    if demangled.returncode or len(names) != len(symbols):
        raise ValueError("Symbol demangling failed")
    by_name = defaultdict(list)
    for symbol, full_name in zip(symbols, names):
        name = full_name.split("(", 1)[0].strip()
        if not re.fullmatch(r"[A-Za-z_~][A-Za-z0-9_:~]*", name):
            continue
        symbol.update(provider_name=name, elf_canonical_address=symbol["value"] & ~1 if machine == 40 else symbol["value"],
                      elf_thumb_tag=bool(symbol["value"] & 1) if machine == 40 else None)
        by_name[name].append(symbol)
    provider = defaultdict(set)
    for row in index["functions"]:
        if row["status"] != "external" and row["address"].startswith("0x"):
            provider[row["name"]].add(int(row["address"], 16))
    candidates = Counter()
    unique = {}
    for name, named in by_name.items():
        if len({s["elf_canonical_address"] for s in named}) != 1 or name not in provider:
            continue
        unique[name] = named[0]
        for delta in {address - named[0]["elf_canonical_address"] for address in provider[name]}:
            candidates[delta] += 1
    ranking = candidates.most_common()
    if not ranking or ranking[0][1] < 20 or (len(ranking) > 1 and ranking[0][1] < 4 * ranking[1][1]):
        raise ValueError("No dominant symbol-supported Ghidra-to-ELF address mapping")
    slide = ranking[0][0]
    anchors = []
    for name, symbol in sorted(unique.items()):
        expected = symbol["elf_canonical_address"] + slide
        if expected in provider[name]:
            anchors.append({"provider_name": name, "elf_symbol": symbol["name"],
                            "elf_symbol_st_value": hex(symbol["value"]),
                            "elf_canonical_address": hex(symbol["elf_canonical_address"]),
                            "elf_thumb_tag": symbol["elf_thumb_tag"], "elf_section_index": symbol["section_index"],
                            "ghidra_address": hex(expected), "analysis_load_slide": hex(slide)})
    preferred = [a for a in anchors if a["provider_name"] == "Ui_frameRealtime::setupUi"]
    sample = preferred + [a for a in anchors if a not in preferred][:12 - len(preferred)]
    return {"analysis_load_slide": slide, "analysis_load_slide_hex": hex(slide),
            "mapping_formula": "ELF_virtual_address = Ghidra_Listing_address - analysis_load_slide",
            "mapping_basis": "dominant-constant-slide-across-defined-function-symbol-anchors",
            "anchor_count": len(anchors), "anchor_sample": sample,
            "all_anchors_sha256": hashlib.sha256(json.dumps(anchors, sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
            "top_candidate_slides": [{"slide": hex(delta), "distinct_symbol_names": count} for delta, count in ranking[:5]],
            "thumb_handling": "For EM_ARM only, normalize ELF STT_FUNC st_value with & ~1; Ghidra Listing byte addresses remain unchanged. An unnamed provider function has unknown ARM/Thumb mode.",
            "qualification": "This constant analysis mapping is corroborated by the listed symbol anchors. It does not claim a runtime ASLR base or prove correctness of unnamed function boundaries."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, required=True)
    parser.add_argument("--native-inventory", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise SystemExit("Use a new report path")
    snapshot = json.loads(args.snapshot.read_bytes())
    inventory = json.loads(args.native_inventory.read_bytes())
    images = {x["target_sha256"]: x for x in snapshot["images"]}
    reports = []
    for source in inventory["images"]:
        if "elf_machine" not in source:
            continue
        image = images[source["target_sha256"]]
        if sha(image["target_path"]) != image["target_sha256"] or sha(image["index_path"]) != image["index_sha256"]:
            raise SystemExit("Source identity changed")
        layout = elf_layout(image["target_path"])
        index = json.loads(Path(image["index_path"]).read_bytes())
        mapping = address_mapping(image["target_path"], index, layout["elf_machine"])
        slide = mapping["analysis_load_slide"]
        by_section = defaultdict(Counter)
        not_section = Counter()
        not_segment = Counter()
        unknown = Counter()
        failures = []
        sample = []
        for row in index["functions"]:
            status = row["status"]
            if status == "external":
                continue
            if not row["address"].startswith("0x"):
                unknown[status] += 1
                continue
            provider_address = int(row["address"], 16)
            address = provider_address - slide
            sections = [s for s in layout["sections"] if s["allocated"] and s["address"] <= address < s["address"] + s["size"]]
            loads = [s for s in layout["load_segments"] if s["address"] <= address < s["address"] + s["memory_size"]]
            section = sections[0] if len(sections) == 1 else None
            by_section[section["name"] if section else "<unmapped-or-ambiguous>"][status] += 1
            if not any(s["executable_segment_flag"] for s in loads):
                not_segment[status] += 1
            if section is None or not section["executable_section_flag"]:
                not_section[status] += 1
                entry = {"ghidra_address": row["address"], "elf_virtual_address": hex(address),
                         "analysis_load_slide": hex(slide), "name": row["name"], "status": status,
                         "ghidra_address_low_bit": provider_address & 1,
                         "arm_thumb_mode": "unknown-for-unnamed-provider-function" if layout["elf_machine"] == 40 else "not-applicable",
                         "section": section["name"] if section else None,
                         "section_flags": section["flags"] if section else None,
                         "executable_section_flag": section["executable_section_flag"] if section else None,
                         "containing_load_segments": [{**s, "entry_file_offset": s["file_offset"] + address - s["address"] if address < s["address"] + s["file_size"] else None} for s in loads],
                         "executable_segment_flag": any(s["executable_segment_flag"] for s in loads)}
                if section is not None and section["type"] != 8:
                    entry["file_offset"] = section["file_offset"] + address - section["address"]
                if status == "failed":
                    entry["failure"] = row["failure"]
                    failures.append(entry)
                if len(sample) < 10:
                    sample.append(entry)
        reports.append({"id": source["id"], "target_path": image["target_path"],
                        "target_sha256": image["target_sha256"], "index_path": image["index_path"],
                        "index_sha256": image["index_sha256"], "analysis_profile_digest": image["analysis_profile_digest"],
                        **layout, "address_mapping": mapping, "provider_status_counts": image["status_counts"],
                        "entry_status_counts_by_section": dict(by_section),
                        "entries_not_in_executable_section": dict(not_section),
                        "entries_not_in_executable_load_segment": dict(not_segment),
                        "uninterpreted_address_status_counts": dict(unknown),
                        "failed_entries_not_in_executable_section": failures,
                        "non_executable_section_entry_sample": sample})
    result = {"schema_version": 1, "observed_at_utc": datetime.now(timezone.utc).isoformat(),
              "script_sha256": sha(__file__), "snapshot_path": str(args.snapshot),
              "snapshot_sha256": sha(args.snapshot), "native_inventory_path": str(args.native_inventory),
              "native_inventory_sha256": sha(args.native_inventory), "target_execution": False,
              "images": reports,
              "limitations": [
                  "Each analysis load slide is derived from a dominant consensus of defined ELF function-symbol anchors; this is not a runtime load-address observation.",
                  "Only the function entry is classified, not the whole body or its control flow.",
                  "SHF_EXECINSTR section flags and PT_LOAD PF_X permissions are reported separately.",
                  "A function entry in a data section needs review; its location alone does not establish an invalid function.",
                  "No row is removed or reclassified in any decompilation index or percentage denominator.",
                  "Written pseudocode and an exhausted provider inventory remain distinct from semantic correctness."]}
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"output": str(args.output), "sha256": sha(args.output),
                      "images": [{k: r[k] for k in ("id", "entries_not_in_executable_section", "entries_not_in_executable_load_segment")} for r in reports]}))


if __name__ == "__main__":
    main()
