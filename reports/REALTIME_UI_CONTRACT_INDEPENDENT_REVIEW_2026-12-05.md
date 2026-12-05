# Independent review — bounded frameRealtime contract

**Verdict:** accept this evidence as a partial static contract for the five exact Windows builds. The recovered object/property associations and the comparison are sufficiently bounded for publication. They do not establish complete UI semantics, wire-protocol ranges, controller compatibility or a new readiness percentage.

## Reviewed inputs

| Input | SHA-256 |
|---|---|
| T1848Z corpus snapshot | `ee284841692e001dcde8d46a50b367e856f4e941e7dadaf3cb35ba48d456f9de` |
| Static extractor | `602d34c2d09bcf436141617fd72c895e25127a778f619550f8daabff5df5447e` |
| Full native evidence | `b7d546a7cb8df70379562fe63364634c7ec06a8ded6be997ce9b8e527fbee11f` |
| Compact contract map | `fae48408abcde994f1442642c03f16bb3bbf5f3b0592a951ce149311efbfac56` |
| Encoded native evidence | `d3aa1de688a4790e83998e0daa00d4448a0817b87f089da3ae258cd88bb7b3fa` |
| Independent ABI receipt | `3aebd5caf3c84790f813318d10c70bc5f36a5f6d22157887f42057fcffe5f741` |

The [compact map](../analysis-data/realtime-ui-contract-20261205.json) and [compressed native evidence](../analysis-data/realtime-ui-native-evidence-20261205.json.gz.b64) were independently reconciled. Decoding the published payload reproduces exactly **3,223,378 bytes** with the native-evidence hash above. Image and index identities match the T1848Z snapshot.

The [machine-readable review](REALTIME_UI_CONTRACT_INDEPENDENT_REVIEW_2026-12-05.json) records the identity, count, constant and relationship checks, grouped by category. The repeated assertions applied to individual events are review checks, not added unit tests or measures of semantic coverage.

## What was reviewed

The extractor reads five existing setup bodies and five directly called translation bodies:

| Build | Setup entry | Translation entry |
|---|---|---|
| Windows V1.5 20250511 | `0x4d5910` | `0x4d3b60` |
| Windows V1.6 20251014 | `0x4da290` | `0x4d84e0` |
| Windows V1.6 20260806 | `0x4daa00` | `0x4d8c50` |
| Windows V1.6 20260912 | `0x4daa00` | `0x4d8c50` |
| Windows V1.7 20261029 | `0x4dfc50` | `0x4ddea0` |

The review recomputed the relative destination of each recorded direct `CALL` to the translation body from its instruction bytes. It also checked that every retained event points to its owning UI field, that member offsets equal four times the field index, and that the named fields and property lists agree with the compact projection.

Per build, the verified evidence contains:

- **90 named fields**.
- **106 other setup-property calls**.
- **31 translation-source property calls**.
- **38 selected calls with unresolved arguments**.
- **24 unresolved indirect call targets**.

Thus **227 retained events per build**, or **1,135 across the five builds**, are present. Their ABI categories are 58 double arguments, 25 int32 arguments, 18 boolean arguments and 126 string arguments per build. The string category includes object names; it is not an additional set of 126 controls.

The 38 refused argument cases remain explicit. An unknown prefix or suffix is not converted into an empty string. The 24 unresolved indirect targets are a separate category, not a census of every unreviewed call. Seven constructor classes remain unknown; matching `null` values do not prove their actual classes equal.

## Corrections made during review

The initial linear tracker could carry temporary facts across branches. The accepted version now clears ordinary registers, local values, call arguments, string associations, allocation associations and x87 values at branch boundaries and destinations. The evidence records **three setup boundaries and 37 translation boundaries per build**, including returns from recorded out-of-line blocks.

Two narrowly admitted facts can survive a boundary:

