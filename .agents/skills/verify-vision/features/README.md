# ATCS Vision Verification Map

Maintained user-path verification index for the ATCS Vision subsystem. Read this index before driving any feature, then follow the matching feature recipe verbatim.

## Baseline Preconditions

- Use `/Users/dhritiman/Documents/dev/atcs/vision/venv/bin/python` via `.agents/skills/verify-vision/scripts/verify_vision.sh`.
- Run `.agents/skills/verify-vision/scripts/verify_vision.sh doctor` and confirm `OK` with `UVH-26-MV-YOLOv11-S.pt` present.
- Create per-run scratch and proof directories:
  - `SCRATCH="/tmp/atcs-verify-vision-$RUN_ID"`
  - `EVIDENCE="/Users/dhritiman/Documents/dev/atcs/validation_results/verify_vision/$RUN_ID"`
- Seed disposable input video (`$SCRATCH/clip.mp4`) with `seed-clip`; never modify source datasets in `vision/dataset*` or `data/`.
- Never drive hardware camera `--source 0` or live ESP32 serial `/dev/cu.usbmodem5B900309611` concurrently across runs.

## Driving Conventions

- Always drive CLI features through `.agents/skills/verify-vision/scripts/verify_vision.sh` with `--standalone --no-show` unless explicitly testing live GUI or serial hardware.
- Keep all command flags explicit (`--device mps`, `--conf`, `--num-lanes`, `--model-mode`).
- Preserve `$EVIDENCE` after running `cleanup "$SCRATCH"`.

## Proof and Skip Reporting

- Capture the exact command, exit code (`exit_code.txt`), full log output (`*.log`), schema validation (`telemetry_validation.json`), and any rendered visual files (`infer_out/` / `track_out/`).
- Report an unreachable path (e.g., missing DETRAC dataset, absent USB serial hardware) honestly with the attempted command and unmet precondition.

## Features

- [Live Perception Pipeline](./live-perception-pipeline.md): End-to-end video ingestion, ByteTrack, `PixelCorridorMapper` queue/PCU/arrival telemetry, and Canonical Schema v1 validation.
- [UVH-26 Multiclass PCU Mapping](./uvh26-multiclass-pcu.md): Canonical class resolution and IRC PCU aggregation for Indian road traffic classes (`Hatchback`/`Sedan`/`SUV`/`MUV`, `Three-wheeler`, `Two-wheeler`, `Bus`/`Truck`, `Van`).
- [Standalone Inference & Counting](./standalone-inference-tracking.md): Annotated detection output (`infer.py`) and stopline directional throughput counting (`track_and_count.py`).
- [Stream Health & Failsafe](./stream-health-failsafe.md): Stale/frozen-frame detection, zeroed `valid=false`/`fresh=false` fail-safe packets, and unit test verification.
