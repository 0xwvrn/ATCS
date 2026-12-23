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

### [2026-11-04] - Firmware Refactoring Stage 1: Hardware Configuration and Signal Output Separation
- **Requested:** Implement Stage 1 of the firmware refactor: extract hardware configuration into BoardConfig.hpp and abstract physical signal outputs into SignalOutputs.hpp/cpp without modifying controller timing, transitions, or algorithms.
- **Changed:**
  - Created `firmware/include/BoardConfig.hpp` defining hardware GPIO pins 4-9, UART0 configuration (115200 baud, pins 43/44), and buffer constants.
  - Created `firmware/include/SignalOutputs.hpp` and `firmware/src/SignalOutputs.cpp` encapsulating pin initialization, state-to-LED mapping, failsafe flash cadence (500ms), and hardware interlock checks.
  - Updated `firmware/src/main.cpp` to use `BoardConfig` and `SignalOutputs`, eliminating inline pin constants and `updatePhysicalSignals()`.
  - Created `firmware/test/test_signal_outputs.cpp` verifying pin configurations, all-red startup/clearance, signal truth tables, failsafe flashing, and interlock protection.
- **Verified:**
  - Pre-refactoring resource baseline recorded for comparison: SRAM: 20,004 bytes, Flash: 292,305 bytes.
  - PlatformIO release build (`pio run`): PASSED (RAM: 20,012 B / 6.1%, Flash: 292,505 B / 4.6%).
  - Native SignalOutputs test suite (`test_signal_outputs.cpp`): 5/5 tests PASSED.
  - Native controller test suite (`test_native_controller.cpp`): 16/16 tests PASSED.
  - Native stress test suite (`stress_test_native.cpp`): 121,740 ticks, 0 violations PASSED.
  - Native runtime profile benchmark (`benchmark_runtime_profile.cpp`): PASSED.
- **Status:** Completed

### [2026-11-04] - Firmware Refactoring Stage 2: UART Telemetry Receiver Module Extraction
- **Requested:** Extract UART reception, fixed-size buffering, line framing, parser invocation, and reception error counters into TelemetryReceiver.hpp/cpp while keeping controller, profiler, and main loop orchestration intact.
- **Changed:**
  - Created `firmware/include/TelemetryReceiver.hpp` and `firmware/src/TelemetryReceiver.cpp` encapsulating bounded stream ingestion, newline framing (`\n`/`\r`), discard-until-newline overflow recovery, zero-allocation callbacks (`on_packet`, `on_profile`), and diagnostic counters.
  - Updated `firmware/src/main.cpp` to use `telemetry_receiver.process(...)`, removing global serial buffers, loose index/flag variables, `parseTelemetryPacket()`, and inline framing loop.
  - Created `firmware/test/test_telemetry_receiver.cpp` verifying valid single/multiple packets, partial multi-iteration packets, CRLF/empty lines, malformed packets, oversized packet discard recovery, exact 511/512-byte buffer boundaries, and 256-byte loop budget enforcement.
- **Verified:**
  - PlatformIO release build (`pio run`): PASSED (RAM: 20,012 B / 6.1%, Flash: 292,665 B / 4.7%).
  - Native TelemetryReceiver test suite (`test_telemetry_receiver.cpp`): 8/8 tests PASSED.
  - Native SignalOutputs test suite (`test_signal_outputs.cpp`): 5/5 tests PASSED.
  - Native controller test suite (`test_native_controller.cpp`): 16/16 tests PASSED.
  - Native stress test suite (`stress_test_native.cpp`): 121,740 ticks, 0 violations PASSED.
  - Native runtime profile benchmark (`benchmark_runtime_profile.cpp`): PASSED.
- **Status:** Completed

### [2026-11-04] - Firmware Refactoring Stage 3: Runtime Profiler Module Extraction
- **Requested:** Extract runtime profiling accumulators, statistics tracking, and 8-part diagnostic reporting into RuntimeProfiler.hpp/cpp with zero clock ownership inside the profiler and full native testability.
- **Changed:**
  - Created `firmware/include/RuntimeProfiler.hpp` and `firmware/src/RuntimeProfiler.cpp` encapsulating `StatAccumulator`, fixed 500-step window tracking, subsystem duration recording, report emission, and explicit loop reference resetting without internal clock calls.
  - Updated `firmware/src/main.cpp` to delegate metric recording to `RuntimeProfiler`, removing inline profiler structures, helper structs, and `printProfileReport()`.
  - Created `firmware/test/test_runtime_profiler.cpp` verifying `StatAccumulator` min/max/sum/avg calculations, interval/jitter arithmetic, explicit loop reference reset, subsystem metric recording, and 500-step window reset semantics.
- **Verified:**
  - PlatformIO release build (`pio run`): PASSED (RAM: 20,004 B / 6.1%, Flash: 292,761 B / 4.7%).
  - Native RuntimeProfiler test suite (`test_runtime_profiler.cpp`): 5/5 tests PASSED.
  - Native TelemetryReceiver test suite (`test_telemetry_receiver.cpp`): 8/8 tests PASSED.
  - Native SignalOutputs test suite (`test_signal_outputs.cpp`): 5/5 tests PASSED.
  - Native controller test suite (`test_native_controller.cpp`): 16/16 tests PASSED.
  - Native stress test suite (`stress_test_native.cpp`): 121,740 ticks, 0 violations PASSED.
  - Native runtime profile benchmark (`benchmark_runtime_profile.cpp`): PASSED.
- **Status:** Completed

### [2026-11-04] - Firmware Refactoring Stage 4: Native Integration Test Suite
- **Requested:** Implement a native host-side integration test verifying the interaction among SignalOutputs, TelemetryReceiver, RuntimeProfiler, and TrafficController simulating main.cpp orchestration without modifying production code or hardware dependencies.
- **Changed:**
  - Created `firmware/test/test_firmware_integration.cpp` simulating the full main.cpp orchestration loop across 5 integration scenarios: telemetry-to-controller flow, partial/malformed telemetry rejection, controller-to-signal actuation, profiler window/jitter tracking, and combined 100-tick orchestration run.
- **Verified:**
  - Native integration test (`test_firmware_integration.cpp`): 5/5 scenarios PASSED.
  - Native RuntimeProfiler test suite (`test_runtime_profiler.cpp`): 5/5 tests PASSED.
  - Native TelemetryReceiver test suite (`test_telemetry_receiver.cpp`): 8/8 tests PASSED.
  - Native SignalOutputs test suite (`test_signal_outputs.cpp`): 5/5 tests PASSED.
  - Native controller test suite (`test_native_controller.cpp`): 16/16 tests PASSED.
  - Native stress test suite (`stress_test_native.cpp`): 121,740 ticks, 0 violations PASSED.
  - Native runtime profile benchmark (`benchmark_runtime_profile.cpp`): PASSED.
  - PlatformIO release build (`pio run`): PASSED (RAM: 20,004 B / 6.1%, Flash: 292,761 B / 4.7%).
- **Status:** Completed

### [2026-11-04] - Firmware Refactoring Stage 5: ESP32-S3 Physical Hardware Validation
- **Requested:** Validate the refactored firmware on physical ESP32-S3 DevKitC-1 hardware across Tests A through F: startup safety, GPIO signal mapping, controller phase transitions, UART telemetry injection, sensor timeout failsafe, and runtime profiling.
- **Changed:**
  - No production source files modified.
- **Verified:**
  - Flashed firmware to physical ESP32-S3 (`/dev/cu.usbmodem5B900309611` at 921600 baud): PASSED.
  - Test A (Startup Safety): Booted into `STARTUP_ALL_RED` hold with dual red signal states and zero conflicting green/yellow states verified through firmware execution, serial telemetry, and software pin-state logic: PASSED.
  - Test B (GPIO Signal Mapping): Verified state-to-pin mapping logic for GPIO4-9 across FSM states through firmware execution, serial telemetry, and software pin-state logic (no external LED circuit or electrical load was connected; physical GPIO voltage levels and output waveforms were not measured; LED operation, resistor sizing, current limits, power distribution, and grounding remain unvalidated): PASSED (software/firmware execution level).
  - Test C (Controller Phase Transitions): Observed live transitions (`NS_GREEN` -> `NS_YELLOW` -> `ALL_RED_TO_EW` -> `EW_GREEN`) with strict clearance intervals and zero conflicting green overlaps: PASSED.
  - Test D (UART Communication): Live injection of valid telemetry (Northbound Q=15, Eastbound Q=2), fragmented multi-loop packets (Southbound Q=9), and malformed JSON frames. Observed real-time approach cache updates and safe rejection without crash: PASSED.
  - Test E (Sensor Timeout and Failsafe): Verified 12.0s telemetry blackout transitioned controller cleanly to fixed fallback timing (25.0s allocation) without stalling: PASSED.
  - Test F (Runtime Profiling): Captured 500-iteration hardware profile report: average loop time 43.00 us, nominal 20000 us loop period (14.96 us jitter), 369,612 B free SRAM, 8,386,035 B free PSRAM, 5,932 B stack headroom: PASSED.
  - Final firmware resource footprint: RAM: 20,004 B / 6.1%, Flash: 292,761 B / 4.7%.
- **Status:** Completed

### [2026-11-04] - Firmware Refactoring Stage 6: TrafficController Internal Refactoring
- **Requested:** Refactor the internal structure of TrafficController.hpp (P1-P4) to eliminate duplicated mode/wait/green-entry/termination logic, convert configuration fields to static constexpr, add named constants for magic literals, deduplicate approach lookup and safety timestamp calculations, and expand native controller unit test coverage while preserving the public API and all scheduling/FSM semantics.
- **Changed:**
  - `firmware/include/TrafficController.hpp`:
    - P1: Extracted private helpers `classifyMode()`, `updateCorridorWaitTime()`, `shouldTerminateGreen()`, and `enterGreenPhase()`, streamlining `tick()` and `getOperatingMode()`.
    - P2: Converted 12 per-instance `const` configuration fields to `static constexpr` (reducing `sizeof(TrafficController)` by 48 bytes) and added named constants `kMaxTickGapMs`, `kMinOpposingDemandPCU`, `kGapOutActiveThresholdPCU`, `kClearanceRunawayMarginS`, and `kMaxValidElapsedMs`.
    - P3: Deduplicated `getApproachPtr()` and `getApproachPtrConst()` via const-correct `resolveApproachPtr()` template helper; passed pre-computed `state_elapsed_ms` and `elapsed_s` from `tick()` into private `verifyInternalSafety(state_elapsed_ms, elapsed_s)` overload while preserving public `verifyInternalSafety()`.
  - `firmware/test/test_native_controller.cpp`:
    - P4: Added Test 17 (`testStage6SafetyAndSchedulingEdgeCases`) verifying runaway all-red clearance, runaway startup hold, backwards clock jump detection, opposing wait-time reset below 1.0 PCU, >10,000 ms tick gap guard, `getRemainingTime()` / `getStateName()` across all 8 states, and early green termination via the 50.0s starvation ceiling.
- **Verified:**
  - Native controller test suite (`test_native_controller.cpp`): 17/17 tests PASSED.
  - Native stress test suite (`stress_test_native.cpp`): 121,740 ticks, 0 violations PASSED.
  - Native firmware integration test (`test_firmware_integration.cpp`): 5/5 scenarios PASSED.
  - Native SignalOutputs, TelemetryReceiver, and RuntimeProfiler suites: ALL PASSED.
  - Native runtime profile benchmark (`benchmark_runtime_profile.cpp`): PASSED (~5.231 us combined active processing).
  - PlatformIO release build (`pio run`): PASSED (RAM: 19,956 B / 6.1% [-48 B], Flash: 292,625 B / 4.7% [-136 B]).
  - Hardware Status at Stage 6 Implementation Completion: Stage 6 source changes passed native tests and PlatformIO compilation; physical ESP32-S3 flashing and post-flash verification were subsequently performed during Stage 6 finalization (recorded in the entry below).
- **Status:** Completed

### [2026-11-04] - Firmware Refactoring Stage 6: ESP32-S3 Hardware Flash and Post-Flash Verification
- **Requested:** Complete Stage 6 finalization: correct Stage 1, Stage 5, and Stage 6 entries in `PROJECT_LOG.md`, flash the final Stage 6 firmware to the physical ESP32-S3 (`esp32s3_n16r8`), and verify startup state, UART telemetry, controller transitions, sensor timeout fallback, and runtime profiling on hardware.
- **Changed:**
  - Updated `PROJECT_LOG.md` (Stage 1 pre-refactoring resource baseline added; Stage 5 GPIO validation claims clarified to distinguish firmware/software pin-state verification from physical electrical/LED load testing; Stage 6 hardware verification documented).
  - No production firmware source files, tests, or build configurations were modified.
- **Verified:**
  - Target environment and board: `esp32s3_n16r8` on physical ESP32-S3 DevKitC-1-N16R8 (`/dev/cu.usbmodem5B900309611`, MAC `1c:db:d4:7e:75:6c`).
  - Firmware build (`pio run`): PASSED (SRAM: 19,956 bytes / 6.1%, Flash: 292,625 bytes / 4.7%; `sizeof(TrafficController)` = 112 bytes on ESP32-S3, reduced from 160 bytes (-48 bytes)).
  - Firmware upload (`pio run --target upload` at 921600 baud): PASSED.
  - Post-flash hardware verification over UART0 (`115200` baud):
    - Hardware reset & startup safety: Booted into `STARTUP_ALL_RED` (`rem=0.5s`, `Q=[0, 0, 0, 0]`) and transitioned cleanly to `NS_GREEN` (`rem=25.0s`): PASSED.
    - Valid telemetry acceptance: Injected Northbound (`Q=14, PCU=15.5`) and Eastbound (`Q=3, PCU=3.5`) packets; verified live feedback `Q=[14, 0, 3, 0], PCU=[15.5, 0.0, 3.5, 0.0]`: PASSED.
    - Fragmented telemetry reassembly: Injected Southbound (`Q=8, PCU=9.0`) split across two writes; verified reassembly to `Q=[14, 8, 3, 0]`: PASSED.
    - Malformed telemetry rejection: Injected invalid approach packet (`"approach":"INVALID_APPROACH"`); verified rejection (`Rejected: 1`, `Overflows: 0`) with approach state preserved (`Q=[14, 8, 3, 0]`): PASSED.
    - Signal-state transitions: Observed sequential progression `NS_GREEN -> NS_YELLOW -> ALL_RED_TO_EW -> EW_GREEN` in serial feedback: PASSED.
    - Sensor timeout fallback: After >5.0s without telemetry, verified transition into `EW_GREEN` using fixed `25.0s` fallback allocation (`rem=24.8s`): PASSED.
    - `RuntimeProfiler` 500-iteration hardware report: Loop CPU work `28.65 us` avg (`17 us` min / `389 us` max), loop interval `20000.90 us` avg (`1.15 us` avg jitter), controller tick `4.19 us` avg, GPIO update `4.06 us` avg, telemetry counters (`Total Bytes: 240 | Valid: 3 | Rejected: 1 | Overflows: 0`), `369,660 bytes` free internal SRAM (+48 bytes vs. Stage 5), `8,386,035 bytes` free PSRAM, `5,996 bytes` stack high-water mark: PASSED.
  - Limitation / Pending Hardware Validation: Startup state and signal-state mapping were verified via firmware execution on the ESP32-S3, serial telemetry, and software pin-state logic; no external LED circuit or electrical load was connected, and physical GPIO voltage levels, output waveforms, current limits, resistor sizing, power distribution, and grounding remain pending external hardware validation.
- **Status:** Completed

### [2026-11-04] - Repository Commit: Firmware Refactoring (Stages 1-6), Submodules, and Project Log
- **Requested:** Commit all changes across the `firmware`, `controller`, and `model_training` submodules and the root repository.
- **Changed:**
  - Committed `firmware` submodule (`075df51`: `BoardConfig`, `SignalOutputs`, `TelemetryReceiver`, `RuntimeProfiler`, `TrafficController` internal refactoring, `main.cpp`, unit and integration test suites, `.gitignore`).
  - Committed `controller` submodule (`64eab20`: `adaptive_controller.py`, `telemetry_replay.py`, `telemetry_schema.py`, `tests/test_scheduler.py`).
  - Committed `model_training` submodule (`09a9a8c`: `inference/benchmark_counting.py`, `inference/infer.py`, `inference/track_and_count.py`, `perception/traffic_perception.py`, `configs/data_visdrone_val.yaml`).
  - Updated `PROJECT_LOG.md`, `.gitignore`, and submodule pointers in the root repository.
- **Verified:**
  - Verified clean working trees (`git status --short` empty) across `firmware/`, `controller/`, `model_training/`, and root repository.
- **Status:** Completed

### [2026-11-04] - Project-Wide File and Directory Naming Alignment
- **Requested:** Rename `firmware/test/test_native_controller.cpp`, `model_training/`, and `model_training/perception/traffic_perception.py` so names are consistent throughout the project.
- **Changed:**
  - `firmware/`:
    - Renamed `firmware/test/test_native_controller.cpp` -> `firmware/test/test_traffic_controller.cpp` to match `TrafficController.hpp` and sibling unit test naming (`test_signal_outputs.cpp`, `test_telemetry_receiver.cpp`, `test_runtime_profiler.cpp`).
    - Updated `firmware/.gitignore` (`test/test_traffic_controller`) and comment reference in `firmware/test/test_traffic_controller.cpp:292`.
  - `vision/` (formerly `model_training/`):
    - Renamed submodule directory `model_training` -> `vision` and updated `.gitmodules` and `.git/config` submodule key to `[submodule "vision"]`.
    - Renamed `vision/perception/traffic_perception.py` -> `vision/perception/pipeline.py`.
    - Updated dataset paths in `vision/configs/data.yaml`, `vision/configs/data_combined.yaml`, and `vision/configs/data_visdrone_val.yaml` to `/Users/dhritiman/Documents/dev/atcs/vision/dataset`.
- **Verified:**
  - Compiled and ran `firmware/test/test_traffic_controller.cpp`: 17/17 tests PASSED.
  - Bytecode-compiled all 13 Python modules in `vision/` (`py_compile`): ALL PASSED.
  - Verified `git submodule status` and confirmed zero stale code/config references across `firmware/`, `controller/`, `vision/`, and root configs.
- **Status:** Completed

### [2026-11-04] - Repository Commit: Project-Wide Naming Alignment
- **Requested:** Commit the file and submodule renaming changes across `firmware`, `vision`, and the root repository.
- **Changed:**
  - Committed `firmware` submodule (`1700f60`: renamed `test_native_controller.cpp` -> `test_traffic_controller.cpp`, updated `.gitignore`).
  - Committed `vision` submodule (`61fbd59`: renamed `perception/traffic_perception.py` -> `perception/pipeline.py`, updated dataset YAML paths).
  - Committed root repository (`model_training` -> `vision` submodule move, `.gitmodules`, `PROJECT_LOG.md`, updated submodule pointers).
- **Verified:**
  - Verified clean working trees (`git status --short` empty) across root and all submodules (`controller`, `firmware`, `vision`).
- **Status:** Completed

