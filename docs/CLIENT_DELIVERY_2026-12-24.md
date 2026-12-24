# FTESC client delivery (2026-12-24)

The client is a static web application (Web Serial and Web Bluetooth, no dependency). It is reserved for
REVOLT ENGINE, so its source is not in this repository. Its integration into the company's private administration
was merged and deployed on 2026-12-24, visible to administrators only.

Covered by its tests and a browser run against a simulator: explicit FTESC-only family, firmware-version gating
(writes on 1.7 only), telemetry, raw frame log with offline replay, setup read/write with backup and read-back,
reconnection that never resumes driving, hold-to-drive with fault and telemetry-loss stops.

Not covered: any real controller, serial port or Bluetooth adapter. The simulator only repeats what static
analysis says. See the hardware checklist in [the protocol ledger](PROTOCOL_LEDGER_2026-12-24.md).
