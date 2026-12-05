#!/usr/bin/env python3
"""Compare already-produced diagnostic audits; never reads or decompiles bodies.

Optional snapshot/chain/new-body inputs validate accounting and preserve provenance.
Output is deterministic. A monotonic diagnostic delta is necessary for this
preserved-output comparison, but is not proof of semantic correctness.
"""
import argparse
import hashlib
import json
from pathlib import Path

COUNTS = ("images", "written_files", "files_with_any_diagnostic",
          "files_with_WARNING_records", "warning_record_occurrences")
MAPS = ("category_files", "category_occurrences", "literal_occurrences")


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_bytes())


def require(condition, message):
    if not condition:
        raise ValueError(message)


def difference(before, after):
    result = {}
    for key in COUNTS:
        require(type(before[key]) is int and type(after[key]) is int,
                "Noninteger diagnostic counter")
        result[key] = after[key] - before[key]
        require(result[key] >= 0, "Decreasing count requires preservation review: " + key)
    for key in MAPS:
        require(set(before[key]) == set(after[key]), "Category set changed: " + key)
        result[key] = {k: after[key][k] - before[key][k] for k in before[key]}
        require(all(type(v) is int and v >= 0 for v in result[key].values()),
                "Decreasing category requires preservation review: " + key)
    return result


