# Runtime Profiling & HIL

Verifies deterministic 500-iteration telemetry/FSM/GPIO execution profiling (`RuntimeProfiler`), 120k+ tick stochastic stress invariants, ESP32-S3 cross-compilation via PlatformIO, and live USB-UART feedback capture.

## Sub-features

- `profiler-window-stats`: Verifies loop jitter, parser duration, controller tick, GPIO duration, and fixed 500-step report rollover.
- `native-stress-benchmark`: Runs extended native fuzz/starvation stress and latency micro-benchmarking.
- `esp32-cross-compile`: Compiles `main.cpp` and all modules for `esp32s3_n16r8` with PlatformIO without flashing.
- `hil-usb-serial`: Reads live JSON `{"state":...,"rem":...,"alloc":...}` broadcasts at `115200` baud when physical hardware is connected.

## How to get to it (user POV)

- Open serial monitor at `115200` baud on `/dev/cu.usbmodem5B900309611`, run `pio run -e esp32s3_n16r8`, or execute `profiler` / `stress` / `benchmark` suites.

## Driving it with verify_firmware.sh

Preconditions:

- `verify_firmware.sh doctor` reports `OK`.
- `build-native "$SCRATCH"` completed cleanly for native suites.
- Physical ESP32-S3 plugged into `/dev/cu.usbmodem5B900309611` is required ONLY for `hil-listen`.

- **Run RuntimeProfiler unit tests.** Execute `.agents/skills/verify-firmware/scripts/verify_firmware.sh drive profiler "$SCRATCH" "$EVIDENCE"`. Exit code `0`; `$EVIDENCE/profiler.log` ends with `ALL RUNTIMEPROFILER VERIFICATION TESTS PASSED (0 ERRORS).`.
- **Run native stress & benchmark harnesses.** Execute `.agents/skills/verify-firmware/scripts/verify_firmware.sh drive stress "$SCRATCH" "$EVIDENCE"` and `.agents/skills/verify-firmware/scripts/verify_firmware.sh drive benchmark "$SCRATCH" "$EVIDENCE"`. Both exit `0` with `0` invariant violations.
- **Cross-compile real ESP32-S3 target binary.** Execute `.agents/skills/verify-firmware/scripts/verify_firmware.sh build-esp32 "$EVIDENCE"`. Exit code `0` (`pio_exit_code.txt` reads `0`); `$EVIDENCE/pio_build.log` ends with `[SUCCESS]` and prints RAM/Flash usage.
- **Capture live hardware serial feedback (when connected).** Execute `.agents/skills/verify-firmware/scripts/verify_firmware.sh hil-listen "$EVIDENCE" /dev/cu.usbmodem5B900309611 5`. Captures valid JSON state broadcasts into `$EVIDENCE/hil_serial.log` (or exits `2` with `[HIL BLOCKED]` if disconnected).

## Gotchas

- `hil-listen` fails with exit `2` (`NOT_CONNECTED`) whenever no ESP32-S3 board is plugged into `/dev/cu.usbmodem5B900309611`; do not substitute `stress_test_native` for hardware-in-the-loop serial proof — report HIL as skipped/blocked.
- Opening `/dev/cu.usbmodem*` resets some ESP32-S3 USB-UART bridges or waits `1.5s` during `setup()`; allow a few seconds of capture before judging missing output.
