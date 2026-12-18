# Stream Health & Failsafe

Guards ATCS perception against frozen frames, dropped camera reads, and missing hardware serial links by resetting tracker/queue state and zeroing telemetry (`valid=false`, `fresh=false`).

## Sub-features

- `health-stale-reset`: Detects stagnant or frozen frames (`stale_timeout_s=2.0`) and sets `fresh=false` / `valid=false` while flushing stale tracks.
- `bridge-standalone-graceful`: Falls back cleanly to `[BRIDGE] Standalone mode active` telemetry logging when `--standalone` is passed or no ESP32-S3 is attached.
- `e2e-health-regression`: Verifies all 8 `(valid, calibrated, fresh)` schema states and frozen-video handling via automated tests.

## How to get to it (user POV)

- Run `python perception/pipeline.py --source <dead_or_frozen_stream> --standalone` or execute the vision test suite under `vision/tests/`.

## Driving it with verify_vision.sh

Preconditions:

- `verify_vision.sh doctor` reports `OK`.

- **Run full vision unit & E2E verification suite.** Execute `.agents/skills/verify-vision/scripts/verify_vision.sh run-unit-tests "$EVIDENCE/unit"`. Exit code is `0` (`exit_code.txt` reads `0`) and `$EVIDENCE/unit/unittest.log` ends with `Ran 63 tests` and `OK`.
- **Verify frozen/short failure handling via CLI.** Run `.agents/skills/verify-vision/scripts/verify_vision.sh run-pipeline /nonexistent/stream.mp4 "$EVIDENCE/missing_stream"` (note: expect non-zero exit `[ERROR] Could not open video source`). `$EVIDENCE/missing_stream/pipeline.log` fails fast with an explicit error instead of emitting stale valid telemetry.

## Gotchas

- Missing `/nonexistent/stream.mp4` exits with code `1` before entering the telemetry loop (expected for unopened `VideoCapture`); frozen-frame mid-stream failsafe (`valid=false, fresh=false`) requires an already-opened stream that stops advancing frames, which is covered directly by `test_camera_health.py` and `test_recorded_pipeline_e2e.py::test_3_frozen_recorded_stream_triggers_stale_and_zeros_telemetry`.
