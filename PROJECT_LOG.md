# Project Activity Log

### [2026-11-03] - Repository Organisation and Submodule Cleanup
- **Requested:** Audit and clean up the ATCS repository structure across submodules, move unused 20 MB firmware header, organize firmware profiling logs, separate model training from inference pipelines, organize controller tests into subdirectories, and keep root documentation and scripts ignored without modifying core logic.
- **Changed:**
  - `firmware/`: Moved `include/model_data.h` to `model_training/runs/tflite/model_data.h`; moved `profile-*.txt` to `firmware/profiling/`; removed compiled native test binaries from `test/`; updated `firmware/.gitignore`.
  - `controller/`: Moved `test_adaptive_scenarios.py`, `test_scheduler.py`, and `stress_test.py` into `controller/tests/` with robust import paths; kept `adaptive_controller.py`, `telemetry_schema.py`, and `telemetry_replay.py` in controller root.
  - `model_training/`: Separated training scripts (`train.py`, `val.py`, `export_tflite.py`, `verify_annotations.py`) into `model_training/training/`; moved vision inference scripts (`bridge_controller.py`, `track_and_count.py`, `infer.py`, `benchmark_counting.py`) into `model_training/inference/`; updated default path anchors.
  - Root: Created `PROJECT_LOG.md`; created `docs/cleanup_report.md`. Kept `docs/` and `scripts/` ignored in `.gitignore`.
- **Verified:**
  - Ran C++ native verification suite: `clang++ -std=c++17 test/test_native_controller.cpp -o test/test_native_controller && ./test/test_native_controller` (16 of 16 tests passed).
  - Ran Python controller test suite: `tests/test_scheduler.py` (6 of 6 passed), `tests/test_adaptive_scenarios.py` (6 of 6 passed), `tests/stress_test.py` (65,500 ticks, 0 invariant violations).
  - Ran `--help` argument validation on all 8 scripts in `model_training/training/` and `model_training/inference/` via `model_training/venv/bin/python` (all exited with code 0).
- **Status:** Completed

### [2026-11-03] - Commit Submodule and Repository Organisation
- **Requested:** Commit everything properly across submodules and repository root.
- **Changed:** Committed changes in `firmware/` (commit `7867273`), `controller/` (commit `e60348d`), and `model_training/` (commit `6432a93`); updated submodule commit pointers and committed `PROJECT_LOG.md` in root repository.
- **Verified:** Checked `git status` across all submodules and root repository confirming clean working trees and synchronized commit pointers.
- **Status:** Completed

### [2026-11-04] - Bridge Controller Tracking, Queue, and Telemetry Hardening
- **Requested:** Fix bugs identified in `bridge_controller.py` across vehicle tracking, speed estimation, queue grouping, stopline detection, PCU calculations, telemetry generation, serial reconnection, dead code, and unused variables.
- **Changed:**
  - `model_training/inference/bridge_controller.py`:
    - Speed & Tracking: Added sub-centimeter contact noise deadband (< 8cm); widened frame-drop guard to 1.5s while preserving established queue state; implemented majority voting class and PCU stabilization in `VehicleTrackState`.
    - Queue Grouping: Integrated physical vehicle length compensation (`CATEGORY_LENGTH_M`) in gap calculation; partitioned lanes into stopline vs upstream clusters without dropping secondary stopped vehicles; resolved median tie-breaking toward latest frame.
    - PCU: Added explicit mapping for `"van"` to 1.4 PCU.
    - Telemetry & Serial: Added `threading.Lock` and `is_connected` property for thread-safe serial access; implemented rx buffer chunk accumulation to prevent partial line reads; added `--allow-approx-calib` flag to permit `valid=True` telemetry without homography JSON; added configurable `--telemetry-rate` (default 2.0 Hz); displayed serial echo feedback on HUD.
    - Code Hygiene: Removed unused variables (`current_frame_ids`, `source_input`, `source_timestamp_ms`, duplicate `estimate_valid`).
