#!/usr/bin/env python3
"""
Phases 2, 4, 5, 8: Baseline Model Evaluation, Confidence Threshold Sweep,
Object Size Analysis, and ATCS PCU Compatibility Evaluation.
"""

import csv
import json
import shutil
import sys
import time
from collections import Counter
from pathlib import Path

import cv2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch
import ultralytics
import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
VISION_ROOT = REPO_ROOT / "vision"
if str(VISION_ROOT) not in sys.path:
    sys.path.insert(0, str(VISION_ROOT))

from training.val import compute_pcu_evaluation_metrics
from perception.vehicle_taxonomy import CANONICAL_ID_TO_NAME

WEIGHTS_PATH = VISION_ROOT / "runs" / "detect" / "atcs_multiclass_p2_960" / "weights" / "best.pt"
DATA_YAML = VISION_ROOT / "configs" / "data_multiclass.yaml"
RESULTS_DIR = REPO_ROOT / "validation_results"
METRICS_DIR = RESULTS_DIR / "metrics"
PLOTS_DIR = RESULTS_DIR / "plots"
CM_DIR = RESULTS_DIR / "confusion_matrix"

CONF_THRESHOLDS = [0.001, 0.01, 0.025, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.50]
IOU_THRESH = 0.5
IMGSZ = 960
MAX_DET = 1000

# Standard COCO pixel-area thresholds (original image pixel coordinates)
SMALL_MAX_AREA = 32 * 32      # 1024 px^2
MEDIUM_MAX_AREA = 96 * 96     # 9216 px^2


def box_iou_matrix(boxes1: np.ndarray, boxes2: np.ndarray) -> np.ndarray:
    """Compute IoU between boxes1 (N,4) and boxes2 (M,4) in xyxy format."""
    if len(boxes1) == 0 or len(boxes2) == 0:
        return np.zeros((len(boxes1), len(boxes2)), dtype=np.float32)
    x1 = np.maximum(boxes1[:, None, 0], boxes2[None, :, 0])
    y1 = np.maximum(boxes1[:, None, 1], boxes2[None, :, 1])
    x2 = np.minimum(boxes1[:, None, 2], boxes2[None, :, 2])
    y2 = np.minimum(boxes1[:, None, 3], boxes2[None, :, 3])
    inter = np.maximum(0.0, x2 - x1) * np.maximum(0.0, y2 - y1)
    area1 = np.maximum(0.0, boxes1[:, 2] - boxes1[:, 0]) * np.maximum(0.0, boxes1[:, 3] - boxes1[:, 1])
    area2 = np.maximum(0.0, boxes2[:, 2] - boxes2[:, 0]) * np.maximum(0.0, boxes2[:, 3] - boxes2[:, 1])
    union = area1[:, None] + area2[None, :] - inter
    return np.where(union > 0, inter / union, 0.0)


def size_bucket(area: float) -> str:
    if area < SMALL_MAX_AREA:
        return "small"
    elif area < MEDIUM_MAX_AREA:
        return "medium"
    return "large"


def load_ground_truth(val_img_dir: Path, val_lbl_dir: Path):
    """Load all validation images and their GT boxes in pixel xyxy."""
    gt_records = {}
    img_paths = sorted(val_img_dir.glob("*"))
    for img_path in img_paths:
        im = cv2.imread(str(img_path))
        if im is None:
            continue
        h, w = im.shape[:2]
        lbl_path = val_lbl_dir / f"{img_path.stem}.txt"
        boxes = []
        if lbl_path.exists():
            text = lbl_path.read_text().strip()
            if text:
                for line in text.splitlines():
                    parts = line.strip().split()
                    if len(parts) < 5:
                        continue
                    cid = int(parts[0])
                    xc, yc, bw, bh = map(float, parts[1:5])
                    x1 = (xc - bw / 2.0) * w
                    y1 = (yc - bh / 2.0) * h
                    x2 = (xc + bw / 2.0) * w
                    y2 = (yc + bh / 2.0) * h
                    area = max(0.0, x2 - x1) * max(0.0, y2 - y1)
                    boxes.append({
                        "cls": cid,
                        "xyxy": [x1, y1, x2, y2],
                        "area": area,
                        "size": size_bucket(area),
                    })
        gt_records[img_path.name] = {
            "path": str(img_path),
            "width": w,
            "height": h,
            "source": "detrac" if img_path.name.startswith("detrac_") else "visdrone",
            "gt": boxes,
        }
    return gt_records