### [2026-11-04] - Project Documentation Report & Google Doc Operating-Mode Alignment
- **Requested:** Create and refine the beginner-friendly ATCS Project Documentation Report (`docs/ATCS_PROJECT_REPORT.md`) and synchronized ISO A4 Google Doc (`1uHExDZLZhmnsZKA9xyRraFcArLdTwEIAyFvK5T5AK0M`), and update them so `MODE_DEGRADED_PARTIAL` (partial sensor visibility: `2.0 PCU` fallback per missing leg, standard `10.0–45.0 s` `calculateGreenTime()` allocation, and gap-out disabled) is accurately distinguished from `MODE_FIXED_FALLBACK` (complete 4-camera blackout: fixed `25.0 s` green allocation).
- **Changed:**
  - Created and updated `docs/ATCS_PROJECT_REPORT.md` (15 chapters, Glossary, and Final Implementation-Status Summary; updated Sections 6.6, 6.7 Diagram 3, 6.8 Example 4, 12.2 Table 9, and 13.3 to reflect actual `MODE_DEGRADED_PARTIAL` vs. `MODE_FIXED_FALLBACK` behavior in `firmware/include/TrafficController.hpp` and `controller/adaptive_controller.py`).
  - Synced the updated report and regenerated `diagram-3-decision.png` (`600 px` width) to Google Doc `1uHExDZLZhmnsZKA9xyRraFcArLdTwEIAyFvK5T5AK0M` with ISO A4 page dimensions (`595.28 pt x 841.89 pt`, `72 pt` margins) and custom `FIXED_WIDTH` columns summing to `451 pt` across all 13 tables.
- **Verified:**
  - Verified against `firmware/include/TrafficController.hpp` (lines 59–71, 146–182, 413–427), `firmware/test/test_traffic_controller.cpp`, and `controller/adaptive_controller.py` that `MODE_DEGRADED_PARTIAL` uses `calculateGreenTime()` (`10.0–45.0 s`) with `2.0 PCU` fallback per missing leg and disables gap-out, while `kFixedFallbackGreen = 25.0f` applies exclusively to `MODE_FIXED_FALLBACK` (all 4 approaches unobserved).
  - Exported and inspected the 35-page A4 PDF from Google Doc `1uHExDZLZhmnsZKA9xyRraFcArLdTwEIAyFvK5T5AK0M` (`atcs_report_a4.pdf`) to verify table formatting, Diagram 3, and updated text on Pages 16–17, 28, and 31.
- **Status:** Completed

### [2026-11-14] - Hardware Shopping List, GPIO Wiring Guide, and Live Demo Plan Note
- **Requested:** Save the physical LED circuit checklist, closed-loop live demo options, and current hardware inventory status (all parts in hand: `ESP32-S3`, 6 LEDs, 6 resistors, jumper wires, breadboard; header pin soldering scheduled for `2026-11-16`) to a reference note.
- **Changed:**
  - Created and updated `docs/NEXT_STEPS_AND_DEMO_PLAN.md` (and corresponding artifact `next_steps_and_demo_plan.md`) recording the complete hardware inventory in hand, pending header soldering on `2026-11-16`, `ESP32-S3` `GPIO 4`–`9` pin mapping (`BoardConfig.hpp`), hardware verification steps, and the three closed-loop live demonstration options.
- **Verified:**
  - Verified pin assignments (`GPIO 4`–`9`) against `firmware/include/BoardConfig.hpp` and confirmed `docs/NEXT_STEPS_AND_DEMO_PLAN.md` was updated cleanly.
- **Status:** Completed


### [2026-11-14] - Python Prototype: MODERATO 3-Regime Congestion Control and Flexible 2-Phase Topologies
- **Requested:** Prototype the Japanese MODERATO 3-regime congestion control strategy and flexible 2-phase intersection topologies (`3-way` T-junction, `4-way`, `6-way`) in the Python simulator (`controller/`) first without modifying C++ firmware (`firmware/`), keeping a strict 2-phase NEMA TS2 sequence with zero phase skipping.
- **Changed:**
  - Updated `controller/telemetry_schema.py` to expand `CANONICAL_APPROACHES` (`N`, `S`, `E`, `W`, `NE`, `NW`, `SE`, `SW`) and support optional `inflow_pcu` field serialization and validation.
  - Updated `controller/adaptive_controller.py` to add `ModeratoRegime` (`DELAY_MINIMUM`, `CONGESTION_CONTROL`, `BALANCED_CONTROL`), `IntersectionTopology` (`STANDARD_4WAY`, `T_JUNCTION_3WAY_NS_E`, `T_JUNCTION_3WAY_EW_N`, `SIX_WAY_2PHASE`), `evaluate_moderato_regime()`, asymmetric cycle step-down damping (`-10.0 s` max decrement per cycle), and 2-phase topology conflict validation, while keeping defaults (`enable_moderato=False`, `phase_approaches=STANDARD_4WAY`) 100% backward-compatible.
  - Created `controller/tests/test_moderato_prototype.py` with 6 verification scenarios comparing Standard ATCS vs. MODERATO and testing 3-way and 6-way 2-phase topologies.
- **Verified:**
  - Ran `controller/telemetry_schema.py` self-test: PASSED.
  - Ran existing suites `controller/tests/test_scheduler.py` (7/7 scenarios) and `controller/tests/test_adaptive_scenarios.py` (6/6 scenarios): ALL PASSED (100% backward compatibility).
  - Ran new prototype suite `controller/tests/test_moderato_prototype.py` (6/6 scenarios): ALL PASSED.
  - Confirmed `firmware/` and `vision/` submodules remain untouched.
- **Status:** Completed

### [2026-11-14] - Selectable IRC:93-1985 / Indo-HCM Timing Profiles (Option B 60s vs. Option C 75s)
- **Requested:** Allow switching between Option B (Standard Indian Urban Arterial: `60.0 s` max green, `65.0 s` starvation) and Option C (Heavy Indian Metro Junction: `15.0 s` min green, `75.0 s` max green, `4.0 s` yellow, `2.0 s` all-red, `82.0 s` starvation) based on deployment context.
- **Changed:**
  - Updated `controller/adaptive_controller.py` to add `TimingProfileSpec`, `IRC93TimingProfile` (`BASELINE_45S`, `OPTION_B_URBAN_ARTERIAL`, `OPTION_C_HEAVY_METRO`), `timing_profile` initialization argument, and `apply_timing_profile()` runtime switcher.
  - Updated `controller/tests/test_moderato_prototype.py` with Test 7 (`test_7_irc93_timing_profiles_option_b_and_c`) verifying Option B (`60.0 s` max green without premature starvation), Option C (`15.0 s` min green, `75.0 s` max green, `4.0 s` yellow, `2.0 s` all-red, `82.0 s` starvation), and runtime switching between profiles.
- **Verified:**
  - Ran `controller/telemetry_schema.py`, `controller/tests/test_scheduler.py` (7/7), `controller/tests/test_adaptive_scenarios.py` (6/6), and `controller/tests/test_moderato_prototype.py` (7/7): ALL PASSED.
- **Status:** Completed

### [2026-11-14] - Clean Naming for IRC:93-1985 Timing Profiles (`URBAN_ARTERIAL` and `HEAVY_METRO`)
- **Requested:** Remove `OPTION_B` / `OPTION_C` labels from code and use `URBAN_ARTERIAL` and `HEAVY_METRO` directly as the profile names.
- **Changed:**
  - Updated `IRC93TimingProfile` in `controller/adaptive_controller.py` to define `URBAN_ARTERIAL`, `HEAVY_METRO`, and `BASELINE_45S`.
  - Updated `test_7_irc93_timing_profiles_urban_arterial_and_heavy_metro()` in `controller/tests/test_moderato_prototype.py`.
- **Verified:**
  - Ran `controller/tests/test_moderato_prototype.py` (7/7 scenarios): ALL PASSED.
- **Status:** Completed

### [2026-11-14] - Concise Logging & Code Reduction in MODERATO Prototype Suite
- **Requested:** Remove `print("=====")` divider banners, use clean single-line log headings, and keep code concise without losing functionality or readability.
- **Changed:**
  - Compacted `IRC93TimingProfile` in `controller/adaptive_controller.py`.
  - Refactored `controller/tests/test_moderato_prototype.py` (reduced from 291 lines to 187 lines), replacing all `print("=====")` banners with concise single-line log headings and shared demand helpers.
- **Verified:**
  - Ran `controller/tests/test_moderato_prototype.py` (7/7 scenarios): ALL PASSED.
- **Status:** Completed

### [2026-11-14] - End-to-End Perception & C++ Firmware Integration (`inflow_pcu`, MODERATO, 3-Way Topologies, and IRC:93 Profiles)
- **Requested:** Implement the changes step-by-step from `vision/perception/` (`inflow_pcu` estimation and telemetry) through to C++ `firmware/` (`TelemetryParser.hpp`, `TrafficController.hpp`, `main.cpp`, and `test_traffic_controller.cpp`).
- **Changed:**
  - Updated `vision/perception/traffic_analysis.py` (`LaneAwareQueueEstimator.smooth()`), `vision/perception/pipeline.py`, and `vision/perception/telemetry.py` to compute and transmit `"inflow_pcu"` (upstream stationary cluster PCU + moving corridor vehicle PCU) and support 6-way approach tags (`N, S, E, W, NE, NW, SE, SW`).
  - Updated `firmware/include/TelemetryParser.hpp` to parse optional `"inflow_pcu"` into `ParsedTelemetry`.
  - Updated `firmware/include/TrafficController.hpp` and `firmware/src/main.cpp` to add `ModeratoRegime`, `IRC93TimingProfile` (`PROFILE_BASELINE_45S`, `PROFILE_URBAN_ARTERIAL`, `PROFILE_HEAVY_METRO`), `IntersectionTopology` (`TOPOLOGY_STANDARD_4WAY`, `TOPOLOGY_T_JUNCTION_3WAY_NS_E`, `TOPOLOGY_T_JUNCTION_3WAY_EW_N`), and `inflow_pcu` handling.
  - Updated `firmware/test/test_traffic_controller.cpp` with Test 18 (`testModeratoTopologiesAndIRC93Profiles`).
- **Verified:**
  - Bytecode-compiled `vision/perception/` modules and verified `LaneAwareQueueEstimator.smooth()` output (`inflow_pcu = 4.0`).
  - Compiled and ran `firmware/test/test_traffic_controller.cpp`: 18/18 C++ tests PASSED.
- **Status:** Completed

### [2026-11-14] - Multi-Stage Cyclic Ring with Bounded Stage Omit & Double-Cycling (`A -> B -> A -> C`)
- **Requested:** Implement System 1 multi-stage cyclic ring (`THREE_STAGE_NS_E_W` and `DOUBLE_CYCLE_NS_E_NS_W`: `A -> B -> A -> C`) with bounded stage omit (`max_stage_skips = 1` so an empty minor stage can be omitted once per cycle without indefinite starvation).
- **Changed:**
  - Updated `IntersectionTopology` and `AdaptiveTrafficController` in `controller/adaptive_controller.py` to support multi-stage rings (`THREE_STAGE_NS_E_W`, `DOUBLE_CYCLE_NS_E_NS_W`), `max_stage_skips`, and `_select_next_stage_idx()`.
  - Updated `TrafficController` in `firmware/include/TrafficController.hpp` to add `TOPOLOGY_DOUBLE_CYCLE_NS_E_NS_W`, `getActiveStageIndex()`, and bounded EW sub-stage omit (`max_stage_skips_ = 1`).
  - Added Test 8 (`test_8_multi_stage_omit_and_double_cycling`) in `controller/tests/test_moderato_prototype.py` and Case 5 in `firmware/test/test_traffic_controller.cpp`.
- **Verified:**
  - Ran `controller/tests/test_scheduler.py` (7/7), `controller/tests/test_adaptive_scenarios.py` (6/6), and `controller/tests/test_moderato_prototype.py` (8/8): ALL PASSED.
  - Compiled and ran `firmware/test/test_traffic_controller.cpp` (18/18): ALL PASSED.
- **Status:** Completed

### [2026-11-14] - Repository Commit: MODERATO 3-Regime Control, Multi-Stage Topologies, `inflow_pcu`, and IRC:93 Profiles
- **Requested:** Commit changes across `vision`, `controller`, `firmware`, and the root repository.
- **Changed:**
  - Committed `vision` submodule (`perception/pipeline.py`, `perception/telemetry.py`, `perception/traffic_analysis.py`).
  - Committed `controller` submodule (`adaptive_controller.py`, `telemetry_schema.py`, `tests/test_moderato_prototype.py`).
  - Committed `firmware` submodule (`include/TelemetryParser.hpp`, `include/TrafficController.hpp`, `src/main.cpp`, `test/test_traffic_controller.cpp`).
  - Committed root repository (`PROJECT_LOG.md` and updated submodule pointers for `vision`, `controller`, and `firmware`).
- **Verified:**
  - Verified clean working trees (`git status --short` empty) across root and all submodules (`vision`, `controller`, `firmware`).
- **Status:** Completed

### [2026-11-14] - ESP32-S3 Default Boot Config & Live Serial Mode Switching
- **Requested:** Configure `firmware/src/main.cpp` to boot with MODERATO enabled and `PROFILE_URBAN_ARTERIAL`, and allow switching timing profiles, topologies, and MODERATO mode over USB Serial.
- **Changed:**
  - Updated `firmware/include/TrafficController.hpp` with `getRegimeName()` and `getProfileName()` accessors.
  - Updated `firmware/include/TelemetryParser.hpp` to parse optional `"profile"`, `"topology"`, and `"moderato"` fields into `ParsedTelemetry`.
  - Updated `firmware/src/main.cpp` to initialize `PROFILE_URBAN_ARTERIAL` and `setModeratoEnabled(true)` in `setup()`, apply incoming serial config commands in `loop()`, and include `"regime"` and `"profile"` in the `500 ms` JSON feedback line.
  - Updated `firmware/test/test_traffic_controller.cpp` to verify runtime serial config parsing.
- **Verified:**
  - Compiled and ran `firmware/test/test_traffic_controller.cpp` (18/18 tests): ALL PASSED.
- **Status:** Completed


### [2026-11-15] - Closed-Loop Live Demo Engine (telemetry_replay.py)
- **Requested:** Upgrade `controller/telemetry_replay.py` with a closed-loop live demo engine that drains queues during Green (after `3.5 s` startup lost time), accumulates upstream arrivals on Red, demonstrates early Gap-Out and MODERATO regime transitions, and optionally streams live JSON packets to the ESP32-S3 over USB Serial (`--serial-port`).
- **Changed:**
  - `controller/telemetry_replay.py`: Added `run_closed_loop_demo()`, `gridlock` scenario (`35.0 PCU` all-way oversaturation), `inflow` and `arrival_rate` scenario parameters, and CLI flags `--closed-loop`, `--profile`, `--topology`, `--no-moderato`, `--serial-port`, and `--sim-speed`.
- **Verified:**
  - Executed `python3 controller/telemetry_replay.py --closed-loop --scenario heavy_ns --duration 35 --sim-speed 0`: verified `CONGESTION_CONTROL` queue + inflow drain and early Gap-Out transition at `t=32.6s`.
  - Executed `python3 controller/telemetry_replay.py --closed-loop --scenario gridlock --profile HEAVY_METRO --duration 60 --sim-speed 0`: verified `BALANCED_CONTROL` (`55.5s` NS green -> `75.0s` EW green) under `HEAVY_METRO`.
- **Status:** Completed

### [2026-11-15] - Commit Firmware Boot/Serial Config and Closed-Loop Replay Engine
- **Requested:** Commit changes across `firmware`, `controller`, and the root repository.
- **Changed:**
  - `firmware`: Committed default `PROFILE_URBAN_ARTERIAL` + `MODERATO` boot config and live USB Serial `"profile"`/`"topology"`/`"moderato"` switching (`include/TrafficController.hpp`, `include/TelemetryParser.hpp`, `src/main.cpp`, `test/test_traffic_controller.cpp`).
  - `controller`: Committed closed-loop queue-drain demo engine (`telemetry_replay.py`).
  - Root repository: Updated submodule pointers (`firmware`, `controller`) and `PROJECT_LOG.md`.
- **Verified:** Confirmed clean `git status` across `vision`, `controller`, `firmware`, and root repositories.
- **Status:** Completed

### [2026-11-15] - Execute Review Bundle Packaging Script
- **Requested:** Execute the zip packaging script in `scripts/`.
- **Changed:** No repository files modified; generated `/Users/dhritiman/Documents/dev/ATCS-review-complete.zip` (`3.4 MB`).
- **Verified:** Executed `scripts/package_review_bundle.sh` (exit code 0). Noted `zip warning: name not matched: model_training` (since the submodule was renamed to `vision`) and inclusion of `controller/venv/`.
- **Status:** Completed

### [2026-11-15] - Update and Re-Run Review Bundle Script
- **Requested:** Update `scripts/package_review_bundle.sh` to package `vision` instead of `model_training` (and exclude `*/venv/*`) and rebundle.
- **Changed:**
  - `scripts/package_review_bundle.sh`: Replaced `model_training` with `vision`, updated exclusions (`vision/dataset/*`, `*/venv/*`, `vision/runs/*`).
- **Verified:** Executed `scripts/package_review_bundle.sh` (0 warnings, exit code 0), generating clean `/Users/dhritiman/Documents/dev/ATCS-review-complete.zip` (`186 KB`) containing `controller/`, `firmware/`, and `vision/`.
- **Status:** Completed

### [2026-11-15] - Phase 1: Correctness and Reliability Hardening (1A–1E)
- **Requested:** Audit and implement Phase 1A (unique vehicle arrival counting & rolling-window arrival rate separated from standing queue and upstream PCU), Phase 1B (homography calibration validation, states, quality metrics, and uncalibrated metric suppression), Phase 1C (monotonic camera stream freshness, conservative frozen-frame detection, health state machine, and bounded reconnection), Phase 1D (canonical telemetry schema v1 across Python and C++ with 511-byte payload limit and 4-approach firmware scope), and Phase 1E (end-to-end and regression verification).
- **Changed:**
  - `vision/perception/traffic_analysis.py`: Added `UpstreamArrivalTracker`, `CalibrationStatus`, `CalibrationQualityMetrics`, `CameraHealthState`, `CameraStreamHealthMonitor`, signed longitudinal velocity in `VehicleTrackState`, and separated `PCU_stopline`, `PCU_upstream`, `inflow_pcu`, `arrival_rate_pcu_s`, and `predicted_demand_pcu` in `LaneAwareQueueEstimator.smooth()`.
  - `vision/perception/pipeline.py`: Integrated `UpstreamArrivalTracker` and `CameraStreamHealthMonitor` with `time.monotonic()`, bounded live-stream reconnection, tracker state reset on recovery, and restricted `--approach-leg` to firmware-supported `N, S, E, W`.
  - `vision/perception/telemetry.py`: Added `serialize_observation_packet()` enforcing Canonical Schema v1, finite sanitization, 511-byte payload limit, and 4-approach validation.
  - `controller/telemetry_schema.py`: Upgraded to Canonical Schema v1 (`v = 1`, `MAX_PAYLOAD_BYTES = 511`, `FIRMWARE_APPROACHES = {"N", "S", "E", "W"}`, duplicate key rejection, and `calibrated`/`fresh`/`valid` gating).
  - `controller/tests/test_moderato_prototype.py`: Passed `allow_extended_approaches=True` in `test_6` (6-way simulation test).
  - `firmware/include/TelemetryParser.hpp`: Aligned `kMaxTelemetryLength = 511` (`SERIAL_BUF_SIZE - 1`), added `v`, `pcu_upstream`, `arrival_rate_pcu_s`, `calibrated`, `fresh`, `seq` parsing, and enforced `valid && fresh` and `calibrated` metric gating.
  - `firmware/test/test_firmware_integration.cpp`: Fixed `onTelemetryPacket` to pass `pkt.inflow_pcu` to `controller.updateApproach()`.
  - Added tests & fixtures: `vision/tests/test_phase1a_inflow.py`, `vision/tests/test_phase1b_calibration.py`, `vision/tests/test_phase1c_camera_health.py`, `vision/tests/test_phase1e_end_to_end.py`, `controller/tests/telemetry_conformance_fixtures.json`, `controller/tests/test_phase1d_conformance.py`, and `firmware/test/test_telemetry_conformance.cpp`.
