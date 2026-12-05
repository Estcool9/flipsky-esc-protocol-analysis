# Repository audit — 5 December 2026

Audited repository: `Estcool9/flipsky-esc-protocol-analysis`, default branch
`main`, commit `058ddea95d762f49a61ba3964020c38ef6ea2411`.
This report concerns the contents of that checkpoint, before the current work.

## What is already implemented

The repository contains offline FTESC and VESC UART/CAN codecs, incremental
framing, request/response helpers, setup serialization, profile extraction,
firmware block helpers and reproducible static corpus tools. The README records
220 local tests after the latest resource integration; dated sections retain
older 177/193/204-test results. A fresh current suite run is required for a new
checkpoint, rather than relabelling an old CI run.

The source corpus manifest covers nine Windows EXEs, three Android APKs and three
macOS DMGs, plus a duplicate root-level V1.7 occurrence whose bytes match the
versioned file. The latest merged work binds the TopFlow XML name to its recovered
62-parameter resource and compares Windows profiles and macOS native behavior.
These are already present and should not be rediscovered as new accomplishments.

## Progress score audit

`STATUS.md` gives `79.9 / 110 = 72.63636…%`, displayed as **72.6%**. The weights
sum to 110 relative points, not 100 percentage points. The arithmetic is correct
for its named historical work packages. It is a replacement-readiness estimate
that includes GUI, transport and hardware work, not measured complete
multi-version decompilation. The newest README makes that distinction explicitly.

No complete function-level semantic ledger is published at this checkpoint.
`verify_decompile_index.py` verifies generated output integrity and deliberately
leaves semantic coverage unknown. Its `latest_run.selected` field cannot serve
as a coverage denominator after a resumed or filtered export.

The newly supplied [coverage method](../docs/RE_COVERAGE_METRICS.md) and two
measurement scripts keep these scopes separate and retain exact fractions.

## Contradictory historical text to keep out of current conclusions

`ANALYSIS_CHECKPOINT.md` contains an older claim that V1.7 does not insert a CAN
envelope and a later explicit correction showing helper calls with `canId` and
`0x10`. The latter supersedes the former; the protected helper's exact bytes
were still unresolved in that checkpoint. The old negative conclusion must not
be repeated as a current fact.

Other chronological sections retain pre-acquisition descriptions, earlier
unresolved TopFlow identity and missing APK tooling states that later reports
resolve. They are useful history, but the latest dated evidence should be the
starting point. `TOOLING_AUDIT.md` is dated 22 November and cannot be used as a
current live capability inventory.

## Remaining work that is not implied by a generated pseudocode file

The main unresolved areas are whole-corpus native ownership and function
inventories, protected/indirect Windows helper behavior, complete firmware and
bootloader state, QML/native contracts, exact model/firmware resource selection,
gateway response routing and validated cross-build compatibility. An application
replacement still requires a real UI and transport integration plus its declared
runtime/device validation. Generated native output and unit-test success do not
close those gaps automatically.

## Handling of this audit

The audit used read-only GitHub access. It did not alter remote files, open or
switch the shared REA target, execute any supplied binary or contact hardware.
New code and tests were prepared in an isolated agent directory for integration
by the coordinating agent. No repository write was performed by this sub-agent.
