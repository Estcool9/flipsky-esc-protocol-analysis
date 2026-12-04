"""Extract bounded compressed XML privately and compare public profile metadata.

Uses the repository's existing scanner and ValueSetups parser. Samples are never
executed. New output directories/files are required; original bytes are preserved.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

from scripts.ftesc_profiles import ProfileError, parse_profile
from scripts.scan_compressed_xml import scan_zlib_xml, write_results

MAX_INPUT = 128 * 1024**2
MAX_XML = 4 * 1024**2
MAX_RESOURCES = 256
MAX_EXTRACTED = 128 * 1024**2


def canonical_hash(value) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                                     separators=(",", ":")).encode()).hexdigest()


def element_metadata(element: ET.Element) -> dict:
    """Preserve repeated/nested fields, attributes and order, ignoring spacing."""
    return {"tag": element.tag, "attributes": dict(element.attrib),
            "text": (element.text or "").strip(), "tail": (element.tail or "").strip(),
            "children": [element_metadata(child) for child in element]}


def parameter_fields(element: ET.Element) -> dict:
    fields = {"$attributes": dict(element.attrib), "$text": (element.text or "").strip(),
              "$field_order": [child.tag for child in element]}
    for child in element:
        fields.setdefault(child.tag, []).append(element_metadata(child))
    return fields


def summarize_profile(path: Path) -> tuple[dict, dict]:
    profile = parse_profile(path)
    all_values = profile["ordered_parameters"] + profile["omitted_parameters"]
    types = {p["xml_id"]: p["valType"] for p in all_values}
    sequence = [p["xml_id"] for p in profile["ordered_parameters"]]
    root = ET.fromstring(path.read_bytes())
    values = root.find("Values")
    fields = {element.tag: parameter_fields(element) for element in values}
    enum_labels = {element.tag: [(child.text or "").strip() for child in element.findall("elistName")]
                   for element in values if element.findall("elistName")}
    texts = list(root.itertext()) + [str(e.tag) for e in root.iter()]
    texts += [v for e in root.iter() for v in e.attrib.values()]
    marker = bool(re.search(r"top[\s_-]*flow", "\n".join(texts), re.I))
    return {"family_heuristic": profile["family"], "value_count": profile["value_count"],
            "sequence_count": profile["sequence_count"], "omitted_count": profile["omitted_count"],
            "values_order_matches_sequence": profile["values_order_matches_sequence"],
            "ordered_ids": sequence, "omitted_ids": [p["xml_id"] for p in profile["omitted_parameters"]],
            "id_types": types, "sequence_sha256": canonical_hash(sequence),
            "ordered_id_types_sha256": canonical_hash([[key, types[key]] for key in sequence]),
            "all_fields_sha256": canonical_hash(fields),
            "metadata_format": "ordered-xml-fields-v2", "ordered_enum_labels": enum_labels,
            "topflow_text_marker": marker}, fields


def profile_delta(left: dict, right: dict, left_fields: dict, right_fields: dict) -> dict:
    a, b = left["id_types"], right["id_types"]
    common = a.keys() & b.keys()
    common_order_left = [x for x in left["ordered_ids"] if x in right["ordered_ids"]]
    common_order_right = [x for x in right["ordered_ids"] if x in left["ordered_ids"]]
    return {"ids_added": sorted(b.keys() - a.keys()), "ids_removed": sorted(a.keys() - b.keys()),
            "type_changes": [{"id": key, "left": a[key], "right": b[key]} for key in sorted(common) if a[key] != b[key]],
            "ordered_ids_equal": left["ordered_ids"] == right["ordered_ids"],
            "relative_common_order_equal": common_order_left == common_order_right,
            "omitted_added": sorted(set(right["omitted_ids"]) - set(left["omitted_ids"])),
            "omitted_removed": sorted(set(left["omitted_ids"]) - set(right["omitted_ids"])),
            "metadata_fields_changed": {key: [f for f in sorted(left_fields[key].keys() | right_fields[key].keys())
                                                if left_fields[key].get(f) != right_fields[key].get(f)]
                                        for key in sorted(common) if left_fields[key] != right_fields[key]}}


def compare_versions(left: dict, right: dict, resources: dict, private_fields: dict) -> dict:
    a = {x["sha256"] for x in left["resources"] if "profile" in resources[x["sha256"]]}
    b = {x["sha256"] for x in right["resources"] if "profile" in resources[x["sha256"]]}
    schemas_a = {resources[x]["profile"]["ordered_id_types_sha256"] for x in a}
    schemas_b = {resources[x]["profile"]["ordered_id_types_sha256"] for x in b}
    changes = []
    for digest in sorted(b - a):
        target = resources[digest]["profile"]
        candidates = []
        for old in sorted(a):
            previous = resources[old]["profile"]
            if previous["family_heuristic"] != target["family_heuristic"]:
                continue
            ids_left, ids_right = set(previous["id_types"]), set(target["id_types"])
            overlap = len(ids_left & ids_right) / max(1, len(ids_left | ids_right))
            if overlap < 0.5:
                continue
            score = (overlap, previous["ordered_id_types_sha256"] == target["ordered_id_types_sha256"])
            candidates.append((score, old))
        best = max((x[0] for x in candidates), default=None)
        tied = [old for score, old in candidates if score == best]
        changes.append({"new_resource_sha256": digest, "family_heuristic": target["family_heuristic"],
                        "candidate_count": len(tied), "candidate_selection": "maximum ID-set overlap, then exact ordered ID/type schema; not model identity",
                        "previous_candidates": [{"resource_sha256": old,
                            "delta": profile_delta(resources[old]["profile"], target, private_fields[old], private_fields[digest])}
                            for old in tied]})
    return {"left": left["artifact_id"], "right": right["artifact_id"],
            "shared_profile_sha256": sorted(a & b), "only_left_profile_sha256": sorted(a - b),
            "only_right_profile_sha256": sorted(b - a),
            "shared_ordered_schema_count": len(schemas_a & schemas_b),
            "new_ordered_schema_sha256": sorted(schemas_b - schemas_a), "new_profile_candidates": changes}


def analyze(manifest: Path, extract_root: Path) -> dict:
    manifest_bytes = manifest.read_bytes()
    source = json.loads(manifest_bytes)
    artifacts = source["artifacts"] if isinstance(source, dict) else source
    ids = [row["artifact_id"] for row in artifacts]
    if len(set(ids)) != len(ids) or any(not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", x) for x in ids):
        raise ValueError("unsafe-or-duplicate-artifact-id")
    extract_root.mkdir(parents=True, exist_ok=False)
    versions, resources, private_fields = [], {}, {}
    for row in artifacts:
        path = Path(row["local_path"])
        record = {"artifact_id": row["artifact_id"], "source_name": path.name,
                  "expected_sha256": row["sha256"], "resources": [], "issues": []}
        versions.append(record)
        try:
            if path.stat().st_size > MAX_INPUT:
                raise ValueError("input-size-limit")
            data = path.read_bytes()
            digest = hashlib.sha256(data).hexdigest()
            record.update(sha256=digest, size_bytes=len(data))
            if digest != row["sha256"] or len(data) != row["size_bytes"]:
                raise ValueError("source-identity-mismatch")
            scan = scan_zlib_xml(data, max_output_size=MAX_XML)
            if len(scan.unique_xml) > MAX_RESOURCES or sum(x.uncompressed_size for x in scan.unique_xml) > MAX_EXTRACTED:
                raise ValueError("extracted-resource-limit")
            directory = extract_root / row["artifact_id"]
            directory.mkdir()
            write_results(scan, directory, data)
            record.update(candidate_headers=scan.candidate_headers,
                          completed_zlib_streams=scan.completed_zlib_streams,
                          xml_stream_count=len(scan.xml_streams), unique_xml_count=len(scan.unique_xml))
            for i, item in enumerate(scan.unique_xml, 1):
                name = f"resource_{i:02d}_{item.offset:08x}.xml"
                occurrence = {"sha256": item.sha256, "offset": item.offset, "file": name,
                              "qcompress_prefix_matches": item.qcompress_prefix_matches}
                record["resources"].append(occurrence)
                if item.sha256 not in resources:
                    metadata = {"sha256": item.sha256, "root_tag": item.root_tag,
                                "uncompressed_size": item.uncompressed_size}
                    resources[item.sha256] = metadata
                    try:
                        metadata["profile"], private_fields[item.sha256] = summarize_profile(directory / name)
                    except (ProfileError, ET.ParseError) as exc:
                        metadata["profile_parse_issue"] = str(exc)
            record["family_counts"] = dict(sorted(Counter(resources[x["sha256"]]["profile"]["family_heuristic"]
                for x in record["resources"] if "profile" in resources[x["sha256"]]).items()))
            record["profile_count"] = sum(record["family_counts"].values())
            print(json.dumps({"artifact_id": row["artifact_id"], "profiles": record["profile_count"],
                              "unique_xml": record["unique_xml_count"], "families": record["family_counts"]}), flush=True, file=sys.stderr)
        except (OSError, ValueError, RuntimeError) as exc:
            record["issues"].append(str(exc))
    comparisons = [compare_versions(a, b, resources, private_fields) for a, b in zip(versions, versions[1:])
                   if not a["issues"] and not b["issues"]]
    schema_groups = defaultdict(list)
    for digest, resource in resources.items():
        if "profile" in resource:
            schema_groups[resource["profile"]["ordered_id_types_sha256"]].append(digest)
    return {"schema_version": 2, "metadata_format": "ordered-xml-fields-v2",
            "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
            "tool_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "scanner_sha256": hashlib.sha256(Path(__file__).with_name("scan_compressed_xml.py").read_bytes()).hexdigest(),
            "profile_parser_sha256": hashlib.sha256(Path(__file__).with_name("ftesc_profiles.py").read_bytes()).hexdigest(),
            "limits": {"max_input_bytes": MAX_INPUT, "max_xml_bytes": MAX_XML,
                       "max_unique_xml_per_binary": MAX_RESOURCES, "max_extracted_bytes_per_binary": MAX_EXTRACTED},
            "versions": versions, "resources": resources, "ordered_schema_groups": dict(sorted(schema_groups.items())),
            "adjacent_comparisons": comparisons,
            "limitations": ["Scanner detects unprotected zlib streams beginning with 0x78; zero matches do not establish absence.",
                            "Family labels are existing field-name heuristics, not hardware/model binding.",
                            "Equal raw XML proves byte identity only; equal ordered ID/type schema does not prove equal ranges, defaults or device compatibility.",
                            "A TopFlow text marker is recorded only within parsed XML; no marker does not exclude an unlabeled/protected TopFlow profile.",
                            "Raw extracted XML remains in private derived directories and is not included in this report."]}


def reparse_extracted(manifest: Path, extract_root: Path, previous_report: Path) -> dict:
    """Rebuild metadata from hash-verified XML without rescanning large binaries."""
    previous_bytes = previous_report.read_bytes()
    report = json.loads(previous_bytes)
    manifest_bytes = manifest.read_bytes()
    if hashlib.sha256(manifest_bytes).hexdigest() != report["manifest_sha256"]:
        raise ValueError("previous-report-manifest-mismatch")
    source = json.loads(manifest_bytes)
    rows = source["artifacts"] if isinstance(source, dict) else source
    by_id = {row["artifact_id"]: row for row in rows}
    if len(by_id) != len(rows) or set(by_id) != {v["artifact_id"] for v in report["versions"]}:
        raise ValueError("previous-report-version-set-mismatch")
    root = extract_root.resolve(strict=True)
    resources, private_fields, verified = {}, {}, 0
    for version in report["versions"]:
        identity = version["artifact_id"]
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", identity):
            raise ValueError("unsafe-artifact-id")
        expected = by_id[identity]
        if (version["issues"] or version.get("sha256") != expected["sha256"] or
                version.get("size_bytes") != expected["size_bytes"]):
            raise ValueError("previous-report-source-identity-mismatch")
        directory = (root / identity).resolve(strict=True)
        if not directory.is_relative_to(root):
            raise ValueError("extracted-directory-outside-root")
        for occurrence in version["resources"]:
            path = (directory / occurrence["file"]).resolve(strict=True)
            if not path.is_relative_to(directory) or path.stat().st_size > MAX_XML:
                raise ValueError("invalid-extracted-resource-path-or-size")
            digest = occurrence["sha256"]
            raw = path.read_bytes()
            if hashlib.sha256(raw).hexdigest() != digest:
                raise ValueError("extracted-resource-hash-mismatch")
            verified += 1
            if digest not in resources:
                metadata = {"sha256": digest, "root_tag": ET.fromstring(raw).tag,
                            "uncompressed_size": len(raw)}
                resources[digest] = metadata
                try:
                    metadata["profile"], private_fields[digest] = summarize_profile(path)
                except (ProfileError, ET.ParseError) as exc:
                    metadata["profile_parse_issue"] = str(exc)
        version["family_counts"] = dict(sorted(Counter(resources[x["sha256"]]["profile"]["family_heuristic"]
            for x in version["resources"] if "profile" in resources[x["sha256"]]).items()))
        version["profile_count"] = sum(version["family_counts"].values())
    report["schema_version"] = 2
    report["metadata_format"] = "ordered-xml-fields-v2"
    report["tool_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    report["profile_parser_sha256"] = hashlib.sha256(Path(__file__).with_name("ftesc_profiles.py").read_bytes()).hexdigest()
    report["resources"] = resources
    report["adjacent_comparisons"] = [compare_versions(a, b, resources, private_fields)
                                       for a, b in zip(report["versions"], report["versions"][1:])]
    groups = defaultdict(list)
    for digest, resource in resources.items():
        if "profile" in resource:
            groups[resource["profile"]["ordered_id_types_sha256"]].append(digest)
    report["ordered_schema_groups"] = dict(sorted(groups.items()))
    report["metadata_reparse"] = {
        "previous_report_sha256": hashlib.sha256(previous_bytes).hexdigest(),
        "verified_xml_occurrences": verified,
        "extraction_root": str(root),
        "method": "Reparse retained XML with exact content hashes; original binary scan evidence retained",
        "source_binaries_rehashed_in_this_step": False,
    }
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--extract-root", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--reparse-existing-report", type=Path,
                        help="Reuse an earlier verified scan and hash-check its extracted XML")
    args = parser.parse_args()
    if args.report.exists():
        parser.error("report already exists")
    report = (reparse_extracted(args.manifest, args.extract_root, args.reparse_existing_report)
              if args.reparse_existing_report else analyze(args.manifest, args.extract_root))
    with args.report.open("x", encoding="utf-8") as output:
        json.dump(report, output, ensure_ascii=False, indent=2)
        output.write("\n")
    return 1 if any(x["issues"] for x in report["versions"]) else 0


if __name__ == "__main__":
    raise SystemExit(main())