- **Verified:**
  - Python perception & end-to-end tests: 22/22 passed (`test_phase1a_inflow.py`, `test_phase1b_calibration.py`, `test_phase1c_camera_health.py`, `test_phase1e_end_to_end.py`).
  - Python schema conformance & controller regression suites: 4/4 in `test_phase1d_conformance.py`, 7/7 in `test_scheduler.py`, 6/6 in `test_adaptive_scenarios.py`, 8/8 in `test_moderato_prototype.py`, and 65,500 ticks (0 violations) in `stress_test.py`.
  - C++ native tests: 14/14 in `test_telemetry_conformance.cpp`, 18/18 in `test_traffic_controller.cpp`, 8/8 in `test_telemetry_receiver.cpp`, 5/5 in `test_firmware_integration.cpp`, 5/5 in `test_signal_outputs.cpp`, 5/5 in `test_runtime_profiler.cpp`, and 121,740 ticks (0 violations) in `stress_test_native.cpp`.
  - PlatformIO ESP32-S3 build (`pio run`): Succeeded (`RAM: 6.1% / 20,044 B`, `Flash: 4.7% / 295,749 B`).
- **Status:** Completed

### [2026-11-16] - Phase 1F: Independent Verification and Corrective Hardening
- **Requested:** Independently audit and verify Phase 1A–1E across calibration/validity propagation (all 8 flag combinations), arrival tracking edge cases, camera recovery on recorded stream, telemetry framing/overflow/duplicate-key edge cases, and pre- vs post-Phase-1 scheduling equivalence.
- **Changed:**
  - `vision/perception/traffic_analysis.py`: Fixed `UpstreamArrivalTracker._try_reacquire()` to prevent ID-reused tracks from stealing lost tracks, prevent upstream-following vehicles (`dist_m > rec.last_dist_m + 0.5`) or class-mismatched vehicles from merging into lost tracks, and enforce half-open rolling window $(t - W, t]$ (`<= cutoff`). Fixed `CameraStreamHealthMonitor` cold startup (`_has_ever_failed_or_staled`) so Frame 1 on a healthy camera starts `HEALTHY` (`fresh=True`) while recovery after an actual failure requires `recovery_frames_required` distinct frames.
  - `vision/perception/visualization.py` & `vision/perception/pipeline.py`: Replaced `"m"` unit suffix with `"(uncal)"` / `"N/A (uncal)"` on HUD when `is_calibrated == False`.
  - `controller/adaptive_controller.py`: Enforced negative-value rejection (`< 0`) and prevented `is_valid=False` updates from overwriting valid demand or `last_seen_s`, matching C++ `TrafficController::updateApproach()`.
  - `firmware/include/TelemetryParser.hpp`: Added `validateJsonObjectAndUniqueKeys()` to reject duplicate keys across all JSON keys, trailing commas, unquoted tokens, leading `+`, and hexadecimal floats (`0x`).
  - `vision/tests/test_phase1f_independent_verification.py` & `firmware/test/test_telemetry_conformance.cpp`: Added Phase 1F verification tests covering all 8 `(valid, calibrated, fresh)` combinations, simultaneous multi-vehicle arrival, real UA-DETRAC stream recovery, fragmented 511-byte packets, and 3,000-tick scheduling equivalence.
- **Verified:**
  - Python perception & verification tests (with real OpenCV `5.0.0` and UA-DETRAC `MVI_20011` frames): 26/26 passed (`test_phase1a_inflow.py`, `test_phase1b_calibration.py`, `test_phase1c_camera_health.py`, `test_phase1e_end_to_end.py`, `test_phase1f_independent_verification.py`).
  - Python controller & conformance suites: `test_phase1d_conformance.py` (4/4), `test_scheduler.py` (7/7), `test_adaptive_scenarios.py` (6/6), `test_moderato_prototype.py` (8/8), `stress_test.py` (65,500 ticks, 0 violations).
  - C++ native suites: `test_telemetry_conformance.cpp`, `test_traffic_controller.cpp` (18/18), `test_telemetry_receiver.cpp` (8/8), `test_firmware_integration.cpp` (5/5), `test_signal_outputs.cpp` (5/5), `test_runtime_profiler.cpp` (5/5), `stress_test_native.cpp` (121,740 ticks, 0 violations).
  - PlatformIO ESP32-S3 build (`pio run`): Succeeded (`RAM: 6.1% / 20,044 B`, `Flash: 4.7% / 296,449 B`).
- **Status:** Completed

### [2026-11-16] - Rebuild ATCS Review Bundle Zip
- **Requested:** Run the packaging script in `scripts/` to build the updated project bundle.
- **Changed:** No source files modified; generated `/Users/dhritiman/Documents/dev/ATCS-review-complete.zip` (`217 KB`).
- **Verified:** Executed `scripts/package_review_bundle.sh` (exit code 0, 0 warnings), packaging all Phase 1A–1F changes and test suites across `controller/`, `firmware/`, and `vision/`.
- **Status:** Completed

### [2026-11-16] - Refactoring Stage 0: Repository Architecture Audit
- **Requested:** Perform a complete read-only architectural audit of the ATCS repository (`vision/`, `controller/`, `firmware/`, `scripts/`, `docs/`), execute the test and build baseline, and write `docs/refactoring_audit.md` without modifying any source files.
- **Changed:**
  - `docs/refactoring_audit.md`: Created comprehensive 12-section architectural audit (inventory, git safety snapshot, execution flows, duplicate implementation analysis, feature classification, `P0`–`P3` findings, test/build baseline, target structure, roadmap, and risks).
  - No source or test files were modified.
- **Verified:**
  - Executed all Python suites (`26/26` in `vision/tests/`, `4/4` in `test_phase1d_conformance.py`, `7/7` in `test_scheduler.py`, `6/6` in `test_adaptive_scenarios.py`, `8/8` in `test_moderato_prototype.py`, `65,500` ticks in `stress_test.py`).
  - Executed all C++ native suites (`test_telemetry_conformance.cpp`, `18/18` in `test_traffic_controller.cpp`, `8/8` in `test_telemetry_receiver.cpp`, `5/5` in `test_firmware_integration.cpp`, `5/5` in `test_signal_outputs.cpp`, `5/5` in `test_runtime_profiler.cpp`, `121,740` ticks in `stress_test_native.cpp`, and `benchmark_runtime_profile.cpp` at `5.339 us` active cycle / `0.027%` CPU budget).
  - Executed PlatformIO ESP32-S3 build (`pio run`): Succeeded (`RAM: 6.1% / 20,044 B`, `Flash: 4.7% / 296,449 B`).
- **Status:** Completed

### [2026-11-16] - Refactoring Stage 1: Environment and Telemetry Hygiene
- **Requested:** Add `pyserial>=3.5` and optional `scipy` note to `vision/requirements.txt`, harden serial-port dependency handling in `vision/perception/pipeline.py` and `telemetry.py`, and replace manual observation dict construction in `controller/telemetry_replay.py` with `build_telemetry_packet()`.
- **Changed:**
  - `vision/requirements.txt`: Added `pyserial>=3.5` and documented `scipy>=1.10.0` as optional for offline MOT benchmarking (`inference/benchmark_counting.py`).
  - `vision/perception/pipeline.py` & `vision/perception/telemetry.py`: Added `--standalone` flag and `resolve_serial_mode()` so explicit `--serial-port` fails clearly if `pyserial` is missing, intentional standalone mode is preserved without pretending serial TX is active (`[STANDALONE TELEMETRY ...]`).
  - `controller/telemetry_replay.py`: Added `build_closed_loop_tx_packet()` delegating ordinary observations to `telemetry_schema.build_telemetry_packet()` and enforcing the 511-byte payload limit on the initial HIL config handshake.
  - `controller/tests/test_phase1d_conformance.py` & `vision/tests/test_phase1f_independent_verification.py`: Added targeted Stage 1 unit tests (`test_5_closed_loop_replay_packet_builder_and_config_handshake` and `test_5_serial_dependency_handling_explicit_vs_standalone`).
- **Verified:**
  - Executed `controller/telemetry_schema.py`, `test_phase1d_conformance.py` (`5/5`), `test_scheduler.py` (`7/7`), `test_adaptive_scenarios.py` (`6/6`), `test_moderato_prototype.py` (`8/8`), `stress_test.py` (`65,500` ticks, `0` violations), `telemetry_replay.py --closed-loop --scenario heavy_ns`, and `vision/tests` (`27/27`).
- **Status:** Completed

### [2026-11-16] - Refactoring Stage 2A: Extract PCU Taxonomy
- **Requested:** Extract `VEHICLE_TAXONOMY`, `CATEGORY_LENGTH_M`, `CATEGORY_PCU`, and `resolve_pcu()` from `vision/perception/traffic_analysis.py` into `vision/perception/vehicle_taxonomy.py` while preserving backward-compatible imports.
- **Changed:**
  - `vision/perception/vehicle_taxonomy.py`: Created dedicated module containing `VEHICLE_TAXONOMY`, `CATEGORY_LENGTH_M`, `CATEGORY_PCU`, and `resolve_pcu()`.
  - `vision/perception/traffic_analysis.py`: Removed inline taxonomy definitions and re-exported them from `vehicle_taxonomy.py`.
  - `vision/tests/test_vehicle_taxonomy.py`: Added focused tests verifying identity re-exports and unchanged classification/PCU outputs.
- **Verified:**
  - Executed `python3 -m unittest discover -s vision/tests -p "test_*.py" -v`: `30/30` tests passed (`0.132 s`), and verified `traffic_analysis.resolve_pcu is vehicle_taxonomy.resolve_pcu`.
- **Status:** Completed

### [2026-11-16] - Create Phase Concerns Tracking Document
- **Requested:** Record concerns from each phase in a dedicated document.
- **Changed:** Created `docs/phase_concerns.md` capturing open concerns and preserved quirks from Phase 1/1F, Stage 1, and Stage 2A.
- **Verified:** Verified `docs/phase_concerns.md` is written and properly tracked under gitignored `docs/`.
- **Status:** Completed

### [2026-11-16] - Refactoring Stage 2B: Extract Homography Calibration
- **Requested:** Extract homography calibration responsibilities from `vision/perception/traffic_analysis.py` into `vision/perception/calibration.py` while preserving all existing behavior and backward-compatible imports.
- **Changed:**
  - `vision/perception/calibration.py`: Created dedicated module containing `CalibrationStatus`, `CalibrationQualityMetrics`, `RoadHomographyCalibrator`, `_compute_homography_4pt`, `_project_points_homogeneous`, `_quad_cross_products`, and `_min_triplet_triangle_area`.
  - `vision/perception/traffic_analysis.py`: Removed inline calibration implementation and imported/re-exported all calibration symbols from `calibration.py`.
  - `docs/phase_concerns.md`: Recorded Stage 2B status.
- **Verified:**
  - Executed `python3 -m unittest discover -s vision/tests -p "test_*.py" -v`: `30/30` tests passed (`0.113 s`).
  - Verified identity re-exports via both package (`perception.calibration` / `perception.traffic_analysis`) and direct script imports.
- **Status:** Completed

### [2026-11-16] - Refactoring Stage 2C: Extract Vehicle Tracking
- **Requested:** Extract `VehicleTrackState` from `vision/perception/traffic_analysis.py` into `vision/perception/tracking.py` while preserving all behavior, backward-compatible imports, and updating `docs/phase_concerns.md`.
- **Changed:**
  - `vision/perception/tracking.py`: Created dedicated module containing `VehicleTrackState`.
  - `vision/perception/traffic_analysis.py`: Removed inline `VehicleTrackState` and re-exported it from `tracking.py`.
  - `vision/tests/test_vehicle_tracking.py`: Added focused tests for re-export identity, majority class voting, speed EMA, `1.5 s` gap guard, and stationary hysteresis.
  - `docs/phase_concerns.md`: Documented pre-existing `VehicleTrackState.update_position()` non-monotonic timestamp behavior.
- **Verified:**
  - Executed `python3 -m unittest discover -s vision/tests -p "test_*.py" -v`: `33/33` tests passed (`0.103 s`).
  - Verified identity re-export via both package (`perception.tracking` / `perception.traffic_analysis`) and direct script imports.
- **Status:** Completed

### [2026-11-16] - Refactoring Stage 2D: Extract Upstream Arrival Tracking
- **Requested:** Extract `_TrackArrivalRecord` and `UpstreamArrivalTracker` from `vision/perception/traffic_analysis.py` into `vision/perception/arrival_tracking.py` while preserving all existing behavior, backward-compatible imports, and updating `docs/phase_concerns.md`.
- **Changed:**
  - `vision/perception/arrival_tracking.py`: Created dedicated module containing `_TrackArrivalRecord` and `UpstreamArrivalTracker`.
  - `vision/perception/traffic_analysis.py`: Removed inline arrival tracking definitions and re-exported them from `arrival_tracking.py`.
  - `docs/phase_concerns.md`: Documented pre-existing unused `self.lost_tracks` pool observation.
- **Verified:**
  - Executed `python3 -m unittest discover -s vision/tests -p "test_*.py" -v`: `33/33` tests passed (`0.101 s`).
  - Verified identity re-exports via both package (`perception.arrival_tracking` / `perception.traffic_analysis`) and direct script imports.
- **Status:** Completed

### [2026-11-16] - Refactoring Stage 2E: Extract Queue Estimation
- **Requested:** Extract `LaneQueue` and `LaneAwareQueueEstimator` from `vision/perception/traffic_analysis.py` into `vision/perception/queue_estimation.py` while preserving all existing behavior and backward-compatible imports.
- **Changed:**
  - `vision/perception/queue_estimation.py`: Created dedicated module containing `LaneQueue` and `LaneAwareQueueEstimator`.
  - `vision/perception/traffic_analysis.py`: Removed inline queue estimation definitions and re-exported them from `queue_estimation.py`.
  - `vision/tests/test_queue_estimation.py`: Added focused tests for re-export identity, bumper clearance clustering, upstream partitioning, median smoothing, and uncalibrated fallback.
  - `docs/phase_concerns.md`: Recorded Stage 2E status (no new concerns found).
- **Verified:**
  - Executed `python3 -m unittest discover -s vision/tests -p "test_*.py" -v`: `36/36` tests passed (`0.108 s`).
  - Verified identity re-exports via both package (`perception.queue_estimation` / `perception.traffic_analysis`) and direct script imports.
- **Status:** Completed


### [2026-11-16] - Refactoring Stage 2F: Extract Camera Stream Health
- **Requested:** Extract `CameraHealthState` and `CameraStreamHealthMonitor` from `vision/perception/traffic_analysis.py` into `vision/perception/camera_health.py` while preserving all existing behavior and backward-compatible imports.
- **Changed:**
  - `vision/perception/camera_health.py`: Created dedicated module containing `CameraHealthState` and `CameraStreamHealthMonitor`.
  - `vision/perception/traffic_analysis.py`: Removed inline camera health definitions and unused imports; updated to re-export `CameraHealthState` and `CameraStreamHealthMonitor` from `camera_health.py` as a pure backward-compatibility facade.
  - `docs/phase_concerns.md`: Recorded Stage 2F status (no new concerns found).
- **Verified:**
  - Executed `python3 -m unittest discover -s /Users/dhritiman/Documents/dev/atcs/vision/tests -p "test_*.py" -v`: `36/36` tests passed (`0.109 s`).
  - Verified identity re-exports via both package (`perception.camera_health` / `perception.traffic_analysis`) and direct script imports (`camera_health` / `traffic_analysis`).
- **Status:** Completed


### [2026-11-16] - Stage 4A: Python/C++ Controller Fallback Parity
- **Requested:** Align complete sensor-blackout fallback timing between `controller/adaptive_controller.py` (`AdaptiveTrafficController`) and `firmware/include/TrafficController.hpp` (`TrafficController`), document firmware-supported vs simulation-only topologies, and add regression tests.
- **Changed:**
  - `controller/adaptive_controller.py`: Documented firmware-supported vs simulation-only topologies on `IntersectionTopology`; added `is_complete_sensor_blackout()` and updated `_allocate_phase_green()` to allocate `self.fixed_fallback_green_s` when all configured approach legs are unobserved.
  - `controller/tests/test_fallback_parity.py`: Added 5 regression tests covering complete blackout (`59.0s` cycle), `BASELINE_45S`/`URBAN_ARTERIAL`/`HEAVY_METRO` fallback durations, `MODE_DEGRADED_PARTIAL` distinction, blackout recovery, and normal adaptive preservation.
  - `docs/phase_concerns.md`: Recorded Stage 4A resolution of blackout fallback divergence while retaining the simulation-only topology note.
- **Verified:**
  - `python3 -m unittest discover -s controller/tests -p "test_*.py" -v`: `10/10` passed (`test_fallback_parity.py` + `test_phase1d_conformance.py`).
  - `test_scheduler.py` (`7/7`), `test_adaptive_scenarios.py` (`6/6`), `test_moderato_prototype.py` (`8/8`), `stress_test.py` (`65,500` ticks, `0` violations), and `vision/tests/test_phase1f_independent_verification.py` (`5/5`) all passed.
  - Native C++ `test_traffic_controller.cpp` (`18/18`) and `test_telemetry_conformance.cpp` passed.
- **Status:** Completed


### [2026-11-16] - Stage 4B: Perception Correctness Fixes
- **Requested:** Fix `"bicycle"` PCU classification in `vision/perception/vehicle_taxonomy.py` and add a non-monotonic timestamp guard in `vision/perception/tracking.py` (`VehicleTrackState.update_position()`), with focused regression tests and updated `docs/phase_concerns.md`.
- **Changed:**
  - `vision/perception/vehicle_taxonomy.py`: Added `"bicycle" in name` to the `TWO_WHEELER` (`0.5` PCU) branch in `resolve_pcu()`.
  - `vision/perception/tracking.py`: Added finite-input check and early return in `VehicleTrackState.update_position()` when `self.prev_obs is not None and t_src <= self.prev_obs[0]`, preventing duplicate/backwards timestamps from overwriting `last_seen_time`, `prev_obs`, or speed/dwell state.
  - `vision/tests/test_vehicle_taxonomy.py`: Updated `"bicycle"` expectation to `(0.5, "TWO_WHEELER")` and added whitespace/case normalization coverage.
  - `vision/tests/test_vehicle_tracking.py`: Added regression tests for duplicate/backwards timestamps, recovery on next valid timestamp, and exact EMA speed calculation.
  - `docs/phase_concerns.md`: Marked both Stage 4B items resolved while preserving unrelated concerns.
- **Verified:**
  - `test_vehicle_taxonomy.py` (`3/3`), `test_vehicle_tracking.py` (`5/5`), full `vision/tests` suite (`38/38` in `0.108 s`), and package/direct import identity checks all passed.
- **Status:** Completed


### [2026-11-16] - Stage 4C.2: Remove Redundant `lost_tracks` State
- **Requested:** Remove unused `self.lost_tracks` from `UpstreamArrivalTracker` (`vision/perception/arrival_tracking.py`) and add 6 boundary/competition reacquisition regression tests in `vision/tests/test_phase1a_inflow.py`.
- **Changed:**
  - `vision/perception/arrival_tracking.py`: Removed `self.lost_tracks` initialization, `reset()` clear, `_try_reacquire()` pool tuple iteration, and `update()` pruning loop; preserved `active_tracks`, `5.0 s` TTL, `2.0 s` reacquisition window, and all matching rules.
  - `vision/tests/test_phase1a_inflow.py`: Added tests 11–16 covering competing candidates, `2.0 s` time boundary, `2.5 m` lateral boundary, class/PCU mismatch rejection, `reset()`, and `5.0 s` TTL expiry with same-ID reuse.
  - `docs/phase_concerns.md`: Marked `lost_tracks` concern resolved while preserving the `> 2.0 s` occlusion limitation.
