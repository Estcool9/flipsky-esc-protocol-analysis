# Reverse-engineering coverage: denominators and evidence

## Current accepted snapshot — T1848Z, 5 December 2026

All **20 / 20 principal application images** have measured exports. The [T1848Z corpus](../analysis-data/decompilation-corpus-manifest-20261205T1848Z.json) contains **154,026 / 154,026 verified application body files (100% of the discovered provider inventory)**, with **zero application export failures**. Across 29 application-plus-wrapper observations, there are **184,229 / 184,616 verified files (99.790376%)** and **387 separate wrapper failures**. The 23,136 external rows remain outside that denominator.

The [four-entry Windows continuation](REMAINING_WINDOWS_EXPORT_CLOSURE_2026-12-05.md) preserves 7,178 earlier bodies and changes no denominator, provider profile or address inventory. The [independent review](../reports/REMAINING_WINDOWS_RETRY_INDEPENDENT_REVIEW_2026-12-05.md) reconciles the final measurements. The [quality delta](../analysis-data/pseudocode-warning-audit-delta-20261205T1848Z.json) adds four files and no diagnostic motifs; 41,327 application files still match a diagnostic rule.

This closes the four measured application export failures. Complete function discovery, original-source recovery and semantic equivalence remain unknown. Hardware validation has zero sessions. The historical readiness score remains **79.9 / 110 points = 72.6%**, as shown in the [generated project scorecard](PROJECT_PROGRESS.md). The [new CAN receive proof](WINDOWS_V1_7_CAN_RECEIVE_ASSOCIATION_2026-12-05.md) scopes host setup-ACK association without proving physical slave identity.


## Current measured cohorts

Use the generated [application-image dashboard](DECOMPILATION_PROGRESS.md) for the explicitly declared **20 application images**: nine Windows application images, eight Android native libraries and three macOS executables. The nine Windows wrappers remain a separate cohort. A measured export may still contain function failures; unknown function denominators are never replaced with zero.

The 5 December final snapshot consolidated at **14:42:21 UTC** records **20/20 principal application images with measured exports**, and **154,022/154,026 verified bodies** in their observed inventories, retaining **four deadlines**. Across the 29 application-plus-wrapper observations, there are **184,225/184,616 verified bodies**, **391 failures**, and **23,136 external rows**. This 100% image-cohort coverage does not establish complete function discovery or correct reconstruction. The two [bounded retry campaigns](APPLICATION_DEADLINE_RETRY_RESULTS_2026-12-05.md) are closed and preserve the earlier files and denominators; the generated dashboard identifies the final accepted snapshot.

## Earlier 5 December cohort

The preserved 13:33:42 UTC snapshot contains **17 native image/provider/profile observations**, **70,673 verified bodies / 71,068 native rows = 99.444194%**, with 395 failed rows. Within that snapshot, **8/20 application images** have measured exports, with **40,470 / 40,478 bodies = 99.980236%** in their observed inventories. These percentages answer different questions and retain their dated scope.

The first public materialization of the historical corpus manifest included one extra trailing newline. The current file restores the exact source bytes and SHA-256; no count, target identity, export file or semantic conclusion changed. The original source SHA-256 is `78ead417ecc4793ead024a33e1ac12b4c3726914c1b96fd57d26da94c0718b18`.

## Historical 4 December cohort


The preserved 4 December 2026 consolidation manifest lists **15 distinct native
image/provider/profile observations**, with 78,247 total indexed rows. Of those,
10,747 are external functions, 67,108 have hash-verified generated pseudocode
files at their recorded measurement times, and 392 failed. Consequently:

**Export coverage of those listed native inventories = 67,108 / 67,500 =
99.419259%.** The exact numerator and denominator are authoritative; the decimal
is rounded. See the [machine-readable snapshot](../analysis-data/decompilation-progress-20261204T1751Z.json).

