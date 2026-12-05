"""Measure the bounded DA32 codec change against an exact parameter catalog.

Run as: python3 -m scripts.audit_da32_catalog --catalog ... --output ...
Rows count embedded profile entries, not unique parameters or hardware coverage.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import struct

from scripts.ftesc_da32 import Da32Error, encode_da32


def classify(value):
    number = float(value)
    if not math.isfinite(number):
        return "nonfinite"
    raw = struct.pack(">f", number)
    word = int.from_bytes(raw, "big")
    if (word & 0x7FFFFFFF) == 0:
        return "negative_zero" if word >> 31 else "positive_zero"
    return "subnormal" if ((word >> 23) & 255) == 0 else "normal"


def audit(path):
    data = path.read_bytes()
    catalog = json.loads(data)
    rows = [r for r in catalog["parameters"]
            if str(r.get("valType")) == "1" and str(r.get("valueTET")) == "9"]
    counts = {key: Counter() for key in ("value_dou", "minimum_dou", "maximum_dou")}
    failures = []
    different = []
    compared = 0
    for row in rows:
        for field in counts:
            value = row.get(field)
            if value is None or value == "":
                counts[field]["missing"] += 1
                continue
            try:
                counts[field][classify(value)] += 1
            except (TypeError, ValueError, OverflowError, struct.error):
                counts[field]["invalid_or_overflow"] += 1
        try:
            number = float(row["value_dou"])
            previous = struct.pack(">f", number)
            updated = encode_da32(number)
            compared += 1
            if previous != updated:
                different.append({"source_file": row["source_file"], "xml_id": row["xml_id"],
                                  "previous_hex": previous.hex(), "updated_hex": updated.hex()})
        except (KeyError, TypeError, ValueError, OverflowError, struct.error, Da32Error) as exc:
            failures.append({"source_file": row.get("source_file"), "xml_id": row.get("xml_id"),
                             "error": str(exc)})
    return {"schema_version": 1, "date": "2026-12-05",
            "catalog": {"path": str(path), "sha256": hashlib.sha256(data).hexdigest(), "size_bytes": len(data)},
            "all_catalog_rows": len(catalog["parameters"]), "da32_rows": len(rows),
            "classification_after_binary32_narrowing": {key: dict(value) for key, value in counts.items()},
            "initializers_compared": compared, "changed_initializers": different,
            "unsupported_initializers": failures,
            "limitations": ["Rows include repeated IDs across embedded profiles; this is not a hardware or unique-parameter denominator.",
                "Initializer agreement does not prove that every value inside the declared min/max interval is supported.",
                "This is an offline comparison with the previous struct.pack codec, not target-process execution."]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = audit(args.catalog)
    result["script_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    with args.output.open("x", encoding="utf-8") as out:
        json.dump(result, out, indent=2, sort_keys=True)
        out.write("\n")


if __name__ == "__main__":
    main()
