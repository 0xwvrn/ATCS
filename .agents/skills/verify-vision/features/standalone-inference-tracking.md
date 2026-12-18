# Standalone Inference & Counting

Provides offline/benchmarking detection (`vision/inference/infer.py`) and stopline directional throughput counting (`vision/inference/track_and_count.py`) using the default UVH-26 YOLOv11-S checkpoint.

## Sub-features

- `infer-image-and-video`: Saves annotated detections and reports per-frame latency/FPS summary.
- `track-directional-count`: Tracks ByteTrack/BoT-SORT IDs across a horizontal stopline ratio and increments directional throughput (`down`, `up`, `both`).

## How to get to it (user POV)

- Run `python inference/infer.py --source <img_or_video> --save` or `python inference/track_and_count.py --source <video> --save` inside `vision/`.

## Driving it with verify_vision.sh

Preconditions:

- `verify_vision.sh doctor` reports `OK`.
- `$SCRATCH/clip.mp4` is seeded via `seed-clip`.

- **Run detection inference & save annotated video.** Execute `.agents/skills/verify-vision/scripts/verify_vision.sh run-infer "$SCRATCH/clip.mp4" "$EVIDENCE/infer"`. Exit code `0`; `$EVIDENCE/infer/infer.log` prints `INFERENCE BENCHMARK SUMMARY` with mean latency and FPS; `$EVIDENCE/infer/infer_out/` contains an annotated `.mp4`.
- **Run directional stopline tracking & throughput count.** Execute `.agents/skills/verify-vision/scripts/verify_vision.sh run-track "$SCRATCH/clip.mp4" "$EVIDENCE/track" --direction down`. Exit code `0`; `$EVIDENCE/track/track.log` prints `Tracking session completed.`, `Total Processed Frames`, and `Total Cumulative Throughput`; `$EVIDENCE/track/track_out/tracking_clip.mp4` exists and is non-empty.

## Gotchas

- `track_and_count.py` defaults to `--conf 0.35`, whereas `infer.py` and `pipeline.py` default to `--conf 0.25`.
- On macOS headless/CI invocations, omit `--no-show` only when a GUI display session is attached; otherwise `cv2.imshow` can block or error. `verify_vision.sh` passes `--no-show` automatically.