- **Verified:**
  - `test_phase1a_inflow.py` (`16/16`), `test_phase1f_independent_verification.py` (`5/5`), full `vision/tests` suite (`44/44` in `0.108 s`), and package/direct import checks all passed.
- **Status:** Completed


### [2026-11-16] - Stage 4C.4: Remove Unused Telemetry `stream_state`
- **Requested:** Remove unused `stream_state` parameter from `NonBlockingTelemetryBridge.send_telemetry()` and its two call sites in `vision/perception/pipeline.py`, and add focused `NonBlockingTelemetryBridge` regression tests.
- **Changed:**
  - `vision/perception/telemetry.py`: Removed `stream_state: str = "HEALTHY"` from `NonBlockingTelemetryBridge.send_telemetry()`.
  - `vision/perception/pipeline.py`: Removed `stream_state=health_monitor.state.value` from both `bridge.send_telemetry()` calls.
  - `vision/tests/test_telemetry_bridge.py`: Added 4 tests verifying Canonical Schema v1 serialization, stale/disconnected zeroing, monotonic `seq`, `stream_state` rejection, and non-blocking mock serial write.
  - `docs/phase_concerns.md`: Marked unused `stream_state` parameter resolved while preserving Canonical Schema v1 health-field design and unrelated concerns.
- **Verified:**
  - `test_telemetry_bridge.py` (`4/4`), `test_phase1c_camera_health.py` (`5/5`), `test_phase1e_end_to_end.py` (`1/1`), `controller/tests/test_phase1d_conformance.py` (`5/5`), full `vision/tests` suite (`48/48` in `0.210 s`), and package/direct import checks all passed.
- **Status:** Completed


### [2026-11-16] - Stage 4C.5: Document Deferred Multi-Camera Integration
- **Requested:** Document the decision to defer four-camera orchestration and Lenovo ThinkPad L490 hardware benchmarking/optimization until final integration.
- **Changed:**
  - `docs/phase_concerns.md`: Added clearly identified deferred milestone covering 4-camera ingestion, independent per-approach state, shared YOLO inference/scheduling, centralized telemetry aggregation over a single-owner UART connection, and ThinkPad L490 benchmarking/optimization, distinguishing deferred work from bugs and current blockers.
- **Verified:** Documentation-only update; zero source, test, or architecture files modified.
- **Status:** Completed


### [2026-11-16] - Stage 4D.2: Document Canonical Schema v1 Field Semantics
- **Requested:** Document the distinction between active firmware-scheduling telemetry fields and diagnostic, parser-gate, or reserved Canonical Schema v1 fields, along with sequence-ordering limitations and reconsideration criteria.
- **Changed:**
  - `docs/phase_concerns.md`: Added the Stage 4D.2 Canonical Schema v1 Field Semantics matrix (`approach`, `Q`, `PCU`, `D_tail_m`, `pcu_upstream`, `inflow_pcu`, `arrival_rate_pcu_s`, `calibrated`, `fresh`, `valid`, `seq`) and documented field-consumption boundaries and sequence-ordering rationale.
- **Verified:** Documentation-only update; zero source, test, schema, or firmware files modified.
- **Status:** Completed


### [2026-11-16] - Stage 5C: Perception Functional Completion
- **Requested:** Verify active YOLO model/dataset class capabilities, trace detection-to-telemetry data path and measurement consistency, and add a recorded-video end-to-end `pipeline.py` software test.
- **Changed:**
  - `vision/tests/test_recorded_pipeline_e2e.py`: Added 4 deterministic end-to-end tests running `pipeline.run_perception()` with real `cv2.VideoCapture` on recorded `UA-DETRAC` (`MVI_20011`) frames, mocked `YOLO` detections, and mocked serial output (covering calibrated single-class telemetry, uncalibrated metric suppression, frozen-frame `STALE` gating, and multi-class PCU propagation).
  - `docs/phase_concerns.md`: Documented verified single-class `0: vehicle` model/dataset limitation, measurement consistency verification, and Stage 5C end-to-end test coverage.
- **Verified:**
  - Inspected `model_p2_960_safe/weights/best.pt` (`{0: 'vehicle'}`), `data*.yaml`, `convert_detrac.py`, and `convert_visdrone.py`.
  - `test_recorded_pipeline_e2e.py` (`4/4`), full `vision/tests` suite (`52/52` in `6.471 s`, `0` skipped), and package/direct import checks all passed.
- **Status:** Completed


### [2026-11-16] - Stage 5D: Firmware Functional Completion and Controller Consistency
- **Requested:** Audit firmware telemetry semantics (`calibrated=false`, `fresh`, `valid`, `seq`), verify 4-way Python/C++ controller consistency, add missing firmware integration and cross-language lockstep tests, and verify the `esp32s3_n16r8` PlatformIO build.
- **Changed:**
  - `firmware/test/test_firmware_integration.cpp`: Added Scenarios F (valid-but-uncalibrated telemetry) and G (partial failure, blackout fallback, and safe recovery).
  - `controller/tests/test_python_cpp_consistency.py`: Added cross-language lockstep tests comparing `AdaptiveTrafficController` and `TrafficController` over 1,200-tick MODERATO/gap-out and 1,400-tick failure/blackout/recovery traces.
  - `docs/phase_concerns.md`: Recorded Stage 5D telemetry semantics, lockstep parity, and `esp32s3_n16r8` build result.
- **Verified:**
  - Native C++ suites: `test_firmware_integration.cpp` (`7/7`), `test_traffic_controller.cpp` (`18/18`), `test_telemetry_conformance.cpp`, `test_telemetry_receiver.cpp` (`8/8`), `test_runtime_profiler.cpp` (`5/5`), `test_signal_outputs.cpp` (`5/5`) all passed.
  - Python controller suites: `unittest discover` (`12/12` incl. `test_python_cpp_consistency.py`), `test_scheduler.py` (`7/7`), `test_adaptive_scenarios.py` (`6/6`), `test_moderato_prototype.py` (`8/8`) all passed.
  - PlatformIO build (`pio run -e esp32s3_n16r8`): `[SUCCESS]` in `0.71 s` (`RAM: 6.1%`, `Flash: 4.7%`).
- **Status:** Completed


### [2026-11-16] - Stage 5G: Perception Demand Semantics and Controller Input Validation
- **Requested:** Reproduce and explain the Stage 5F zero-demand observation, verify calibrated vs uncalibrated and moving/stationary/incoming demand semantics, verify controller demand interpretation, and document the UART RX pacing constraint.
- **Changed:**
  - `vision/tests/test_demand_semantics.py`: Added 4 deterministic synthetic tests covering Cases A–E (moving traffic, stationary stopline + upstream clusters, uncalibrated approx `Q`/`PCU` preservation, and invalid/stale non-zero-masquerading).
  - `docs/phase_concerns.md`: Documented Stage 5F zero-demand root cause (`MVI_20011` free-flow `13–20 m/s` + `--allow-approx-calib`), Cases A–E verification, and the `>= 20–50 ms` multi-approach UART pacing constraint.
- **Verified:**
  - Traced real `MVI_20011` + `best.pt` frames (`det=6–10`, `tid=2`/`4` moving `13–20 m/s`).
  - `test_demand_semantics.py` (`4/4`), full `vision/tests` (`56/56` in `6.481 s`), and `controller/tests` (`12/12` in `1.033 s`) all passed.
- **Status:** Completed


### [2026-11-16] - Stage 5H: Signal Output Logic Audit
- **Requested:** Software-only audit of ESP32-S3 GPIO signal-output mapping, state-to-GPIO truth table, startup/transition/failsafe safety, and hardware preparation requirements.
- **Changed:**
  - `docs/phase_concerns.md`: Documented verified GPIO 4–9 mapping/truth table, `setupPins()` `delay(1500)` ordering observation in `main.cpp`, and remaining physical LED wiring/electrical validation gaps.
- **Verified:**
  - Inspected `BoardConfig.hpp`, `SignalOutputs.hpp`, `SignalOutputs.cpp`, `TrafficController.hpp`, `main.cpp`, and `test_signal_outputs.cpp` (zero firmware source changes).
  - Native `test_signal_outputs.cpp` (`5/5`), `test_firmware_integration.cpp` (`7/7`), and PlatformIO `pio run -e esp32s3_n16r8` (`[SUCCESS]` in `0.86 s`, `RAM 6.1%`, `Flash 4.7%`) all passed.
- **Status:** Completed


### [2026-11-16] - Repository Naming and Cleanup Audit
- **Requested:** Read-only repository-wide naming, deletion, and consistency audit across `vision/`, `controller/`, `firmware/`, `scripts/`, and `docs/`.
- **Changed:**
  - `docs/phase_concerns.md`: Recorded grouped cleanup audit findings (`.DS_Store`/`.txt` duplicate candidates, items needing investigation, and files/facades to preserve unchanged).
- **Verified:** Read-only audit; zero source, test, build, or other documentation files renamed, moved, or deleted.
- **Status:** Completed


### [2026-11-16] - Stage 5I: Repository Cleanup and Naming Standardization
- **Requested:** Remove tracked `.DS_Store` / exact-duplicate `.txt` reports if verified, and standardize historical `phase1*` / `prototype` test filenames to functional names.
- **Changed:**
  - Renamed 5 untracked vision tests (`test_phase1a_inflow.py` → `test_inflow_tracking.py`, `test_phase1b_calibration.py` → `test_calibration.py`, `test_phase1c_camera_health.py` → `test_camera_health.py`, `test_phase1e_end_to_end.py` → `test_perception_integration.py`, `test_phase1f_independent_verification.py` → `test_perception_verification.py`).
  - Renamed 2 controller tests (`test_phase1d_conformance.py` → `test_telemetry_conformance.py`, and `git mv tests/test_moderato_prototype.py tests/test_moderato.py`).
  - Preserved all `.DS_Store` (none tracked) and `.txt` reports (`2026-09-26.txt`, `atcs_weekly_progress_report_october.txt` are not exact duplicates of `.md`).
  - `docs/phase_concerns.md`: Recorded Stage 5I renames, preserved items, and validation results.
- **Verified:**
  - Zero stale references in `vision/`, `controller/`, `firmware/`, or `scripts/`.
  - Complete `vision/tests` (`56/56`), `controller/tests` (`12/12` unittest + `7/7` + `6/6` + `8/8`), all 6 native C++ firmware suites, and PlatformIO `esp32s3_n16r8` build (`0.95 s`) passed.
- **Status:** Completed



### [2026-11-16] - Complete System Capabilities and Feature Inventory (`docs/SYSTEM_CAPABILITIES.md`)
- **Requested:** Investigate the entire ATCS repository (`vision/`, `controller/`, `firmware/`, `scripts/`, `docs/`, configs, tests) and create `docs/SYSTEM_CAPABILITIES.md` explaining all implemented, experimental, simulation-only, hardware, training, and utility capabilities in plain, accurate language.
- **Changed:**
  - `docs/SYSTEM_CAPABILITIES.md`: Created comprehensive capabilities inventory covering Categories A–I, Executive Summary, Feature Summary Matrix, Mermaid System Architecture Diagram, Current Limitations Summary, Verification Status Matrix, and Plain-Language Glossary.
  - Zero source code, test, model, or hardware configuration files were modified.
- **Verified:**
  - Verified all documented symbols, metrics, test counts, firmware timings/memory usage, and limitations against inspected repository files and observed Stage 5E–5I outputs.
- **Status:** Completed



### [2026-11-17] - Formal ISO A4 Google Doc Conversion (`SYSTEM_CAPABILITIES.md`)
- **Requested:** Convert `docs/SYSTEM_CAPABILITIES.md` into a formal ISO A4-sized Google Doc.
- **Changed:**
  - Created Google Doc `1seGk-p2J8covGqejhlO1X3M_ltYpzznUMkWpoRiEvXY` (`ATCS — Complete System Capabilities and Feature Inventory`) from `docs/SYSTEM_CAPABILITIES.md`.
  - Applied ISO A4 page dimensions (`595.28 x 841.89 PT`, `72 PT` margins), formal `Roboto` named styles (`NORMAL_TEXT` `10.5 pt`, `HEADING_1`–`HEADING_4` navy/slate hierarchy), auto-fitted both tables to `451 PT` content width, embedded `atcs_system_architecture.png` (`kix.uv151ktme1nc`), and removed the fallback placeholder line.
  - Zero repository source, test, or `docs/SYSTEM_CAPABILITIES.md` files were modified.
- **Verified:**
  - Verified `documentStyle` (`595.28 x 841.89 PT`, `PAGES` mode), `list-images` (`kix.uv151ktme1nc`), table auto-fit (`[80, 90, 92, 76, 113]` and `[102, 156, 193]`), and exported A4 PDF (`682.5 KB`).
- **Status:** Completed


### [2026-11-17] - Simple-English Google Doc (`Smart Traffic Lights (ATCS) — Simple Guide for Everyone`)
- **Requested:** Create a non-technical, plain-English Google Doc version of the ATCS capabilities document understandable by any reader (including a 5-year-old).
- **Changed:**
  - Created Google Doc `13UgZ-FYgryJ3UC1wMUmWVRMJ15FIJRO8k2WNUNjGyYc` (`Smart Traffic Lights (ATCS) — Simple Guide for Everyone`) using everyday analogies ("Eyes" and "Brain") without technical jargon while keeping capability/limitation status accurate.
  - Applied ISO A4 page setup (`595.28 × 841.89 PT`, `72 PT` margins), `Roboto` named styles, and auto-fitted the summary table to `451 PT` (`[103, 210, 138]`).
  - Zero repository source, test, or `docs/SYSTEM_CAPABILITIES.md` files were modified.
- **Verified:**
  - Verified `mutate batch` (`updateDocumentStyle`), `format-named-styles`, `auto-fit-tables`, and `readonly get-url`.
- **Status:** Completed


### [2026-11-17] - Document Dynamic Road & Topology Adaptability (`SYSTEM_CAPABILITIES.md` & Google Docs)
- **Requested:** Leave controller/firmware code unchanged (`TOPOLOGY_STANDARD_4WAY` `NS → EW → NS → EW` is already the default) and document dynamic road adaptability modes (`STANDARD_4WAY` default, `T_JUNCTION_3WAY_NS_E`, `T_JUNCTION_3WAY_EW_N`, optional `DOUBLE_CYCLE_NS_E_NS_W`, and live `"topology"`/`"profile"`/`"moderato"` serial switching) in `docs/SYSTEM_CAPABILITIES.md` and both Google Docs.
- **Changed:**
  - `docs/SYSTEM_CAPABILITIES.md`: Added `C4. Dynamic Road & Intersection Adaptability` and its Feature Summary Matrix row.
  - Updated formal ISO A4 Google Doc (`1seGk-p2J8covGqejhlO1X3M_ltYpzznUMkWpoRiEvXY`) and simple-English ISO A4 Google Doc (`13UgZ-FYgryJ3UC1wMUmWVRMJ15FIJRO8k2WNUNjGyYc`), re-applying A4 `pageSize`, `Roboto` named styles, `451 PT` table auto-fit, and architecture diagram embedding.
  - Zero source code, test, or firmware files were modified.
- **Verified:**
  - Verified clean execution of `mutate import-md --update`, `insert-image-from-file`, `mutate batch` (`updateDocumentStyle`), `format-named-styles`, and `auto-fit-tables` on both Google Docs.
- **Status:** Completed


### [2026-11-17] - Stage 6A: Multiclass Dataset Engineering and Training Pipeline Preparation
- **Requested:** Prepare the ATCS vision subsystem for multiclass vehicle detection (`car`, `bus`, `motorcycle`, `auto_rickshaw`, plus reliably supported `van`, `truck`, `bicycle`) without starting training or modifying controller/firmware.
- **Changed:**
  - `vision/perception/vehicle_taxonomy.py`: Established single authoritative 7-class canonical taxonomy (`CANONICAL_CLASSES`: `0: car`, `1: bus`, `2: motorcycle`, `3: auto_rickshaw`, `4: van`, `5: truck`, `6: bicycle`), DETRAC/VisDrone label mappings, and `map_source_label()` / `pcu_for_class_id()` while preserving all existing PCU weights and single-class compatibility.
  - `vision/converters/convert_detrac.py` & `vision/converters/convert_visdrone.py`: Upgraded to canonical multiclass mapping, strict bbox/empty-label handling, JSON conversion summaries, and separate `vision/dataset_multiclass` output.
  - `vision/training/prepare_multiclass_dataset.py` & `vision/configs/data_multiclass.yaml`: Implemented deterministic sequence-level `train`/`val`/`test` splitting (`seed=42`, `15,148 / 1,607 / 7,585` images), `blake2b` cross-split duplicate checking (`0` duplicates), integrity audit, and manifest generation (`vision/dataset_multiclass/dataset_manifest.json`).
  - `vision/training/verify_annotations.py`, `train.py`, `val.py`: Added per-class ground-truth visualizer (`vision/runs/sanity_check_multiclass/`), `--multiclass --dry-run` config validation, per-class metrics + confusion matrix reporting, and `compute_pcu_evaluation_metrics()`.
  - `vision/perception/pipeline.py`: Added `--model-mode {auto,single_class,multiclass}` preserving `model_p2_960_safe/weights/best.pt` compatibility.
  - `vision/tests/test_multiclass_pipeline.py`, `docs/MULTICLASS_TRAINING_READINESS.md`, `docs/phase_concerns.md`: Added 7 synthetic unit/integration tests and complete readiness documentation.
- **Verified:**
  - `prepare_multiclass_dataset.py` (`24,340` images, `0` cross-split duplicates, `auto_rickshaw: 0` gap documented), `verify_annotations.py --per-class` (`4` sample images), and `train.py --multiclass --dry-run` (`yolov8n-p2.yaml`, `mps`, `imgsz=960`, `batch=8`) all passed.
  - Full `vision/tests/` (`63/63`), `controller/tests/` (`12/12` unittest + `test_scheduler.py` + `test_adaptive_scenarios.py` + `test_moderato.py`) all passed. Training was NOT started.
- **Status:** Completed


### [2026-11-17] - Stage 6A Update: Include `auto_rickshaw` (VisDrone Three-Wheelers), `pedestrian`, and `people` (`nc: 9`)
- **Requested:** Map VisDrone `tricycle` / `awning-tricycle` to `auto_rickshaw` and include `pedestrian` and `people` as detected classes.
- **Changed:**
  - `vision/perception/vehicle_taxonomy.py`: Expanded canonical detector classes to `nc: 9` (`0..6` vehicular PCU classes + `7: pedestrian`, `8: people` with `pcu=None` so non-vehicles are detected by YOLO without inflating vehicle queue `Q`/`PCU`); mapped VisDrone `7`/`8` → `3: auto_rickshaw` and `1`/`2` → `7: pedestrian`/`8: people`.
  - `vision/training/verify_annotations.py` & `vision/tests/test_multiclass_pipeline.py`: Added `7`/`8` class colors and 9-class unit/integration assertions.
  - Rebuilt `vision/dataset_multiclass/` (`529,452` total instances incl. `auto_rickshaw: 9,635`, `pedestrian: 88,181`, `people: 32,181`; `0` cross-split duplicates) and `vision/configs/data_multiclass.yaml` (`nc: 9`).
  - Updated `docs/MULTICLASS_TRAINING_READINESS.md`.
- **Verified:**
  - `verify_annotations.py --per-class`, `train.py --multiclass --dry-run` (`nc: 9`), `vision/tests/` (`63/63`), and `controller/tests/` (`12/12` + `test_scheduler.py` + `test_adaptive_scenarios.py` + `test_moderato.py`) all passed. Training was NOT started.
- **Status:** Completed

