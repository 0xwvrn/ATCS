# Signal Outputs & Hardware Interlock

Verifies `SignalOutputs` pin mapping (`BoardConfig.hpp`), active-HIGH LED logic, All-Red clearance enforcement, 500ms `FAILSAFE_FLASH` cadence, and hardware conflict interlock checks.

## Sub-features

- `signals-pin-truth-table`: Maps every `SignalState` to exact NS/EW Red/Yellow/Green actuator states.
- `signals-interlock-guard`: Rejects any state combination that activates conflicting NS and EW green/yellow phases simultaneously (`verifyHardwareInterlock`).
- `signals-failsafe-blink`: Drives deterministic 500ms All-Red/failsafe blinking cadence.

## How to get to it (user POV)

- Physical 12-pin GPIO header outputs defined in `firmware/include/BoardConfig.hpp`, or host-native verification via `test_signal_outputs.cpp`.

## Driving it with verify_firmware.sh

Preconditions:

- `verify_firmware.sh doctor` reports `OK`.
- `build-native "$SCRATCH"` completed cleanly.

- **Run native SignalOutputs test suite.** Execute `.agents/skills/verify-firmware/scripts/verify_firmware.sh drive signals "$SCRATCH" "$EVIDENCE"`. Exit code `0` (`signals_exit_code.txt` reads `0`); `$EVIDENCE/signals.log` passes all 5 suites ending with `ALL SIGNALOUTPUTS VERIFICATION TESTS PASSED (0 ERRORS).`.

## Gotchas

- Signal LEDs/relays are **active-HIGH** (`HIGH` turns an LED ON, `LOW` turns it OFF across the 6 pins `GPIO 4–9`); `UNIT_TEST` mode stubs `digitalWrite`/`pinMode` cleanly on macOS so native assertions check recorded pin arrays without ESP32 registers.
