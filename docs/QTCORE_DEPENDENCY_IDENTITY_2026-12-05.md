# Shipped QtCore identity and the Qt API references

**Checkpoint:** 2026-12-05. **Finding:** every selected QtCore in the 15
distributions reports **5.14.2 through its statically resolved `qVersion`
function**. The 20 dependency occurrences contain six distinct binaries.
None of these results relies on an unreferenced version string or on a
filename alone.

The selected official Qt 5.14.2 and 5.15.2 API implementations used by the
protocol analysis agree: nine QByteArray bodies are identical, and the
complete selected `QLowEnergyService` header and C++ source are identical.
The existing byte-array and `WriteMode` interpretations therefore require
no semantic correction because of this version-reference difference.

This establishes a **version reported by the delivered binary**. It does
not establish that any delivered library is an unmodified official Qt
build, nor that it is the library loaded during a particular execution.

## 1. Exact dependency groups

| Distribution scope | Dependency | Occurrences | SHA-256 |
|---|---|---:|---|
| Android V1.4, V1.5, V1.6 | ARM64 QtCore | 3 | `efd4c0c5ae076892358ec0fdf27144c69eaf08703150efc59af690e8e2dec58a` |
| Android V1.4, V1.5, V1.6 | ARM32 QtCore | 3 | `0b3e56ef3044df6c44b45ff9c8068d254bfa19f90618b42fd0825c9fe49ffcea` |
| Android V1.4 | x86 QtCore | 1 | `a8b8b15c127733d891b0aa1caeb57f08db16c9142ecc1a10473d2fa41a1f74ca` |
| Android V1.4 | x86-64 QtCore | 1 | `b0d988a62a54a1cda0d575ff3d7acaea7090063f19bc4a5990ee79bcdcde38f4` |
| All nine Windows distributions | `Qt5Core.dll` | 9 | `2af418a34f2076b05ee08dc4bedbe6eb7050bcb6b0658a3db2d5d4302af2db45` |
| macOS V1.4, V1.5, V1.6 | `QtCore.framework/Versions/5/QtCore` | 3 | `c1b2959f4e83b8edd3ef4726514c28961dcfedfac0a5e93c2278fb4715e16239` |

The Windows set comprises V1.1, V1.2, V1.3, V1.4 20240826, V1.5 20250511,
the three V1.6 distributions dated 20251014/20260806/20260912, and V1.7
20261029. The macOS distribution dates are 20241113, 20250511 and 20251014.

These are dependency-file occurrence counts. They happen to total 20;
they are a different population from the project's 20 principal
application images and do not change that metric or its denominator.
The identical ARM binaries across APK releases, identical Windows DLLs,
and identical macOS frameworks are exact file-level observations. The
applications and their other dependencies may still differ.

## 2. Symbol-to-string evidence

The [full evidence](../analysis-data/qtcore-identity-20261205.json) records
container paths/digests, exact member names, extraction paths and hashes,
format/machine fields, symbols, instructions and string offsets. The
following addresses are ELF virtual addresses, PE preferred virtual
addresses, or Mach-O preferred virtual addresses as indicated; no Ghidra
application-image bias is applied to these dependency libraries.

| Binary group | `qVersion` entry | Statically returned string address | Resolution |
|---|---:|---:|---|
| ELF ARM64 | `0xBC81C` | `0x2EC628` | ADRP + ADD into X0, then RET |
| ELF ARM32 Thumb | `0x9672C` (symbol value `0x9672D`) | `0x241ADC` | Literal load + architectural PC addition into R0, then BX LR |
| ELF x86 | `0x9F010` | `0x310CB4` | PIC call/pop, base addition and LEA into EAX |
| ELF x86-64 | `0xCB1B4` | `0x2F7C68` | RIP-relative LEA into RAX |
| PE32, preferred base `0x68A80000` | `0x68A95790` | `0x68E42B6D` | MOV EAX with immediate pointer, then RET |
| Mach-O x86-64 | `0x139F0` | `0x540EEC` | RIP-relative LEA into RAX, frame teardown and RET |

Each pointer maps to the bytes `35 2e 31 34 2e 32 00`, or the terminated
string `5.14.2`. The collector resolves every selected occurrence, even
when its complete-file digest repeats. Instructions after a return are
not treated as part of the return calculation; in particular, the ARM32
literal pool is not misinterpreted as executable instructions.

There is corroborating evidence:

- Android's exported `QLibraryInfo::version()` passes the components
  5, 14 and 2 in the architecture's observed calling sequence.
- Windows contains version-resource strings `FileVersion=5.14.2.0` and
  `ProductVersion=5.14.2.0`; its fixed resource fields agree.
- The macOS framework `Info.plist` has `CFBundleVersion=5.14.2` and
  `CFBundleShortVersionString=5.14`. Its Mach-O `LC_ID_DYLIB` declares
  current version 5.14.2 and compatibility version 5.14.0.
- The Windows and macOS `QLibraryInfo::version()` bodies also return the
  same compact constant `0x020E0507`. The version conclusion does not
  depend on decoding that internal representation.