This metric describes files generated for functions that the provider already
discovered. It is not complete software decompilation. The 15 native observations
are not the same population as the 15 acquired distributions: a Windows wrapper
and its extracted application image have different hashes and are separate
observations; a multi-ABI APK contains several native modules. The consolidated
snapshot also retains one ARM32 provider failure and two started jobs without
completed export observations. They receive no success credit.

The underlying manifest was consolidated at `2026-12-04T17:51:37.385379+00:00`;
its SHA-256 is
`78ead417ecc4793ead024a33e1ac12b4c3726914c1b96fd57d26da94c0718b18`.
Each image retains its own measurement time, target digest, provider/version,
analysis-profile digest, index digest and measurement digest. This summary does
not assert a new check of every remote pseudocode file.

| Axis | Meaning | Current interpretation |
|---|---|---|
| Acquisition | Hash-verified supplied distribution files | Separate 15-distribution manifest; it does not count native functions |
| Provider export | Verified generated files / nonexternal rows in a complete observed inventory | 67,108 / 67,500 for this dated 15-image snapshot |
| Pseudocode quality | Reviewer assessment of generated output against actual instructions | No complete reviewed denominator; unknown |
| Application semantics | Documented contracts for functions whose ownership is evidenced | No complete classified function ledger; unknown |
| Protocol compatibility | Specific behavior matched for exact build/device/protocol scopes | Use the scoped protocol-capabilities matrix; no global compatibility percentage |
| Runtime and hardware | Independently observed execution and device behavior | No hardware coverage inferred from static analysis |
| Replacement readiness | UI, transport, firmware, tests and validation work packages | Historical 72.6% estimate, a different metric |

A provider may emit a hash-valid file containing `halt_baddata`, truncated flow,
unknown jumps or other defects. Warning-text counts are diagnostic signals;
their categories overlap, and absence of a marker does not establish correctness.
Neither subtracting warning counts nor treating every written file as understood
produces a valid semantic percentage.

The [native export quality audit](NATIVE_EXPORT_QUALITY_2026-12-05.md) separately
compares ELF section/segment placement and textual pseudocode diagnostics.
Section flags, segment permissions, symbol evidence and decompiler address
bias must be distinguished. A provider entry inside `.rodata` is a review
candidate, not by itself proof of a false function: these files place that
section in an executable load segment. Diagnostic categories overlap and the
scanner may match application strings. No warning-free or section-filtered
semantic percentage is derived from these observations.

The [independent retry-accounting review](../reports/APPLICATION_RETRY_ACCOUNTING_REVIEW_2026-12-05.md)
documents the preservation gates. A new accepted export substitutes the same
target/provider/profile observation; it is not added as another application.
The baseline is retained when a retry loses a row, changes a profile or cannot
verify an announced body. A failed row cannot become external to improve the
fraction. The recorded measurement time still bounds every hash assertion.

## Reproduce the dated consolidation summary

```sh
python scripts/summarize_decompile_corpus.py \
  analysis-data/decompilation-corpus-manifest-20261204T1751Z.json
```

The script checks image identity fields, measurement hashes, exact status-count
totals, verified-file counts, unfiltered-inventory accounting and measurement/index
consistency assertions. An inconsistent image blocks its percentage and the
aggregate percentage. Duplicate target/provider/profile observations cannot
inflate the result. It never uses `selected_in_latest_run` as a denominator.
It keeps failed and pending job receipts separately and emits no whole-project
or semantic percentage.

This is a deterministic check of a recorded measurement. The manifest's
accounting assertions remain claims made by that measurement; this script does
not independently authenticate the provider or read the remote bodies again.

## Measure a new export against an independent inventory

For fresh work, collect the provider's complete procedure inventory as well as
the export index. Preserve the raw `list_procedures` Evidence. A normalized
inventory has this shape:

