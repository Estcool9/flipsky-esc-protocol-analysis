#!/usr/bin/env python3
"""Package the bounded realtime UI evidence without rerunning native analysis.

The input is the full JSON produced by extract_realtime_ui_contract.py.
Outputs are a compact five-build map and deterministic gzip/base64 evidence.
Both outputs must be new files. No target, provider or external command runs.
"""
import argparse
import base64
import gzip
import hashlib
import json
from pathlib import Path


def digest(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", required=True, type=Path)
    parser.add_argument("--output-directory", required=True, type=Path)
    args = parser.parse_args()
    raw = args.evidence.read_bytes()
    full = json.loads(raw)
    require(full["native_provider_invocations"] == 0, "Unexpected provider use")
    require(full["target_execution"] is False, "Unexpected target execution")
    require(full["semantic_percent"] is None, "A semantic percentage is out of scope")
    images = full["images"]
    require(len(images) == 5, "Expected the fixed five-build scope")
    reference = next(x for x in images if x["id"] == "windows-v1_7-embedded-original")
    common = reference["normalized_contract"]
    common_sha = digest(json.dumps(common, sort_keys=True, ensure_ascii=False).encode())
    require(all(x["normalized_contract"] == common for x in images),
            "Partial contracts differ; do not silently publish a common contract")
    require(all(x["normalized_contract_sha256"] == common_sha for x in images),
            "Normalized contract hash mismatch")
    for key in ("unresolved_selected_calls", "unresolved_call_targets"):
        require(len({x["counts"][key] for x in images}) == 1,
                "Per-build unresolved counts differ")
    compressed = gzip.compress(raw, compresslevel=9, mtime=0)
    # Python 3.11/3.12 may inherit the zlib OS byte; 3.13 uses 255.
    # Canonicalize only that header byte so the published bytes are portable.
    require(compressed[:9] == bytes.fromhex("1f8b08000000000002"),
            "Unexpected deterministic gzip header")
    compressed = compressed[:9] + bytes([255]) + compressed[10:]
    encoded = base64.b64encode(compressed) + b"\n"
    proof_name = "realtime-ui-native-evidence-20261205.json.gz.b64"
    compact_name = "realtime-ui-contract-20261205.json"
    compact = {
        "schema_version": full["schema_version"],
        "snapshot_sha256": full["snapshot_sha256"],
        "script_sha256": full["script_sha256"],
        "scope": full["scope"],
        "native_provider_invocations": 0,
        "target_execution": False,
        "semantic_percent": None,
        "limitations": full["limitations"],
        "evidence": {
            "path": proof_name,
            "expanded_path": "realtime-ui-native-evidence-20261205.json",
            "expanded_sha256": digest(raw),
            "expanded_bytes": len(raw),
            "gzip_sha256": digest(compressed),
            "encoded_sha256": digest(encoded),
        },
        "common_recovered_contract": common,
        "common_contract_sha256": common_sha,
        "comparison_with_v1_7": full["comparison_with_v1_7"],
        "builds": [
            {key: x[key] for key in (
                "id", "target_path", "target_sha256", "index_path", "index_sha256",
                "setup", "translation", "counts", "normalized_contract_sha256"
            )} for x in images
        ],
        "unresolved": {
            "parent_hierarchy": "not reconstructed",
            "layout_ordering": "not reconstructed",
            "signal_slot_edges": "not reconstructed",
            "runtime_bindings": "not reconstructed",
            "per_build_unresolved_argument_calls": reference["counts"]["unresolved_selected_calls"],
            "per_build_unresolved_call_targets": reference["counts"]["unresolved_call_targets"],
            "constructor_class_unknown_objects": [
                x["object_name"] for x in reference["objects"]
                if x["constructor_class"] is None
            ],
        },
    }
    packed = json.dumps(compact, indent=2, ensure_ascii=False).encode() + b"\n"
    args.output_directory.mkdir(parents=True, exist_ok=True)
    outputs = [(compact_name, packed), (proof_name, encoded)]
    require(all(not (args.output_directory / name).exists() for name, _ in outputs),
            "Use a fresh output directory")
    for name, content in outputs:
        path = args.output_directory / name
        with path.open("xb") as handle:
            handle.write(content)
        print(json.dumps({"path": str(path), "bytes": len(content), "sha256": digest(content)}))


if __name__ == "__main__":
    main()
