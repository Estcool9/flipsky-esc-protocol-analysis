# Reverse engineering baseline — 2026-12-04

Baseline Git commit: `4a05f37ebd9bf56de2355963198774969732d119`. Fresh clone, restored payloads, `python3 -m unittest discover -s tests -q`: 177 passed in 0.655 s; compileall passed. Existing local checkout was older and had an uncommitted checkpoint edit; left untouched.

## Observed artifacts

Nextcloud lists V1.1–V1.7 directories; the REA host currently stages four Windows builds and one Android APK. V1.4 and V1.5 Windows binaries are inventoried in ARTIFACT_INVENTORY.md but were not present in the inspected staging directories. V1.1–V1.3 contents still need inventory. Recomputed SHA-256 for all five staged artifacts; all four Windows hashes match ARTIFACT_INVENTORY.md. Android APK (44,167,894 bytes): `26404ff6467971ff7c0fedbe1f326c6b0ccb5722571b7309d9913818960b4d7e`. Both ARM32 and ARM64 application libraries and extracted QML resources are present. Rizin 0.9.1 verified; Ghidra 12.2 directory present.

## New cross-build .text comparison

Read PE section headers and hash min(VirtualSize, SizeOfRawData) bytes from PointerToRawData, without executing samples. All four builds have .enigma1/.enigma2 sections. Section identity is not function identity.

| Build | .text bytes | SHA-256 |
|---|---:|---|
| V1.6 20251014 | 1141564 | 0539d07d094a84a937a4f9671867cc1755a62d261e84a59dc133d475b63e76d8 |
| V1.6 20260806 | 1144396 | bd0b47878e17939e3034a58349c0169418b476e2f2d17e94aafb4532b207dffb |
| V1.6 20260912 | 1144396 | a3908f8462853b0aa7d07428eaedca4a1220e09c90f58a747d95a193ec2941ad |
| V1.7 20261029 | 1167744 | 45dd85d67f5236c31b2778cc7da9012a717adefa09e2dd06721cdb97f84ecdb7 |

August/September 2026 pair: 1,120,506 matching byte positions out of 1,144,396 (97.91%), 23,890 differing positions; 16 identical aligned full 4096-byte pages. All other pairs had zero identical aligned full pages and under 7% equal byte positions. These are raw alignment metrics, not semantic similarity or coverage. Prioritize August/September as a paired function-level comparison, then use normalized instruction/control-flow matching for other builds.

## Acceptance criteria and next work

Track every discovered application-owned function per artifact by address, classification, decompilation state, semantic evidence and validation. Separate library/protector code, unresolved indirect calls, and data. A decompiler output alone does not establish semantic coverage. Keep the existing 72.6% historical replacement-readiness estimate unchanged. Hardware validation remains 0%. Compare VESC Tool using the pinned reference manifest, keeping FTESC and FSESC transport namespaces separate. Next priorities: full older-version inventory, function-level mapping, QML/native bindings, CAN forwarding, firmware state machine, TopFlow profiles and read-only capture validation. No binary execution, hardware transmission, firmware flash, original sample changes or infrastructure changes occurred. Direct sub-agent invocation and direct REA MCP actions were not exposed in this session; SSH read-only inspection was used instead. No sub-agent was launched.