- **Verified:** Ran CLI `--help` argument validation and executed automated unit test verifying PCU mapping, speed deadband, vehicle length queue clustering, tie-breaking median smoothing, and approximate calibration telemetry generation.
- **Status:** Completed

### [2026-11-04] - Traffic Perception Reorganisation and Standardization
- **Requested:** Rename `bridge_controller.py` to `traffic_perception.py`, reorganize into 11 logical sections, extract OpenCV visualization and capture factory functions, evaluate modular extraction, update references across repository, and verify behavior preservation.
- **Changed:**
  - `model_training/inference/`: Renamed `bridge_controller.py` to `traffic_perception.py`; structured cleanly into 11 sections (Imports & Constants, Configuration & Validation, Calibration, Tracking & Speed, Queue & Smoothing, PCU Mapping, Telemetry, Video Input, Visualization, Pipeline, Entry Point); removed dead code and redundant assignments.
  - `firmware/test/test_native_controller.cpp`: Updated telemetry packet comment reference to `traffic_perception.py`.
  - `docs/atcs_comprehensive_technical_report.md` & `docs/cleanup_report.md`: Updated perception script references.
- **Verified:**
  - Verified Python syntax and CLI `--help` on `traffic_perception.py`.
  - Executed automated unit tests covering PCU mapping, speed deadband, vehicle length gap clustering, tie-breaking median smoothing, and telemetry schema serialization.
  - Executed C++ native verification suite (`test_native_controller.cpp`: 16 of 16 tests passed).
  - Executed Python controller verification suites (`test_scheduler.py` and `test_adaptive_scenarios.py`: 12 of 12 tests passed).
- **Status:** Completed

### [2026-11-04] - Traffic Perception Modular Refactoring
- **Requested:** Refactor `traffic_perception.py` into four focused modules (`traffic_perception.py`, `traffic_analysis.py`, `telemetry.py`, `visualization.py`), simplify observation history, synchronize class and PCU, remove unused parameters/variables, ensure safe serial fallback, and update cleanup documentation.
- **Changed:**
  - `model_training/inference/`:
    - Created `traffic_analysis.py`: Contains `RoadHomographyCalibrator`, `VehicleTrackState`, `LaneQueue`, `LaneAwareQueueEstimator`, `resolve_pcu`, and vehicle taxonomy/length constants. Replaced 20-element history deque with minimal previous observation state. Synchronized majority class voting with PCU. Removed unused `lane_id` parameter.
    - Created `telemetry.py`: Contains `NonBlockingTelemetryBridge`. Removed unused `frame_wall_ms` parameter and `last_diagnostic_record`. Guarded serial references for safe standalone operation without `pyserial`.
    - Created `visualization.py`: Contains all OpenCV drawing functions (`draw_approach_corridor`, `draw_moving_vehicle`, `draw_queued_vehicle`, `draw_heads_up_display`).
    - Refactored `traffic_perception.py`: Streamlined to 382 lines as the main pipeline entry point and orchestrator.
  - `docs/cleanup_report.md`: Appended Section 5 documenting module breakdown, line counts, code removals, simplifications, and verification.
- **Verified:** Ran syntax validation, CLI `--help`, 7-stage automated unit verification, C++ native verification suite (16 of 16 passed), and Python controller scenarios (12 of 12 passed).
- **Status:** Completed

### [2026-11-04] - Perception Modules Minimization and Simplification
- **Requested:** Review and minimize all four perception modules (`traffic_perception.py`, `traffic_analysis.py`, `telemetry.py`, `visualization.py`) to make each file as concise as reasonably possible without losing functionality, logical clarity, error handling, or important behaviour.
- **Changed:**
  - `model_training/inference/traffic_analysis.py`: Reduced from 383 to 333 lines (-13.1%). Removed unreachable dead code in `smooth()`, consolidated homography bounds checks, used `np.hypot()`, and streamlined clearance clustering while preserving all algorithm constants, thresholds, and hysteresis.
  - `model_training/inference/telemetry.py`: Reduced from 157 to 135 lines (-14.0%). Streamlined queue dispatching, UART reassembly, and reconnection logic while preserving exact JSON telemetry contract and thread safety.
  - `model_training/inference/visualization.py`: Reduced from 132 to 78 lines (-40.9%). Extracted internal `_put_text()` helper to eliminate repetitive font, scale, and antialiasing arguments across drawing routines while preserving visual overlays and HUD elements.
  - `model_training/inference/traffic_perception.py`: Reduced from 382 to 256 lines (-33.0%). Streamlined checkpoint resolution, argument range validation, loop tracking iteration, and guaranteed resource cleanup in `finally` block.
  - `docs/cleanup_report.md`: Appended Section 6 documenting line counts, simplifications, and verification results.