def run_ultralytics_val(model):
    """Run official Ultralytics model.val() with exact evaluation parameters."""
    val_out_dir = RESULTS_DIR / "ultralytics_val"
    eval_device = "cpu"  # Safe for imgsz=960 val on Apple Silicon (matching val.py logic)
    t0 = time.perf_counter()
    metrics = model.val(
        data=str(DATA_YAML),
        split="val",
        imgsz=IMGSZ,
        iou=IOU_THRESH,
        conf=0.001,
        max_det=MAX_DET,
        rect=True,
        device=eval_device,
        plots=True,
        save_json=False,
        project=str(val_out_dir),
        name="baseline",
        exist_ok=True,
    )
    elapsed = time.perf_counter() - t0

    run_dir = val_out_dir / "baseline"
    # Copy plots and confusion matrices to required directories
    for fname in ["confusion_matrix.png", "confusion_matrix_normalized.png"]:
        src = run_dir / fname
        if src.exists():
            shutil.copy2(src, CM_DIR / fname)
    for fname in ["BoxPR_curve.png", "BoxF1_curve.png", "BoxP_curve.png", "BoxR_curve.png"]:
        src = run_dir / fname
        if src.exists():
            shutil.copy2(src, PLOTS_DIR / f"ultralytics_{fname}")

    return metrics, elapsed