The Windows company/product metadata and the framework identifier are
self-descriptions. They are retained as metadata, not signatures proving
authenticity or upstream provenance.

## 3. Extraction and reproducibility

Only the selected QtCore files were extracted, plus the three framework
Info.plist files. All 15 source containers were rehashed against the
hash-pinned corpus inventory. APK member digests were also checked against
the previously complete ZIP inventory. Windows used the existing reviewed
EVB reader with `--select Qt5Core.dll`, and its individual extraction
manifests record the source and container node. macOS used literal
regular-file selections from the existing 7-Zip listings, with no symlink
extraction or mounting.

The files are under
`/data/analysis/extracted/qtcore-identity-20261205/`. They remain analysis
artifacts on the analysis host; no dependency binaries are added to the
repository. Existing samples and earlier extraction results were not
modified. No library was executed, installed or loaded for inspection.

The [collector](../scripts/inspect_qtcore_dependencies.py) can reproduce
the work under account `rea` with a fresh extraction directory and a new
report filename:

```bash
python3 scripts/inspect_qtcore_dependencies.py \
  --corpus /data/analysis/reports/corpus-inventory-v2-20261204.json \
  --extraction-root /data/analysis/extracted/qtcore-identity-recheck \
  --output /data/analysis/reports/qtcore-identity-recheck.json
```

It uses the already reviewed EVB extractor, 7-Zip, pefile and Capstone.
Equal existing selected outputs may be verified; differing files are
rejected. The evidence JSON SHA-256 is
`6893a66ebb22d3a14eb71acea13418a49b009d6bea5d793e0866fd30229a6fc0`.

## 4. Consequences for the cited Qt API contracts

### QByteArray

The official `qt/qtbase` tag `v5.14.2` resolves to commit
`3a6d8df5219653b043bd642668cee193f563ec84`. It was compared with the already
used Qt 5.15.2 commit `40143c189b7c1bf3c2058b77d00ea5c4e3be8b28`.

The [separate source comparison](QT_QBYTEARRAY_API_VERSION_CHECK_2026-12-05.md)
and its [evidence](../analysis-data/qt-qbytearray-5_14_2-vs-5_15_2-20261205.json)
pin both complete C++/header blobs and compare nine selected bodies:
`replace(int,int,const QByteArray&)`, `remove(int,int)`,
`insert(int,const QByteArray&)`, the insertion helper, `prepend(char)`,
`append(char)`, `append(const QByteArray&)`, and the empty/copy constructors.
All nine are byte-for-byte identical between the two official source
versions. Consequently, the existing conclusions about the CAN prefix,
firmware footer append and configuration byte-array operations retain
their source-level support.

### QLowEnergyService::WriteMode

This API belongs to `qt/qtconnectivity`, a distinct repository and module:

| Official tag | Commit |
|---|---|
| `v5.14.2` | `b445ea4ff203fbcb5011adae0236dd028f11bc89` |
| `v5.15.2` | `ca6cc606d9fc0947ea6c27738a1ca8f12f3258ea` |

The entire `src/bluetooth/qlowenergyservice.h` file has the same Git blob
`a271547195339c2d3c474d749a808faff578cb0a` in both versions. The entire
`qlowenergyservice.cpp` file has the same blob
`2e6d1f9b0780299c04f1167a7f41384e2034d6cf`. Those full-file hashes were
recomputed after retrieval before comparing the enum.

The declarations remain `WriteWithResponse=0`, `WriteWithoutResponse=1`,
and `WriteSigned=2`. Thus the native Windows V1.7 argument **1** retains
the `WriteWithoutResponse` interpretation with either API reference.
This comparison does not establish a negotiated MTU or successful device
write. [Comparison evidence](../analysis-data/qt-writemode-5_14_2-vs-5_15_2-20261205.json)
and a [reproduction script](../scripts/compare_qt_writemode_api.py) are retained.

Primary sources: [5.14.2 header](https://github.com/qt/qtconnectivity/blob/b445ea4ff203fbcb5011adae0236dd028f11bc89/src/bluetooth/qlowenergyservice.h),
[5.14.2 implementation](https://github.com/qt/qtconnectivity/blob/b445ea4ff203fbcb5011adae0236dd028f11bc89/src/bluetooth/qlowenergyservice.cpp),
[5.15.2 header](https://github.com/qt/qtconnectivity/blob/ca6cc606d9fc0947ea6c27738a1ca8f12f3258ea/src/bluetooth/qlowenergyservice.h),
[5.15.2 implementation](https://github.com/qt/qtconnectivity/blob/ca6cc606d9fc0947ea6c27738a1ca8f12f3258ea/src/bluetooth/qlowenergyservice.cpp).

## 5. Remaining limits

QtCore has now been independently identified within every distribution.
Other modules, including QtBluetooth, have not been independently versioned
by this task. A QtCore version cannot substitute for that inspection.
The API source comparisons are useful without making that substitution:
their selected contracts agree at both explicit source versions.

Unknowns still include local Qt modifications, build flags, runtime library
resolution, platform backend behavior, complete dependency reconstruction
and device behavior. A matching version number is not an upstream binary
identity proof. No source-completion percentage or hardware-validation
claim is added by this result.
