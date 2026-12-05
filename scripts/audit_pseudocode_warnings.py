#!/usr/bin/env python3
"""Count literal pseudocode diagnostics without publishing body text.

Static reads only. Default mode rehashes every written file. A prior cache can
reuse classification by body SHA; --reuse-measured-diagnostics also skips reads
of cached bodies and explicitly reports that those bodies were not rehashed.
That option relies on the supplied snapshot's independent file measurement.
"""

import argparse
from collections import Counter
from datetime import datetime, timezone
import gzip
import hashlib
import io
import json
from pathlib import Path
import re


PATTERNS = {
    "bad_instruction": r"\bBad\s+instruction\b",
    "halt_baddata": r"\bhalt_baddata\s*\(",
    "unrecovered_jump_table": r"\bCould\s+not\s+recover\s+jump\s*table\b",
    "indirect_jump_as_call": r"\bTreating\s+indirect\s+jump\s+as\s+call\b",
    "unreachable_block": r"\b(?:Removing\s+)?unreachable\s+block\b",
}
REGEX = {key: re.compile(value, re.IGNORECASE) for key, value in PATTERNS.items()}
WARNING = re.compile(r"WARNING\s*:(.*?)(?=\*/|WARNING\s*:|\Z)", re.IGNORECASE | re.DOTALL)
SCANNER_SPEC = {"version": 1, "patterns": PATTERNS, "warning_record": WARNING.pattern,
                "encoding": "UTF-8 with replacement", "flags": "case-insensitive; warning records DOTALL"}
SCANNER_SHA = hashlib.sha256(json.dumps(SCANNER_SPEC, sort_keys=True).encode()).hexdigest()
CATEGORIES = ("bad_instruction_or_halt", "unrecovered_jump_table", "indirect_jump_as_call",
              "unreachable_block", "other_warning")
WRAPPERS = {"v16-20251014", "v16-20260806", "v16-20260912", "v17", "windows-v1_1",
            "windows-v1_2", "windows-v1_3", "windows-v1_4-20240826", "windows-v1_5-20250511"}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def analyze(raw):
    text = raw.decode("utf-8", errors="replace")
    counts = {key: len(rx.findall(text)) for key, rx in REGEX.items()}
    warnings = list(WARNING.finditer(text))
    counts["warning_records"] = len(warnings)
    counts["other_warning"] = sum(not any(rx.search(w.group(1)) for rx in REGEX.values()) for w in warnings)
    counts["bad_instruction_or_halt"] = counts["bad_instruction"] + counts["halt_baddata"]
    return {"bytes": len(raw), "counts": counts}


def zero():
    return {"images": 0, "written_files": 0, "files_with_any_diagnostic": 0,
            "files_with_WARNING_records": 0, "warning_record_occurrences": 0,
            "freshly_read_and_hashed_files": 0, "reused_without_body_read_files": 0,
            "category_files": dict.fromkeys(CATEGORIES, 0),
            "category_occurrences": dict.fromkeys(CATEGORIES, 0),
            "literal_occurrences": dict.fromkeys(PATTERNS, 0)}


def add(result, values, fresh):
    c = values["counts"]
    result["written_files"] += 1
    result["files_with_any_diagnostic"] += int(bool(c["warning_records"] or any(c[k] for k in CATEGORIES)))
    result["files_with_WARNING_records"] += int(c["warning_records"] > 0)
    result["warning_record_occurrences"] += c["warning_records"]
    result["freshly_read_and_hashed_files" if fresh else "reused_without_body_read_files"] += 1
    for k in CATEGORIES:
        result["category_files"][k] += int(c[k] > 0)
        result["category_occurrences"][k] += c[k]
    for k in PATTERNS:
        result["literal_occurrences"][k] += c[k]


def write_gzip(path, value):
    with path.open("xb") as raw:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as compressed:
            compressed.write(json.dumps(value, sort_keys=True, separators=(",", ":")).encode())