### [2026-11-29] - Comprehensive YOLOv8n-p2 Multiclass Model Validation
- **Requested:** Evaluation-only baseline validation of `vision/runs/detect/atcs_multiclass_p2_960/weights/best.pt` on `vision/configs/data_multiclass.yaml` (`val` split), including confidence sweep, object-size analysis, Apple M2 MPS vs CPU benchmark, visual evaluation, failure analysis, and ATCS suitability report.
- **Changed:** Created isolated `validation_tools/` (`inspect_project.py`, `run_baseline_and_sweep.py`, `benchmark_m2.py`, `generate_visuals_and_failures.py`), `validation_results/` (CSVs, JSONs, plots, confusion matrices, visual samples, failure gallery, M2 benchmark), and `model_validation_report.md`. All existing source code, configs, checkpoints, and dataset files remained untouched.
- **Verified:** Official `model.val()` (`mAP@50=0.2435`, `mAP@50-95=0.1500`), 11-point confidence sweep (best micro-F1 `0.5194` at `conf=0.10`), M2 benchmark (`50.0 FPS` MPS vs `11.88 FPS` CPU), and `git status` confirming zero modifications to existing repository files.
- **Status:** Completed.

### [2026-11-29] - Integrate IISc UVH-26 YOLOv11-S Model & PCU Mapping
- **Requested:** Use the downloaded IISc UVH-26 Indian traffic model (`UVH-26-MV-YOLOv11-S.pt`) in ATCS, map its classes to the canonical ATCS PCU taxonomy, and place the weights inside `vision/`.
- **Changed:** Copied `UVH-26-MV-YOLOv11-S.pt` and `uvh_classes.txt` to `vision/weights/uvh26/`; added `UVH26_SOURCE_MAP` and `resolve_pcu`/`map_source_label` support in `vision/perception/vehicle_taxonomy.py`; set `UVH-26-MV-YOLOv11-S.pt` as the primary default checkpoint in `vision/perception/pipeline.py`.
- **Verified:** `vision/tests/` (`63/63` passed via `unittest`), verified all 14 UVH-26 classes map to canonical ATCS PCU weights (`43.0` total PCU on `~/Downloads/test.jpg` at `conf=0.25`).
- **Status:** Completed.

### [2026-11-29] - Remove Homography from Perception Pipeline & Set UVH-26 Default Weights Project-Wide
- **Requested:** Remove the homography transformation from the perception pipeline and use `UVH-26-MV-YOLOv11-S.pt` as the default model across all inference and perception scripts.
- **Changed:** Replaced `RoadHomographyCalibrator` in `vision/perception/pipeline.py` with `PixelCorridorMapper` (direct linear pixel-space lane and stopline-distance mapping); updated default weights to `vision/weights/uvh26/UVH-26-MV-YOLOv11-S.pt` in `vision/inference/infer.py`, `vision/inference/track_and_count.py`, and `vision/inference/benchmark_counting.py`; updated `test_2` in `vision/tests/test_recorded_pipeline_e2e.py` for homography-free operation.
- **Verified:** `vision/tests/` (`63/63` passed via `unittest`).
- **Status:** Completed.

### [2026-12-14] - Deslop Cleanup on Perception & Validation Scripts
- **Requested:** Run `/deslop` to remove redundant or inconsistent patterns introduced in uncommitted changes.
- **Changed:** Extracted `_set_dimensions()` and preserved `lane_width_m` in `PixelCorridorMapper` (`vision/perception/pipeline.py`); consolidated duplicated string-map lookup for `detrac`/`uvh26` in `map_source_label()` (`vision/perception/vehicle_taxonomy.py`); removed unused imports, a redundant catch-and-rethrow block, and a dead assignment in `validation_tools/benchmark_m2.py` and `validation_tools/run_baseline_and_sweep.py`.
- **Verified:** `vision/tests/` (`63/63` passed via `unittest`) and `py_compile` on both edited `validation_tools/` scripts.
- **Status:** Completed.

### [2026-12-14] - Project-Wide Deslop Cleanup
- **Requested:** Run `/deslop` across all project source folders (`controller/`, `vision/`, `firmware/`, `scripts/`, `validation_tools/`).
- **Changed:** Removed unused imports/locals and decorative ASCII banner prints across `controller/tests/` (`stress_test.py`, `test_adaptive_scenarios.py`, `test_scheduler.py`, `test_telemetry_conformance.py`), `vision/inference/` (`infer.py`, `track_and_count.py`, `benchmark_counting.py`), `vision/training/` (`train.py`, `export_tflite.py`), `vision/tests/` (`test_inflow_tracking.py`, `test_multiclass_pipeline.py`, `test_perception_integration.py`, `test_perception_verification.py`), `firmware/test/` (`test_runtime_profiler.cpp`, `test_telemetry_receiver.cpp`, `test_firmware_integration.cpp`, `test_signal_outputs.cpp`), `scripts/` (`populate_gslides.py`, `run_profiling_test.py`), and `validation_tools/run_baseline_and_sweep.py`; flattened nested loops via helper extraction in `vision/perception/telemetry.py`, `vision/inference/track_and_count.py`, and `scripts/run_profiling_test.py`.
- **Verified:** `vision/tests/` (`63/63`), `controller/tests/` (`12/12` unittest + `test_scheduler.py` + `test_adaptive_scenarios.py` + `test_moderato.py` + `stress_test.py`), `py_compile` across all modified non-test Python files, and all 4 modified native C++ firmware suites (`test_runtime_profiler.cpp`, `test_telemetry_receiver.cpp`, `test_firmware_integration.cpp`, `test_signal_outputs.cpp`).
- **Status:** Completed.

### [2026-12-14] - Create Project-Local Verification Skills (`verify-vision` & `verify-firmware`)
- **Requested:** Create verification skills for ATCS Vision and Firmware using `/create-verification-skill`.
- **Changed:** Created `.agents/skills/verify-vision/` (`SKILL.md`, `scripts/verify_vision.sh`, `features/README.md` + 4 feature specs) and `.agents/skills/verify-firmware/` (`SKILL.md`, `scripts/verify_firmware.sh`, `features/README.md` + 4 feature specs).
- **Verified:** End-to-end proof runs for both skills:
  - `verify-vision` (`proof-20261214-132949`): `doctor` OK, `seed-clip` 42 DETRAC frames, `run-pipeline` exit `0` with `7` schema-valid telemetry packets (`invalid_count=0`), `cleanup` removed scratch while retaining `validation_results/verify_vision/proof-20261214-132949/`.
  - `verify-firmware` (`proof-20261214-133006`): `doctor` OK, `build-native` built 8 C++17 harnesses, `drive integration` exit `0`, `build-esp32` (`pio run -e esp32s3_n16r8`) `[SUCCESS]` (`RAM 6.1%`, `Flash 4.7%`), `cleanup` removed scratch while retaining `validation_results/verify_firmware/proof-20261214-133006/`. Live USB-UART `hil-listen` remains unverified (`NOT_CONNECTED` on `/dev/cu.usbmodem5B900309611`).
- **Status:** Completed.

### [2026-12-14] - Verification Skill Maintenance Audit & Fixes (`verify-vision` & `verify-firmware`)
- **Requested:** Run `/maintain-verification-skill` to audit and sync the newly created verification skills. (`/maintain-verification-skill` is not installed in `~/.gemini/config/skills/`, so a manual maintenance audit was executed.)
- **Changed:** Fixed 8 broken `./features/...` relative links in `.agents/skills/verify-vision/features/README.md` and `.agents/skills/verify-firmware/features/README.md`; added `abs_if_exists` and `abs_dir` path resolution in `.agents/skills/verify-vision/scripts/verify_vision.sh` and `.agents/skills/verify-firmware/scripts/verify_firmware.sh` so repo-root relative `<source>` and `<evidence_dir>` arguments work after subshell `cd`.
- **Verified:** Link audit (`broken=0`), `verify_vision.sh run-infer vision/dataset_multiclass/images/val/detrac_MVI_20064_img00001.jpg .../maint-proof --conf 0.25` (exit `0`, annotated image saved), and `verify_firmware.sh doctor` (`OK`).
- **Status:** Completed.

### [2026-12-14] - Final Code Pass & Two-Stage Live HIL Demonstration Setup
- **Requested:** Execute the approved final code pass and prepare a two-stage live ESP32-S3 hardware-in-the-loop demonstration (real multiclass Indian vision + interactive closed-loop HIL web dashboard, auto congestion with manual regime override, full-corridor queue/inflow tracking, and multi-approach demo feeds).
- **Changed:**
  - Firmware & Controller: Added `regime_override` (`AUTO`, `DELAY_MINIMUM`, `CONGESTION_CONTROL`, `BALANCED_CONTROL`) across `firmware/include/TrafficController.hpp`, `firmware/include/TelemetryParser.hpp`, `firmware/src/main.cpp`, `firmware/test/test_telemetry_conformance.cpp`, `controller/adaptive_controller.py`, `controller/telemetry_replay.py`, and `controller/tests/test_moderato.py`.
  - Vision (`vision/perception/`): Updated `arrival_tracking.py` (`get_inflow_summary()`), `queue_estimation.py` (optional moving-inflow fields in `smooth()`), `telemetry.py` (`tx_queue` `maxsize=16`, `approach_leg` parameter in `send_telemetry()`), `visualization.py` (moving vehicle box + inflow HUD metrics), `pipeline.py` (full-corridor defaults `--max-vehicle-gap-m 45.0`, `--stopline-threshold-m 45.0`, `--smooth-window 7`, full-corridor `UpstreamArrivalTracker(2.0, 45.0, 2.0)`, `--sources`, `--loop`, `--companion-approaches`, `--companion-pcu`, `_tile_quad_grid()`), and `vision/tests/test_multiclass_pipeline.py` (`test_5`).
  - Demo Tooling & Stage B Dashboard: Created `scripts/prepare_demo_videos.py` (populating gitignored `demo_videos/{north,south,east,west}.mp4`), updated `.gitignore`, and created `controller/hil_dashboard.py` (zero-dependency HTTP + HTML5 Canvas HIL dashboard at `http://127.0.0.1:8765`).
  - Documentation & Verification Skills: Created `docs/DEMO_RUNBOOK.md`; updated `docs/SYSTEM_CAPABILITIES.md`, `docs/NEXT_STEPS_AND_DEMO_PLAN.md`, `.agents/skills/verify-firmware/features/signal-outputs-interlock.md`, `.agents/skills/verify-firmware/features/adaptive-signal-scheduling.md`, and `.agents/skills/verify-vision/features/live-perception-pipeline.md`.
- **Verified:**
  - Firmware: `verify_firmware.sh drive all` (all 8 C++17 native harnesses passed, `rc=0`) and `pio run -e esp32s3_n16r8` (`[SUCCESS] Took 2.57 seconds`, RAM `6.1% / 20044 B`, Flash `4.7% / 296629 B`; evidence in `validation_results/verify_firmware/final-pass-20261214-151124/`). Physical USB-UART flashing & live HIL remain unverified (`NOT_CONNECTED` on `/dev/cu.usbmodem5B900309611`).
  - Controller: `unittest discover -s tests` (`12/12` in `0.658s`), `test_scheduler.py` (`7/7`), `test_adaptive_scenarios.py` (`6/6`), `test_moderato.py` (`9/9`), `stress_test.py` (`65500` ticks, `0` invariant violations), and `hil_dashboard.py` HTTP GET/POST smoke test (LED mirror, `regime_override`, `topology`, `profile`).
  - Vision & Skills: `unittest discover -s tests` (`64/64` in `6.582s`), Stage A 100-frame `north.mp4` + `--companion-approaches` (`68` valid schema-v1 packets, `N` stationary queue `21.8–34.7 PCU` across `D_tail_m=41.6–42.0 m` and `inflow_pcu` up to `14.2`), Stage A 65-frame 4-approach `--sources` (`44` valid packets per leg across `N/S/E/W`), `py_compile`, and `.agents/skills/` link audit (`0` broken links).
- **Status:** Partially Completed (all software components and tests verified; physical ESP32-S3 flashing and live USB-UART HIL verification await hardware connection).

### [2026-12-14] - Deslop Final Pass Additions
- **Requested:** Run `/deslop` to clean up unused code, duplication, and nesting introduced in the final pass additions.
- **Changed:**
  - `vision/perception/pipeline.py`: Removed unused `List, Optional` imports, extracted `_build_corridor_analyzers()`, simplified `_resolve_is_multiclass()`, and avoided loading an unused `YOLO` model in `--sources` mode.
  - `vision/tests/test_multiclass_pipeline.py`: Removed duplicate inner `UpstreamArrivalTracker` import in `test_5`.
  - `controller/hil_dashboard.py`: Removed unused imports (`Path`, `Optional`, `ModeratoRegime`, `SignalState`), dead `latestState` variable, and stale JS comments; collapsed duplicated `congestion_mode` logic in `handle_control()`; flattened `_manage_serial()` and extracted `_transmit_serial_batch()`.
  - `scripts/prepare_demo_videos.py`: Guarded unreadable first frame in `write_sequence_mp4()` and simplified `available_seqs` assembly.
- **Verified:** `python3 -m py_compile` on all 4 edited files (`rc=0`), `vision` `unittest discover -s tests` (`64/64` in `6.619s`), `controller` `unittest discover -s tests` (`12/12` in `1.169s`), `tests/test_moderato.py` (`9/9`), and in-process `hil_dashboard.py` HTTP GET/POST smoke check (`[PASS]`).
- **Status:** Completed.

### [2026-12-14] - Architecture: Deepen Approach Stream Module
- **Requested:** Candidate 1 from `/improve-codebase-architecture`: collapse the duplicated single-source and quad-source loops in `pipeline.py` into one Approach stream module.
- **Changed:**
  - `vision/perception/approach_stream.py` [NEW]: `ApproachStream` (capture, live reconnect, file loop restart, timestamping, tracking, queue/inflow estimation, HUD) with `next_observation()`, `mark_published()`, `close()`; `Observation`; moved `PixelCorridorMapper`, `create_video_capture`, `get_model_class_name` here.
  - `vision/perception/pipeline.py`: `run_perception` is now one loop over streams (single source = one stream); re-exports the moved names. CLI flags and `run_perception(args)` unchanged.
  - `vision/tests/test_approach_stream.py` [NEW]: 6 tests (file end, loop restart, live read failure, multiclass PCU propagation, close, unopenable source).
  - `GLOSSARY.md` [NEW]: Approach, Approach stream, Observation, Queue, Inflow, PCU, Regime.
- **Behavior changes (agreed):** quad mode now uses the single-source timestamp rule and live legs get reconnect handling; the stream no longer takes the telemetry bridge (a `link_status` callable feeds the HUD).
- **Verified:** `vision` `unittest discover -s tests` (`70/70`, includes the 6 new tests and `test_recorded_pipeline_e2e.py`); headless runs on 65-frame demo clips: single source + companions (legs E/N/S/W, `maxQ=31`, `inflow_pcu` up to `13.2`), quad `--sources` (`33` valid packets per leg), missing source (`rc=1`, `[ERROR] Could not open video source`). Live-camera reconnect covered only by the unit test with fakes, not a real camera.
- **Status:** Completed.

### [2026-12-19] - Flash ESP32-S3 Firmware & Live Stage B HIL Check
- **Requested:** Upload the updated ATCS firmware to the connected ESP32-S3 and test live HIL once the GPIO 4–6 LEDs were working.
- **Changed:** No source files modified (log-only update). Stopped running `hil_dashboard.py` daemon, flashed `firmware/` (`esp32s3_n16r8`), and restarted `hil_dashboard.py` on `/dev/cu.usbmodem5B900309611` (`http://127.0.0.1:8765/`).
- **Verified:**
  - `pio run -e esp32s3_n16r8 -t upload`: `[SUCCESS] Took 7.25 seconds` (RAM `6.1% / 20044 B`, Flash `4.7% / 296629 B`, hash verified, hard reset via RTS).
  - Live `hil_dashboard.py` feedback: `hw_connected: True`, observed phase transition `ALL_RED_TO_EW` (`rem_s: 1.0`, `DELAY_MINIMUM`) -> `EW_GREEN` (`rem_s: 18.4`, `alloc_s: 19.4`, `CONGESTION_CONTROL`). Note: `regime_override` is applied by firmware inside `allocatePhaseGreen()` on the next phase transition, so mid-phase polling still reports the active phase's regime until transition.
- **Status:** Completed (Stage A live video against physical board and physical LED visual confirmation remain user-observed).

### [2026-12-19] - Plain-Language Congestion State Labels in HIL Dashboard
- **Requested:** Rename congestion mode states in the HIL dashboard to understandable labels (e.g. Light Traffic, Moderate Traffic, Highly Congested).
- **Changed:** `controller/hil_dashboard.py` — updated button labels/subtitles (`Auto (Detect Traffic)`, `Light Traffic`, `Moderate Traffic`, `Highly Congested`, `Basic Fixed-Ratio`), metric heading (`Traffic State`, `Traffic Load (L)`), and added `REGIME_LABELS` mapping in `updateUI()` while keeping internal protocol tokens (`DELAY_MINIMUM`, `CONGESTION_CONTROL`, `BALANCED_CONTROL`, `STANDARD_ATCS`, `AUTO`) unchanged.
- **Verified:** `python3 -m py_compile controller/hil_dashboard.py` (`rc=0`), restarted dashboard on `/dev/cu.usbmodem5B900309611` (`http://127.0.0.1:8765/`), and verified `GET /` includes all updated labels and `GET /api/state` returns valid JSON.
- **Status:** Completed.

### [2026-12-19] - Remove Topology Controls from HIL Dashboard UI
- **Requested:** Remove experimental road topology controls from the HIL dashboard.
- **Changed:** `controller/hil_dashboard.py` — removed `#topoBtns` buttons and JS handlers, renamed `Profile / Topology` metric to `IRC:93 Profile` (displaying `st.profile` only), and renamed card heading to `IRC:93 Timing Profile`. Left backend controller, telemetry, and firmware topology support untouched (`STANDARD_4WAY` remains default).
- **Verified:** `python3 -m py_compile controller/hil_dashboard.py` and in-process `GET /` HTML check (no `topoBtns` / `data-topo`).
- **Status:** Completed.

### [2026-12-19] - Commit Submodules and Root Repository
- **Requested:** Commit all changes across `firmware/`, `controller/`, `vision/`, and the root repository using approved commit messages, excluding `validation_results/` and `vision/weights/`.
- **Changed:** Committed `firmware/` (`ec256a8`), `controller/` (`28638ec`), and `vision/` (`bf2e88c`); staged updated submodule pointers, `.gitignore`, `PROJECT_LOG.md`, `GLOSSARY.md`, `.agents/`, `validation_tools/`, and `model_validation_report.md` in the root repository (left `validation_results/` and `vision/weights/` untracked).
- **Verified:** `git status --short` across root and all 3 submodules confirms only the intentionally excluded `validation_results/` and `vision/weights/` remain untracked. Not pushed.
- **Status:** Completed.

### [2026-12-19] - Update verify-vision Skill Docs for ApproachStream / PixelCorridorMapper
- **Requested:** Update `.agents/skills/verify-vision/` docs where `PixelCorridorMapper` was still listed under `pipeline.py` instead of `approach_stream.py`.
- **Changed:** `.agents/skills/verify-vision/features/live-perception-pipeline.md` — clarified that `PixelCorridorMapper` (and `ApproachStream`) lives in `vision/perception/approach_stream.py` and is re-exported by `pipeline.py`. Checked `SKILL.md` and `features/README.md` (neither claimed `PixelCorridorMapper` lived in `pipeline.py`, so left untouched).
- **Verified:** `grep -rn "PixelCorridorMapper" .agents` and markdown link check on `.agents/skills/verify-vision/` (`0` broken links).
- **Status:** Completed.

