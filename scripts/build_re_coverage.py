"""Measure a pinned native-function inventory against a verified REA export.

This reports export coverage of one provider inventory, never original-source
recovery, whole-product readiness, or runtime/hardware correctness.  A complete
provider inventory may itself miss protected, generated or otherwise undiscovered
code.  latest_run.selected is diagnostic and is never a denominator.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

try:
    from .verify_decompile_index import verify, _address_key
except ImportError:  # Direct execution from scripts/.
    from verify_decompile_index import verify, _address_key


_SHA = re.compile(r"[0-9a-fA-F]{64}\Z")
_CLASSES = {"application", "third_party", "protector", "unknown"}


def _read_json(path: Path):
    raw = Path(path).read_bytes()
    return json.loads(raw), hashlib.sha256(raw).hexdigest()


def _fraction(numerator: int, denominator: int, reasons: list[str]) -> dict:
    return {
        "numerator": numerator,
        "denominator": denominator,
        "percent": round(100 * numerator / denominator, 6)
        if denominator and not reasons else None,
        "unavailable_reasons": reasons or (["empty-denominator"] if not denominator else []),
    }


def _refs(value) -> bool:
    return (isinstance(value, list) and bool(value)
            and all(isinstance(item, str) and item.strip() for item in value))


def build(inventory_path: Path, index_path: Path, ledger_path: Path | None = None) -> dict:
    """Return a deterministic report; any integrity/identity error blocks rates."""
    result = {
        "schema_version": 1,
        "metric": "verified-pseudocode-export-over-observed-native-inventory",
        "scope": "one-target-one-provider-one-analysis-profile",
        "target_sha256": None,
        "provider": None,
        "analysis_profile_digest": None,
        "inventory_sha256": None,
        "inventory_evidence_id": None,
        "inventory_complete_claim": False,
        "index_verification": verify(index_path),
        "inventory_counts": {},
        "export_fraction": None,
        "review": None,
        "issues": [],
        "whole_project_percent": None,
        "original_source_recovery": "not-claimed",
        "functional_equivalence": "unknown",
        "hardware_coverage": "not-measured-by-this-tool",
        "limitations": [
            "Inventory completeness is a provider-scoped claim, not proof that every source function exists in it.",
            "A hash-valid pseudocode file may contain bad instruction data or an incorrect decompilation.",
            "No semantic or behavioral equivalence is inferred from generated text.",
            "Library, protector and application ownership require explicit review evidence.",
        ],
    }
    issues = result["issues"]
    try:
        inventory, digest = _read_json(inventory_path)
    except (OSError, ValueError, UnicodeError):
        issues.append({"issue": "inventory-read-or-json-error"})
        return result
    result["inventory_sha256"] = digest
    if not isinstance(inventory, dict) or inventory.get("schema_version") != 1:
        issues.append({"issue": "invalid-inventory-schema"})
        return result
    if not isinstance(inventory.get("functions"), list):
        issues.append({"issue": "invalid-inventory-functions"})
        return result
    verification = result["index_verification"]
    for field in ("target_sha256", "provider", "analysis_profile_digest"):
        value = inventory.get(field)
        result[field] = value
        valid = isinstance(value, str) and bool(value.strip())
        if field == "provider" and isinstance(value, dict):
            valid = all(isinstance(value.get(key), str) and value[key].strip()
                        for key in ("id", "name", "version"))
        if field in {"target_sha256", "analysis_profile_digest"}:
            valid = valid and _SHA.fullmatch(value) is not None
        if not valid:
            issues.append({"issue": "invalid-inventory-identity", "field": field})
        elif value != verification.get(field):
            issues.append({"issue": "inventory-export-identity-mismatch", "field": field})
    evidence = inventory.get("evidence_id")
    if not isinstance(evidence, str) or not evidence.strip():
        issues.append({"issue": "missing-inventory-evidence"})
    result["inventory_evidence_id"] = evidence
    result["inventory_complete_claim"] = inventory.get("complete") is True
    if inventory.get("complete") is not True:
        issues.append({"issue": "incomplete-provider-inventory"})

    functions = {}
    for row_number, row in enumerate(inventory["functions"]):
        if not isinstance(row, dict) or not isinstance(row.get("address"), str) or not row["address"]:
            issues.append({"issue": "invalid-inventory-row", "row": row_number})
            continue
        key = _address_key(row["address"])
        if key in functions:
            issues.append({"issue": "duplicate-inventory-address", "address": row["address"]})
            continue
        functions[key] = row
        if not isinstance(row.get("is_external"), bool):
            issues.append({"issue": "unknown-external-classification", "address": row["address"]})

    internal = {key for key, row in functions.items() if row.get("is_external") is False}
    external = {key for key, row in functions.items() if row.get("is_external") is True}
    result["inventory_counts"] = {
        "rows": len(inventory["functions"]),
        "distinct_addresses": len(functions),
        "nonexternal_functions": len(internal),
        "external_functions": len(external),
        "unknown_external_classification": len(functions) - len(internal) - len(external),
        "nonexternal_thunks": sum(functions[key].get("is_thunk") is True for key in internal),
    }

    try:
        index, _ = _read_json(index_path)
    except (OSError, ValueError, UnicodeError):
        index = {}
    indexed = index.get("functions", []) if isinstance(index, dict) else []
    written = set()
    if isinstance(indexed, list):
        for row in indexed:
            if not isinstance(row, dict) or not isinstance(row.get("address"), str):
                continue  # The independent verifier already records malformed rows.
            key = _address_key(row["address"])
            if key not in functions:
                issues.append({"issue": "export-address-outside-inventory", "address": row["address"]})
                continue
            if row.get("status") == "written":
                if key not in internal:
                    issues.append({"issue": "written-non-native-address", "address": row["address"]})
                else:
                    written.add(key)
            elif row.get("status") == "external" and key not in external:
                issues.append({"issue": "external-status-conflicts-with-inventory", "address": row["address"]})
    if verification["issues"]:
        issues.append({"issue": "export-integrity-errors", "count": len(verification["issues"])})
    reasons = sorted({item["issue"] for item in issues})
    result["export_fraction"] = _fraction(len(written), len(internal), reasons)
    result["export_fraction"]["not_written_addresses"] = len(internal - written)
    result["export_fraction"]["scope"] = "all-nonexternal-functions-in-the-supplied-provider-inventory"
    result["export_fraction"]["numerator_is_hash_verified"] = not bool(verification["issues"])

    # Reviews can narrow ownership and document a contract; they cannot silently
    # exclude unknown functions from an application-wide semantic denominator.
    review = {
        "ledger_sha256": None,
        "classification_counts": {"application": 0, "third_party": 0, "protector": 0, "unknown": len(internal)},
        "documented_application_contracts": 0,
        "partial_application_contracts": 0,
        "reviewed_usable_exports": 0,
        "reviewed_unusable_exports": 0,
        "application_contract_fraction": _fraction(0, 0, ["no-review-ledger"]),
        "issues": [],
    }
    result["review"] = review
    if ledger_path is None:
        return result
    review_issues = review["issues"]
    try:
        ledger, ledger_hash = _read_json(ledger_path)
        review["ledger_sha256"] = ledger_hash
    except (OSError, ValueError, UnicodeError):
        review_issues.append({"issue": "ledger-read-or-json-error"})
        return result
    if (not isinstance(ledger, dict) or ledger.get("schema_version") != 1
            or not isinstance(ledger.get("functions"), list)):
        review_issues.append({"issue": "invalid-ledger-schema"})
        return result
    for field in ("target_sha256", "provider", "analysis_profile_digest"):
        if ledger.get(field) != result[field]:
            review_issues.append({"issue": "ledger-identity-mismatch", "field": field})

    classes = Counter({"unknown": len(internal)})
    seen = set()
    for row_number, row in enumerate(ledger["functions"]):
        if not isinstance(row, dict) or not isinstance(row.get("address"), str):
            review_issues.append({"issue": "invalid-ledger-row", "row": row_number})
            continue
        key = _address_key(row["address"])
        if key in seen:
            review_issues.append({"issue": "duplicate-ledger-address", "address": row["address"]})
            continue
        seen.add(key)
        if key not in internal:
            review_issues.append({"issue": "ledger-address-not-native", "address": row["address"]})
            continue
        classification = row.get("classification", "unknown")
        if not isinstance(classification, str) or classification not in _CLASSES:
            review_issues.append({"issue": "invalid-ownership-classification", "address": row["address"]})
            continue
        if classification != "unknown" and not _refs(row.get("ownership_evidence")):
            review_issues.append({"issue": "ownership-without-evidence", "address": row["address"]})
            continue
        classes["unknown"] -= 1
        classes[classification] += 1
        semantic = row.get("semantic_status", "unknown")
        if not isinstance(semantic, str) or semantic not in {"unknown", "partial", "documented"}:
            review_issues.append({"issue": "invalid-semantic-status", "address": row["address"]})
        elif semantic != "unknown":
            if (not _refs(row.get("semantic_evidence"))
                    or not isinstance(row.get("contract_id"), str) or not row["contract_id"].strip()):
                review_issues.append({"issue": "semantic-claim-without-contract-evidence", "address": row["address"]})
            elif classification == "application":
                field = "documented_application_contracts" if semantic == "documented" else "partial_application_contracts"
                review[field] += 1
        quality = row.get("pseudocode_quality", "unreviewed")
        if not isinstance(quality, str) or quality not in {"unreviewed", "usable", "unusable"}:
            review_issues.append({"issue": "invalid-quality-status", "address": row["address"]})
        elif quality != "unreviewed":
            if key not in written or not _refs(row.get("quality_evidence")):
                review_issues.append({"issue": "quality-claim-without-export-evidence", "address": row["address"]})
            else:
                review["reviewed_" + quality + "_exports"] += 1
    review["classification_counts"] = {key: classes[key] for key in sorted(_CLASSES)}
    semantic_reasons = sorted({item["issue"] for item in issues + review_issues})
    if classes["unknown"]:
        semantic_reasons.append("incomplete-ownership-classification")
    review["application_contract_fraction"] = _fraction(
        review["documented_application_contracts"], classes["application"], semantic_reasons)
    review["application_contract_fraction"]["scope"] = "reviewer-declared-function-contracts-not-complete-behavioral-equivalence"
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("index", type=Path)
    parser.add_argument("--ledger", type=Path)
    args = parser.parse_args()
    result = build(args.inventory, args.index, args.ledger)
    print(json.dumps(result, indent=2, sort_keys=True))
    raise SystemExit(1 if result["issues"] or (result.get("review") or {}).get("issues") else 0)


if __name__ == "__main__":
    main()
