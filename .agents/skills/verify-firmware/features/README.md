# ATCS Firmware Verification Map

Maintained verification index for the ATCS ESP32-S3 firmware (`firmware/`). Read this index first, run `doctor`, then execute the matching feature recipe.

## Baseline Preconditions

- Run `.agents/skills/verify-firmware/scripts/verify_firmware.sh doctor` and confirm `clang++`, `pio`, and firmware sources are `OK`.
- Create isolated scratch and evidence directories per run:
  - `SCRATCH="/tmp/atcs-verify-firmware-$RUN_ID"`
  - `EVIDENCE="/Users/dhritiman/Documents/dev/atcs/validation_results/verify_firmware/$RUN_ID"`
- Build native harnesses with `build-native "$SCRATCH"` so no compiled binaries land inside `firmware/test/`.
- Never flash or reset the ESP32-S3 unless explicitly asked (`build-esp32` is compile-only).
- Never drive two `build-esp32` or two `hil-listen` runs at the same time (`.pio/build/` and `/dev/cu.usbmodem5B900309611` are shared).

## Driving Conventions

- Treat every `verify_firmware.sh` subcommand as literal.
- Keep native proof separated from target HIL proof: passing native harnesses does not prove physical USB-UART serial connectivity.
- Always run `cleanup "$SCRATCH"` after verification while preserving `$EVIDENCE`.

## Proof and Skip Reporting

- Every run saves `<suite>.log` and `<suite>_exit_code.txt` inside `$EVIDENCE`.
- If `/dev/cu.usbmodem5B900309611` is absent, report `hil-listen` as blocked with the exact `NOT_CONNECTED` precondition rather than claiming HIL verification.

## Features

- [Telemetry Ingestion & Validation](./telemetry-ingestion-validation.md): Bounded 256-byte/loop serial parsing, 511-byte overflow recovery, NaN/Inf/boolean/negative rejection, and cross-language schema parity.
- [Adaptive Signal Scheduling](./adaptive-signal-scheduling.md): MODERATO vehicle-actuated FSM transitions, IRC93 timing profiles, 4-way/T-junction topologies, anti-starvation, and blackout fallback.
- [Signal Outputs & Hardware Interlock](./signal-outputs-interlock.md): Active-low 12-pin ESP32-S3 GPIO actuation, clearance All-Red invariants, failsafe 500ms flashing, and conflict interlock.
- [Runtime Profiling & HIL](./runtime-profiling-hil.md): Zero-allocation loop/jitter/parser telemetry profiling, 50Hz stress testing, ESP32-S3 cross-compilation, and live USB-UART feedback.
