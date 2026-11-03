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