1. A register value introduced by the prologue, only where the observed direct-control-flow analysis establishes that value on all incoming paths and accounts for later clobbers.
2. A local holding a unique imported function pointer, only where its observed writes consistently store that import, no direct address-taking is observed, and definition is established on all observed incoming paths.

These are observed-graph properties under the modeled ABI and normal call-return assumptions. They do not establish arbitrary exception paths or runtime reachability. The review does not certify a complete control-flow reconstruction.

Numeric calls are also separated by native signature. `Ed` requires an explicitly stored eight-byte floating value, `Ei` an int32 value, and `Eb` a tracked 0 or 1. Unsupported widening and numeric-flow forms are not used to invent a setter value.

## Independent argument and constant checks

For all **290 retained double-argument events**, the review decoded the recorded little-endian floating constants, or the exact `fldz`/`fld1` producer, and matched the resulting value to the event. The eight-byte `fstp [esp]` stores and the producer/store/setter ordering were checked. No recorded branch boundary lies inside those retained chains.

String source bytes were decoded independently and compared with each event's value, explicit lengths and object names. Producer-to-setter chains remain inside the recorded branch-delimited windows. Translation context strings remain source evidence; no installed translation or locale-dependent rendered text is inferred.

A separate [ABI review](realtime-ui-abi-independent-review-20261205.json) decoded **37,385 instructions in the ten primary ranges**. It found no partial-width same-register XOR, no register-destination FSTP, no interfering call inside the retained floating producer/store chains, and no tested stack-pointer or QString-alias conflict in the retained argument chains. That receipt states its exact predicates and scope; it is not a general correctness certificate for the tracker.

This publication review script did not reread original PE files or invoke any provider. The ABI reviewer separately read and decoded existing native bytes. Neither review executed an analyzed target or contacted hardware.

## UI properties remain UI properties

A numeric setter proves the value passed to that Qt UI API in the recovered setup path. It does not prove a wire encoding, an electrical unit, a controller limit, a safe operating range or the later runtime value.

For example, the `currentBox` evidence contains `setMinimum(-2000)`, `setMaximum(2000)` and `setValue(5)`. The `motorpositionbox` evidence contains read-only configuration and UI bounds 0–360. These observations must not add corresponding protocol clamps or hardware assumptions to an encoder.

Similarly, the map contains an explicit maximum of 100 for `cpuloadbox`; it does not invent an unobserved minimum. Qt defaults are not inserted into missing properties. Titles carrying units are not assigned to neighboring controls without a proven parent/binding relationship.

The report correctly preserves these limits and distinguishes a field index from a Qt signal/slot method index.

## Meaning of the cross-build equality

The normalized contract was recomputed from each build's recovered fields and setter lists. Each produces:

```text
880d90eee2c230e71be233e1600b8daf83121949219db9aaa5fd5a778239b9ce
```

All four comparisons with V1.7 contain **90 exactly equal recovered tuples**, with no difference in that projection. The comparison includes only the explicitly recovered field index, object name, resolved constructor class and retained setter tuples.

It omits unobserved behavior. Consequently, this result does not establish equality of layout, dimensions, styles, runtime translations, signal/slot edges, event handlers, telemetry bindings, transport behavior or the complete UI. Those fields remain unknown or not reconstructed in the published data. The same applies to constructors represented by `null`.

## Remaining tracker limits and conclusion

The ABI receipt lists general forms that the tracker does not fully implement, including x87 state across arbitrary calls, partial-width XOR, register-destination FSTP, fallback handling of unknown UTF-8 lengths, and general stack/alias analysis. None of the specifically checked problematic forms affected the retained events in this exact cohort. A different artifact or expanded event set requires a fresh scoped review.

The [static-contract report](../docs/REALTIME_UI_STATIC_CONTRACT_2026-12-05.md) and its explicit unknowns match the reviewed data. This lot provides a usable partial map for future UI reconstruction. It leaves the export denominators, historical readiness score and unestablished semantic/hardware equivalence unchanged.