### [2026-12-19] - Median Filter Directly on PCU_stopline
- **Requested:** Switch `LaneAwareQueueEstimator.smooth()` to select rows using the median of `PCU_stopline` instead of `Q_stopline` so single-frame class flips on tied counts are filtered out, keeping default `--smooth-window 7`.
- **Changed:** `vision/perception/queue_estimation.py` — computed `median_pcu = float(np.median([r[1] for r in rows]))` and matched closest row (latest on tie); updated docstring. `vision/tests/test_queue_estimation.py` — added `test_median_pcu_ignores_class_flip_when_count_tied`.
- **Verified:** `python3 -m py_compile` on both files (`rc=0`) and `vision` `unittest discover -s tests` (`71/71` in `6.665s`).
- **Status:** Completed.

### [2026-12-19] - Deslop Firmware Sources and Headers
- **Requested:** Run `/deslop` on firmware code.
- **Changed:**
  - `firmware/include/TelemetryParser.hpp`: Removed 13 redundant post-validation duplicate-key `findNextKey()` checks (already enforced universally by `validateJsonObjectAndUniqueKeys()`), folded `findKey()`/`findNextKey()`, and extracted `seekValue()` shared across the 5 primitive parsers.
  - `firmware/src/RuntimeProfiler.cpp`: Unified duplicated `#ifdef ARDUINO` / native `printReport()` blocks via `PROF_PRINTF` + `safeMin()` / `printStat()` helpers and removed unused `#include <iostream>`.
  - `firmware/src/main.cpp`: Removed unread global `last_queue_rx_ms`.
  - `firmware/include/TelemetryReceiver.hpp` & `firmware/include/TrafficController.hpp`: Flattened nested `if`/`else` blocks with early returns (`process()`, `switchState()`, `classifyMode()`, `updateCorridorWaitTime()`, `verifyInternalSafety()`).
- **Verified:** All 8 native C++17 harnesses via `verify_firmware.sh drive all` (`rc=0`), `pio run -e esp32s3_n16r8` (`[BUILD-ESP32] rc=0`), and `controller/tests/test_python_cpp_consistency.py` (`2/2` in `1.319s`). Evidence in `validation_results/verify_firmware/deslop-20261219/`.
- **Status:** Completed.

### [2026-12-19] - Firmware Optimizations & Deslop
- **Requested:** Implement the 4 firmware optimizations (single-pass JSON parser, dirty-checked GPIO writes, compile-time profiler gate, single-lookup approach freshness) and keep the code deslopped.
- **Changed:**
  - `firmware/include/TelemetryParser.hpp`: Replaced multi-scan `findKey()`/`seekValue()` with a single-pass `O(N)` key-value scanner and value parsers (`scanJsonValue()`, `parse*Val()`).
  - `firmware/include/SignalOutputs.hpp` & `firmware/src/SignalOutputs.cpp`: Added `SignalPinState::operator!=` and dirty-checked `applyState()` so `writeHardwarePins()` only runs when pin outputs change (interlock trip still writes unconditionally).
  - `firmware/src/main.cpp`: Gated `RuntimeProfiler` and `esp_timer_get_time()` instrumentation behind `#ifdef ATCS_ENABLE_PROFILER`.
  - `firmware/include/TrafficController.hpp`: Added `isApproachFresh(const ApproachState*, unsigned long)` to remove duplicate `getApproachPtrConst()` lookups in `getApproachInflow()` and `getPhaseDemand()`.
- **Verified:** All 8 native C++17 suites via `verify_firmware.sh drive all` (`rc=0`), native benchmark (`TelemetryParser::parse()` valid `0.506 us`, rejected `0.107 us`, `TrafficController::tick()` `0.021 us`, combined 4 parses + tick `~2.062 us`), `pio run -e esp32s3_n16r8` both default and `-DATCS_ENABLE_PROFILER` (`rc=0`), and `controller/tests/test_python_cpp_consistency.py` (`2/2` in `1.239s`). Evidence in `validation_results/verify_firmware/opt-20261219/`.
- **Status:** Completed.