def collect_predictions(model, gt_records):
    """Run model.predict() once across all val images at conf=0.001, iou=0.5, max_det=1000."""
    device = "mps" if (hasattr(torch.backends, "mps") and torch.backends.mps.is_available()) else "cpu"
    img_names = sorted(gt_records.keys())
    img_paths = [gt_records[name]["path"] for name in img_names]

    preds_by_image = {}
    t0 = time.perf_counter()
    # Batch size 8 matching training
    batch_size = 8
    for i in range(0, len(img_paths), batch_size):
        batch_paths = img_paths[i:i + batch_size]
        batch_names = img_names[i:i + batch_size]
        results = model.predict(
            source=batch_paths,
            imgsz=IMGSZ,
            conf=0.001,
            iou=IOU_THRESH,
            max_det=MAX_DET,
            rect=True,
            device=device,
            verbose=False,
        )
        for name, res in zip(batch_names, results):
            img_preds = []
            if res.boxes is not None and len(res.boxes) > 0:
                xyxy = res.boxes.xyxy.cpu().numpy()
                confs = res.boxes.conf.cpu().numpy()
                clss = res.boxes.cls.cpu().numpy().astype(int)
                for box, conf, cid in zip(xyxy, confs, clss):
                    area = max(0.0, float(box[2] - box[0])) * max(0.0, float(box[3] - box[1]))
                    img_preds.append({
                        "cls": int(cid),
                        "conf": float(conf),
                        "xyxy": [float(box[0]), float(box[1]), float(box[2]), float(box[3])],
                        "area": area,
                        "size": size_bucket(area),
                    })
            preds_by_image[name] = img_preds
        if (i // batch_size) % 25 == 0:
            print(f"Predicted {min(i + batch_size, len(img_paths))}/{len(img_paths)} val images...")
    elapsed = time.perf_counter() - t0
    print(f"Finished predicting {len(img_paths)} images on {device} in {elapsed:.1f}s")
    return preds_by_image, device, elapsed


def evaluate_at_threshold(gt_records, preds_by_image, conf_thresh: float, iou_thresh: float = 0.5, num_classes: int = 9, subset_filter=None):
    """
    Greedy IoU matching per class per image at conf >= conf_thresh.
    Returns overall and per-class TP/FP/FN/Precision/Recall/F1, plus size-bucket stats.
    """
    tp_cls = Counter()
    fp_cls = Counter()
    fn_cls = Counter()
    gt_cls = Counter()

    size_stats = {s: {"gt": 0, "tp": 0, "fp": 0, "fn": 0} for s in ["small", "medium", "large"]}

    for name, rec in gt_records.items():
        if subset_filter is not None and not subset_filter(rec):
            continue
        gts = rec["gt"]
        preds = [p for p in preds_by_image.get(name, []) if p["conf"] >= conf_thresh]

        for g in gts:
            gt_cls[g["cls"]] += 1
            size_stats[g["size"]]["gt"] += 1

        # Match per class
        for cid in range(num_classes):
            gt_c = [g for g in gts if g["cls"] == cid]
            pred_c = sorted([p for p in preds if p["cls"] == cid], key=lambda x: x["conf"], reverse=True)

            if not gt_c and not pred_c:
                continue
            if not gt_c:
                fp_cls[cid] += len(pred_c)
                for p in pred_c:
                    size_stats[p["size"]]["fp"] += 1
                continue
            if not pred_c:
                fn_cls[cid] += len(gt_c)
                for g in gt_c:
                    size_stats[g["size"]]["fn"] += 1
                continue

            gt_boxes = np.array([g["xyxy"] for g in gt_c], dtype=np.float32)
            pred_boxes = np.array([p["xyxy"] for p in pred_c], dtype=np.float32)
            ious = box_iou_matrix(pred_boxes, gt_boxes)

            matched_gt = set()
            for pi, p in enumerate(pred_c):
                best_gi = -1
                best_iou = iou_thresh
                for gi in range(len(gt_c)):
                    if gi in matched_gt:
                        continue
                    if ious[pi, gi] >= best_iou:
                        best_iou = float(ious[pi, gi])
                        best_gi = gi
                if best_gi >= 0:
                    matched_gt.add(best_gi)
                    tp_cls[cid] += 1
                    # Attribute TP to GT size
                    size_stats[gt_c[best_gi]["size"]]["tp"] += 1
                else:
                    fp_cls[cid] += 1
                    size_stats[p["size"]]["fp"] += 1

            for gi, g in enumerate(gt_c):
                if gi not in matched_gt:
                    fn_cls[cid] += 1
                    size_stats[g["size"]]["fn"] += 1

    per_class = {}
    for cid in range(num_classes):
        tp = tp_cls[cid]
        fp = fp_cls[cid]
        fn = fn_cls[cid]
        gt_n = gt_cls[cid]
        p = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        r = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = (2 * p * r / (p + r)) if (p + r) > 0 else 0.0
        per_class[cid] = {
            "class_id": cid,
            "class_name": CANONICAL_ID_TO_NAME[cid],
            "gt_instances": gt_n,
            "tp": tp,
            "fp": fp,
            "fn": fn,
            "precision": round(p, 4),
            "recall": round(r, 4),
            "f1": round(f1, 4),
        }

    tot_tp = sum(tp_cls.values())
    tot_fp = sum(fp_cls.values())
    tot_fn = sum(fn_cls.values())
    micro_p = tot_tp / (tot_tp + tot_fp) if (tot_tp + tot_fp) > 0 else 0.0
    micro_r = tot_tp / (tot_tp + tot_fn) if (tot_tp + tot_fn) > 0 else 0.0
    micro_f1 = (2 * micro_p * micro_r / (micro_p + micro_r)) if (micro_p + micro_r) > 0 else 0.0

    macro_p = float(np.mean([v["precision"] for v in per_class.values()]))
    macro_r = float(np.mean([v["recall"] for v in per_class.values()]))
    macro_f1 = float(np.mean([v["f1"] for v in per_class.values()]))

    for s, d in size_stats.items():
        tp, fp, fn = d["tp"], d["fp"], d["fn"]
        d["precision"] = round(tp / (tp + fp), 4) if (tp + fp) > 0 else 0.0
        d["recall"] = round(tp / (tp + fn), 4) if (tp + fn) > 0 else 0.0
        d["f1"] = round((2 * d["precision"] * d["recall"] / (d["precision"] + d["recall"])), 4) if (d["precision"] + d["recall"]) > 0 else 0.0

    return {
        "conf": conf_thresh,
        "overall": {
            "tp": tot_tp,
            "fp": tot_fp,
            "fn": tot_fn,
            "micro_precision": round(micro_p, 4),
            "micro_recall": round(micro_r, 4),
            "micro_f1": round(micro_f1, 4),
            "macro_precision": round(macro_p, 4),
            "macro_recall": round(macro_r, 4),
            "macro_f1": round(macro_f1, 4),
        },
        "per_class": per_class,
        "size_stats": size_stats,
    }


def evaluate_size_per_class(gt_records, preds_by_image, conf_thresh: float, num_classes: int = 9):
    """Compute per-class recall/precision/missed detections by object size bucket."""
    buckets = ["small", "medium", "large"]
    counts = {s: {cid: {"gt": 0, "tp": 0, "fp": 0, "fn": 0} for cid in range(num_classes)} for s in buckets}
    for name, rec in gt_records.items():
        gts = rec["gt"]
        preds = [p for p in preds_by_image.get(name, []) if p["conf"] >= conf_thresh]
        for g in gts:
            counts[g["size"]][g["cls"]]["gt"] += 1
        for cid in range(num_classes):
            gt_c = [g for g in gts if g["cls"] == cid]
            pred_c = sorted([p for p in preds if p["cls"] == cid], key=lambda x: x["conf"], reverse=True)
            if not gt_c:
                for p in pred_c:
                    counts[p["size"]][cid]["fp"] += 1
                continue
            if not pred_c:
                for g in gt_c:
                    counts[g["size"]][cid]["fn"] += 1
                continue
            ious = box_iou_matrix(
                np.array([p["xyxy"] for p in pred_c], dtype=np.float32),
                np.array([g["xyxy"] for g in gt_c], dtype=np.float32),
            )
            matched_gt = set()
            for pi, p in enumerate(pred_c):
                best_gi, best_iou = -1, IOU_THRESH
                for gi in range(len(gt_c)):
                    if gi not in matched_gt and ious[pi, gi] >= best_iou:
                        best_iou = float(ious[pi, gi])
                        best_gi = gi
                if best_gi >= 0:
                    matched_gt.add(best_gi)
                    counts[gt_c[best_gi]["size"]][cid]["tp"] += 1
                else:
                    counts[p["size"]][cid]["fp"] += 1
            for gi, g in enumerate(gt_c):
                if gi not in matched_gt:
                    counts[g["size"]][cid]["fn"] += 1
    return counts


def plot_curves(sweep_results, size_results_025, size_results_001):
    confs = [r["conf"] for r in sweep_results]
    micro_p = [r["overall"]["micro_precision"] for r in sweep_results]
    micro_r = [r["overall"]["micro_recall"] for r in sweep_results]
    micro_f1 = [r["overall"]["micro_f1"] for r in sweep_results]
    macro_p = [r["overall"]["macro_precision"] for r in sweep_results]
    macro_r = [r["overall"]["macro_recall"] for r in sweep_results]
    macro_f1 = [r["overall"]["macro_f1"] for r in sweep_results]

    # 1. Precision-Recall Curve (custom sweep)
    plt.figure(figsize=(8, 6))
    plt.plot(micro_r, micro_p, marker="o", label="Micro-averaged P-R (IoU=0.5)")
    plt.plot(macro_r, macro_p, marker="s", linestyle="--", label="Macro-averaged P-R (IoU=0.5)")
    for c, r, p in zip(confs, micro_r, micro_p):
        if c in (0.001, 0.05, 0.15, 0.25, 0.40, 0.50):
            plt.annotate(f"{c}", (r, p), textcoords="offset points", xytext=(5, 4), fontsize=8)
    plt.xlabel("Recall")
    plt.ylabel("Precision")
    plt.title("Precision-Recall Curve Across Confidence Thresholds (IoU=0.5)")
    plt.xlim(0, 1.0)
    plt.ylim(0, 1.0)
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(PLOTS_DIR / "precision_recall_curve.png", dpi=150)
    plt.close()

    # 2. F1-Confidence Curve
    plt.figure(figsize=(8, 6))
    plt.plot(confs, micro_f1, marker="o", label="Micro F1")
    plt.plot(confs, macro_f1, marker="s", linestyle="--", label="Macro F1")
    best_idx = int(np.argmax(micro_f1))
    plt.axvline(confs[best_idx], color="red", linestyle=":", label=f"Best Micro F1 @ conf={confs[best_idx]} ({micro_f1[best_idx]:.3f})")
    plt.xlabel("Confidence Threshold")
    plt.ylabel("F1 Score")
    plt.title("F1-Confidence Curve (IoU=0.5)")
    plt.ylim(0, 1.0)
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(PLOTS_DIR / "f1_confidence_curve.png", dpi=150)
    plt.close()

    # 3. Precision-Confidence Curve
    plt.figure(figsize=(8, 6))
    plt.plot(confs, micro_p, marker="o", label="Micro Precision")
    plt.plot(confs, macro_p, marker="s", linestyle="--", label="Macro Precision")
    plt.xlabel("Confidence Threshold")
    plt.ylabel("Precision")
    plt.title("Precision-Confidence Curve (IoU=0.5)")
    plt.ylim(0, 1.0)
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(PLOTS_DIR / "precision_confidence_curve.png", dpi=150)
    plt.close()

    # 4. Recall-Confidence Curve (overall + per-class)
    plt.figure(figsize=(10, 6))
    plt.plot(confs, micro_r, marker="o", linewidth=2.5, color="black", label="Overall Micro Recall")
    for cid in range(9):
        cname = CANONICAL_ID_TO_NAME[cid]
        cls_r = [r["per_class"][cid]["recall"] for r in sweep_results]
        plt.plot(confs, cls_r, marker=".", alpha=0.8, label=cname)
    plt.xlabel("Confidence Threshold")
    plt.ylabel("Recall")
    plt.title("Recall-Confidence Curve (Overall & Per-Class, IoU=0.5)")
    plt.ylim(0, 1.0)
    plt.grid(True, alpha=0.3)
    plt.legend(bbox_to_anchor=(1.02, 1), loc="upper left", fontsize=8)
    plt.tight_layout()
    plt.savefig(PLOTS_DIR / "recall_confidence_curve.png", dpi=150)
    plt.close()

    # 5. Object Size Performance Plot
    buckets = ["small", "medium", "large"]
    x = np.arange(len(buckets))
    w = 0.25
    _, axes = plt.subplots(1, 2, figsize=(12, 5))
    for ax, res, title in [
        (axes[0], size_results_025, "Object Size Performance @ conf=0.25"),
        (axes[1], size_results_001, "Object Size Performance @ conf=0.001"),
    ]:
        recs = [res[b]["recall"] for b in buckets]
        precs = [res[b]["precision"] for b in buckets]
        f1s = [res[b]["f1"] for b in buckets]
        ax.bar(x - w, precs, width=w, label="Precision")
        ax.bar(x, recs, width=w, label="Recall")
        ax.bar(x + w, f1s, width=w, label="F1")
        ax.set_xticks(x)
        ax.set_xticklabels([f"{b.title()}\n(GT={res[b]['gt']})" for b in buckets])
        ax.set_ylim(0, 1.0)
        ax.set_title(title)
        ax.grid(True, axis="y", alpha=0.3)
        ax.legend()
    plt.tight_layout()
    plt.savefig(PLOTS_DIR / "object_size_performance.png", dpi=150)
    plt.close()


def main():
    from ultralytics import YOLO

    with open(DATA_YAML, "r") as f:
        data_cfg = yaml.safe_load(f)
    dataset_dir = Path(data_cfg["path"])
    val_img_dir = dataset_dir / "images" / "val"
    val_lbl_dir = dataset_dir / "labels" / "val"

    print("Loading validation ground truth...")
    gt_records = load_ground_truth(val_img_dir, val_lbl_dir)
    print(f"Loaded {len(gt_records)} validation images.")

    model = YOLO(str(WEIGHTS_PATH))

    print("Running official Ultralytics model.val()...")
    metrics, val_elapsed = run_ultralytics_val(model)

    overall_map50 = float(metrics.box.map50)
    overall_map50_95 = float(metrics.box.map)
    overall_mp = float(metrics.box.mp)
    overall_mr = float(metrics.box.mr)
    overall_f1_ul = (2 * overall_mp * overall_mr / (overall_mp + overall_mr)) if (overall_mp + overall_mr) > 0 else 0.0

    ultralytics_per_class = {}
    if hasattr(metrics.box, "ap_class_index") and metrics.box.ap_class_index is not None:
        for idx, cid in enumerate(metrics.box.ap_class_index):
            p_val, r_val, ap50_val, ap_val = metrics.box.class_result(idx)
            ultralytics_per_class[int(cid)] = {
                "precision": round(float(p_val), 4),
                "recall": round(float(r_val), 4),
                "map50": round(float(ap50_val), 4),
                "map50_95": round(float(ap_val), 4),
            }

    print("Running single-pass predictions for threshold sweep & size analysis...")
    preds_by_image, pred_device, pred_elapsed = collect_predictions(model, gt_records)

    # Save raw predictions cache for Phase 3 & Phase 7 visual/failure scripts
    cache_path = METRICS_DIR / "val_predictions_cache.json"
    cache_path.write_text(json.dumps(preds_by_image))
    print(f"Saved prediction cache to {cache_path}")

    # Evaluate across all confidence thresholds
    sweep_results = []
    for conf in CONF_THRESHOLDS:
        res = evaluate_at_threshold(gt_records, preds_by_image, conf_thresh=conf, iou_thresh=IOU_THRESH)
        sweep_results.append(res)

    # Overall metrics CSV
    res_001 = sweep_results[0]  # conf=0.001
    res_025 = next(r for r in sweep_results if r["conf"] == 0.25)
    best_f1_res = max(sweep_results, key=lambda r: r["overall"]["micro_f1"])

    overall_rows = [
        {
            "evaluation_mode": "ultralytics_val_max_recall",
            "conf_threshold": 0.001,
            "iou_threshold": IOU_THRESH,
            "imgsz": IMGSZ,
            "max_det": MAX_DET,
            "precision": round(overall_mp, 4),
            "recall": round(overall_mr, 4),
            "f1": round(overall_f1_ul, 4),
            "map50": round(overall_map50, 4),
            "map50_95": round(overall_map50_95, 4),
        },
        {
            "evaluation_mode": "iou05_micro_conf_0.001",
            "conf_threshold": 0.001,
            "iou_threshold": IOU_THRESH,
            "imgsz": IMGSZ,
            "max_det": MAX_DET,
            "precision": res_001["overall"]["micro_precision"],
            "recall": res_001["overall"]["micro_recall"],
            "f1": res_001["overall"]["micro_f1"],
            "map50": round(overall_map50, 4),
            "map50_95": round(overall_map50_95, 4),
        },
        {
            "evaluation_mode": "iou05_micro_conf_0.25_deployment",
            "conf_threshold": 0.25,
            "iou_threshold": IOU_THRESH,
            "imgsz": IMGSZ,
            "max_det": MAX_DET,
            "precision": res_025["overall"]["micro_precision"],
            "recall": res_025["overall"]["micro_recall"],
            "f1": res_025["overall"]["micro_f1"],
            "map50": round(overall_map50, 4),
            "map50_95": round(overall_map50_95, 4),
        },
        {
            "evaluation_mode": f"iou05_micro_best_f1_conf_{best_f1_res['conf']}",
            "conf_threshold": best_f1_res["conf"],
            "iou_threshold": IOU_THRESH,
            "imgsz": IMGSZ,
            "max_det": MAX_DET,
            "precision": best_f1_res["overall"]["micro_precision"],
            "recall": best_f1_res["overall"]["micro_recall"],
            "f1": best_f1_res["overall"]["micro_f1"],
            "map50": round(overall_map50, 4),
            "map50_95": round(overall_map50_95, 4),
        },
    ]

    with open(METRICS_DIR / "overall_metrics.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(overall_rows[0].keys()))
        writer.writeheader()
        writer.writerows(overall_rows)

    # Per-class metrics CSV (combining Ultralytics AP with IoU=0.5 TP/FP/FN at conf=0.001 and conf=0.25)
    per_class_rows = []
    for cid in range(9):
        ul = ultralytics_per_class.get(cid, {"precision": 0.0, "recall": 0.0, "map50": 0.0, "map50_95": 0.0})
        c001 = res_001["per_class"][cid]
        c025 = res_025["per_class"][cid]
        per_class_rows.append({
            "class_id": cid,
            "class_name": CANONICAL_ID_TO_NAME[cid],
            "gt_instances": c001["gt_instances"],
            "ultralytics_precision": ul["precision"],
            "ultralytics_recall": ul["recall"],
            "map50": ul["map50"],
            "map50_95": ul["map50_95"],
            "tp_conf_0.001": c001["tp"],
            "fp_conf_0.001": c001["fp"],
            "fn_conf_0.001": c001["fn"],
            "precision_conf_0.001": c001["precision"],
            "recall_conf_0.001": c001["recall"],
            "tp_conf_0.25": c025["tp"],
            "fp_conf_0.25": c025["fp"],
            "fn_conf_0.25": c025["fn"],
            "precision_conf_0.25": c025["precision"],
            "recall_conf_0.25": c025["recall"],
            "f1_conf_0.25": c025["f1"],
        })

    with open(METRICS_DIR / "per_class_metrics.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(per_class_rows[0].keys()))
        writer.writeheader()
        writer.writerows(per_class_rows)

    # Confidence threshold sweep CSV
    sweep_rows = []
    for r in sweep_results:
        row = {
            "conf_threshold": r["conf"],
            "micro_precision": r["overall"]["micro_precision"],
            "micro_recall": r["overall"]["micro_recall"],
            "micro_f1": r["overall"]["micro_f1"],
            "macro_precision": r["overall"]["macro_precision"],
            "macro_recall": r["overall"]["macro_recall"],
            "macro_f1": r["overall"]["macro_f1"],
        }
        for cid in range(9):
            cname = CANONICAL_ID_TO_NAME[cid]
            row[f"recall_{cname}"] = r["per_class"][cid]["recall"]
        sweep_rows.append(row)

    with open(METRICS_DIR / "confidence_threshold_analysis.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(sweep_rows[0].keys()))
        writer.writeheader()
        writer.writerows(sweep_rows)

    # Object size analysis (per-class at conf=0.25)
    size_per_class_025 = evaluate_size_per_class(gt_records, preds_by_image, 0.25)

    # Source breakdown (DETRAC vs VisDrone in val)
    detrac_025 = evaluate_at_threshold(gt_records, preds_by_image, 0.25, subset_filter=lambda r: r["source"] == "detrac")
    visdrone_025 = evaluate_at_threshold(gt_records, preds_by_image, 0.25, subset_filter=lambda r: r["source"] == "visdrone")

    # ATCS PCU compatibility evaluation
    gt_ids_by_img = {name: [g["cls"] for g in rec["gt"]] for name, rec in gt_records.items()}
    pred_ids_025 = {name: [p["cls"] for p in preds_by_image[name] if p["conf"] >= 0.25] for name in gt_records}
    pred_ids_best = {name: [p["cls"] for p in preds_by_image[name] if p["conf"] >= best_f1_res["conf"]] for name in gt_records}
    pcu_eval_025 = compute_pcu_evaluation_metrics(gt_ids_by_img, pred_ids_025, is_multiclass=True)
    pcu_eval_best = compute_pcu_evaluation_metrics(gt_ids_by_img, pred_ids_best, is_multiclass=True)

    # Generate plots
    plot_curves(sweep_results, res_025["size_stats"], res_001["size_stats"])

    # Save full JSON summary
    summary = {
        "evaluation_parameters": {
            "weights": str(WEIGHTS_PATH.relative_to(REPO_ROOT)),
            "data": str(DATA_YAML.relative_to(REPO_ROOT)),
            "split": "val",
            "imgsz": IMGSZ,
            "iou": IOU_THRESH,
            "conf_for_pr": 0.001,
            "max_det": MAX_DET,
            "rect": True,
            "val_device": "cpu",
            "predict_device": pred_device,
            "val_elapsed_s": round(val_elapsed, 2),
            "predict_elapsed_s": round(pred_elapsed, 2),
            "python": sys.version.split()[0],
            "torch": torch.__version__,
            "ultralytics": ultralytics.__version__,
        },
        "overall_metrics": overall_rows,
        "per_class_metrics": per_class_rows,
        "best_f1_threshold": {
            "conf": best_f1_res["conf"],
            "overall": best_f1_res["overall"],
        },
        "size_analysis": {
            "thresholds_px2": {"small_lt": SMALL_MAX_AREA, "medium_lt": MEDIUM_MAX_AREA},
            "conf_0.25": res_025["size_stats"],
            "conf_0.001": res_001["size_stats"],
            "per_class_conf_0.25": {
                s: {CANONICAL_ID_TO_NAME[c]: size_per_class_025[s][c] for c in range(9)}
                for s in ["small", "medium", "large"]
            },
        },
        "source_breakdown_conf_0.25": {
            "detrac_val": {
                "num_images": sum(1 for r in gt_records.values() if r["source"] == "detrac"),
                "overall": detrac_025["overall"],
            },
            "visdrone_val": {
                "num_images": sum(1 for r in gt_records.values() if r["source"] == "visdrone"),
                "overall": visdrone_025["overall"],
            },
        },
        "pcu_compatibility": {
            "conf_0.25": pcu_eval_025,
            f"conf_{best_f1_res['conf']}": pcu_eval_best,
        },
    }
    (METRICS_DIR / "baseline_and_sweep_summary.json").write_text(json.dumps(summary, indent=2))
    print("Saved all metrics, CSVs, and plots successfully!")
    print("Overall Ultralytics:", overall_rows[0])
    print("Best Micro F1:", overall_rows[3])


if __name__ == "__main__":
    main()
