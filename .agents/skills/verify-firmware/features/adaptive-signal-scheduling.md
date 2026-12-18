# Adaptive Signal Scheduling

Verifies `TrafficController` FSM sequencing, MODERATO saturation-headway green scaling, IRC93 timing profiles (`URBAN_ARTERIAL`, `COMPACT_URBAN`, `WIDE_HIGH_SPEED`), intersection topologies (`STANDARD_4WAY`, `T_JUNCTION_3WAY_*`), and sensor-timeout fallback.

## Sub-features

- `controller-fsm-core`: Enforces legal state transitions (`ALL_RED_STARTUP`, `NS_GREEN`, `NS_YELLOW`, `ALL_RED_NS_TO_EW`, `EW_GREEN`, `EW_YELLOW`, `ALL_RED_EW_TO_NS`, `FAILSAFE_FLASH`).
- `controller-moderato-gapout`: Scales allocated green from demand, auto-selects congestion regime (or honors manual `"regime_override"` lock), triggers early gap-out when active corridor clears, and protects cross-street wait with anti-starvation.
- `controller-blackout-fallback`: Decays unobserved approaches into safe pre-timed fallback after telemetry stalls.
- `controller-e2e-integration`: Exercises `TelemetryReceiver -> TrafficController -> SignalOutputs -> RuntimeProfiler` in `SimulatedFirmwareContext`.

## How to get to it (user POV)

- Drive `TrafficController` ticks on ESP32-S3 (`main.cpp` at `50 Hz`), send runtime config commands in telemetry JSON, or run the native integration & unit suites.

## Driving it with verify_firmware.sh

Preconditions:

- `verify_firmware.sh doctor` reports `OK`.
- `build-native "$SCRATCH"` completed cleanly.

- **Run unit FSM & MODERATO suite.** Execute `.agents/skills/verify-firmware/scripts/verify_firmware.sh drive controller "$SCRATCH" "$EVIDENCE"`. Exit code `0`; `$EVIDENCE/controller.log` completes all `TrafficController` verification checks with `0` assertion failures.
- **Run closed-loop firmware integration scenarios A–G.** Execute `.agents/skills/verify-firmware/scripts/verify_firmware.sh drive integration "$SCRATCH" "$EVIDENCE"`. Exit code `0` (`integration_exit_code.txt` reads `0`); `$EVIDENCE/integration.log` ends with `ALL 7 INTEGRATION SCENARIOS PASSED WITH ZERO DEFECTS (0 ERRORS).`.

## Gotchas

- `test_firmware_integration.cpp` runs inside host-native `SimulatedFirmwareContext`; it verifies C++ logic and state coupling identically to ESP32-S3 `loop()`, not physical ESP32 voltage levels or `esp_timer` drift.
- T-junction modes suppress unserved approaches cleanly only when configured at compile time or sent via valid `"topology"` command packets.
- Sending `"regime_override"` (`"AUTO"`, `"DELAY_MINIMUM"`, `"CONGESTION_CONTROL"`, `"BALANCED_CONTROL"`) requires firmware built with `"regime_override"` parser support; older builds safely ignore the key.
