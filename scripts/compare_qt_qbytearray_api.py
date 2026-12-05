#!/usr/bin/env python3
"""Compare nine selected QByteArray bodies in two pinned official Qt sources.

Each input directory must contain qbytearray.cpp and qbytearray.h fetched from
src/corelib/text at the pinned commit. Complete Git blob hashes are checked
before extracting the specified bodies. No source download or code execution.
"""

import argparse
import hashlib
import json
import re
from pathlib import Path


SOURCES = {
    "5.14.2": ("3a6d8df5219653b043bd642668cee193f563ec84", {
        "qbytearray.cpp": "e89caabdb0a99efb1fbad13ed59b54d61649f998",
        "qbytearray.h": "5d8ccbfb1a5be31544393258ddecf894fe9910b0",
    }),
    "5.15.2": ("40143c189b7c1bf3c2058b77d00ea5c4e3be8b28", {
        "qbytearray.cpp": "9a72df58d36777236f1ce4141235ddf90df83bc5",
        "qbytearray.h": "f4c335ca93465e2021f8d0f53f29dabb76e0656e",
    }),
}
METHODS = [
    ("qbytearray.cpp", "QByteArray &QByteArray::replace(int pos, int len, const QByteArray &after)"),
    ("qbytearray.cpp", "QByteArray &QByteArray::remove(int pos, int len)"),
    ("qbytearray.cpp", "QByteArray &QByteArray::insert(int i, const QByteArray &ba)"),
    ("qbytearray.cpp", "static inline QByteArray &qbytearray_insert("),
    ("qbytearray.cpp", "QByteArray &QByteArray::prepend(char ch)"),
    ("qbytearray.cpp", "QByteArray &QByteArray::append(const QByteArray &ba)"),
    ("qbytearray.h", "inline QByteArray::QByteArray()"),
    ("qbytearray.cpp", "QByteArray& QByteArray::append(char ch)"),
    ("qbytearray.h", "inline QByteArray::QByteArray(const QByteArray &a)"),
]


def extract_body(text, signature):
    # These pinned, short bodies contain no braces inside literals/comments.
    matches = list(re.finditer("^" + re.escape(signature), text, re.MULTILINE))
    if len(matches) != 1:
        raise ValueError("Missing or ambiguous source method: " + signature)
    start = matches[0].start()
    begin = text.index("{", start)
    depth, end = 1, begin + 1
    while depth and end < len(text):
        depth += (text[end] == "{") - (text[end] == "}")
        end += 1
    if depth:
        raise ValueError("Unbalanced selected source method")
    body = text[start:end].encode("utf-8")
    return body, {
        "start_line": text[:start].count("\n") + 1,
        "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest(),
    }


def compare(paths):
    source, versions = {}, []
    for version, root in paths.items():
        commit, expected = SOURCES[version]
        files = []
        for name, blob in expected.items():
            raw = (root / name).read_bytes()
            actual = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
            if actual != blob:
                raise ValueError("Official source blob mismatch: " + version + "/" + name)
            source[version, name] = raw.decode("utf-8")
            files.append({"path": "src/corelib/text/" + name, "git_blob": blob})
        versions.append({"version": version, "tag": "v" + version,
                         "commit": commit, "files": files})
    comparisons = []
    for name, signature in METHODS:
        before, left = extract_body(source["5.14.2", name], signature)
        after, right = extract_body(source["5.15.2", name], signature)
        comparisons.append({"file": name.rsplit(".", 1)[1], "signature": signature,
                            "older": left, "newer": right, "exact_equal": before == after})
    return {
        "schema_version": 1, "observed_date": "2026-12-05", "repository": "qt/qtbase",
        "versions": versions, "comparisons": comparisons,
        "limits": ["Selected function-body source equality only; not whole-Qt equivalence.",
                   "Does not establish the packaged Qt DLL build identity or execute its imports.",
                   "No hardware or authentication outcome follows from these API contracts."],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--qt514", type=Path, required=True)
    parser.add_argument("--qt515", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = compare({"5.14.2": args.qt514, "5.15.2": args.qt515})
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"output": str(args.output), "selected_bodies": len(result["comparisons"]),
                      "exact_equal": sum(row["exact_equal"] for row in result["comparisons"]),
                      "sha256": hashlib.sha256(args.output.read_bytes()).hexdigest()}))


if __name__ == "__main__":
    main()
