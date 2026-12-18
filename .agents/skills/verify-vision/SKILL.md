---
name: verify-vision
description: "Verify the ATCS Vision subsystem (YOLOv11-S UVH-26 detection, ByteTrack tracking, PixelCorridorMapper queue/PCU estimation, and Canonical Schema v1 telemetry) end-to-end via isolated CLI runs, seeded clips, and saved proof artifacts. Use whenever asked to verify ATCS vision, test perception/inference/tracking changes, or capture runtime evidence on macOS Apple Silicon."
---

# Verify ATCS Vision

ATCS Vision exposes Python CLI entry points (`vision/perception/pipeline.py`, `vision/inference/infer.py`, `vision/inference/track_and_count.py`), an optional OpenCV HUD window, and newline-delimited JSON telemetry (`[STANDALONE TELEMETRY ...]` or USB-UART to ESP32-S3).

Use the bundled helper `.agents/skills/verify-vision/scripts/verify_vision.sh` for all checks. Read [`features/README.md`](features/README.md) first, then pick the matching feature file.

## Launch

Always run with the project virtualenv `/Users/dhritiman/Documents/dev/atcs/vision/venv/bin/python` (never global `python3`, which hits a PyTorch 2.5.1 MPS stride error) and default weights `vision/weights/uvh26/UVH-26-MV-YOLOv11-S.pt`.

Each verification run uses its own isolated scratch and evidence directories:

```bash
export RUN_ID="run-$(date +%Y%m%d-%H%M%S)"
export SCRATCH="/tmp/atcs-verify-vision-$RUN_ID"
export EVIDENCE="/Users/dhritiman/Documents/dev/atcs/validation_results/verify_vision/$RUN_ID"
mkdir -p "$SCRATCH" "$EVIDENCE"

# Seed a disposable 30-frame traffic clip (uses DETRAC val frames if present, else synthetic vehicles)
.agents/skills/verify-vision/scripts/verify_vision.sh seed-clip "$SCRATCH/clip.mp4"
```

Readiness criteria:
- `seed-clip` exits `0` and writes a readable non-empty MP4 at `"$SCRATCH/clip.mp4"`.
- For `run-pipeline`, stdout emits `# ATCS Traffic Perception Pipeline (v4.0)` and `[BRIDGE] Standalone mode active` followed by `[STANDALONE TELEMETRY (Seq: ...)]` JSON lines.

## Doctor

Run this read-only health check before driving any feature:

```bash
.agents/skills/verify-vision/scripts/verify_vision.sh doctor
```

It verifies:
- `/Users/dhritiman/Documents/dev/atcs/vision/venv/bin/python` exists and imports `torch`, `ultralytics`, `cv2`, `numpy`.
- Apple Silicon `mps` backend status.
- Default weights (`vision/weights/uvh26/UVH-26-MV-YOLOv11-S.pt`) and class list (`uvh_classes.txt`) exist.
- Core perception, inference, and controller schema modules exist.

## Drive

Drive features through `.agents/skills/verify-vision/scripts/verify_vision.sh`:

- **Live perception pipeline (`pipeline.py`):**
  ```bash
  .agents/skills/verify-vision/scripts/verify_vision.sh run-pipeline "$SCRATCH/clip.mp4" "$EVIDENCE"
  ```
- **Image/video detection (`infer.py`):**
  ```bash
  .agents/skills/verify-vision/scripts/verify_vision.sh run-infer "$SCRATCH/clip.mp4" "$EVIDENCE"
  ```
- **Multi-object stopline counting (`track_and_count.py`):**
  ```bash
  .agents/skills/verify-vision/scripts/verify_vision.sh run-track "$SCRATCH/clip.mp4" "$EVIDENCE"
  ```
- **Vision automated unit & E2E suite (`vision/tests/`):**
  ```bash
  .agents/skills/verify-vision/scripts/verify_vision.sh run-unit-tests "$EVIDENCE"
  ```

You can append extra CLI flags after `<evidence_dir>` (for example `--conf 0.15 --num-lanes 3 --model-mode multiclass`).

## Isolation

- `--standalone --no-show` runs on distinct `RUN_ID`s are completely isolated and safe to run sequentially or side by side.
- Live hardware inputs (`--source 0` webcam) and live serial (`/dev/cu.usbmodem5B900309611`) are shared host resources: never drive them concurrently or without verifying no other process holds the device.

## Evidence

All proof artifacts live under `/Users/dhritiman/Documents/dev/atcs/validation_results/verify_vision/$RUN_ID/` and survive cleanup:
- `pipeline.log` & `exit_code.txt`: full CLI command, stdout/stderr, and exit code.
- `telemetry_validation.json`: packet-by-packet Canonical Schema v1 validation via `controller/telemetry_schema.py::parse_and_validate_telemetry` (checks finite `Q`, `PCU`, `D_tail_m`, `pcu_upstream`, `inflow_pcu`, `arrival_rate_pcu_s`, `calibrated`, `fresh`, `valid`, monotonically increasing `seq`).
- `infer_out/` / `track_out/`: saved annotated images or MP4 videos with bounding boxes and HUD overlays.

## Cleanup

Remove disposable scratch files and any PIDs started inside `$SCRATCH` (never kill by process name; never delete `$EVIDENCE`):

```bash
.agents/skills/verify-vision/scripts/verify_vision.sh cleanup "$SCRATCH"
```

## Helpers

Executable script: `.agents/skills/verify-vision/scripts/verify_vision.sh`

- `doctor` — read-only environment, weights, and module check.
- `seed-clip <out_mp4>` — build a disposable 30-frame traffic video into `/tmp`.
- `run-pipeline <source> <evidence_dir> [extra_args...]` — run `perception/pipeline.py` standalone + validate emitted telemetry schema.
- `run-infer <source> <evidence_dir> [extra_args...]` — run `inference/infer.py --save --no-show` and save annotated outputs.
- `run-track <source> <evidence_dir> [extra_args...]` — run `inference/track_and_count.py --save --no-show` and save tracking video.
- `run-unit-tests <evidence_dir>` — run `unittest discover -s tests` inside `vision/`.
- `cleanup <scratch_dir>` — kill tracked PIDs (if any) and delete `/tmp/atcs-verify-vision-*`.
