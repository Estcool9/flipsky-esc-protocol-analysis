# Independent VESC change review — 5 December 2026

## Result

The VESC source audit and offline position-codec correction are suitable for
integration after one numeric-overflow fix identified during this review and
applied by the owning agent. No hardware or transport was used.

## Source and scope checks

- Re-executed `audit_vesc_upstream_delta.audit()` against the two acquired source
  snapshots and compared the resulting object to the delivered JSON: identical.
- Reproduced 11 file pairs / 22 expected Git blob identities and 40 selected
  function records: 25 unchanged, eight changed, seven added, zero removed.
- Independently fetched the pinned firmware CAN documentation and implementation
  through GitHub. Their blob identities are respectively
  `7a5b38c46af758d4098f3e7101a4f1d414614140` and
  `424848693458e938e787038a3662d3c34ed5777a`.
- The [pinned CAN documentation](https://github.com/vedderb/bldc/blob/636576dbf16f93e3a5f6e12f5d2e3cf38dead899/documentation/comm_can.md)
  describes position in degrees with scale 1,000,000 and range 0..360. The
  [pinned native builder](https://github.com/vedderb/bldc/blob/636576dbf16f93e3a5f6e12f5d2e3cf38dead899/comm/comm_can.c)
  converts `pos * 1000000.0` to a signed 32-bit payload without the former
  Python codec's -180..180 interval check.
- The delivered report and machine-readable scope explicitly describe selected
  source bodies. Neither converts 40 selected functions into whole-program or
  FTESC compatibility coverage. Exact text identity does not assert transitive
  or runtime equivalence.

## Numeric checks

The offline builder still validates the signed 32-bit result:

| Degrees supplied | Observed result |
|---:|---|
| -2147.483648 | `80000000` (-2147483648) |
| 2147.483647 | `7fffffff` (2147483647) |
| -2147.483649 | `VescCanError` |
| 2147.483648 | `VescCanError` |

The first review additionally found that finite values `1e308` and `-1e308`
overflowed the intermediate floating multiplication, leaking Python
`OverflowError` from `int(infinity)`. Removing the old angle check made that path
newly reachable for `build_position`.

The owning agent corrected `_scaled_i32` to reject a nonfinite product before
integer conversion and added both values to the existing invalid-input test.
Independent follow-up calls now produce `VescCanError` for both. The signed
32-bit bounds and existing truncation-toward-zero conversion remain in place.

The offline representation does not normalize angle or claim physical-device
acceptance. Python floating arithmetic also does not establish exact emulation
of every upstream float32 caller value; that is a comparison limitation.

## Validation

The existing revised CAN tests and source-audit tests were rerun independently:
**19 tests passed, zero failures**. No additional redundant test suite was added.
The delivered VESC codec was compared with repository checkpoint
`058ddea95d762f49a61ba3964020c38ef6ea2411`; relevant changes are the position
interval correction/documentation and the finite-product validation.
