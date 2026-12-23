# VESC response schemas and supported firmware generations (2026-12-24)

Code: `scripts/vesc_responses.py`, tests: `tests/test_vesc_responses.py`. Offline and read-only: it decodes bytes,
opens no transport and builds no control command. Derived from [vedderb/bldc](https://github.com/vedderb/bldc)
source only; no hardware or capture has confirmed it.

## Supported generations

Official motor-controller firmware (`hw_type` 0), test version 0, exactly:

| Version | Release-branch commit | `comm/commands.c`: FW_VERSION / GET_VALUES | HW CRC |
|---|---|---|---|
| 6.00 | `b794314b408036d988933658e6b6e0573ea72760` | 225-288 / 376-475 | no |
| 6.02 | `f7c2b34e1cff2234cae98be3abf0cd50e249558f` | 228-291 / 379-478 | no |
| 6.05 | `a0d40e2c5a42c810888d8c379307e6b0a118a125` | 231-296 / 384-483 | yes |
| 6.06 | `94b305ec124b67b0161f2d3d85c4d5b35e48edc5` | 231-296 / 384-483 | yes |
| 7.00 | `7d0d5bdbda6eb5ef0a6b3a2cba266300267b9314` | 231-296 / 384-483 | yes |

Everything else is refused, including test builds, BMS and custom modules, and replies whose layout does not
match their version. Adding a generation means reading both serializers at a pinned commit, then adding a row and a test.

## Negotiation

1. The operator selects the VESC family before any byte is sent. No auto-probing and no fallback between VESC and
   FTESC: command numbers collide ([comparison](VESC_COMPARISON.md)).
2. The transport requests `COMM_FW_VERSION` (0); `require_supported` must succeed before anything else is decoded.
3. Repeat for each controller reached over CAN forwarding, and after every reconnect or reboot.

## Limits

A vendor fork reporting a listed version with test 0 cannot be told apart from official firmware.
`COMM_GET_VALUES_SELECTIVE`, setup values and configuration replies are not decoded.
