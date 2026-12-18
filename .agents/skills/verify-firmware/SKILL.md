---
name: verify-firmware
description: "Verify the ATCS ESP32-S3 Firmware subsystem (C++17 native controller/telemetry/signal/profiler harnesses, PlatformIO esp32s3_n16r8 cross-compilation, and optional USB-UART HIL verification) end-to-end with isolated scratch binaries and saved proof logs. Use whenever asked to verify ATCS firmware, test C++ controller/parser/signal/profiler changes, or validate ESP32-S3 builds."
---

# Verify ATCS Firmware

ATCS Firmware lives under `firmware/` (`esp32s3_n16r8` PlatformIO Arduino target, `115200` baud USB-UART JSON telemetry interface on `/dev/cu.usbmodem5B900309611`, plus 8 host-native C++17 harnesses under `firmware/test/`).

Use `.agents/skills/verify-firmware/scripts/verify_firmware.sh` for all verification tasks. Read [`features/README.md`](features/README.md) first, then pick the matching feature file.

## Launch

Host-native verification compiles disposable C++17 binaries into `/tmp/atcs-verify-firmware-$RUN_ID/bin/` (so `firmware/test/` stays clean), and target compilation runs `pio run -e esp32s3_n16r8` (compile-only, never uploads/flashes):

```bash
export RUN_ID="run-$(date +%Y%m%d-%H%M%S)"
export SCRATCH="/tmp/atcs-verify-firmware-$RUN_ID"
export EVIDENCE="/Users/dhritiman/Documents/dev/atcs/validation_results/verify_firmware/$RUN_ID"
mkdir -p "$SCRATCH" "$EVIDENCE"

# Build all 8 host-native C++17 test/stress/benchmark binaries into $SCRATCH/bin/
.agents/skills/verify-firmware/scripts/verify_firmware.sh build-native "$SCRATCH"
```

Readiness criteria:
- `build-native` exits `0` and leaves all 8 executable binaries under `"$SCRATCH/bin/"`.

## Doctor

Run this read-only environment check first:

```bash
.agents/skills/verify-firmware/scripts/verify_firmware.sh doctor
```

It checks:
- `clang++` and `pio` (`PlatformIO`) availability.
- Presence of `firmware/platformio.ini`, headers under `firmware/include/*.hpp`, and sources under `firmware/src/*.cpp`.
- Physical ESP32-S3 USB-UART link status at `/dev/cu.usbmodem5B900309611` (`CONNECTED` or `NOT_CONNECTED`).

## Drive

Run individual suites or all native suites plus ESP32 cross-compilation:

- **Execute a single native suite** (`integration`, `conformance`, `telemetry`, `controller`, `signals`, `profiler`, `stress`, `benchmark`, or `all`):
  ```bash
  .agents/skills/verify-firmware/scripts/verify_firmware.sh drive integration "$SCRATCH" "$EVIDENCE"
  ```
- **Run all 8 native C++17 suites:**
  ```bash
  .agents/skills/verify-firmware/scripts/verify_firmware.sh drive all "$SCRATCH" "$EVIDENCE"
  ```
- **Compile ESP32-S3 firmware target (`esp32s3_n16r8`, no upload):**
  ```bash
  .agents/skills/verify-firmware/scripts/verify_firmware.sh build-esp32 "$EVIDENCE"
  ```
- **Physical USB-UART HIL telemetry check (only when ESP32-S3 is connected on `/dev/cu.usbmodem5B900309611`):**
  ```bash
  .agents/skills/verify-firmware/scripts/verify_firmware.sh hil-listen "$EVIDENCE" /dev/cu.usbmodem5B900309611 5
  ```

## Isolation

- Host-native compiles and runs in `/tmp/atcs-verify-firmware-$RUN_ID/` are completely isolated and safe to run concurrently.
- PlatformIO `.pio/build/esp32s3_n16r8/` and physical USB-UART `/dev/cu.usbmodem5B900309611` are shared host resources: never drive two `build-esp32` or two `hil-listen` invocations concurrently.

## Evidence

Proof artifacts are saved under `/Users/dhritiman/Documents/dev/atcs/validation_results/verify_firmware/$RUN_ID/` and survive cleanup:
- `<suite>.log` and `<suite>_exit_code.txt`: exact executed command, full test stdout/stderr, and exit code.
- `pio_build.log` and `pio_exit_code.txt`: `pio run -e esp32s3_n16r8` output including Flash/RAM footprint and `[SUCCESS]`.
- `hil_serial.log`: captured ESP32-S3 JSON feedback frames when hardware is attached (or explicit `BLOCKED` note if disconnected).

## Cleanup

Delete the temporary binaries under `$SCRATCH` while leaving `$EVIDENCE` intact:

```bash
.agents/skills/verify-firmware/scripts/verify_firmware.sh cleanup "$SCRATCH"
```

## Helpers

Executable script: `.agents/skills/verify-firmware/scripts/verify_firmware.sh`

- `doctor` — read-only compiler, PlatformIO, source tree, and serial-port check.
- `build-native <scratch_dir>` — compile all 8 C++17 native harnesses into `<scratch_dir>/bin/`.
- `drive <suite> <scratch_dir> <evidence_dir>` — run one (`integration|conformance|telemetry|controller|signals|profiler|stress|benchmark`) or `all` compiled binaries and log evidence.
- `build-esp32 <evidence_dir>` — run compile-only `pio run -e esp32s3_n16r8`.
- `hil-listen <evidence_dir> [port] [seconds]` — non-flashing serial smoke check reading live ESP32-S3 JSON feedback frames.
- `cleanup <scratch_dir>` — delete `/tmp/atcs-verify-firmware-*` scratch directories cleanly.
