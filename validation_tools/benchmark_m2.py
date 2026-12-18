#!/usr/bin/env python3
"""
Phase 6: Inference Performance Benchmark on Apple M2 (MPS vs CPU).
Measures model loading time, warmup, separate preprocess/inference/postprocess latency,
mean/median/P95 latency, steady-state FPS, and peak RSS memory.
"""

import csv
import json
import resource
import subprocess
import sys
import time
from pathlib import Path

import cv2
import numpy as np
import torch
import ultralytics

REPO_ROOT = Path(__file__).resolve().parent.parent
VISION_ROOT = REPO_ROOT / "vision"
WEIGHTS_PATH = VISION_ROOT / "runs" / "detect" / "atcs_multiclass_p2_960" / "weights" / "best.pt"
VAL_IMG_DIR = VISION_ROOT / "dataset_multiclass" / "images" / "val"
OUT_DIR = REPO_ROOT / "validation_results" / "inference_benchmarks"

WARMUP_ITERS = 20
TIMED_ITERS = 220
IMGSZ = 960
CONF = 0.25
IOU = 0.5


def benchmark_device(device: str, img_paths: list[Path]):
    from ultralytics import YOLO

    rss_before_mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024 * 1024)

    t_load0 = time.perf_counter()
    model = YOLO(str(WEIGHTS_PATH))
    # Trigger model setup on target device via a single dummy/first image
    first_im = cv2.imread(str(img_paths[0]))
    _ = model.predict(source=first_im, imgsz=IMGSZ, conf=CONF, iou=IOU, device=device, verbose=False)
    if device == "mps" and hasattr(torch, "mps"):
        torch.mps.synchronize()
    load_time_s = time.perf_counter() - t_load0

    # Pre-load a cycling set of 20 identical val images into memory so disk I/O doesn't pollute inference timing
    sample_images = [cv2.imread(str(p)) for p in img_paths[:20]]

    # Warm-up
    for i in range(WARMUP_ITERS):
        im = sample_images[i % len(sample_images)]
        _ = model.predict(source=im, imgsz=IMGSZ, conf=CONF, iou=IOU, device=device, verbose=False)
        if device == "mps" and hasattr(torch, "mps"):
            torch.mps.synchronize()

    # Timed iterations
    pre_ms, inf_ms, post_ms, total_ms = [], [], [], []
    for i in range(TIMED_ITERS):
        im = sample_images[i % len(sample_images)]
        t0 = time.perf_counter()
        res = model.predict(source=im, imgsz=IMGSZ, conf=CONF, iou=IOU, device=device, verbose=False)
        if device == "mps" and hasattr(torch, "mps"):
            torch.mps.synchronize()
        t1 = time.perf_counter()

        total_ms.append((t1 - t0) * 1000.0)
        speed = res[0].speed  # dict with 'preprocess', 'inference', 'postprocess' in ms
        pre_ms.append(float(speed.get("preprocess", 0.0)))
        inf_ms.append(float(speed.get("inference", 0.0)))
        post_ms.append(float(speed.get("postprocess", 0.0)))

    rss_after_mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024 * 1024)

    tot_arr = np.array(total_ms)
    mean_tot = float(np.mean(tot_arr))
    return {
        "device": device,
        "imgsz": IMGSZ,
        "conf": CONF,
        "iou": IOU,
        "warmup_iters": WARMUP_ITERS,
        "timed_iters": TIMED_ITERS,
        "model_load_time_s": round(load_time_s, 4),
        "avg_total_ms": round(mean_tot, 2),
        "median_total_ms": round(float(np.median(tot_arr)), 2),
        "p95_total_ms": round(float(np.percentile(tot_arr, 95)), 2),
        "min_total_ms": round(float(np.min(tot_arr)), 2),
        "max_total_ms": round(float(np.max(tot_arr)), 2),
        "steady_state_fps": round(1000.0 / mean_tot, 2) if mean_tot > 0 else 0.0,
        "avg_preprocess_ms": round(float(np.mean(pre_ms)), 2),
        "avg_inference_ms": round(float(np.mean(inf_ms)), 2),
        "avg_postprocess_ms": round(float(np.mean(post_ms)), 2),
        "peak_rss_mb": round(rss_after_mb, 2),
        "rss_delta_mb": round(rss_after_mb - rss_before_mb, 2),
    }


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    img_paths = sorted(VAL_IMG_DIR.glob("*"))[:20]
    if not img_paths:
        raise RuntimeError(f"No validation images found in {VAL_IMG_DIR}")

    results = []
    devices = ["mps", "cpu"] if (hasattr(torch.backends, "mps") and torch.backends.mps.is_available()) else ["cpu"]

    # Run each device in a clean subprocess so peak RSS memory and load time are isolated!
    if len(sys.argv) == 2 and sys.argv[1] in ("mps", "cpu"):
        res = benchmark_device(sys.argv[1], img_paths)
        print(json.dumps(res))
        return

    for dev in devices:
        print(f"Benchmarking device={dev} in isolated subprocess...")
        proc = subprocess.run(
            [sys.executable, str(Path(__file__).resolve()), dev],
            capture_output=True,
            text=True,
            check=True,
        )
        # Last non-empty line is JSON
        lines = [ln.strip() for ln in proc.stdout.splitlines() if ln.strip()]
        res = json.loads(lines[-1])
        results.append(res)
        print(f"  {dev}: avg={res['avg_total_ms']}ms, median={res['median_total_ms']}ms, p95={res['p95_total_ms']}ms, FPS={res['steady_state_fps']}, peak_rss={res['peak_rss_mb']}MB")

    csv_path = OUT_DIR / "inference_benchmark.csv"
    with open(csv_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(results[0].keys()))
        writer.writeheader()
        writer.writerows(results)

    (OUT_DIR / "inference_benchmark.json").write_text(json.dumps({
        "hardware": "Apple M2",
        "python": sys.version.split()[0],
        "torch": torch.__version__,
        "ultralytics": ultralytics.__version__,
        "results": results,
    }, indent=2))
    print(f"Saved M2 benchmark to {csv_path}")


if __name__ == "__main__":
    main()