```json
{
  "schema_version": 1,
  "target_sha256": "64 lowercase hexadecimal characters",
  "provider": {"id": "ghidra", "name": "Ghidra", "version": "12.2"},
  "analysis_profile_digest": "64 lowercase hexadecimal characters",
  "evidence_id": "exact retained inventory Evidence ID",
  "complete": true,
  "functions": [
    {"address": "0x401000", "is_external": false, "is_thunk": false},
    {"address": "EXTERNAL:0x1", "is_external": true, "is_thunk": false}
  ]
}
```

The identities must be those actually recorded for this inventory and match the
export; do not copy them from another image merely to satisfy the check. The
normalizer must retain all entries, address spaces and external classifications,
and record any missing or partial provider result as `complete: false`. The
Evidence ID is a provenance reference; the script does not independently resolve
or authenticate that reference.

```sh
python scripts/build_re_coverage.py native-inventory.json /private/export/decompile-index.json
```

`verify_decompile_index.py` re-hashes the files referenced by the index and checks
missing files, duplicate addresses, reused output paths, traversal and hash
errors. The coverage layer additionally checks inventory/export identity,
inventory completeness, membership and external classification. Unknown external
status, missing evidence, partial inventory or any integrity mismatch blocks a
percentage. Thunks stay in the native denominator unless the provider marks the
function external. Decimal percent is accompanied by exact numerator/denominator.

The resulting `export_fraction` only covers that observed provider inventory.
`latest_run.selected` remains a diagnostic. A resumed subset does not shrink the
denominator. `whole_project_percent` is always null, functional equivalence stays
unknown, and this tool does not measure hardware coverage.

## Add reviewed ownership and semantic contracts

An optional ledger uses the same target, provider and analysis-profile identity:

```json
{
  "schema_version": 1,
  "target_sha256": "64 lowercase hexadecimal characters",
  "provider": {"id": "ghidra", "name": "Ghidra", "version": "12.2"},
  "analysis_profile_digest": "64 lowercase hexadecimal characters",
  "functions": [
    {
      "address": "0x401000",
      "classification": "application",
      "ownership_evidence": ["exact symbol or call-path evidence reference"],
      "semantic_status": "documented",
      "contract_id": "frame-construction",
      "semantic_evidence": ["exact scoped contract document/evidence reference"],
      "pseudocode_quality": "usable",
      "quality_evidence": ["exact disassembly-review evidence reference"]
    }
  ]
}
```

Run with `--ledger review-ledger.json`. Ownership classes are `application`,
`third_party`, `protector` and `unknown`. A non-unknown classification requires
ownership evidence. Semantic states are `unknown`, `partial` and `documented`;
the latter two need a named contract and evidence. Quality states are
`unreviewed`, `usable` and `unusable`, with evidence required for reviewed states.

The application-contract percentage stays unavailable while any native function
has unknown ownership. Excluding unclassified functions would make a small
well-understood subset appear complete. Even after all ownership is classified,
the percentage describes reviewer-declared contracts; it does not establish
complete behavior, original source, or equivalence under every possible input.

## Required conditions before claiming a complete reconstruction

1. Enumerate the exact distributions, extracted executables, architectures,
   application libraries, QML/resources and embedded firmware included in scope.
2. Record complete provider inventories and residual executable regions not
   covered by those inventories; identify protected and runtime-generated code.
3. Keep application, library, protector, thunk and unresolved ownership explicit.
4. Review the pseudocode against instructions and resolve failed/truncated bodies,
   indirect calls, ABI details, state variables and cross-module boundaries.
5. Link implemented behavior to named evidence-backed contracts and independent
   replay/reference vectors, then validate the declared runtime/device scope.
6. Report unresolved behavior and excluded scopes alongside every percentage.

## Tests

The 20 new synthetic-fixture tests cover cross-build/profile mismatches,
partial inventories, external/address-space handling, resumed-subset counts,
tampered/missing files, duplicate identities, bad decompiler output, pending jobs,
unevidenced reviews and incomplete semantic ownership. They do not execute any
sample or contact hardware.

```sh
python -m unittest discover -s tests -p test_build_re_coverage.py -v
python -m unittest discover -s tests -p test_summarize_decompile_corpus.py -v
```