- **Verified:**
  - Validated CLI `--help` on `traffic_perception.py` (exit code 0).
  - Executed 7-stage automated perception test suite (PCU resolution, tracking hysteresis, speed deadband, vehicle length gap clustering, tie-breaking median smoothing, telemetry packet generation with `--allow-approx-calib`, standalone operation without `pyserial`, and synthetic frame visualization: all passed).
  - Executed C++ native verification suite (`test_native_controller.cpp`: 16 of 16 tests passed).
  - Executed Python controller verification suites (`test_scheduler.py` and `test_adaptive_scenarios.py`: 12 of 12 tests passed).
- **Status:** Completed

### [2026-11-04] - Perception Resource Cleanup and Telemetry Lifecycle Hardening
- **Requested:** Address code review findings: ensure all resources close if initialization raises an exception in `traffic_perception.py`, verify `model.names` compatibility (dict, list, tuple), resolve telemetry worker shutdown race in `telemetry.py`, and ensure standalone telemetry logs outgoing packets when `pyserial` is missing.
- **Changed:**
  - `model_training/inference/traffic_perception.py`: Wrapped initialization and main loop in a unified `try...finally` block guaranteeing that `cap.release()`, `bridge.close()`, and `cv2.destroyAllWindows()` execute on exceptions, `sys.exit()`, or user interruptions. Added `get_model_class_name()` helper providing safe class resolution across `dict`, `list`, or `tuple` formats for `model.names`.
  - `model_training/inference/telemetry.py`: Resolved shutdown race by closing any newly-opened serial instance if `stop_event` is set, executing `worker_thread.join()` prior to final close, wrapping the worker loop in `try...finally` to guarantee `safe_close()`, and setting `_last_print_connected = False` when `pyserial` is not installed so standalone telemetry packets are logged to stdout.
- **Verified:**
  - Verified `get_model_class_name()` with dictionary, list, and tuple class name containers.
  - Verified rapid thread shutdown and clean standalone packet logging to stdout when running without serial hardware or `pyserial`.
  - Executed 7-stage automated perception test suite (all passed).
  - Executed C++ native verification suite (`test_native_controller.cpp`: 16 of 16 tests passed).
  - Executed Python controller verification suites (`test_scheduler.py` and `test_adaptive_scenarios.py`: 12 of 12 tests passed).
- **Status:** Completed

### [2026-11-04] - Separate Traffic Perception Pipeline from Model Inference
- **Requested:** Reorganize the inference directory so file organization accurately reflects domain responsibilities, moving perception pipeline modules into a dedicated directory within `model_training`.
- **Changed:**
  - Created `model_training/perception/` and moved perception modules into it:
    - `traffic_perception.py`: Pipeline entry point and orchestrator.
    - `traffic_analysis.py`: Calibration, tracking, queue estimation, PCU mapping.
    - `telemetry.py`: ESP32-S3 serial telemetry bridge.
    - `visualization.py`: OpenCV overlays and HUD display.
    - `__init__.py`: Package initialization.
  - Added relative/absolute import fallback in `traffic_perception.py` to allow execution as both a direct script and an importable package (`from perception.traffic_perception import ...`).
  - Retained pure inference, tracking inference, and benchmarking utilities in `model_training/inference/` (`infer.py`, `track_and_count.py`, `benchmark_counting.py`, `__init__.py`).
  - Updated technical report reference in `docs/atcs_comprehensive_technical_report.md`.