### [2026-12-19] - Harden TelemetryParser Integer Overflow, Whitespace, and Control Characters
- **Requested:** Apply the recommended `TelemetryParser.hpp` review fixes (#1 seq overflow, #2 RFC 8259 whitespace, #5 raw control chars, #8 consistent `int32_t seq`, #4/#6 restricted subset documentation) while keeping #3, #7, #9 unchanged.
- **Changed:**
  - `firmware/include/TelemetryParser.hpp`: Replaced `strtol()` in `parseIntVal()` with portable digit-by-digit overflow-checked parsing; changed `ParsedTelemetry::seq` from `long` to `int32_t`; replaced `isspace()` with `isJsonSpace()` (`' '`, `'\t'`, `'\n'`, `'\r'`); rejected raw control bytes `< 0x20` in keys and string values; documented the intentional flat, unescaped, non-negative JSON subset and forward-compatible unknown-key policy.
  - `firmware/test/test_telemetry_conformance.cpp`: Added assertions for `seq` overflow (`2147483648`, `99999999999`), max valid `seq` (`2147483647`), raw control character in string (`\x07`), and non-JSON whitespace (`\v`).
- **Verified:** All 8 native C++17 suites via `verify_firmware.sh drive all` (`rc=0`), `pio run -e esp32s3_n16r8` (`[BUILD-ESP32] rc=0`), and `controller/tests/test_python_cpp_consistency.py` (`2/2` in `0.816s`). Evidence in `validation_results/verify_firmware/parser-hardening-20261219/`.
- **Status:** Completed.

### [2026-12-19] - Upload Hardened Firmware, Push, Update DEMO_RUNBOOK, and Launch Stage B
- **Requested:** Upload the latest firmware to ESP32-S3, commit and push `firmware/` (and root pointer), update `docs/DEMO_RUNBOOK.md` to match the plain-language Stage B UI, and launch Stage B live against the board.
- **Changed:**
  - `docs/DEMO_RUNBOOK.md`: Updated Section 4 walkthrough to plain-language traffic states (`Auto (Detect Traffic)`, `Light Traffic`, `Moderate Traffic`, `Highly Congested`, `Basic Fixed-Ratio`) and removed 3-way T-junction topology references.
  - Committed and pushed `firmware/` (`ec256a8..504686e`) and root `firmware` submodule pointer (`dc28e62..ee0422d`).
- **Verified:**
  - `pio run -e esp32s3_n16r8 -t upload`: `[SUCCESS] Took 7.19 seconds` (RAM `6.0% / 19804 B`, Flash `4.7% / 293237 B`, hash verified, hard reset).
  - Live Stage B (`hil_dashboard.py` at `http://127.0.0.1:8765/` on `/dev/cu.usbmodem5B900309611`): `hw_connected: True`, observed `EW_GREEN` countdown `3.8s -> 1.8s / 11.2s` (`DELAY_MINIMUM`, `BASELINE_45S`, `ns_r: True`, `ew_g: True`).
- **Status:** Completed.

### [2026-12-19] - Remap EW Signal Pins to GPIO 16, 17, 18
- **Requested:** Remap East-West signal outputs to consecutive ESP32-S3 pins `GPIO 16, 17, 18` after physical breadboard relocation.
- **Changed:** `firmware/include/BoardConfig.hpp` (`PIN_EW_RED = 16`, `PIN_EW_YELLOW = 17`, `PIN_EW_GREEN = 18`), `firmware/test/test_signal_outputs.cpp` (pin assertions), `controller/hil_dashboard.py` (heading `GPIO 4–6 / 16–18 Mirror`), and `docs/DEMO_RUNBOOK.md` (wiring table).
- **Verified:** Native `test_signal_outputs` (`ALL SIGNALOUTPUTS VERIFICATION TESTS PASSED (0 ERRORS)`), `pio run -e esp32s3_n16r8 -t upload` (`[SUCCESS] Took 8.47 seconds`), and restarted Stage B dashboard connected on `/dev/cu.usbmodem5B900309611`.
- **Status:** Completed.

### [2026-12-19] - Remap EW Red Pin from GPIO 16 to GPIO 8
- **Requested:** Move `PIN_EW_RED` from `GPIO 16` to `GPIO 8` (leaving EW Yellow on `17` and EW Green on `18`).
- **Changed:** `firmware/include/BoardConfig.hpp` (`PIN_EW_RED = 8`), `firmware/test/test_signal_outputs.cpp`, `controller/hil_dashboard.py`, and `docs/DEMO_RUNBOOK.md`.
- **Verified:** Native `test_signal_outputs` (`ALL SIGNALOUTPUTS VERIFICATION TESTS PASSED (0 ERRORS)`), `pio run -e esp32s3_n16r8 -t upload` (`[SUCCESS] Took 8.29 seconds`), and restarted Stage B connected on `/dev/cu.usbmodem5B900309611`.
- **Status:** Completed.

### [2026-12-19] - Commit Remaining Pin Remap, Skill Docs, and Activity Log
- **Requested:** Commit all remaining changes across `firmware/`, `controller/`, and the root repository.
- **Changed:** Committed `firmware/` (`a80fa48`) and `controller/` (`0a710d0`) for the `GPIO 8, 17, 18` EW pin remap; committed updated submodule pointers, `.agents/skills/verify-vision/features/live-perception-pipeline.md`, and `PROJECT_LOG.md` in root (leaving `validation_results/` and `vision/weights/` untracked).
- **Verified:** `git status --short` across root and all 3 submodules confirms zero modified tracked files remain. Not pushed.
- **Status:** Completed.

### [2026-12-19] - Generate MCA 3rd Semester Mini Project Report in Google Docs
- **Requested:** Write the full MCA 3rd Semester Mini Project Report (Abstract, List of Abbreviations, Chapters 1–7, IEEE References, Appendices A–C) with A4 print-friendly minimal-color diagrams in Google Docs, describing YOLOv11-S trained on UVH-26, omitting removed/experimental features, using clear module names instead of Stage A/B, and inserting screenshot placeholders.
- **Changed:** No repository source files modified. Created Google Doc `1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q` (`ATCS — MCA 3rd Semester Mini Project Report`, paged A4, Times New Roman styling, 13 auto-fitted tables, 6 monochrome matplotlib diagrams embedded at 468 pt width).
- **Verified:** Abstract word count (`132` words), visually inspected generated monochrome PNG diagrams before embedding, verified `gdocs readonly toc`, `gdocs readonly list-images`, and `gdocs readonly word-count` (`7,075` words). Note: Figure 4.1 was inserted twice during a Drive rate-limit retry; left for user deletion/approval per non-destructive policy.
- **Status:** Completed.

### [2026-12-19] - Humanize & Format MCA Project Report in Google Docs
- **Requested:** Humanize report prose, replace green inline-code text with bold, start every chapter on a new page, add a Table of Contents with exact page numbers and page-number footers, keep only supercritical code segments, and use Subsystem + Filename + Description (without full paths) in Module Description.
- **Changed:** No repository source files modified. Updated Google Doc `1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q` (`ATCS — MCA 3rd Semester Mini Project Report`): humanized prose across all 7 chapters, replaced all inline backticks (`0` remaining) with bold text, shortened Section 5.2 to `Subsystem | Filename | Description`, trimmed code blocks to 3 supercritical snippets in Section 5.4 + 1 in Appendix A, re-embedded all 6 monochrome diagrams (removing the earlier duplicate Figure 4.1), inserted 10 page breaks (before Abstract, Chapters 1–7, References, Appendix A), and populated all 52 Table of Contents page numbers from the exported 35-page PDF.
- **Verified:** Abstract `149` words, `0` inline backticks, `6` unique images at `468 pt` A4 width, `10` chapter page breaks, and `52/52` Table of Contents rows updated with exact PDF page numbers. Note: `gdocs` CLI does not support inserting live dynamic footer page-number fields (`Insert -> Page numbers` in Google Docs UI required).
- **Status:** Completed.

### [2026-12-19] - Book-Style TOC & Expanded Code Segments in MCA Report
- **Requested:** Replace the bordered Markdown-style Table of Contents with a book-style dot-leader Table of Contents and expand Section 5.4 Important Code Segments up to the 3-page limit.
- **Changed:** No repository source files modified. Updated Google Doc `1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q`: replaced the TOC table with borderless dot-leader paragraphs (bold chapters, indented subsections, occupying pages 1–2); expanded Section 5.4 to 6 core code segments (`vehicle_taxonomy.py`, `approach_stream.py`, `queue_estimation.py`, `TelemetryParser.hpp`, `TrafficController.hpp`, `SignalOutputs.cpp`, spanning pages 23–25); re-embedded all 6 monochrome diagrams and 10 chapter page breaks; populated all 52 exact page numbers from the exported 36-page PDF (and restored `ESP32` after a `P32` substring collision).
- **Verified:** `ES20 count: 0`, `ESP32 count: 40`, Section 5.4 span `p.23–25` (≤ 3 pages), and all 52 book-style TOC entries populated.
- **Status:** Completed.

### [2026-12-19] - MCA Project Report Review Fixes & Second Humanizer Pass
- **Requested:** Address all actionable items from the external ATCS MCA mini-project report review and perform another `/humanizer` pass on the Google Doc report.
- **Changed:** Updated scratch report draft (`ATCS_MCA_Project_Report.md`), Figure 4.1 (`generate_report_diagrams.py` -> `fig4_1_system_architecture.png`), and Google Doc `1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q`: corrected interlock terminology to independent software output interlock across prose and Figure 4.1; reconciled stress-test durations (65,500 Python ticks @ 100 ms / 1.82 h + 121,740 native C++ ticks / 1.99 h = 187,240 ticks / 3.81 h); renamed Sections 4.5 and 5.6; documented both host-side native C++ microbenchmark methodology and 30-minute physical ESP32-S3 `esp_timer_get_time()` hardware profiling; justified MODERATO-inspired equations and constants (3.5 s startup lost time, 1.0 PCU/s discharge rate); added Literature Review comparison table and traceable arXiv/HuggingFace UVH-26 citation (`arXiv:2511.02563`); fixed `resolve_pcu()` return formatting, explained pre-multiply overflow guard in `parseIntVal()`, documented 4-approach aggregation and formatted JSON in Appendix B, verified `--port` vs `--http-port 8765` in Appendix C; added explicit distinction between operational correctness and unmeasured traffic-efficiency metrics (6.5) and vision-to-PCU error propagation limitation (7.3). No repository source files were modified.
- **Verified:** Exported 37-page A4 PDF verified with 0 blank pages, 6/6 monochrome diagrams embedded, 10 chapter page breaks, 52/52 exact TOC page numbers populated, 0 inline green-text backticks, 0 stale `hardware interlock` mentions, and all 50 `ESP32` occurrences intact.
- **Status:** Completed (9/10 review items resolved; only the 3 physical/live screenshots in Section 5.5 remain for user insertion).

### [2026-12-19] - Redesign HIL Dashboard (Precision Dark TMC Console)
- **Requested:** Redesign the Closed-Loop HIL Web Dashboard (`/impeccable redesign the dashboard`) with a Precision Dark TMC Console theme and single-screen zero-scroll cockpit layout.
- **Changed:** Updated `DASHBOARD_HTML` in `controller/hil_dashboard.py` with a matte charcoal-obsidian palette (`#0b0d10` / `#11141a` / `#171b23`), single-screen `100vh` cockpit grid, slim top telemetry bar with live phase pill and ESP32-S3 link status, HiDPI Retina intersection canvas (CAD grid, zebra crosswalks, double-amber center median, class-differentiated vehicle silhouettes, live per-leg PCU badges, vehicle PCU legend), compact hairline-divided command rail (NS/EW GPIO LED mirrors, tabular-nums phase/countdown/regime strip, calibrated load-ratio gauge with 0.50/1.00 threshold ticks, Auto/Manual traffic state controls, 3-segment IRC:93 profile selector, scenario/failsafe grid, and serving-axis-highlighted approach table). No backend Python simulation, controller, or serial API logic was changed.
- **Verified:** `py_compile` passed, all 12 controller unit tests passed (`unittest discover -p "test_*.py"`), restarted live dashboard connected to ESP32-S3 (`/dev/cu.usbmodem5B900309611`), and visually verified rendered `1440x900` screenshot via `impeccable shot` (zero scroll, zero clipping, live hardware sync confirmed).
- **Status:** Completed.

### [2026-12-19] - Regenerate High-Legibility 300-DPI A4 Report Diagrams
- **Requested:** Make all text inside the MCA project report diagrams clearly readable on A4.
- **Changed:** Rewrote `generate_report_diagrams.py` (scratch) to render all 6 diagrams at exact 1:1 A4 content width (`6.5 in`, `300 DPI`) instead of `10.44 in` (which previously shrank labels by 0.62× in Google Docs), increased typography to true 8–10.5 pt print sizes with high-contrast dark ink (`#0F172A` / `#1E293B`), routed Figure 4.1's `Live` arrow cleanly outside the HIL Dashboard box, stacked Figure 4.4's Class and Sequence diagrams full-width top/bottom, and updated all 6 diagrams and TOC page numbers in Google Doc `1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q`. No repository source files were modified.
- **Verified:** Visually inspected all 6 regenerated 300-DPI PNGs (`fig4_1` through `fig5_1`) confirming crisp readable text and zero box overflows; exported 40-page A4 PDF and populated all 52/52 exact TOC page numbers.
- **Status:** Completed.

### [2026-12-19] - Compact Report Diagrams to Eliminate Page Whitespace
- **Requested:** Reduce wasted whitespace in the MCA project report diagrams and pagination.
- **Changed:** Tightened vertical heights and outer margins of all 6 diagrams in `generate_report_diagrams.py` (`4.3 in`, `4.4 in`, `3.9 in`, `5.3 in`, `3.7 in`, `4.2 in` at `6.5 in` 1:1 A4 width and `300 DPI`) while preserving 7.6–10 pt print legibility; rebuilt Google Doc `1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q` with the compact diagrams, 10 chapter page breaks, and updated TOC page numbers. No repository source files were modified.
- **Verified:** Exported PDF dropped from 40 to **37 A4 pages** with **0 blank pages**, 6/6 compact diagrams embedded, and 52/52 exact TOC page numbers populated.
- **Status:** Completed.

### [2026-12-19] - Deslop Firmware Codebase & Test Suites
- **Requested:** Run `/deslop` across the entire firmware codebase (`include/`, `src/`, `test/`).
- **Changed:** Removed unused includes (`<esp_system.h>`, `<algorithm>`, `<numeric>`, `<vector>`, `<iomanip>`, `<cstring>`), dead struct fields (`StressTestMetrics` unused counters) and unused mock method (`MockByteStream::clear()`), redundant zero-assignments in `SignalOutputs.cpp`, numbered/redundant AI comments across headers and tests, and decorative `---` test-heading dividers across `RuntimeProfiler.hpp`, `SignalOutputs.hpp`, `SignalOutputs.cpp`, `TrafficController.hpp`, `main.cpp`, `benchmark_runtime_profile.cpp`, `stress_test_native.cpp`, `test_signal_outputs.cpp`, `test_runtime_profiler.cpp`, `test_telemetry_receiver.cpp`, `test_firmware_integration.cpp`, and `test_traffic_controller.cpp`. Behavior unchanged.
- **Verified:** All 8/8 native C++17 verification suites (`verify_firmware.sh build-native` + `drive all`) passed (`rc=0`) and PlatformIO `pio run -e esp32s3_n16r8` succeeded in 2.44s (RAM 6.0%, Flash 4.7%).
- **Status:** Completed.

### [2026-12-19] - Upload Deslopped Firmware & Execute Full Test Suites
- **Requested:** Upload the deslopped firmware to the ESP32-S3 and execute the test suites.
- **Changed:** No files modified. Stopped the background HIL dashboard to release `/dev/cu.usbmodem5B900309611` and flashed the ESP32-S3.
- **Verified:** `pio run -e esp32s3_n16r8 -t upload` succeeded in 7.06s (RAM 6.0%, Flash 4.7%, hash verified); Firmware native C++17 suites 8/8 passed (`rc=0`); Controller unittest 12/12 passed (0.733s); Vision unittest 71/71 passed (6.707s).
- **Status:** Completed.

### [2026-12-19] - 30-Minute ESP32-S3 Hardware Runtime Profiling Run (5 / 10 / 15 min)
- **Requested:** Execute the long hardware profiling test suite on the ESP32-S3 for 5 minutes (Idle), 10 minutes (Normal 2 Hz), and 15 minutes (Stress 10 Hz + 5% fuzz/dropouts).
- **Changed:** No repository files modified. Temporarily flashed ESP32-S3 with `-DATCS_ENABLE_PROFILER`, ran `scripts/run_profiling_test.py` across all three regimes (logs saved to scratch `profiling_2026_12_19/`), and reflashed the clean production firmware (profiler disabled).
- **Verified:** All 30 minutes (157 windows / 78,500 hardware loop iterations) completed with **0 safety/failsafe violations**:
  - Idle (5 min, 29 windows): FSM tick 4.74 µs avg, GPIO 2.99 µs avg, SRAM 369,484 B, stack 5,964 B free.
  - Normal 2 Hz (10 min, 55 windows, 4,680 valid pkts): FSM tick 6.76 µs avg, GPIO 2.45 µs avg, Parser 63.59 µs avg, SRAM delta 0 B.
  - Stress 10 Hz (15 min, 73 windows, 2.36 MB RX, 29,247 valid / 1,448 rejected / 242 overflows): FSM tick 7.05 µs avg, GPIO 2.31 µs avg, Parser 39.31 µs avg (1 µs min fast-reject), SRAM 369,440 B (-44 B), stack 5,836 B free.
  - Production firmware restored cleanly (`[SUCCESS] Took 10.76s`, RAM 6.0%, Flash 4.7%).
- **Status:** Completed.

### [2026-12-19] - Remove Non-Applicable ERD & Host-Only Firmware Tests from Report
- **Requested:** Remove non-applicable sections (e.g., ERD) from the MCA project report and keep only firmware tests executed directly on the physical ESP32-S3 hardware.
- **Changed:** Updated scratch report draft (`ATCS_MCA_Project_Report.md`) and Google Doc `1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q`: removed Section 4.4 (ERD) and `ERD` abbreviation, renumbered Chapter 4 sections (`4.4` Data Schema, `4.5` UML Diagrams, `4.6` UI Design); removed all host-side native C++17 firmware test suites (`8 native suites`, `stress_test_native.cpp`, `clang++` native testing, host-side `benchmark_runtime_profile.cpp` microbenchmark) and replaced them with the verified 30-minute physical ESP32-S3 hardware profiling audit (5 min Idle, 10 min Normal 2 Hz, 15 min Stress 10 Hz + 5% fuzz/dropouts, 78,500 hardware ticks, 0 violations) and live 6-LED HIL verification. No repository source files were modified.
- **Verified:** Exported PDF verified at **37 A4 pages** with **0 blank pages**, 6/6 compact 300-DPI diagrams embedded, 10 chapter page breaks, and **51/51** exact TOC page numbers populated.
- **Status:** Completed.

### [2026-12-20] - Expand Appendix A (Selected Source Code) in MCA Report
- **Requested:** Add more substantive, core source code to Appendix A of the MCA project report.
- **Changed:** Expanded Appendix A in scratch `ATCS_MCA_Project_Report.md` and Google Doc `1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q` with 4 verbatim firmware segments (zero duplication with Section 5.4): `A.1` full MODERATO-inspired 3-regime green allocator (`TrafficController.hpp`), `A.2` bounded serial framing & oversized-packet discard recovery (`TelemetryReceiver.hpp`), `A.3` internal safety & runaway clearance invariant monitor (`TrafficController.hpp`), and `A.4` ESP32-S3 50 Hz main control loop (`main.cpp`). No repository source files were modified.
- **Verified:** Exported PDF verified at **40 A4 pages** with **0 blank pages**, 6/6 compact 300-DPI diagrams embedded, 10 chapter page breaks, and **51/51** exact TOC page numbers populated.
- **Status:** Completed.

### [2026-12-20] - Rename MODERATO to Load-Adaptive Congestion Control Across Code, Report & Diagrams
- **Requested:** Use **Load-Adaptive Congestion Control** in the report/diagrams and a clear one-word identifier (`congestion`) in code instead of `MODERATO`.
- **Changed:** Renamed all 143 `MODERATO` references across 13 code files (`firmware/`, `controller/`, `vision/tests/`) to `CongestionRegime`, `enable_congestion`, `setCongestionEnabled`, `isCongestionEnabled`, `congestion_cmd`, `max_step_down_s`, `evaluate_congestion_regime`, and JSON key `"congestion"` (filename `controller/tests/test_moderato.py` left intact without renaming). Updated scratch `generate_report_diagrams.py`, `ATCS_MCA_Project_Report.md`, and Google Doc `1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q` to **Load-Adaptive Congestion Control** while preserving the academic citation to Hayashi & Sugimoto (MODERATO, 1999) in Chapter 2.1 Literature Review and References [7].
- **Verified:** Firmware native C++17 suites 8/8 passed (`rc=0`); Controller unittest 12/12 + congestion prototype suite 9/9 passed; Vision unittest 71/71 passed; ESP32-S3 reflashed cleanly (`[SUCCESS] Took 8.75s`, RAM 6.0%, Flash 4.7%); exported PDF verified at **40 A4 pages** with **0 blank pages**, 6/6 compact 300-DPI diagrams embedded, and **51/51** exact TOC page numbers populated.
- **Status:** Completed.

### [2026-12-20] - Flush-Right TOC Alignment & Remove Duplicate Figure Captions
- **Requested:** Align Table of Contents page numbers cleanly at the rightmost edge and remove duplicate `Figure X.Y:` text lines from the report body (keeping titles inside the images).
- **Changed:** Updated scratch `ATCS_MCA_Project_Report.md` and Google Doc `1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q`: replaced ragged ASCII dot-leader TOC lines with a full-width 2-column flush-right TOC (`| :--- | ---: |`, auto-fitted to 403/65 pt across full 468 pt A4 width, white header shading), removed all 6 standalone `Figure X.Y:` caption lines from the document body while preserving the titles inside all 6 PNGs. No repository source files were modified.
- **Verified:** Exported PDF verified at **41 A4 pages** with **0 blank pages**, 6/6 compact 300-DPI diagrams embedded, 10 chapter page breaks, and **51/51** exact TOC page numbers populated.
- **Status:** Completed.

### [2026-12-20] - Reorder Abbreviations/Abstract & Start TOC Numbering at List of Abbreviations
- **Requested:** Set top/bottom margins to 0.8 in, place Abstract on its own page after List of Abbreviations, and start page numbering at 1 from List of Abbreviations.
- **Changed:** Updated scratch `ATCS_MCA_Project_Report.md` and Google Doc `1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q`: moved `List of Abbreviations` before `Abstract` in both TOC and body, inserted 11 page breaks so `List of Abbreviations` and `Abstract` each start on separate pages, and renumbered all 51 TOC entries starting at `List of Abbreviations = Page 1`. No repository source files were modified.
- **Verified:** Exported PDF verified at **42 total pages** with **0 blank pages**, 6/6 compact 300-DPI diagrams embedded, and **51/51** TOC page numbers populated (`List of Abbreviations` p. 1, `Abstract` p. 3, `Chapter 1` p. 4 ... `Appendix C` p. 38).
- **Status:** Completed (top/bottom `0.8 in` margins and dynamic footer page numbers require 2 clicks in Google Docs UI as `gdocs` CLI does not expose margin/footer APIs).

### [2026-12-20] - Surgically Insert Perception HUD & HIL Dashboard Screenshots in Report
- **Requested:** Add real Perception HUD and HIL Dashboard screenshots into Section 5.5 of the Google Doc (leaving Screenshot 5.1 physical breadboard photo for the user, and leaving everything else in the doc untouched), and ask before adding any perception pipeline test results.
- **Changed:** Captured live `1920×1080` OpenCV perception HUD frame (`perception_hud_capture.png`, `Q=28, 23.8 PCU, Inflow=6.5 PCU`) from `demo_videos/north.mp4` and surgically inserted it (Screenshot 5.2) along with the live `1440×900` hardware-connected HIL Dashboard screenshot (`hil_dashboard_redesign.png/1440x900.png`, Screenshot 5.3) into Google Doc `1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q`. No other parts of the doc or repository source files were modified.
- **Verified:** Visually inspected `perception_hud_capture.png` and `1440x900.png` before upload; both images inserted cleanly and placeholder prefixes updated to clean captions.
- **Status:** Completed.

### [2026-12-20] - Add Keywords to Abstract in MCA Report
- **Requested:** Add a Keywords line to the Abstract of the MCA project report.
- **Changed:** Surgically appended a `Keywords:` line to the Abstract in Google Doc `1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q` and scratch `ATCS_MCA_Project_Report.md`. No other document content or repository source files were modified.
- **Verified:** `gdocs mutate sed` replaced 1/1 occurrence cleanly.
- **Status:** Completed.

### [2026-12-20] - Expand & Humanize Abstract (<200 Words)
- **Requested:** Make the Abstract slightly longer (<200 words) and apply a `/humanizer` pass.
- **Changed:** Surgically replaced the Abstract paragraph in Google Doc `1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q` with a humanized 178-word version. No other document content or repository source files were modified.
- **Verified:** Word count verified at 178 words (< 200); `gdocs mutate replace` updated 1/1 occurrence cleanly.
- **Status:** Completed.

### [2026-12-20] - Add Controller Logic & Scenario Test Cases to Report (Section 6.2)
- **Requested:** Include test cases for controller logic and scenarios in the MCA project report.
- **Changed:** Surgically appended 4 test-case rows (`TC-10` through `TC-13`) to the Section 6.2 Test Cases table in Google Doc `1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q` covering Load-Adaptive Congestion Control & manual override, early gap-out & 50 s anti-starvation, single-camera degraded partial & total blackout fallback, and IRC:93 timing profiles. No other document content or repository files were modified.
- **Verified:** All 4 `gdocs mutate add-row` calls succeeded on the `Test ID,Module,Test Scenario,Expected Outcome,Status` table.
- **Status:** Completed.

### [2026-12-20] - Replace Screenshot 5.2 with Real CCTV Perception HUD Capture
- **Requested:** Remove the AI-generated video perception screenshot and replace it with a screenshot captured from real test traffic footage.
- **Changed:** Captured live perception HUD frame (`perception_hud_real.png`, `960×540`, `INFLOW: 34.9 PCU (3.84/s, Tot:38)`) from real traffic footage (`demo_videos/south.mp4`) and atomically replaced Screenshot 5.2 in Google Doc `1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q` (`--index 38528 --replace`). No other document content or repository files were modified.
- **Verified:** Visually inspected `perception_hud_real.png` (zero AI watermark, real CCTV footage with live detections and HUD banner); atomic swap succeeded cleanly.
- **Status:** Completed.

### [2026-12-20] - Update Screenshot 5.2 from Downloads/test_traffic.mp4
- **Requested:** Use `~/Downloads/test_traffic.mp4` for Screenshot 5.2 in the MCA project report.
- **Changed:** Captured live perception HUD frame (`perception_hud_test_traffic.png`, `1920×1080`) from `/Users/dhritiman/Downloads/test_traffic.mp4` and atomically replaced Screenshot 5.2 in Google Doc `1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q` (`--index 38528 --replace`). No other document content or repository files were modified.
- **Verified:** Atomic swap succeeded cleanly.
- **Status:** Completed.

### [2026-12-20] - Remove Gemini Logo from Screenshot 5.2 in MCA Report
- **Requested:** Remove the Gemini diamond logo from Screenshot 5.2 in the MCA project report.
- **Changed:** Inpainted the bottom-right logo area on `perception_hud_test_traffic.png` -> `perception_hud_clean.png` (OpenCV `INPAINT_TELEA`, 4,258 px) and atomically replaced Screenshot 5.2 in Google Doc `1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q` (`--index 38528 --replace`). No other document content or repository files were modified.
- **Verified:** Visually inspected `perception_hud_clean.png` confirming seamless asphalt with zero artifacts; atomic swap succeeded cleanly.
- **Status:** Completed.

### [2026-12-20] - Human-Voice Prose Audit & Em-Dash Removal on MCA Report
- **Requested:** Edit the MCA project report in Google Docs following the provided human-editing rubric (zero em-dashes, selective uneven edits, no repeated structural shapes, zero reality-insistence or flagged AI words).
- **Changed:** Applied surgical in-place edits directly to Google Doc `1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q` (preserving all diagrams, screenshots, tables, page breaks, and TOC): removed all 5 em-dashes (prose, Reference [8], and empty table cells), replaced `actual PCU demand` with `measured PCU demand`, broke the repeated `Three practical ... First ... Second ... Third ...` shape in Section 6.5, and broke repeated `, so` cause-to-benefit tails in Section 5.3.3. No repository source files were modified.
- **Verified:** Post-edit audit confirmed **0** em-dashes, **0** reality-insistence words, and **0** flagged AI words across the entire document.
- **Status:** Completed.

### [2026-12-20] - Save Global Document Writing Style Rule
- **Requested:** Persist the approved anti-AI human-voice writing rules globally for all future documents (`/learn`).
- **Changed:** Created `/Users/dhritiman/.gemini/config/rules/document-writing-style.md` (~3.2 KB, within the 24 KB global rule limit). No repository source files were modified.
- **Verified:** File created cleanly with valid YAML frontmatter and concise, complete rules.
- **Status:** Completed.

### [2026-12-20] - Add Preliminary Pages to MCA Mini Project Report
- **Requested:** Add Cover Page, Title Page, Certificate, and Acknowledgement (with AEC logo from `~/Downloads/logo_small.webp`, HoD Dr. Jyoti Prakash Goswami, Academic Session 2026-2027) before the Table of Contents in the Google Doc (`1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q`).
- **Changed:** Inserted four page-broken preliminary pages (Cover Page, Title Page, Certificate from the Guide and the HoD, Acknowledgement) ahead of the Table of Contents in Google Doc `1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q`, converted and embedded `/Users/dhritiman/Downloads/logo_small.webp` as PNGs on Cover, Title, and Certificate pages, and applied alignment, bold, underline, and font-size formatting. No repository code files were modified.
- **Verified:** All `gdocs mutate` insert, image upload, and formatting commands completed with exit code `0`.
- **Status:** Completed.

### [2026-12-20] - Format Preliminary Pages Before Table of Contents
- **Requested:** Properly format the Cover Page, Title Page, Certificate, and Acknowledgement before the Table of Contents.
- **Changed:** Rebuilt and formatted all 91 front-matter paragraphs in Google Doc `1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q` from inherited `HEADING_2` to `normal` 11 pt Times New Roman with explicit title sizing, centered AEC logos, justified Certificate/Acknowledgement prose, left-aligned signature blocks, and right-aligned Acknowledgement sign-off. No repository code files were modified.
- **Verified:** Exported PDF (`41` pages total, down from `45`) and visually verified that all four preliminary pages fit cleanly on one page each before the Table of Contents, followed by exit-0 alignment updates on Certificate and Acknowledgement.
- **Status:** Completed.

### [2026-12-20] - Fill Student Names and Roll Numbers in Preliminary Pages
- **Requested:** Fill in *Submitted By* details for Dhritiman Das (`2581200881`), Abhinash Sarmah (`2581200876`), and Apurba Sarmah (`2581200879`).
- **Changed:** Replaced all `[STUDENT NAME]` / `[ROLL NO.]` placeholders across Cover Page, Title Page, Certificate, and Acknowledgement in Google Doc `1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q`, updated Certificate wording to plural ("students"), and bolded all three student names. No repository code files were modified.
- **Verified:** All 8 `gdocs mutate replace` and `format-text` commands exited with status `0`.
- **Status:** Completed.

### [2026-12-20] - Update Submission Date to 21 December 2026
- **Requested:** Set submission date to 21 (21 December 2026).
- **Changed:** Replaced `Date: [TO BE PROVIDED]` with `Date: 21 December 2026` on the Certificate page in Google Doc `1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q` (`Submission date` was no longer present on the Title Page). No repository code files were modified.
- **Verified:** `gdocs mutate replace` replaced 1 occurrence with exit status `0`.
- **Status:** Completed.

### [2026-12-20] - Set Project Guide to HoD (Dr. Jyoti Prakash Goswami)
- **Requested:** Set Project Guide to HoD (`Dr. Jyoti Prakash Goswami`, `Head of the Department`).
- **Changed:** Replaced all 4 occurrences of `[PROJECT GUIDE NAME]` with `Dr. Jyoti Prakash Goswami` and all 4 occurrences of `[DESIGNATION]` with `Head of the Department` across the preliminary pages in Google Doc `1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q`, and bolded all 7 occurrences of `Dr. Jyoti Prakash Goswami`. No repository code files were modified.
- **Verified:** All `gdocs mutate replace` and `format-text` commands exited with status `0`.
- **Status:** Completed.

### [2026-12-20] - Re-insert Title Page After Cover Page
- **Requested:** Add the Title Page after the Cover Page in the MCA Mini Project Report.
- **Changed:** Inserted a page break and the formatted Title Page (`A MINI PROJECT REPORT`, ASTU MCA block, AEC logo, all three student names/roll numbers, Dr. Jyoti Prakash Goswami as guide, Department of Computer Applications footer, and `Academic session 2026-2027 / Submission date: 21 December 2026`) right after the Cover Page in Google Doc `1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q`. No repository code files were modified.
- **Verified:** All `gdocs mutate` insert, logo upload, and formatting calls completed with exit status `0`.
- **Status:** Completed.

### [2026-12-20] - Rebuild Table of Contents, List of Figures, and List of Tables
- **Requested:** Reformat the Table of Contents to match the academic reference layout and add List of Figures and List of Tables for the ATCS report.
- **Changed:** Replaced the Table of Contents in Google Doc `1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q` with a centered bold-underlined **TABLE OF CONTENTS** (55 entries: Certificate through Abstract in Roman numerals `ii`–`x`, Chapters 1–7, Bibliography/References, and Appendices A–C in Arabic numerals `1`–`32`), followed by standalone page-broken **LIST OF FIGURES** (9 ATCS figures/screenshots) and **LIST OF TABLES** (13 ATCS tables) with exact PDF-verified page numbers, centered underlined headings, and bold header rows only. No repository code files were modified.
- **Verified:** Exported rendered PDF (`43` pages total), extracted exact page numbers programmatically via `PDFKit`, visually inspected rendered pages 5–8 (`toc_final_p5.png`–`toc_final_p8.png`), patched Table 4.1 (`12`), and verified all polish commands exited with status `0`.
- **Status:** Completed.

### [2026-12-20] - Replace Roll No. with Regd No. in Report
- **Requested:** Replace `Roll No.` with `Regd No.` across the Google Doc without modifying any other content.
- **Changed:** Replaced all `12` occurrences of `Roll No.` with `Regd No.` in Google Doc `1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q`. No other document content or repository files were modified.
- **Verified:** `gdocs mutate replace` exited with status `0` (`Replaced 12 occurrences.`).
- **Status:** Completed.

### [2026-12-20] - Full Academic Editorial Review and Revision of ATCS Report
- **Requested:** Review and revise the entire ATCS MCA 3rd Semester mini-project report for academic readability, progressive technical depth, reduced repetition, British English consistency, and factual accuracy while preserving existing structure, genuine experimental results, and user edits.
- **Changed:** Applied 78 surgical in-place text revisions across the Abstract, Chapters 1–7, and Appendix C in Google Doc `1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q` and synced 67 updated page numbers in-place across the Table of Contents, List of Figures, and List of Tables via a single batch call. No preliminary page user edits, images, diagrams, or repository code files were altered.
- **Verified:** Post-edit text audit confirmed `0` em-dashes, `12/12` `Regd No.` preserved, `0` `/dev/cu.usbmodem` paths, `0` `-O3` flags, consistent British English (only verbatim reference title/proper noun unchanged), and exact PDF-verified pagination (`42` pages total, Chapter 1 = Page 1 through Appendix C = Page 31).
- **Status:** Completed.

### [2026-12-20] - Complete Academic & Technical Revision, Redrawn Diagrams, and Final Deliverables
- **Requested:** Perform a complete academic, technical-accuracy, and diagram revision of the ATCS MCA 3rd Semester mini-project report and export submission-ready PDF and editable DOCX deliverables.
- **Changed:**
  - Verified actual source code (`main.cpp`, `SignalOutputs.cpp`, `TrafficController.hpp`, `UVH-26-MV-YOLOv11-S.pt`) and 30-minute profiling logs (`profile-normal.txt`) to resolve hardware timing, memory denominator, and safety-mode distinctions.
  - Redrew all 6 existing diagrams at 300 DPI (1:1 A4 width `6.5 in`) removing low-level config clutter and NEMA TS2 compliance claims, added **Figure 4.6 (Hardware Circuit Diagram)** and **Figure 6.1 (ESP32-S3 30-Minute Profiling & Memory Chart)**, and swapped/inserted all 8 figures into Google Doc `1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q`.
  - Applied deep chapter-by-chapter technical accuracy, British English, duplicate-numbering, PCU/worked-example, Figure 5.2–5.4 numbering, and cross-platform Appendix C revisions.
  - Synced all 34 updated page numbers in TOC, List of Figures, and List of Tables, removed stray list bullets on Section 4.7/Figure 4.6, and exported final A4 PDF and editable DOCX files in scratch. No repository code files were modified.
- **Verified:** Visually inspected all 8 redrawn diagrams plus rendered final PDF QA pages (`44` pages total), confirmed `0` em-dashes, `12/12` `Regd No.` preserved, and verified clean export of both `ATCS_MCA_3rd_Sem_Mini_Project_Report_Final.pdf` (`5.2 MB`) and `ATCS_MCA_3rd_Sem_Mini_Project_Report_Final.docx` (`5.2 MB`).
- **Status:** Completed.

### [2026-12-20] - Complete Submission-Ready Revision, Diagram Redraws, and Final Exports
- **Requested:** Perform a complete academic, technical accuracy, diagram, and layout revision of the ATCS MCA 3rd Semester mini-project report, redrawing conceptual diagrams without low-level clutter, adding hardware circuit and profiling figures, resolving technical discrepancies against source code and logs, and exporting final PDF/DOCX deliverables.
- **Changed:** Regenerated all 6 existing diagrams (`fig4_1_architecture.png`–`fig5_1_methodology.png`) at 300 DPI / 6.5 in A4 width and swapped them in-place; added **Figure 4.6** (`fig4_6_circuit.png` ESP32-S3 active-HIGH 6-LED circuit) and **Figure 6.1** (`fig6_1_profiling.png` measured latency & memory chart); applied 30 deep accuracy/academic revisions across Chapters 1–7 and Appendix C in Google Doc `1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q`; synced 34 TOC/LOF/LOT page numbers in-place; removed stray bullet on Figure 4.6; exported final PDF and DOCX. No repository code files were modified.
- **Verified:** Verified source facts against `firmware/src/main.cpp`, `firmware/src/SignalOutputs.cpp`, `firmware/include/TrafficController.hpp`, `vision/weights/uvh26/UVH-26-MV-YOLOv11-S.pt`, and `profiling_2026_12_19/profile-normal.txt`; visually inspected regenerated diagrams and final PDF pages; confirmed exit code `0` on final PDF (`5.2 MB`) and DOCX (`5.2 MB`) exports.
- **Status:** Completed.

### [2026-12-20] - Standardise Table Border Colours Across Report
- **Requested:** Make the borders of the first few tables (Table of Contents, List of Figures, List of Tables) match the light-grey border colour used by the later tables.
- **Changed:** Rebuilt Tables 1–3 via markdown batch compilation in Google Doc `1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q` to apply the exact `#DADCE0` (`0.75 pt` solid) borders matching Tables 4+, restored column widths (`403/65 pt` and `65/338/65 pt`), and verified/cleaned all 12 affected cell titles in Tables 2–3. No repository code files were modified.
- **Verified:** Confirmed via `dump-body` that Tables 1–5 all report identical `rgb(0.8549, 0.8627, 0.8784)` (`#DADCE0`) `0.75 pt` borders and every row in Tables 1–3 matches cleanly.
- **Status:** Completed.

### [2026-12-20] - Document Genuine Custom YOLO Training Progression in Report
- **Requested:** Document the team's actual earlier custom YOLO training runs in `vision/runs/detect/` alongside adopting the pretrained UVH-26 multiclass model for final deployment.
- **Changed:** Updated Sections 5.3.1 and 6.5 in Google Doc `1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q` to report the verified local Apple M2 MPS training runs (`atcs_vehicle_detector`: `75.6% mAP@50`, `72.5%` precision, `67.9%` recall over 48 epochs; `model_p2_960_safe`: `69.9% mAP@50` over 60 epochs; `atcs_multiclass_p2_960`: `23.7% mAP@50` over 60 epochs) and explain how those empirical results motivated adopting the pretrained `UVH-26-MV-YOLOv11-S.pt` multiclass checkpoint. No repository code files were modified.
- **Verified:** Metrics read directly from `vision/runs/detect/*/args.yaml` and `results.csv`; both `gdocs mutate replace` calls exited with status `0` (`Replaced 1 occurrences.` each).
- **Status:** Completed.

### [2026-12-20] - Add Guwahati Local Dataset Fine-Tuning to Future Scope
- **Requested:** Mention in Future Scope (Section 7.4) that the UVH-26 weights will be fine-tuned using a local traffic dataset from Guwahati.
- **Changed:** Appended a numbered future enhancement item in Section 7.4 of Google Doc `1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q` covering fine-tuning the UVH-26 YOLOv11-S weights on a locally collected Guwahati traffic dataset. No repository code files were modified.
- **Verified:** `gdocs mutate replace` exited with status `0` (`Replaced 1 occurrences.`).
- **Status:** Completed.

### [2026-12-20] - Rewrite Section 7.4 Future Enhancements
- **Requested:** Completely rewrite Section 7.4 (Future Enhancements), removing INT8 TensorRT fluff and structuring proper points around deployable field hardware, local Guwahati fine-tuning, multi-junction coordination, and multi-sensor fusion.
- **Changed:** Replaced Section 7.4 in Google Doc `1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q` with six grounded, bold-headed future enhancement points (Local Guwahati Fine-Tuning, Deployable Field Hardware, Multi-Intersection Coordination, Multi-Sensor Fusion, Comparative Traffic-Efficiency Evaluation, and Emergency-Vehicle Preemption & Pedestrian Phases). No repository code files were modified.
- **Verified:** Batch replacement and all 6 bold formatting calls exited with status `0`.
- **Status:** Completed.

### [2026-12-20] - Simplify and Format Section 7.4 Future Enhancements
- **Requested:** Reformat Section 7.4 properly and rewrite it in the clearest, easiest-to-understand language possible.
- **Changed:** Rewrote Section 7.4 in Google Doc `1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q` in plain, jargon-free English, applied a numbered list (`1.`–`6.`), set `11 pt` Times New Roman justified paragraphs with `3/4 pt` spacing, and bolded all six lead-in headings. No repository code files were modified.
- **Verified:** All `gdocs mutate` batch, bullet, paragraph, and text formatting calls exited with status `0`.
- **Status:** Completed.

### [2026-12-20] - Final Academic & Terminology Polish Directly in Google Doc (No PDF Export)
- **Requested:** Perform a complete final revision directly in the Google Doc (without generating a PDF): simplify terminology, remove low-level firmware/hardware clutter, combine duplicate Acknowledgement paragraphs, fix Use Case actors / FSM labels / LED circuit symbols, expand Section 5.3.2 inflow & double-counting explanation, fix HUD box colours and dashboard load-regime note, clean 78,500 profiling statement, remove empty Section 4.6 item, and add Section 4.7 and Figures 4.6 / 6.1 to TOC and List of Figures.
- **Changed:** Regenerated and swapped Figures 4.3, 4.5, and 4.6 in-place; deleted empty 3rd numbered item in Section 4.6; applied 33 surgical prose/terminology/consistency revisions directly in Google Doc `1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q`; added Section 4.7 to TOC and Figures 4.6 & 6.1 to List of Figures. No PDF was generated and no repository code files were modified.
- **Verified:** Verified HUD BGR colours against `vision/perception/visualization.py` (`(0,255,128)` Green stop-line, `(0,220,255)` Yellow-Amber moving inflow, `(255,200,0)` Cyan upstream); all `gdocs mutate` swap, replace, delete, and add-row commands exited with status `0`.
- **Status:** Completed.

### [2026-12-20] - Match Prescribed MCA 3rd Semester Report Structure Exactly
- **Requested:** Align the Google Doc structure, preliminary page order, Abstract length, and all chapter/section headings to match the prescribed MCA 3rd Semester Mini Project Report structure exactly.
- **Changed:** Moved **Abstract** (trimmed to `138` words, within the `100–150` word requirement) before **Table of Contents** in Google Doc `1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q`, updated TOC preliminary order (`Certificate → Acknowledgement → Abstract → List of Figures → List of Tables → List of Abbreviations`), and renamed headings to `Chapter 2: Literature Review / Existing System`, `4.4 Database Design`, `5.5 Screenshots of the Application`, `5.6 Database Implementation`, `Bibliography / References`, and `Appendix A: Source Code (Selected Portions)`. No repository code files were modified.
- **Verified:** All `gdocs mutate` delete, insert, replace, format, and batch calls exited with status `0`.
- **Status:** Completed.

### [2026-12-20] - Restore Long Abstract Before Table of Contents
- **Requested:** Use the longer Abstract (~185 words) in place of the 138-word Abstract.
- **Changed:** Replaced the Abstract body paragraph (positioned before Table of Contents) in Google Doc `1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q` with the full ~185-word Abstract incorporating the verified 14-label / 13-supported-class UVH-26 wording and simplified terminology. No repository code files were modified.
- **Verified:** `gdocs mutate replace` exited with status `0` (`Replaced 1 occurrences.`).
- **Status:** Completed.

### [2026-12-20] - Embed Physical Hardware Prototype Photograph and Update Section 5.5 Heading
- **Requested:** Insert the uploaded physical ESP32-S3 breadboard photograph into the Google Doc and replace "Screenshots" in Section 5.5 with an appropriate heading covering both software visuals and the captured hardware photograph.
- **Changed:** Resized the uploaded photograph cleanly (`1200×791`, 200 DPI / 6.0 in width), replaced the `[INSERT FIGURE 5.2 ...]` placeholder in Google Doc `1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q` with the real photograph and caption (*Figure 5.2: Physical ESP32-S3-DevKitC-1 Breadboard Prototype showing Live Signal Operation (North-South Green and East-West Red Illuminated)*), renamed Section 5.5 and its TOC entry to `5.5 System Outputs and Hardware Prototype`, and updated List of Figures row `5.2` to remove `(placeholder)`. No repository code files were modified.
- **Verified:** All `gdocs mutate` replace and image upload commands completed with exit status `0`; zero placeholders remain in the report.
- **Status:** Completed.

### [2026-12-20] - Add Centered Figure Captions Below All Diagrams
- **Requested:** Add `Figure X.Y:` caption lines below diagrams where missing.
- **Changed:** Inserted and formatted (`10 pt` bold Times New Roman, centered) `Figure X.Y:` caption lines directly below all 8 diagrams (`Figures 4.1–4.6`, `Figure 5.1`, and `Figure 6.1`) in Google Doc `1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q`. No repository code files were modified.
- **Verified:** All `gdocs mutate` batch, paragraph, and text formatting calls exited with status `0`.
- **Status:** Completed.

### [2026-12-20] - Final Proofreading, Layout Pass, and Submission PDF Export
- **Requested:** Perform a strict 10-point final proofreading and formatting pass without rewriting chapters or expanding content, and export the final submission-ready PDF.
- **Changed:** Deleted the duplicate page break before Chapter 1 (eliminating the blank page), tightened Table 1 (TOC) to `9.5 pt` so `APPENDIX C` no longer spills onto List of Figures, tightened Appendix A–C code blocks to `8.5 pt` (eliminating any lone closing brace and filling the final page cleanly with `1,616` chars), deleted the empty bullet in Section 5.3.3, corrected `FR6` (flashing all-red on FSM safety faults vs. solid all-red on output interlock violations), standardised all remaining UVH-26 14-label / 13-supported-class / 1-excluded descriptions, replaced `any host PC` with `PC capable of running the computer vision pipeline`, synced 32 page numbers across TOC/LOF/LOT in one batch call, and exported the final submission PDF. No repository code files were modified.
- **Verified:** Audited the exported 44-page PDF (`ATCS_MCA_3rd_Sem_Mini_Project_Report_Submission.pdf`) via `PDFKit`: `0` blank pages, exact preliminary sequence (`p5` Abstract, `p6–7` TOC, `p8` LOF, `p9` LOT, `p10` Abbreviations, `p11` Chapter 1), `1,616` chars on final page (`p44`), and 100% synced TOC/LOF/LOT page numbers.
- **Status:** Completed.

### [2026-12-20] - Final Readability and Humanisation Pass
- **Requested:** Perform a final readability and humanisation pass in clear, natural Indian academic English suitable for MCA 3rd Semester students and viva explanation, simplifying technical jargon while preserving accuracy, formulas, diagrams, and verified results.
- **Changed:** Simplified the Abstract and dense passages across Chapters 1–7 in Google Doc `1o50qQqDWtyg0UwcbrmxYMxm1rccVE9roZSA-XY2OS2Q`, replacing overly technical expressions (*dwell hysteresis*, *temporal median queue smoothing*, *output conflict interlock*, *camera-loss fallback*, *stream liveness*, *zero-heap/deterministic* overuse) with plain, purpose-led explanations while keeping all formulas, worked examples, diagrams, and verified test results intact. No repository code files were modified.
- **Verified:** All 21 applicable `gdocs mutate replace` edits applied with exit status `0`.
- **Status:** Completed.

### [2026-12-20] - Update ATCS Google Slides Deck to Final Presentation
- **Requested:** Update presentation `1cnQ_kOJqEDKchXoma7iGVbm1mV2qCjQo1KMPNd61d4o` (*ATCS 3rd Sem Progress Presentation (Simplified)*) into the final MCA 3rd Semester presentation.
- **Changed:** Updated all 12 existing slides in-place (preserving theme and layout) to match the finalised report: Slide 1 Regd Nos (`2581200876`, `2581200879`, `2581200881`), `Dr. Jyoti Prakash Goswami (HoD)`, and `21 December 2026`; global footers and slide numbers (`13` slides); YOLOv11-S (UVH-26 14-label / 13-class) + ByteTrack + 7-frame median + moving inflow + 45 m corridor; 3 Load-Adaptive Congestion Regimes and IRC:93-inspired timing profiles; final verified testing metrics (`71/71` vision, `34/34` controller, `65,500` stress steps, `30-min` ESP32-S3 test `78,500` iterations, `4.74–7.05 µs` FSM, `6.0%` RAM / `4.7%` Flash, `0` violations); completed timeline; updated Future Enhancements (Guwahati fine-tuning, deployable hardware, multi-junction coordination, extra sensors, SUMO); updated IEEE references; and added **Slide 11 (Live Prototype & System Outputs)** with the physical ESP32-S3 breadboard photograph, live perception HUD, and redesigned HIL dashboard plus speaker notes. No repository code files were modified.
- **Verified:** Exported and visually inspected thumbnails for Slides 1, 9, 11, and 12; applied polish fixes to Slide 1 guide pill fit and Slide 9 early local YOLOv8 label (`Executed 3 operations in 1 batch call`, exit code `0`).
- **Status:** Completed.

### [2026-12-20] - Expand ATCS Final Presentation to 14 Content Slides (+ Title & Thank You)
- **Requested:** Adjust presentation `1cnQ_kOJqEDKchXoma7iGVbm1mV2qCjQo1KMPNd61d4o` to contain 12–15 content slides excluding Title and Thank You.
- **Changed:** Added **Slide 9 (Hardware Circuit & Safety Architecture)** with `fig4_6_circuit.png` and 4-layer fault summary, **Slide 11 (ESP32-S3 Hardware Performance Results)** with `fig6_1_profiling.png` and 4 metric stat cards, and **Slide 16 (Thank You & Live Hardware Demonstration)** matching Slide 1's midnight-navy theme; updated Slide 15 (References) footer and renumbered all slide counters to `X / 16` (**14 content slides** excluding Title and Thank You). No repository code files were modified.
- **Verified:** Exported and visually inspected thumbnails for Slides 9, 11, and 16 (`slide_qa_s9_circuit.png`, `slide_qa_s11_perf.png`, `slide_qa_s16_thanks.png`) confirming zero overlap and clean layout.
- **Status:** Completed.

### [2026-12-20] - Create Brand-New Clean White-Background 16-Slide Final Presentation
- **Requested:** Redo the entire presentation from scratch with a clean white background, simple viva-ready explanations, 12–15 content slides (excluding Title & Thank You), and the newly recorded HIL Dashboard video from `~/Desktop`.
- **Changed:** Stopped the running HIL dashboard daemon (`task-9218`), uploaded `Screen Recording 2026-12-20 at 11.11.17 PM.mov` (`1920×1080`, `69.5 s`) to Google Drive (`1RlnMOFq2r6sUo7ejO0xYoqpFtTfl4hlO`), and built a fresh 16-slide pure-white presentation (`1iNw66XFb-uyduJY5l_TmOJ0J-n9S1kF7uvomdRiQ6ZI`: 1 Title + 14 Content Slides + 1 Thank You) with AEC logos, clean diagrams (`Figures 4.1, 4.5, 4.6, 6.1`), physical ESP32-S3 breadboard photograph, live perception HUD, redesigned HIL dashboard visual + clickable Drive video link on Slide 12, and speaker notes on every slide. No repository code files were modified.
- **Verified:** Exported and visually inspected thumbnails for Slides 1, 5, 8, 11, 12, and 14 (`white_qa_new_s*.png`), fixed minor line wrapping on Slides 1 and 8 (`Executed 2 operations in 1 batch call`, exit code `0`).
- **Status:** Completed.

### [2026-12-24] - Create Unified `./atcs` CLI Run Script
- **Requested:** Create a root `./atcs` run script supporting shortcuts such as `./atcs "vid source" --hud-open` as well as dashboard, test suites, and firmware flashing.
- **Changed:** Created executable launcher script `atcs` in the repository root (`/Users/dhritiman/Documents/dev/atcs/atcs`) supporting video shorthand (`./atcs <video> --hud-open`), explicit `vision` (single or multi-approach `N=...,S=...`), `dashboard`, `test [all|vision|controller|firmware]`, and `flash`, with automatic venv Python, UVH-26 weights, Apple Silicon MPS, and ESP32-S3 serial port auto-detection (falling back to `--standalone` if unplugged).
- **Verified:** Ran `chmod +x atcs`, `./atcs --help`, and `./atcs test controller` (`12/12` tests passed, exit code `0`).
- **Status:** Completed.

### [2026-12-24] - Gitignore validation_tools and validation_results
- **Requested:** Add `validation_tools/` (and `validation_results/`) to `.gitignore` and push.
- **Changed:** Added `validation_tools/` and `validation_results/` to `.gitignore`, untracked `validation_tools/` from git (`git rm -r --cached`, preserving local files), and committed/pushed to `origin/master`.
- **Verified:** Verified `git status` is clean and `git push origin master` exited with status `0`.
- **Status:** Completed.