def compare(before_path, after_path, snapshot=None, chain=None, new_body_metadata=None):
    before, after = read(before_path), read(after_path)
    for key in ("schema_version", "scanner_spec_sha256", "universe_sha256", "collector_sha256"):
        require(before[key] == after[key], "Incomparable audit identity: " + key)
    require(before["schema_version"] == 1, "Unsupported audit schema")
    old = {r["id"]: r for r in before["images"]}
    new = {r["id"]: r for r in after["images"]}
    require(len(old) == len(before["images"]) and len(new) == len(after["images"]),
            "Duplicate image identity")
    require(set(old) == set(new), "Image cohort changed")
    require(set(before["groups"]) == set(after["groups"]), "Group cohort changed")
    images = []
    for identifier in sorted(old):
        a, b = old[identifier], new[identifier]
        for key in ("group", "target_sha256", "analysis_profile_digest"):
            require(a[key] == b[key], "Image identity/profile changed: " + identifier)
        delta = difference(a, b)
        require(b["freshly_read_and_hashed_files"] + b["reused_without_body_read_files"]
                == b["written_files"], "Body-observation accounting differs")
        if a["index_sha256"] != b["index_sha256"] or delta["written_files"]:
            images.append({"id": identifier, "group": b["group"],
                           "target_sha256": b["target_sha256"],
                           "analysis_profile_digest": b["analysis_profile_digest"],
                           "before_index_sha256": a["index_sha256"],
                           "after_index_sha256": b["index_sha256"],
                           "delta": delta})
    groups = {k: {"before": before["groups"][k], "after": after["groups"][k],
                  "delta": difference(before["groups"][k], after["groups"][k])}
              for k in before["groups"]}
    for name, group in after["groups"].items():
        rows = [r for r in new.values() if r["group"] == name]
        for key in COUNTS + ("freshly_read_and_hashed_files", "reused_without_body_read_files"):
            require(sum(r[key] for r in rows) == group[key], "Group counter mismatch: " + key)
        for key in MAPS:
            for marker in group[key]:
                require(sum(r[key][marker] for r in rows) == group[key][marker],
                        "Group category mismatch: " + marker)
    result = {
        "schema_version": 1,
        "before_audit_sha256": digest(before_path), "after_audit_sha256": digest(after_path),
        "before_snapshot_sha256": before["snapshot_sha256"],
        "after_snapshot_sha256": after["snapshot_sha256"],
        "scanner_spec_sha256": after["scanner_spec_sha256"],
        "universe_sha256": after["universe_sha256"],
        "groups": groups, "changed_images": images, "final_cache": after["cache"],
        "target_execution": False, "native_provider_invocations": 0,
        "semantic_coverage": "unknown",
        "limitations": [
            "This compares existing evidence only; it does not read or rehash pseudocode bodies.",
            "A reused diagnostic is an earlier observation tied to a body SHA, not a new physical read.",
            "Nondecreasing counters alone cannot prove preservation; use the separate preservation evidence.",
            "No marker does not establish correct code; diagnostic categories overlap and may match string literals."
        ]
    }
    if snapshot:
        require(digest(snapshot) == after["snapshot_sha256"], "Snapshot SHA mismatch")
        native = read(snapshot)
        source_rows = {r["id"]: r for r in native["images"]}
        require(set(source_rows) == set(new), "Native snapshot cohort differs")
        strict = {}
        for identifier, row in new.items():
            src = source_rows[identifier]
            for key in ("target_sha256", "index_sha256", "analysis_profile_digest"):
                require(src[key] == row[key], "Native snapshot identity differs: " + identifier)
            require(src["verified_written_files"] == row["written_files"], "Written total differs")
            name = row["group"]
            entry = strict.setdefault(name, {"strict_WARNING_colon_files": 0,
                                             "broad_diagnostic_files": 0})
            entry["strict_WARNING_colon_files"] += src["written_files_with_text_markers"].get("WARNING:", 0)
            entry["broad_diagnostic_files"] += row["files_with_any_diagnostic"]
        for entry in strict.values():
            entry["broad_minus_strict"] = entry["broad_diagnostic_files"] - entry["strict_WARNING_colon_files"]
        result["strict_pattern_comparison"] = strict
        result["strict_pattern_limit"] = ("The historical case-sensitive literal WARNING: and the broader "
            "case-insensitive rules are different counters; their difference is not proven additional defects.")
    if chain:
        proof = read(chain)
        require(proof["snapshot_chain_sha256"][0] == before["snapshot_sha256"] and
                proof["snapshot_chain_sha256"][-1] == after["snapshot_sha256"],
                "Preservation chain endpoints differ")
        require(proof["validated_transition_count"] == len(proof["transitions"]), "Transition count differs")
        result["preservation_evidence"] = {"sha256": digest(chain),
                                           "validated_transition_count": len(proof["transitions"]),
                                           "basis": proof["basis"]}
    if new_body_metadata:
        added = read(new_body_metadata)
        rows = added["new_bodies"]
        require(added["new_body_count"] == len(rows) == after["cache"]["new_classifications"],
                "New-body count differs")
        require(added["final_cache_sha256"] == after["cache"]["sha256"] and
                added["baseline_cache_sha256"] == after["cache"]["input_sha256"],
                "New-body cache identity differs")
        require(len({r["body_sha256"] for r in rows}) == len(rows), "Repeated new SHA")
        require(len({(r["image"], r["address"]) for r in rows}) == len(rows), "Repeated new reference")
        result["new_body_metadata"] = {
            "sha256": digest(new_body_metadata), "new_bodies": len(rows),
            "with_diagnostics": sum(any(v for v in r["diagnostics"].values()) for r in rows),
            "without_selected_diagnostics": sum(not any(r["diagnostics"].values()) for r in rows),
            "bad_instruction_or_halt": [
                {"image": r["image"], "address": r["address"], "body_sha256": r["body_sha256"],
                 "diagnostics": r["diagnostics"]}
                for r in rows if r["diagnostics"]["bad_instruction_or_halt"]]
        }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("--snapshot", type=Path)
    parser.add_argument("--preservation-chain", type=Path)
    parser.add_argument("--new-body-metadata", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = compare(args.before, args.after, args.snapshot, args.preservation_chain, args.new_body_metadata)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"output": str(args.output), "sha256": digest(args.output),
                      "new_classifications": output["final_cache"]["new_classifications"]}))


if __name__ == "__main__":
    main()