- **Verified:**
  - Verified package import: `import perception.traffic_perception`.
  - Verified CLI `--help` on all scripts in `model_training/perception/` and `model_training/inference/`.
  - Executed 7-stage automated perception test suite in `model_training/perception/` (all passed).
  - Executed C++ native verification suite (`test_native_controller.cpp`: 16 of 16 tests passed).
  - Executed Python controller verification suites (`test_scheduler.py` and `test_adaptive_scenarios.py`: 12 of 12 tests passed).
- **Status:** Completed

### [2026-11-04] - End-to-End Perception Pipeline Runtime Verification
- **Requested:** Perform a comprehensive runtime execution check across all modules in `model_training/perception/` to verify defect-free execution.
- **Changed:**
  - No source code changes required. Cleaned up temporary test video artifacts.
- **Verified:**
  - Executed `perception/traffic_perception.py` end-to-end on extracted video clip with real model weights (`runs/detect/model_p2_960_safe/weights/best.pt`), ByteTrack tracking, planar homography, lane assignment, and serial telemetry generation.
  - Executed targeted unit calls on `traffic_analysis.py` (PCU resolution, tracking state, speed deadband, queue estimation, median smoothing).
  - Executed non-blocking dispatch and shutdown on `telemetry.py`.
  - Executed synthetic frame overlay rendering on `visualization.py`.
  - All tests exited with code 0 and zero warnings.
- **Status:** Completed

### [2026-11-04] - Minimize Inference and Tracking Scripts
- **Requested:** Review and minimize `benchmark_counting.py`, `infer.py`, and `track_and_count.py` in `model_training/inference/` while preserving intended functionality, evaluation methodology, CLI options, and resource cleanup.
- **Changed:**
  - `model_training/inference/benchmark_counting.py`: Reduced from 439 to 350 lines (-20.3%). Streamlined XML parsing, ignored region filtering, vectorized IoU calculation, and metric aggregation while strictly preserving Hungarian matching, ID-switch counts, and summary reporting.
  - `model_training/inference/infer.py`: Reduced from 423 to 308 lines (-27.2%). Streamlined weight resolution, HUD rendering, and rolling metric calculations; preserved image, folder, webcam, and video inputs; guaranteed capture, writer, and window cleanup in `finally`.
  - `model_training/inference/track_and_count.py`: Reduced from 358 to 257 lines (-28.2%). Streamlined trajectory processing, directional stopline crossing checks, and frame generator; preserved single-count per track ID and queue occupancy vs throughput terminology.
  - `docs/cleanup_report.md`: Appended Section 7 documenting line count changes, simplifications, and verification results.
- **Verified:**
  - Validated CLI `--help` on all three scripts (exit code 0).
  - Executed unit tests for `benchmark_counting.py` (point-in-box, IoU matrix, mock UA-DETRAC XML sequence parsing).
  - Executed unit tests and synthetic benchmark run for `infer.py`.
  - Executed unit tests and synthetic video tracking run for `track_and_count.py`.
- **Status:** Completed

### [2026-11-04] - Commit Submodules and Repository Refactoring
- **Requested:** Verify all submodules and code for errors, then commit changes properly.
- **Changed:**
  - `firmware/`: Committed comment reference update in `test/test_native_controller.cpp` (commit `47d47cf`).
  - `model_training/`: Committed separation of perception pipeline into `perception/`, minimization of perception modules and inference utilities (`infer.py`, `track_and_count.py`, `benchmark_counting.py`) (commit `e57feb5`).
  - Root: Updated submodule references and `PROJECT_LOG.md`.
- **Verified:**
  - Executed C++ native test suite (`test_native_controller.cpp`: 16 of 16 tests passed).
  - Executed Python controller scenario test suite (12 of 12 tests passed) and 65,500-tick stress test (0 invariant violations).
  - Executed perception and inference verification suite across all modules (100% passed).
- **Status:** Completed
