# Nextcloud Software source inventory

**Verified snapshot: 4 December 2026.** The Flipsky ESC Tool subtree contains 76 entries at depth 5 without truncation. All **15 application distributions** were acquired through authenticated Nextcloud download links, checked against exact listed sizes and SHA-256, transferred to REA, and independently hashed again. Total source bytes: **679,786,643**.

Authoritative identities, original Nextcloud paths, acquisition timestamps and REA paths are in [the corpus manifest](../analysis-data/corpus-manifest-20261204.json). Detailed static metadata is restored from [the compressed inventory](../analysis-data/corpus-inventory-20261204.json.gz.b64); its integrity record is [here](../analysis-data/corpus-inventory-provenance-20261204.json). The originals were not changed.

## Acquired distributions

| Artifact ID | Size (bytes) | SHA-256 | Acquisition status |
|---|---:|---|---|
| `android-v1_4` | 85,801,054 | `81737802180f8e09b2fe71050c4ee307f0020c88d15d6117a5b2eb27e80e7a9f` | Acquired; transfer hash verified |
| `android-v1_5` | 43,087,806 | `35e6ec43fddd08071e7ec61fb4be5534cc6fc16ad9aaf431d3723eeda25dffc9` | Acquired; transfer hash verified |
| `android-v1_6` | 44,167,894 | `26404ff6467971ff7c0fedbe1f326c6b0ccb5722571b7309d9913818960b4d7e` | Acquired; transfer hash verified |
| `macos-v1_4-20241113` | 21,607,671 | `cbbe51f29e3f2736c3a38f4bd785b233e3d57fa5e98d020f576bf5a602d5d549` | Acquired; transfer hash verified |
| `macos-v1_5-20250511` | 23,026,010 | `96601fd43e3a4e6e735036a32c21d5bb1c0d635a98b2e5d4bb65d426518b212f` | Acquired; transfer hash verified |
| `macos-v1_6-20251014` | 23,527,248 | `eb183f54412df2d512f4fc350dcf113f0f80c737026c716045fa320cd36cfadd` | Acquired; transfer hash verified |
| `windows-v1_1` | 25,850,368 | `36933cdc24993ccc3386ea30540046b7c0eb4b915280b7d4720f239f072727fc` | Acquired; transfer hash verified |
| `windows-v1_2` | 28,235,776 | `646f54ec2a6c7b448920f9327d5bef248afdbe2de9b3c150c16e6df196776236` | Acquired; transfer hash verified |
| `windows-v1_3` | 28,941,312 | `a11061dd9ae9e1b4d6ad7680b0881e3fd4ca4609a9abb745137d93e12528fe72` | Acquired; transfer hash verified |
| `windows-v1_4-20240826` | 18,999,808 | `3c76e4cb9930583563eff1ab12179014a51e0509d49e93949ccb3f3a622f258f` | Acquired; transfer hash verified |
| `windows-v1_5-20250511` | 97,531,904 | `6aff4ac60b4d0ed872b23acb397f53c5942622948f8dbfcbd0bc2a2a919b73b4` | Acquired; transfer hash verified |
| `windows-v1_6-20251014` | 97,949,184 | `1dc93bd84f4dab1a3ee7b3946fa0522c78fc870227523d8d5fe6d6e187ea2b07` | Acquired; transfer hash verified |
| `windows-v1_6-20260806` | 44,867,072 | `94cfd851a5ccce38b8c42c9f154128e10fa2906ce9efc9cddfa39c4a00361a03` | Acquired; transfer hash verified |
| `windows-v1_6-20260912` | 45,582,336 | `051d57a776782ae8daaeaa45179f9b568f7e89b4a78ab8dd8e558ecd3e53b968` | Acquired; transfer hash verified |
| `windows-v1_7-20261029` | 50,611,200 | `dba48a24cf8a65c16e752037ffa93407c0ebf9fa39883d03180db35bce557b38` | Acquired; transfer hash verified |

These IDs distinguish nine Windows builds, three Android releases and three macOS packages. They are labels derived from source packaging; a filename date is not automatically an authoritative compilation timestamp. In particular, retain each extracted executable's own identity separately.

## Static intake results

- Nine PE32 x86 executables. Normal import tables expose 200 entries each under the reader's declared virtual-section mapping. This does not account for runtime-resolved or bundled-module imports.
- Three APKs. V1.4 has application libraries for ARM64, ARMv7, x86 and x86_64; V1.5 and V1.6 each have ARM64 and ARMv7. All eight selected application libraries were extracted to version/ABI-specific derived directories and hashed.
- Three UDIF DMGs. This container-level report recognizes their trailers; separate macOS analysis inspects the actual bundles and Mach-O files.
- The final triage returned exit status 0, with 15 matching source hashes/sizes and zero recorded inventory issues. This is container triage, not decompilation or semantic coverage.

See [reproducible corpus triage](CORPUS_STATIC_TRIAGE.md) for the exact parser scope, bounds, commands and the correction separating raw section bytes from mapped virtual extents.

## Other occurrences and product boundaries

The parent Software folder also contains a root-level `Flipsky_ESC_Tool_V1.7_20261029(1).exe`, outside the 15-distribution subtree. It was independently downloaded and hashed after transfer: its size and full SHA-256 are identical to the V1.7 build in the subtree (`dba48a24cf8a65c16e752037ffa93407c0ebf9fa39883d03180db35bce557b38`). It is therefore an additional source occurrence, not a sixteenth distinct distribution. See [the alias receipt](../analysis-data/corpus-source-aliases-20261204.json).

The `Flipsky TFT V2.0` and `VESC Protocol` directories remain separate source groups. The earlier parent-folder inventory recorded TFT firmware V2.0/V2.1 and a remote update tool. These are not treated as additional ESC Tool releases or substituted for ESC firmware.

## Analysis status

Acquisition is complete for the 15 listed distributions. Native exports, DEX reconstruction, resource comparisons, container unpacking and semantic evidence are tracked by their own reports. Earlier statements that these Windows V1.6 or Android artifacts were not staged are superseded by this verified snapshot. No acquisition percentage is presented as source-code reconstruction completeness.
