# UVH-26 Multiclass PCU Mapping

Resolves the 14 Indian traffic categories emitted by `UVH-26-MV-YOLOv11-S.pt` into canonical ATCS categories and Indian IRC PCU weights (`1.0`, `1.2`, `0.5`, `1.4`, `2.5`) inside `vehicle_taxonomy.py`.

## Sub-features

- `uvh26-auto-mode`: Auto-detects multiclass mode from `model.names` (`nc=14`) without requiring `--model-mode multiclass`.
- `uvh26-pcu-weights`: Assigns `CAR=1.0`, `AUTO_RICKSHAW=1.2`, `TWO_WHEELER=0.5`, `VAN=1.4`, `BUS/TRUCK=2.5`, and drops `Others` (`None`).
- `uvh26-single-class-fallback`: Preserves `best.pt` single-class compatibility when `--weights` points to `model_p2_960_safe/weights/best.pt` or `--model-mode single_class` is passed.

## How to get to it (user POV)

- Pass `--weights vision/weights/uvh26/UVH-26-MV-YOLOv11-S.pt` (now default) to `perception/pipeline.py`, or invoke `resolve_pcu()` / `map_source_label("uvh26", label)` from `vision/perception/vehicle_taxonomy.py`.

## Driving it with verify_vision.sh

Preconditions:

- `verify_vision.sh doctor` reports `UVH-26-MV-YOLOv11-S.pt` present.
- Test image available (e.g. from `vision/dataset_multiclass/images/val/` or a seeded clip `$SCRATCH/clip.mp4`).

- **Verify default multiclass telemetry vs single-class weighting.** Run `.agents/skills/verify-vision/scripts/verify_vision.sh run-pipeline "$SCRATCH/clip.mp4" "$EVIDENCE/multiclass"` and `.agents/skills/verify-vision/scripts/verify_vision.sh run-pipeline "$SCRATCH/clip.mp4" "$EVIDENCE/single_cls" --model-mode single_class`. Both exit `0` with `invalid_count == 0`.
- **Verify per-class detection on an image.** Run `.agents/skills/verify-vision/scripts/verify_vision.sh run-infer vision/dataset_multiclass/images/val/detrac_MVI_20064_img00001.jpg "$EVIDENCE/infer_check" --conf 0.25`. Exit code is `0` and `$EVIDENCE/infer_check/infer_out/` contains the saved annotated `.jpg`.
- **Confirm taxonomy mapping invariants.** Run `.agents/skills/verify-vision/scripts/verify_vision.sh run-unit-tests "$EVIDENCE/unit"`. `test_vehicle_taxonomy.py` and `test_multiclass_pipeline.py` pass inside the `63`-test suite (`OK`).

## Gotchas

- `resolve_pcu("Others", True)` intentionally returns `(None, None)` so ambiguous UVH-26 `Others` detections do not inflate PCU counts.
- `Two-wheeler` and `Three-wheeler` require exact `UVH26_SOURCE_MAP` keys in `vehicle_taxonomy.py` (hyphenated strings); changing `uvh_classes.txt` spelling breaks resolution.
