# Integration review — 4 December 2026

Base reviewed: `dcf9590bf73923b017ca555e8465020d8f9543b5`, branch
`re/full-decompile-integration-20261204` in
`Estcool9/flipsky-esc-protocol-analysis`.

This review used a separate local checkout. The existing homelab working tree
and its uncommitted checkpoint were not changed. All validation was offline;
compiled synthetic ELF fixtures were inspected, never executed.

## Findings and changes

| Finding | Reproduction / consequence | Correction |
|---|---|---|
| Incorrect VESC capture wire length | The unmodified branch ran 186 tests with two failures. Six INFO bytes were reported as six wire bytes instead of eleven; a 257-byte INFO was reported as 257 instead of 263. | Account for the actual marker's header width, CRC and terminator. Cover short, medium and long VESC headers. |
| Eager lookahead loses valid fragmented frames | A valid outer frame whose payload contains `encode_frame(b"\x05nested")` emitted that inner payload if the first chunk ended before the outer CRC; feeding the complete outer frame emitted the outer payload. | Preserve incomplete candidates in ordinary `feed()`. Explicit `VescStreamDecoder.resynchronize()` handles a caller-established abandoned prefix. Test every split of a valid embedded-frame example for both families. |
| Export verifier crashes or inflates counts | Invalid index/row/field types raised exceptions. Duplicate rows increased `verified_written_files`, although they referenced the same output. | Return structured issues for malformed input; normalize hexadecimal address spelling; count distinct files and addresses separately; flag reused paths, duplicate addresses and escaping symlinks. Preserve unknown status strings for future REA versions. |
| Large ELF symbol size crashes inventory | GNU readelf displays a synthetic 131,072-byte function's size as `0x20000`; decimal-only `int()` raised `ValueError`. | Accept GNU decimal and hexadecimal size notation. Exercise the real toolchain with two synthetic shared libraries, aliases and an undefined import. |

The resynchronization change is intentional behavior visible to callers. An
incomplete prefix and a complete frame inside its payload are ambiguous without
external boundary information. A caller that wants to discard an abandoned
prefix now requests that decision explicitly. Invalid complete candidates and
ordinary noise are still discarded automatically. See
[`OFFLINE_CAPTURE_INTEGRATION.md`](../docs/OFFLINE_CAPTURE_INTEGRATION.md) for the
API contract and examples.

## Validation performed

Environment: Python 3.12.16; GNU gcc, readelf and c++filt available.
The repository workflow uses Python 3.11; its CI result remains a separate gate.

| Check | Result |
|---|---|
| Restore research payloads | 25 / 25 processed successfully |
| Full offline unittest suite | **193 passed, 0 failures, 0 skipped** |
| Compile Python scripts and tests | Passed |
| Rebuild parameter catalog | Three generated files byte-identical to restored artifacts |
| Rebuild ordered profiles | Two generated files byte-identical; 19 profiles, 1,135 ordered values, 17 omitted values |
| Whitespace/error check | `git diff --check` passed |

Commands run from the isolated repository root:

```sh
python3 scripts/restore_payloads.py --root .
python3 -m unittest discover -s tests -q
python3 -m compileall -q scripts tests
python3 scripts/build_parameter_catalog.py embedded-xml/original --out ../integration-catalog
python3 scripts/ftesc_profiles.py embedded-xml/original --out ../integration-profiles
git diff --check
```

A Python byte comparison verified all five rebuilt outputs against
`analysis-data`, plus the profile-summary counts. This check is equivalent to
the workflow's five `cmp` operations and summary assertions.

## Limits retained explicitly

- VESC capture-parser defaults and accepted nonminimal length widths are not a
  claim of identical acceptance rules in every VESC Tool or firmware version.
- Matching ELF names, sizes or addresses are candidates for semantic comparison,
  not proof of function equivalence.
- Hash-verified pseudocode files are export-integrity evidence. No semantic
  completeness percentage is computed from them; `latest_run.selected` may
  describe only the latest resumed subset.
- This review does not validate any live serial/BLE/CAN transport, device command,
  parameter write or firmware update.
