# Telemetry Ingestion & Validation

Verifies `TelemetryReceiver` and `TelemetryParser` behavior on fragmented serial frames, CRLF delimiters, 512-byte overflows, malformed JSON fields, and live `"profile"` / `"topology"` / `"moderato"` command tags.

## Sub-features

- `telemetry-rx-framing`: Handles partial packets across loop ticks, blank lines, and 256-byte per-loop budget enforcement.
- `telemetry-overflow-recovery`: Discards `>= 512`-byte oversized payloads cleanly and parses subsequent valid packets.
- `telemetry-schema-conformance`: Rejects NaN, Inf, booleans, negative `Q`/`PCU`/`D_tail_m`, and unknown approaches while agreeing with Python's `telemetry_schema.py`.

## How to get to it (user POV)

- Stream Canonical Schema v1 JSON lines at `115200` baud to ESP32-S3 `Serial`, or execute the native C++ receiver and conformance suites.

## Driving it with verify_firmware.sh

Preconditions:

- `verify_firmware.sh doctor` reports `OK`.
- `build-native "$SCRATCH"` completed cleanly.

- **Run native receiver boundary suite.** Execute `.agents/skills/verify-firmware/scripts/verify_firmware.sh drive telemetry "$SCRATCH" "$EVIDENCE"`. Exit code `0` (`telemetry_exit_code.txt` reads `0`); `$EVIDENCE/telemetry.log` logs all 8 passing tests ending with `ALL TELEMETRYRECEIVER VERIFICATION TESTS PASSED (0 ERRORS).`.
- **Run shared cross-language conformance suite.** Execute `.agents/skills/verify-firmware/scripts/verify_firmware.sh drive conformance "$SCRATCH" "$EVIDENCE"`. Exit code `0` (`conformance_exit_code.txt` reads `0`); `$EVIDENCE/conformance.log` reports every conformance fixture and command-override case passing.

## Gotchas

- `TelemetryReceiver::process` strictly limits each loop iteration to `256` bytes (`RX_BUDGET_PER_LOOP`) so bursty UART traffic cannot starve the `50 Hz` FSM loop; multi-packet tests depend on calling `process` across successive ticks.
- Payload capacity is `511` bytes (`512`th byte triggers overflow discard until the next `\n`).
