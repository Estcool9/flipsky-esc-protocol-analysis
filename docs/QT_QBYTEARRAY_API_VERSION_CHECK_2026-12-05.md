# QByteArray API source check: Qt 5.14.2 and 5.15.2

## Result

The **nine selected source bodies are byte-for-byte identical** in the official Qt 5.14.2 and 5.15.2 sources. This closes the version-reference concern for the specific byte-array operations used to interpret the Windows CMD21/CMD22, CAN prefix and firmware footer call sites. It does not assert that the complete Qt versions or shipped DLLs are identical.

The selection covers the empty and copy constructors, `append(char)`, `append(const QByteArray&)`, `prepend(char)`, `remove(int,int)`, `insert(int,const QByteArray&)`, the latter's insertion helper and `replace(int,int,const QByteArray&)`. No protocol percentage is derived from this list.

## Source identity

| Source | Official commit | C++ Git blob | Header Git blob |
|---|---|---|---|
| Qt 5.14.2 | `3a6d8df5219653b043bd642668cee193f563ec84` | `e89caabdb0a99efb1fbad13ed59b54d61649f998` | `5d8ccbfb1a5be31544393258ddecf894fe9910b0` |
| Qt 5.15.2 | `40143c189b7c1bf3c2058b77d00ea5c4e3be8b28` | `9a72df58d36777236f1ce4141235ddf90df83bc5` | `f4c335ca93465e2021f8d0f53f29dabb76e0656e` |

The source files are `src/corelib/text/qbytearray.cpp` and `qbytearray.h` in `qt/qtbase`. The 5.14.2 commit was resolved directly from the official `v5.14.2` tag. The four complete files were retrieved through GitHub, and their Git blob hashes were recomputed before comparing method bodies.

Primary sources: [5.14.2 C++](https://github.com/qt/qtbase/blob/3a6d8df5219653b043bd642668cee193f563ec84/src/corelib/text/qbytearray.cpp), [5.14.2 header](https://github.com/qt/qtbase/blob/3a6d8df5219653b043bd642668cee193f563ec84/src/corelib/text/qbytearray.h), [5.15.2 C++](https://github.com/qt/qtbase/blob/40143c189b7c1bf3c2058b77d00ea5c4e3be8b28/src/corelib/text/qbytearray.cpp), [5.15.2 header](https://github.com/qt/qtbase/blob/40143c189b7c1bf3c2058b77d00ea5c4e3be8b28/src/corelib/text/qbytearray.h).

## Scope of the comparison

| Selected body | Qt 5.14.2 start line | Qt 5.15.2 start line | Result |
|---|---:|---:|---|
| `replace(int,int,const QByteArray&)` | 2247 | 2255 | Exact equality |
| `remove(int,int)` | 2223 | 2231 | Exact equality |
| `insert(int,const QByteArray&)` | 2115 | 2122 | Exact equality |
| `qbytearray_insert` | 2086 | 2093 | Exact equality |
| `prepend(char)` | 1949 | 1955 | Exact equality |
| `append(const QByteArray&)` | 1984 | 1990 | Exact equality |
| Empty constructor, header | 473 | 494 | Exact equality |
| `append(char)` | 2072 | 2079 | Exact equality |
| Copy constructor, header | 503 | 524 | Exact equality |

For `replace`, the second integer describes the destination segment to remove. The replacement array supplies its own full size. The observed `replace(1,16,argument)` on a one-byte destination and `replace(0,12,DATA)` on an empty destination consequently insert the entire source. The checked source implementations agree on these contracts in both versions.

The selected `prepend(char)` inserts one byte at offset zero, preserving the existing contents after it. Two calls with `canId` followed by `0x10` therefore produce `10 || canId || original`. `append(const QByteArray&)` copies the full supplied array after the existing contents, preserving embedded zero bytes. These are source-level API consequences, not measurements of a running sample or controller.

## Reproduction

The [comparison script](../scripts/compare_qt_qbytearray_api.py) accepts two local directories containing the official C++ and header files. It checks all four complete Git blob hashes, locates each selected definition, extracts from the signature through the closing brace, and compares those exact UTF-8 bytes.

```bash
python3 scripts/compare_qt_qbytearray_api.py \
  --qt514 /path/to/qt-5.14.2-source-files \
  --qt515 /path/to/qt-5.15.2-source-files \
  --output /tmp/qt-qbytearray-api-comparison.json
```

The generated [comparison evidence](../analysis-data/qt-qbytearray-5_14_2-vs-5_15_2-20261205.json) records the source identities, locations, byte counts and SHA-256 values for each selected body. Its SHA-256 is `757ece298e772da83449e2cdac4e87cd45f6d3c64939df387de499e77bf48b0f`.

The shipped libraries' exact build identity, linker resolution at runtime and controller acceptance remain separate questions. This comparison does not inspect `QLowEnergyService::WriteMode`; that enum belongs to the separate Qt Bluetooth source check.
