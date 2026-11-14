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
