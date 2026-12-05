"""Map distribution contents outside the explicit principal-image universe.

Static metadata/header reads only; no Ghidra/JADX, extraction or sample execution.
Names are classification hints, never proof of code authorship or Qt identity.
Run with --verify-containers to rehash source containers and inspect APK headers.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path, PurePosixPath
import struct
import subprocess
import zipfile


CORPUS_SHA = "a95d06b7049ffb95b65036b823b259e5a5d1ac5a647c0c2862564d564aab6c77"
WINDOWS_SHA = "1c11f5abde0f848f7c18b2eea7ed25c29a930b6019fac2f44179c085290d8dac"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def file_sha(path):
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for part in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(part)
    return digest.hexdigest()


def read_json(path, expected=None):
    if path.stat().st_size > 16 * 1024 * 1024:
        raise ValueError("metadata input too large")
    raw = path.read_bytes()
    if expected and sha(raw) != expected:
        raise ValueError("metadata digest mismatch: " + str(path))
    return json.loads(raw), sha(raw)


def parse_listing(text):
    records = []
    for block in text.replace("\r\n", "\n").split("\n\n"):
        row = dict(line.split(" = ", 1) for line in block.splitlines() if " = " in line)
        if "Path" in row:
            records.append(row)
    return records


def file_group(name):
    parts = PurePosixPath(name).parts
    if "Contents" in parts:
        tail = parts[parts.index("Contents") + 1:]
        return tail[0] if tail else "Contents"
    return "outside-app-Contents"


def build(universe, universe_sha, corpus_path, windows_path, verify_containers=False):
    corpus, corpus_sha = read_json(corpus_path, CORPUS_SHA)
    windows, windows_sha = read_json(windows_path, WINDOWS_SHA)
    images = universe["images"]
    selected_shas = {i["target_sha256"] for i in images}
    if len(images) != 20 or len(selected_shas) != 20:
        raise ValueError("this audit expects the explicit 20-image universe")
    win_by_sha = {r["sha256"]: r for r in windows["artifacts"]}
    records = []
    apk_other_digests = set()
    for artifact in corpus["artifacts"]:
        digest = artifact["sha256"]
        chosen = [i for i in images if i["distribution_sha256"] == digest]
        if not chosen or not artifact["sha256_matches_manifest"] or artifact["issues"]:
            raise ValueError("distribution mapping or original inventory issue")
        path = Path(artifact["local_path"])
        if verify_containers and (path.stat().st_size != artifact["size_bytes"] or file_sha(path) != digest):
            raise ValueError("source container identity changed")
        row = {"distribution_id": artifact["artifact_id"], "source_sha256": digest,
               "source_path": str(path), "principal_image_ids": [i["id"] for i in chosen],
               "source_rehashed_now": verify_containers, "kind": artifact["kind"]}
        if artifact["kind"] == "apk_zip":
            entries = artifact["apk"]["entries"]
            native = [e for e in entries if e["category"] == "native_library"]
            excluded = [e for e in native if e.get("sha256") not in selected_shas]
            if any(not e.get("sha256") for e in native):
                raise ValueError("native occurrence lacks recorded digest")
            verified_headers = []
            if verify_containers:
                with zipfile.ZipFile(path) as archive:
                    by_name = {i.filename: i for i in archive.infolist()}
                    if len(by_name) != len(entries) or set(by_name) != {e["name"] for e in entries}:
                        raise ValueError("APK listing differs from preserved inventory")
                    for entry in entries:
                        z = by_name[entry["name"]]
                        if z.file_size != entry["size_bytes"] or f"{z.CRC:08x}" != entry["crc32"]:
                            raise ValueError("APK entry metadata mismatch")
                    for entry in native:
                        with archive.open(entry["name"]) as member:
                            head = member.read(64)
                        if len(head) < 20 or head[:4] != b"\x7fELF" or head[4] not in (1, 2) or head[5] != 1:
                            raise ValueError("native-library entry has unexpected ELF header")
                        kind, machine = struct.unpack_from("<HH", head, 16)
                        verified_headers.append({"path": entry["name"], "elf_bits": 32 if head[4] == 1 else 64,
                                                 "elf_type": kind, "elf_machine": machine})
            apk_other_digests.update(e["sha256"] for e in excluded)
            row.update(archive_member_count=len(entries), native_library_occurrences=len(native),
                       principal_native_occurrences=len(native) - len(excluded),
                       outside_principal_native_occurrences=len(excluded),
                       outside_native_by_abi=dict(Counter(e["abi"] for e in excluded)),
                       native_header_checks=verified_headers,
                       outside_native_members=[{"path": e["name"], "sha256": e["sha256"], "size_bytes": e["size_bytes"]} for e in excluded],
                       other_members=[{"path": e["name"], "category_in_original_inventory": e["category"],
                                       "size_bytes": e["size_bytes"], "recorded_sha256": e.get("sha256")}
                                      for e in entries if e["category"] != "native_library"])
        elif artifact["kind"] == "pe":
            observation = win_by_sha[digest]
            if observation["status"] != "valid-tree":
                raise ValueError("VFS inventory is not valid-tree")
            nodes = observation["nodes"]
            files = [n for n in nodes if "original_size" in n]
            main_names = set()
            extraction_proof = []
            for principal in chosen:
                if principal.get("derivation") == "exact-vfs-extraction":
                    manifest, mh = read_json(Path(principal["manifest_path"]), principal["manifest_sha256"])
                    if manifest["source"]["sha256"] != digest:
                        raise ValueError("VFS extraction source mismatch")
                    exact = [e for e in manifest["extracted"] if e["sha256"] == principal["target_sha256"]]
                    if len(exact) != 1:
                        raise ValueError("principal image absent from exact extraction")
                    main_names.add(exact[0]["relative_path"])
                    extraction_proof.append({"path": principal["manifest_path"], "sha256": mh})
            omitted = [n for n in files if n["relative_path"] not in main_names]
            categories = Counter()
            members = []
            for node in omitted:
                name = node["relative_path"]
                ext = PurePosixPath(name).suffix.lower()
                category = "dll-named-candidate" if ext == ".dll" else "exe-named-candidate" if ext == ".exe" else "other-file"
                categories[category] += 1
                if node["offset"] < 0 or node["offset"] + node["stored_size"] > artifact["size_bytes"]:
                    raise ValueError("VFS stored range outside source")
                members.append({"path": name, "classification": category, "uncompressed_size_declared": node["original_size"],
                                "stored_offset": node["offset"], "stored_size": node["stored_size"],
                                "content_sha256": None, "binary_format_verified": False})
            row.update(vfs_nodes=len(nodes), vfs_file_occurrences=len(files),
                       exact_main_vfs_members=len(main_names),
                       principal_placement=chosen[0].get("derivation"),
                       exact_main_extraction_proof=extraction_proof,
                       outside_principal_vfs_files=len(omitted), outside_vfs_categories=dict(categories),
                       outside_vfs_members=members,
                       wrapper_metric="separate from the 20 principal images; may appear in broader native export snapshots")
        elif artifact["kind"] == "dmg_udif":
            principal = chosen[0]
            manifest_path = Path(principal["extraction_manifest_path"])
            manifest, manifest_sha = read_json(manifest_path, principal["extraction_manifest_sha256"])
            if manifest["source"]["sha256"] != digest:
                raise ValueError("DMG extraction source mismatch")
            listing_path = manifest_path.parent / "archive-listing.txt"
            listing_bytes = listing_path.read_bytes()
            if len(listing_bytes) > 4 * 1024 * 1024:
                raise ValueError("DMG listing exceeds bound")
            listing = [r for r in parse_listing(listing_bytes.decode()) if r.get("Path") != str(path)]
            if len(listing) != manifest["archive_entries"]:
                raise ValueError("DMG listing count mismatch")
            if verify_containers:
                fresh = subprocess.run(["7z", "l", "-slt", "--", str(path)], capture_output=True,
                                       text=True, check=True, timeout=45)
                fresh_rows = [r for r in parse_listing(fresh.stdout) if r.get("Path") != str(path)]
                if fresh_rows != listing:
                    raise ValueError("current DMG listing differs from preserved listing")
            fs = [r for r in listing if "Folder" in r]
            regular = [r for r in fs if r.get("Folder") == "-" and r.get("Mode", "").startswith("-") and r.get("Alternate Stream") != "+"]
            other = [r for r in regular if r["Path"] != principal["archive_member"]]
            symlinks = [r for r in fs if r.get("Mode", "").startswith("l")]
            row.update(extraction_manifest={"path": str(manifest_path), "sha256": manifest_sha},
                       preserved_listing={"path": str(listing_path), "sha256": sha(listing_bytes)},
                       listing_reproduced_now=verify_containers, technical_listing_records=len(listing),
                       filesystem_entries=len(fs), regular_file_occurrences=len(regular), symlink_occurrences=len(symlinks),
                       original_selected_extraction_files=len(manifest["files"]),
                       outside_principal_regular_files=len(other), outside_regular_by_location=dict(Counter(file_group(r["Path"]) for r in other)),
                       outside_regular_files=[{"path": r["Path"], "size_bytes_declared": int(r["Size"]), "mode": r["Mode"],
                                               "location_group": file_group(r["Path"]), "content_format": "not-inspected-by-this-audit"} for r in other],
                       symlinks=[r["Path"] for r in symlinks])
        else:
            raise ValueError("unexpected distribution format")
        records.append(row)
    if len(records) != 15 or sum(len(r["principal_image_ids"]) for r in records) != 20:
        raise ValueError("distribution/principal universe reconciliation failed")
    return {"schema_version": 1, "analysis_date": "2026-12-05",
            "universe_sha256": universe_sha, "universe_scope": universe["scope"],
            "inputs": [{"path": str(corpus_path), "sha256": corpus_sha}, {"path": str(windows_path), "sha256": windows_sha}],
            "summary": {"distributions": len(records), "principal_images": len(images),
                        "apk_native_occurrences": sum(r.get("native_library_occurrences", 0) for r in records),
                        "apk_outside_principal_native_occurrences": sum(r.get("outside_principal_native_occurrences", 0) for r in records),
                        "apk_outside_principal_distinct_native_sha256": len(apk_other_digests),
                        "windows_outside_principal_vfs_files": sum(r.get("outside_principal_vfs_files", 0) for r in records),
                        "macos_outside_principal_regular_files": sum(r.get("outside_principal_regular_files", 0) for r in records)},
            "distributions": records,
            "whole_software_reconstruction_percent": None,
            "limitations": [
                "These are scope/occurrence counts, not function-discovery or semantic-completion denominators.",
                "Exclusion from the 20-image metric does not mean no prior targeted analysis exists for that component.",
                "Qt-like filenames, plugin directories and library suffixes do not prove authorship, upstream version, license or unmodified official-library identity.",
                "Windows VFS member contents and macOS dependency formats/hashes are not recovered by this audit; names and declared sizes remain distinct from content verification.",
                "Android library hashes come from the preserved fully hashed inventory; optional current reads verify container identity, listing and ELF headers, not fresh per-library full SHA-256.",
                "Repeated library occurrences are not distinct implementations; only the APK content hashes support the stated deduplication.",
                "Embedded QML/RCC/XML/firmware assets within selected native images are not semantically covered by counting decompiled native function bodies.",
                "DEX/JNI glue, wrapper/loader behavior, dependencies, dynamic loading, external OS/driver components and live behavior require separate scoped evidence.",
            ]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--universe", type=Path, required=True)
    parser.add_argument("--corpus", type=Path, required=True)
    parser.add_argument("--windows", type=Path, required=True)
    parser.add_argument("--verify-containers", action="store_true")
    args = parser.parse_args()
    universe, digest = read_json(args.universe)
    result = build(universe, digest, args.corpus, args.windows, args.verify_containers)
    result["script_sha256"] = file_sha(Path(__file__))
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
