# Resource and platform integration review — 4 December 2026

Base: merged PR #2, commit `a139cb746c4e086e3022678fb7e52b2e9e507995` in
`Estcool9/flipsky-esc-protocol-analysis`. This change joins three independently
produced evidence sets and makes their artifact scopes usable by an application.

## Evidence integrated

| Workstream | Measured result | Evidence |
|---|---|---|
| Windows XML corpus | 9 verified inputs, 94 profile occurrences, 24 distinct XML bodies, 17 ordered ID/type schemas | [Comparison](../docs/WINDOWS_PROFILE_CORPUS_2026-12-04.md) |
| V1.7 named Qt resources | 42 nodes, 32 files, 27 distinct payloads; 24 named profile occurrences for 19 XML bodies | [Qt resource proof](../docs/WINDOWS_V1_7_QT_RESOURCE_BINDINGS.md) |
| Mac native comparison | 3 exact Mach-O identities; native CAN and BLE call evidence, distinct V1.6 send/ADC paths | [Mac report](../docs/MACOS_V1_4_V1_5_V1_6_STATIC_COMPARISON.md) |
| Mac/Windows resource intersection | 7/9 XML bodies shared for V1.4, 11/12 for V1.5, 14/14 for V1.6 | [Full SHA sets](../analysis-data/macos-windows-profile-parity-2026-12-04.json) |

The TopFlow name now resolves to XML SHA
`0e3f2d99e64222b9cfdcb6dbb7446ea21cae4824d8f90977220ca88a688bcf57`.
Its 62-parameter body was already catalogued under a field-name heuristic;
the new result is the proven name/tree/data association. Every one of the 24
named bindings was checked against its restored XML SHA and size and the ordered
catalog's sequence/omission counts. All 19 distinct existing XML identities are
represented. An internal `/1.6/` directory remains scoped to the V1.7 executable.

## Review corrections

The Windows comparison initially inherited a single-value XML projection that
discarded repeated enum labels. Schema 2 retains repeated elements and their
order, attributes, unknown nested fields and complete ordered enum labels.
The 94 retained XML occurrences were rehashed and reparsed; the original binary
scan report remains preserved. The published report records the current
comparison/parser hashes and the historical scanner hash. Non-profile XML is
retained as such during both scanning and reparsing.

Mac inspection previously reused cached JSON without binding it to its native
input. New caches verify native SHA, exact command and output hashes and retain
the reader executable identity. Info.plist identity is also checked. Legacy
caches are preserved and refused unless analysis is directed to a fresh output
directory. The three historical real results were produced in distinct roots;
they have not been relabelled as outputs of the hardened tool. Literal 7-Zip
selection disables wildcard/list-file interpretation, and normalized path
aliases cannot select the same output twice.

The protocol capability matrix now has 25 claims, 16 sources and nine scopes.
Native Mac CAN evidence does not silently resolve the Windows helper; the older
claim that Windows forwards unchanged INFO was corrected to reflect its two
observed helper calls. Firmware, SKU, response correlation and live behavior
retain their own unresolved status.

## Validation performed

- `python3 scripts/restore_payloads.py --root .`: all 26 payloads restored, with
  their byte lengths and SHA-256 printed and checked by the restoration tool.
- `python3 -m unittest discover -s tests -q`: **220 tests passed, zero skipped**.
  The new tests cover five Windows metadata/reparse cases, six Qt resource
  parsing cases, four Mac provenance/cache cases and one archive alias case.
- `python3 -m compileall -q scripts tests`: exit 0.
- `git diff --check`: exit 0.
- All capability source/scope references resolve; new source content SHA and Git
  blob identities are recorded. Mac/Windows intersections use full SHA-256 sets.
- Real Windows reparsing completed with exit 0 under `rea`, and the published
  report SHA matches the retrieved file. The original scan, second interim
  projection and final projection are separately preserved on the analysis host.

The tests use synthetic malformed inputs where needed and restored resource
evidence. No application binary was executed, no ESC interface was opened and
no settings or firmware were transmitted. Neither export counts nor XML counts
are used as a claim of complete source reconstruction.
