#!/usr/bin/env python3
"""
Phase 1: Project Inspection for ATCS YOLOv8n-p2 Multiclass Model Validation.
Read-only audit of checkpoints, dataset configs, training results, and dataset splits.
"""

import csv
import json
import platform
import sys
from collections import Counter
from pathlib import Path

import cv2
import numpy as np
import torch
import ultralytics
import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
VISION_ROOT = REPO_ROOT / "vision"
OUT_PATH = REPO_ROOT / "validation_results" / "metrics" / "project_inspection.json"


def count_split_annotations(dataset_dir: Path, split: str, num_classes: int):
    img_dir = dataset_dir / "images" / split
    lbl_dir = dataset_dir / "labels" / split
    images = sorted(img_dir.glob("*")) if img_dir.exists() else []
    labels = sorted(lbl_dir.glob("*.txt")) if lbl_dir.exists() else []

    class_counts = Counter()
    empty_label_files = 0
    total_boxes = 0
    resolutions = Counter()

    # Sample up to 200 images for resolution distribution (fast)
    step = max(1, len(images) // 200) if images else 1
    for idx, img_path in enumerate(images):
        if idx % step == 0:
            im = cv2.imread(str(img_path))
            if im is not None:
                h, w = im.shape[:2]
                resolutions[f"{w}x{h}"] += 1

    for lbl_path in labels:
        text = lbl_path.read_text().strip()
        if not text:
            empty_label_files += 1
            continue
        for line in text.splitlines():
            parts = line.strip().split()
            if not parts:
                continue
            cid = int(parts[0])
            class_counts[cid] += 1
            total_boxes += 1

    return {
        "image_count": len(images),
        "label_count": len(labels),
        "empty_label_files": empty_label_files,
        "total_instances": total_boxes,
        "class_counts": {str(i): class_counts.get(i, 0) for i in range(num_classes)},
        "sampled_resolutions": dict(resolutions.most_common(10)),
    }


def main():
    run_dir = VISION_ROOT / "runs" / "detect" / "atcs_multiclass_p2_960"
    best_pt = run_dir / "weights" / "best.pt"
    last_pt = run_dir / "weights" / "last.pt"
    args_yaml = run_dir / "args.yaml"
    results_csv = run_dir / "results.csv"
    data_yaml = VISION_ROOT / "configs" / "data_multiclass.yaml"

    with open(data_yaml, "r") as f:
        data_cfg = yaml.safe_load(f)

    with open(args_yaml, "r") as f:
        args_cfg = yaml.safe_load(f)

    # Read results.csv
    results_rows = []
    with open(results_csv, "r") as f:
        reader = csv.DictReader(f)
        for row in reader:
            results_rows.append({k.strip(): v.strip() for k, v in row.items()})

    # Inspect model via ultralytics
    from ultralytics import YOLO
    model = YOLO(str(best_pt))
    total_params = sum(p.numel() for p in model.model.parameters())
    trainable_params = sum(p.numel() for p in model.model.parameters() if p.requires_grad)

    # Locate all runs and configs
    all_runs = sorted(str(p.relative_to(REPO_ROOT)) for p in (VISION_ROOT / "runs" / "detect").glob("*"))
    all_configs = sorted(str(p.relative_to(REPO_ROOT)) for p in (VISION_ROOT / "configs").glob("*.yaml"))
    val_scripts = sorted(str(p.relative_to(REPO_ROOT)) for p in (VISION_ROOT / "training").glob("*.py"))
    inf_scripts = sorted(str(p.relative_to(REPO_ROOT)) for p in (VISION_ROOT / "perception").glob("*.py"))

    existing_plots = sorted(
        p.name for p in run_dir.iterdir()
        if p.suffix.lower() in {".png", ".jpg"} and ("matrix" in p.name.lower() or "curve" in p.name.lower() or "results" in p.name.lower())
    )

    dataset_dir = Path(data_cfg["path"])
    nc = int(data_cfg["nc"])
    splits_info = {
        s: count_split_annotations(dataset_dir, s, nc)
        for s in ["train", "val", "test"]
    }

    report = {
        "environment": {
            "os": f"{platform.system()} {platform.release()} ({platform.machine()})",
            "python": sys.version.split()[0],
            "torch": torch.__version__,
            "ultralytics": ultralytics.__version__,
            "opencv": cv2.__version__,
            "numpy": np.__version__,
            "mps_available": bool(hasattr(torch.backends, "mps") and torch.backends.mps.is_available()),
        },
        "artifacts_located": {
            "best_pt": str(best_pt.relative_to(REPO_ROOT)),
            "best_pt_size_bytes": best_pt.stat().st_size,
            "last_pt": str(last_pt.relative_to(REPO_ROOT)),
            "last_pt_size_bytes": last_pt.stat().st_size,
            "data_yaml": str(data_yaml.relative_to(REPO_ROOT)),
            "args_yaml": str(args_yaml.relative_to(REPO_ROOT)),
            "results_csv": str(results_csv.relative_to(REPO_ROOT)),
            "existing_run_plots": existing_plots,
            "all_detect_runs": all_runs,
            "all_configs": all_configs,
            "training_and_val_scripts": val_scripts,
            "perception_and_inference_scripts": inf_scripts,
        },
        "model_details": {
            "architecture_yaml": args_cfg.get("model"),
            "task": model.task,
            "nc": nc,
            "names": model.names,
            "total_parameters": total_params,
            "trainable_parameters": trainable_params,
            "input_imgsz": args_cfg.get("imgsz"),
            "rect": args_cfg.get("rect"),
            "epochs_configured": args_cfg.get("epochs"),
            "epochs_logged": len(results_rows),
            "optimizer": args_cfg.get("optimizer"),
            "batch": args_cfg.get("batch"),
            "lr0": args_cfg.get("lr0"),
            "lrf": args_cfg.get("lrf"),
            "cos_lr": args_cfg.get("cos_lr"),
            "close_mosaic": args_cfg.get("close_mosaic"),
            "loss_weights": {
                "box": args_cfg.get("box"),
                "cls": args_cfg.get("cls"),
                "dfl": args_cfg.get("dfl"),
            },
            "val_during_training": args_cfg.get("val"),
            "final_epoch_results_csv": results_rows[-1] if results_rows else {},
        },
        "dataset_details": {
            "dataset_root": str(dataset_dir.relative_to(REPO_ROOT)),
            "data_yaml_names": data_cfg["names"],
            "splits": splits_info,
        },
    }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(report, indent=2))
    print(f"Saved project inspection to {OUT_PATH}")
    print(json.dumps({
        "model": report["model_details"]["architecture_yaml"],
        "nc": nc,
        "params": total_params,
        "splits": {k: {"images": v["image_count"], "instances": v["total_instances"]} for k, v in splits_info.items()},
    }, indent=2))


if __name__ == "__main__":
    main()