def audit(snapshot_path, universe_path, output, cache_path=None, reuse=False):
    snapshot_raw, universe_raw = snapshot_path.read_bytes(), universe_path.read_bytes()
    snapshot, universe = json.loads(snapshot_raw), json.loads(universe_raw)
    application = {row["target_sha256"] for row in universe["images"]}
    if len(application) != len(universe["images"]) or len(application) != 20:
        raise ValueError("Expected the explicit twenty-image principal application scope")
    rows = snapshot["images"]
    if len(rows) != 29 or len({r["target_sha256"] for r in rows}) != 29:
        raise ValueError("Expected 29 distinct target observations")
    if application - {r["target_sha256"] for r in rows}:
        raise ValueError("A principal application image has no snapshot observation")
    if {r["id"] for r in rows if r["target_sha256"] not in application} != WRAPPERS:
        raise ValueError("Unexpected non-application scope; classify it explicitly")
    cached, source_cache_sha = {}, None
    if cache_path:
        source_cache_sha = sha(cache_path.read_bytes())
        with gzip.open(cache_path, "rt") as stream:
            prior = json.load(stream)
        if prior["scanner_spec_sha256"] != SCANNER_SHA:
            raise ValueError("Prior cache uses different diagnostic rules")
        cached = prior["bodies"]
    if reuse and not cache_path:
        raise ValueError("Measured diagnostic reuse requires an explicit prior cache")
    output.mkdir(parents=True, exist_ok=False)
    groups = {name: zero() for name in ("principal_applications", "wrappers")}
    image_results, distinct_seen = [], set()
    reused_classifications, new_classifications = 0, 0
    manifest_path = output / "body-diagnostic-references.jsonl.gz"
    with manifest_path.open("xb") as mf:
        with gzip.GzipFile(filename="", fileobj=mf, mode="wb", mtime=0) as gz:
            with io.TextIOWrapper(gz, encoding="utf-8") as refs:
                for image in rows:
                    index_path = Path(image["index_path"])
                    raw = index_path.read_bytes()
                    if sha(raw) != image["index_sha256"]:
                        raise ValueError("Index digest changed: " + image["id"])
                    index = json.loads(raw)
                    if any(index[k] != image[k] for k in ("target_sha256", "analysis_profile_digest", "provider")):
                        raise ValueError("Index identity changed: " + image["id"])
                    if (image["issues"] or not image["index_matches_measurement_now"] or
                            Counter(r["status"] for r in index["functions"]) != image["status_counts"]):
                        raise ValueError("Unverified snapshot image: " + image["id"])
                    group = "principal_applications" if image["target_sha256"] in application else "wrappers"
                    stats = zero()
                    stats["images"] = 1
                    groups[group]["images"] += 1
                    seen_addresses, seen_files = set(), set()
                    for row in index["functions"]:
                        if row["status"] != "written":
                            continue
                        address, expected = row["address"], row["sha256"]
                        if not re.fullmatch(r"[0-9a-f]{64}", expected) or address in seen_addresses:
                            raise ValueError("Invalid or duplicated written identity")
                        seen_addresses.add(address)
                        relative = Path(row["relative_path"])
                        path = (index_path.parent / relative).resolve()
                        if relative.is_absolute() or not path.is_relative_to(index_path.parent.resolve()) or path in seen_files:
                            raise ValueError("Unsafe or reused output path")
                        seen_files.add(path)
                        fresh = not (reuse and expected in cached)
                        if fresh:
                            body = path.read_bytes()
                            if sha(body) != expected:
                                raise ValueError("Body digest changed: " + image["id"] + ":" + address)
                        if expected in cached:
                            values = cached[expected]
                            reused_classifications += 1
                        else:
                            values = cached[expected] = analyze(body)
                            new_classifications += 1
                        if fresh and values["bytes"] != len(body):
                            raise ValueError("Cache byte-count mismatch")
                        if any(not isinstance(v, int) or isinstance(v, bool) or v < 0 for v in values["counts"].values()):
                            raise ValueError("Invalid cached diagnostic count")
                        distinct_seen.add(expected)
                        add(stats, values, fresh)
                        add(groups[group], values, fresh)
                        refs.write(json.dumps({"image": image["id"], "address": address,
                                               "body_sha256": expected, "bytes": values["bytes"]}, separators=(",", ":")) + "\n")
                    if stats["written_files"] != image["verified_written_files"]:
                        raise ValueError("Written denominator changed: " + image["id"])
                    if sha(index_path.read_bytes()) != image["index_sha256"]:
                        raise ValueError("Index changed during diagnostic scan")
                    stats.update(id=image["id"], group=group, target_sha256=image["target_sha256"],
                                 index_path=str(index_path), index_sha256=image["index_sha256"],
                                 analysis_profile_digest=image["analysis_profile_digest"])
                    image_results.append(stats)
                    print(json.dumps({"image": image["id"], "files": stats["written_files"],
                                      "affected": stats["files_with_any_diagnostic"]}), flush=True)
    cache_output = output / "body-diagnostic-cache.json.gz"
    write_gzip(cache_output, {"schema_version": 1, "scanner_spec_sha256": SCANNER_SHA,
                             "source_snapshot_sha256": sha(snapshot_raw), "bodies": cached})
    result = {
        "schema_version": 1, "observed_at_utc": datetime.now(timezone.utc).isoformat(),
        "snapshot_path": str(snapshot_path), "snapshot_sha256": sha(snapshot_raw),
        "universe_path": str(universe_path), "universe_sha256": sha(universe_raw),
        "collector_sha256": sha(Path(__file__).read_bytes()),
        "scanner_spec": SCANNER_SPEC, "scanner_spec_sha256": SCANNER_SHA,
        "groups": groups, "images": image_results,
        "cache": {"input_sha256": source_cache_sha, "path": str(cache_output),
                  "sha256": sha(cache_output.read_bytes()), "distinct_body_hashes_in_snapshot": len(distinct_seen),
                  "new_classifications": new_classifications, "reused_classifications": reused_classifications,
                  "reuse_measured_diagnostics_without_read": reuse},
        "body_reference_manifest": {"path": str(manifest_path), "sha256": sha(manifest_path.read_bytes())},
        "semantic_coverage": "unknown", "target_execution": False,
        "limitations": [
            "Counts measure literal diagnostic strings, not correct or incorrect functions.",
            "File totals count image-specific outputs; identical SHA bodies can occur in several images.",
            "Categories overlap at file level and cannot be summed as unique faulty files.",
            "Bad-instruction/halt occurrences sum two distinct literal markers; one underlying failure may emit both.",
            "WARNING records run from each literal WARNING: through the next WARNING:, comment terminator or EOF.",
            "Patterns are case-insensitive text matches, not a C lexer; literals/comments can cause false positives and wording variants can be missed.",
            "Other WARNING means records not matching the five named literal patterns; it is not a severity ranking.",
            "Absent diagnostics do not establish accurate pseudocode, complete code discovery, source equivalence or hardware behavior.",
            "Cached diagnostic reuse is keyed by body SHA and rule hash; without-read reuse relies on prior diagnostics and the supplied independent snapshot measurement.",
        ],
    }
    report = output / "pseudocode-warning-audit.json"
    with report.open("x") as stream:
        stream.write(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"report": str(report), "sha256": sha(report.read_bytes()), "groups": groups,
                      "cache": result["cache"], "body_reference_manifest": result["body_reference_manifest"]}), flush=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, required=True)
    parser.add_argument("--universe", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--reuse-measured-diagnostics", action="store_true")
    args = parser.parse_args()
    audit(args.snapshot, args.universe, args.output_dir, args.cache, args.reuse_measured_diagnostics)


if __name__ == "__main__":
    main()
