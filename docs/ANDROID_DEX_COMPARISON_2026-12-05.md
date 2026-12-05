# Android V1.4–V1.6 Java shell and DEX integrity comparison

## Scope and result

The three acquired Android distributions were re-read on 5 December 2026. Each contains one conventional root `classes.dex` member, 226,716 bytes, with **130 class definitions: 41 top-level descriptors and 89 nested descriptors**. The previously generated JADX 1.5.7 trees contain **41 Java files each**. All **123 recorded files** were re-hashed and match their acquisition/export records. The 1,771 method identifiers in each DEX include referenced methods; they are not an implemented-method denominator.

Here, the labels “top-level” and “nested” use a descriptor-name convention:
41 names contain no `$`, and 89 contain `$`. The script does not inspect
`InnerClass` or enclosing-class annotations, so these labels are not a
verified Java nesting classification.

The DEX files differ only in their header checksum/signature bytes and **one version-string byte at file offset 155154**. The rest of the exact DEX bytes are identical across the three pairs. After replacing only the exact, verified input path in a full-line JADX provenance comment, 40 of 41 reconstructed source files are byte-identical for each pair. The sole changed source is `org/qtproject/example/BuildConfig.java`, with version string 1.4, 1.5 or 1.6. This comparison does not imply equality of native libraries, QML, resources, firmware assets or runtime behavior.

Evidence: [DEX/output audit](../analysis-data/android-dex-audit-20261205.json), [REA package metadata](../analysis-data/android-package-metadata-20261205.json), and [reproducible script](../scripts/audit_android_dex_outputs.py). Original DEX and decompiled Java bodies stay on the analysis host.

## Exact DEX identities

| Distribution | DEX SHA-256 | Verified Java files |
|---|---|---:|
| Android V1.4 | `0fd23da8b52c72f21a430be44d5076092ff39117b46cbe782bbb7a0d978d4c91` | 41 |
| Android V1.5 | `20b2555470a6688165b919faa043c969b1c45e5cf0780b3a326799efd008f91b` | 41 |
| Android V1.6 | `380f0165335e01c17acebc154577bf5baa4aa7548279a76473fdca78d9086df1` | 41 |

The audit recomputes each whole-APK SHA-256 and verifies that the local DEX equals the exact ZIP member, before inspecting its declarations. It also checks the actual Java-file inventory and each recorded file size/hash. A mismatched acquisition digest blocks the audit.

## Header integrity observation

All three DEX members have a correct Adler-32 checksum but a **stored SHA-1 signature different from the recomputed signature**. This is present in the exact acquired APK members; this analysis did not repair or modify them. The cause remains unknown.

The calculations follow the primary [Android DEX header specification](https://source.android.com/docs/core/runtime/dex-format#header-item): Adler-32 covers bytes from offset 12 onward; SHA-1 covers bytes from offset 32 onward. The [DEX integrity constraints](https://source.android.com/docs/core/runtime/constraints) define the corresponding requirements. The script retains stored and computed values separately and continues bounded structural inspection; it does not certify these files as fully valid DEX. Header SHA-1 is also distinct from APK signing-certificate verification, which was not performed.

| Distribution | Stored SHA-1 | Recomputed SHA-1 | Adler-32 matches |
|---|---|---|---|
| V1.4 | `cbe7d41433bc52853bd9bc4fb9cb37a070e3fecf` | `da6f9eb38f2fc76858bdf17fc26670a2275d0903` | yes |
| V1.5 | `ce4a23ae1a57c78539eeabc9208b864ba384038e` | `83c6286fdecd53ddb6131f1c74575acf30830dc9` | yes |
| V1.6 | `5ac86cde3d1cfac8709a2243f7d600d93605fa90` | `5317838a17e8cb512a0aefb28b9ea89156b10b8f` | yes |

## Manifest and class declarations

Independent REA/JADX package inspection reports the same package `org.qtproject.example`, version code 1, minimum SDK 21 and target SDK 28. The version names are 1.4/1.5/1.6. Resource counts differ (290, 150 and 148), reinforcing that DEX similarity does not describe the whole application.

Each manifest declares the Qt activity and a service named `com.ftesc.VForegroundService`. That service's descriptor is **absent from the 130 class definitions in each inspected DEX**. This is a bounded declaration mismatch, not a claim about whether the service is launched, dynamically supplied or usable on a handset. No Android device was involved.

Full package evidence was exported by REA to `/data/analysis/reports/android-package-evidence-20261205.json` (six retained records). The public summary retains exact evidence IDs and artifact identities. The MCP resources were closed after export.

## Reproduction

Run under the analysis account with the already recorded DEX export report and unchanged files:

```sh
python scripts/audit_android_dex_outputs.py \
  /data/analysis/reports/android-dex-decompilation-20261204.json
```

The report's paths refer to their existing locations on the analysis host. The script is read-only and uses Python's standard library. Six focused tests cover stale-signature reporting without mutation, bounded table access, header size, nested-class counts, exact difference offsets, and preserving string literals/unlisted paths during provenance normalization.

This completes a reproducible comparison of these shipped Java shells. It does not claim complete source reconstruction or add a semantic-completion percentage.
