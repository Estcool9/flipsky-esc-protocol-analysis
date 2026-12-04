"""Compare defined dynamic ELF function names across architectures.

Requires GNU readelf and c++filt. Matching names are candidates for semantic
comparison, not proof of identical implementations.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess


def inventory(path: Path) -> dict:
    text = subprocess.check_output(["readelf", "--dyn-syms", "-W", str(path.resolve())], text=True)
    symbols = {}
    for line in text.splitlines():
        p = line.split()
        if len(p) >= 8 and p[0].endswith(":") and p[3] == "FUNC" and p[6] != "UND" and p[4] in ("GLOBAL", "WEAK"):
            # GNU readelf switches large symbol sizes to hexadecimal notation.
            size = int(p[2], 16 if p[2].lower().startswith("0x") else 10)
            symbols.setdefault(p[7], []).append({"value": p[1], "size": size, "binding": p[4]})
    return symbols


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("left", type=Path)
    parser.add_argument("right", type=Path)
    args = parser.parse_args()
    left, right = inventory(args.left), inventory(args.right)
    common = sorted(left.keys() & right.keys())
    demangled = subprocess.check_output(["c++filt"], input="\n".join(common) + "\n", text=True).splitlines() if common else []
    print(json.dumps({
        "left": {"name": args.left.name, "sha256": hashlib.sha256(args.left.read_bytes()).hexdigest(), "unique_names": len(left)},
        "right": {"name": args.right.name, "sha256": hashlib.sha256(args.right.read_bytes()).hexdigest(), "unique_names": len(right)},
        "common_count": len(common),
        "only_left": sorted(left.keys() - right.keys()),
        "only_right": sorted(right.keys() - left.keys()),
        "candidate_matches": [{"symbol": name, "demangled": pretty, "left": left[name], "right": right[name]} for name, pretty in zip(common, demangled)],
        "semantic_equivalence": "not-established",
    }, indent=2))


if __name__ == "__main__":
    main()
