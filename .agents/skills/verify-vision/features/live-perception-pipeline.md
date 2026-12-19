# Live Perception Pipeline

Runs `vision/perception/pipeline.py` (backed by `ApproachStream` / `PixelCorridorMapper` in `vision/perception/approach_stream.py`) on a traffic video to produce multi-object tracks, linear pixel-corridor lane queues, arrival rates, and Canonical Schema v1 JSON telemetry packets.

## Sub-features

- `pipeline-detect-track`: Runs `UVH-26-MV-YOLOv11-S.pt` with ByteTrack (`persist=True`) on 1–4 approach feeds (`--source` or `--sources N=...,S=...,E=...,W=...`).
- `pipeline-queue-cluster`: Captures full-corridor stationary queues (`--max-vehicle-gap-m 45.0`, `--stopline-threshold-m 45.0`, `Q`, `PCU`, `D_tail_m`) and moving approaching inflow (`inflow_pcu`, `arrival_rate_pcu_s`, `total_arrivals`).
- `pipeline-telemetry-emit`: Emits schema-valid JSON telemetry at `--telemetry-rate` Hz in `--standalone` mode (or over shared USB-UART serial, including `--companion-approaches`).

## How to get to it (user POV)

- Run `python perception/pipeline.py --source <video_or_cam> --standalone` in `vision/` (omit `--no-show` for interactive OpenCV HUD; pass `--no-show` for headless verification).

## Driving it with verify_vision.sh

Preconditions:

- `verify_vision.sh doctor` reports `OK`.
- `SCRATCH` and `EVIDENCE` directories exist, and `$SCRATCH/clip.mp4` is seeded via `seed-clip`.

- **Execute headless pipeline.** Run `.agents/skills/verify-vision/scripts/verify_vision.sh run-pipeline "$SCRATCH/clip.mp4" "$EVIDENCE"`. Process exits `0` (`exit_code.txt` reads `0`).
- **Verify startup banner & standalone bridge.** Inspect `$EVIDENCE/pipeline.log`. Output contains `# ATCS Traffic Perception Pipeline (v4.0)`, `[BRIDGE] Standalone mode active`, and `[INFO] Video feed ended or completed.`.
- **Confirm Canonical Schema v1 telemetry & active queue/arrival values.** Inspect `$EVIDENCE/telemetry_validation.json`. `packet_count >= 1`, `invalid_count == 0`, `last_packet.calibrated == true`, `last_packet.valid == true`, and `seqs` are strictly increasing starting at `1`.
- **Verify gap-clustering sensitivity (optional parameter drive).** Re-run with `--max-vehicle-gap-m 10.0` into a fresh `$EVIDENCE/gap10` directory. Process exits `0` and produces valid packets.
- **Verify 4-approach or companion-leg multiplexing (optional).** Pass `--companion-approaches` (single source) or `--sources N="$SCRATCH/clip.mp4",S="$SCRATCH/clip.mp4"` and confirm packets for multiple approach legs validate cleanly.

## Gotchas

- `PixelCorridorMapper` (defined in `vision/perception/approach_stream.py`, re-exported by `pipeline.py`) sets `calibrated=true` without requiring `--calib-file` (homography was removed from the live pipeline); `D_tail_m` is approximate linear vertical scaling (`0.90H` to `0.05H` mapped to `0..45m`), not true ground-plane meters.
- If a clip is shorter than `1.0s` or vehicles move fast continuously, stationary `Q` stays `0` while `arrival_rate_pcu_s` and `inflow_pcu` may still be non-zero; `seed-clip` repeats the final frame for `1.2s` specifically to exercise stationary dwell hysteresis.
- Do not pass `--no-show` if you are manually inspecting bounding boxes on screen; for automated agent verification, always pass `--no-show` via `verify_vision.sh`.
