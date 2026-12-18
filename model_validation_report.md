# ATCS — Comprehensive YOLOv8n-p2 Multiclass Model Validation Report

**Date:** 2026-11-29  
**Checkpoint Evaluated:** `vision/runs/detect/atcs_multiclass_p2_960/weights/best.pt`  
**Dataset Config:** `vision/configs/data_multiclass.yaml` (`val` split, 1,607 images, 33,764 GT instances)  
**Scope:** Evaluation-only baseline audit. No model weights, datasets, configs, or existing source files were modified.

---

## 1. Executive Summary

- **What Works Well:**
  - **Core CCTV Vehicle Classes:** On roadside/overpass traffic (`car`, `van`, `bus`), the model achieves strong detection performance (`car` mAP@50 = **0.7220**, `van` mAP@50 = **0.5027**, `bus` mAP@50 = **0.4457**). On DETRAC validation frames alone (1,287 CCTV-angle images) at `conf=0.25`, micro-averaged **Precision = 0.7047**, **Recall = 0.8453**, and **F1 = 0.7686**.
  - **Real-Time Apple M2 Throughput:** On Apple M2 `MPS` at `imgsz=960`, steady-state inference reaches **50.0 FPS** (`20.0 ms` average latency; `3.40 ms` model forward pass + `15.76 ms` NMS/postprocess), **4.21× faster** than CPU (`11.88 FPS`, `84.18 ms`).
  - **Low Duplicate Rate:** Only **15 duplicate detections** occurred across all 33,764 ground-truth objects (`0.04%`) at `conf=0.25, iou=0.5`.
- **What Fails / Current Limitations:**
  - **Overall Multiclass mAP:** Official Ultralytics `model.val()` reports macro **Precision = 0.3340**, **Recall = 0.2578**, **mAP@50 = 0.2435**, and **mAP@50-95 = 0.1500**.
  - **Rare & Aerial Small-Object Classes:** Classes present only in VisDrone aerial imagery suffer severe recall collapse at `conf=0.25`: `auto_rickshaw` (`0.0000` recall, mAP@50 = `0.0655`), `bicycle` (`0.0000`, mAP@50 = `0.0170`), `people` (`0.0000`, mAP@50 = `0.0859`), `truck` (`0.0025`, mAP@50 = `0.0480`), `motorcycle` (`0.0111`, mAP@50 = `0.1105`), and `pedestrian` (`0.0352`, mAP@50 = `0.1942`).
  - **Confidence Suppression vs Localization:** Small objects (`< 1,024 px²`) account for **83.4%** of all false negatives (`17,585 / 21,089` at `conf=0.25`), yet **44.4%** of all missed objects (`9,358`) were actually localized with `0.001 <= conf < 0.25`.
  - **Partial-Label Cross-Dataset Penalty:** Of `3,007` background false positives at `conf=0.25`, **2,821 (93.8%)** occur in DETRAC images, where `pedestrian`, `motorcycle`, `truck`, `bicycle`, and `auto_rickshaw` are unannotated.

---

## 2. Model and Dataset Details

### 2.1 Environment & Software Versions
- **OS / Hardware:** `Darwin 24.6.0 (arm64)` — Apple M2
- **Python / PyTorch / Ultralytics:** Python `3.11.6`, PyTorch `2.14.0` (`MPS` available), Ultralytics `8.4.138`, OpenCV `4.13.0`, NumPy `2.4.1`

### 2.2 Located Project Artifacts
- **Best / Last Checkpoints:** `vision/runs/detect/atcs_multiclass_p2_960/weights/best.pt` (`6,425,680` bytes) and `last.pt` (`6,425,680` bytes)
- **Training Config & Logs:** `vision/runs/detect/atcs_multiclass_p2_960/args.yaml`, `results.csv` (60 epochs logged; `val=False` during epochs 1–59, final epoch 60 logged `val/cls_loss = 22.7822`, `mAP50 = 0.23663`, `mAP50-95 = 0.14971`)
- **Dataset Config:** `vision/configs/data_multiclass.yaml`
- **Existing Plots in Run Dir:** `confusion_matrix.png`, `confusion_matrix_normalized.png`, `BoxPR_curve.png`, `BoxF1_curve.png`, `BoxP_curve.png`, `BoxR_curve.png`, `results.png`
- **Validation & Inference Scripts:** `vision/training/val.py`, `vision/perception/pipeline.py`, `vision/perception/vehicle_taxonomy.py`

### 2.3 Model Architecture & Training Configuration
- **Architecture:** `yolov8n-p2.yaml` (91 fused layers, `2,922,228` fused parameters / `2,927,748` checkpoint parameters, `12.2 GFLOPs`) with a P2 high-resolution detection head for small objects.
- **Classes (`nc = 9`):** `0: car`, `1: bus`, `2: motorcycle`, `3: auto_rickshaw`, `4: van`, `5: truck`, `6: bicycle`, `7: pedestrian`, `8: people`.
- **Training Hyperparameters:** `imgsz=960`, `rect=True`, `epochs=60`, `batch=8`, `optimizer=AdamW`, `lr0=0.01`, `lrf=0.01`, `cos_lr=True`, `close_mosaic=10`, `box=7.5`, `cls=1.5`, `dfl=1.5`, `seed=42`, `device=mps`.

### 2.4 Dataset Distribution (`vision/dataset_multiclass`)

| Split | Images | Labels | Empty Labels | Total GT Instances | Dominant Resolutions (Sampled) |
|---|---:|---:|---:|---:|---|
| `train` | 15,148 | 15,148 | 30 | 380,678 | `960x540`, `1400x1050`, `1400x788`, `2000x1500` |
| `val` | 1,607 | 1,607 | 1 | 33,764 | `960x540` (DETRAC), `1360x765` / `1400x1050` / `1920x1080` (VisDrone) |
| `test` | 7,585 | 7,585 | 11 | 115,010 | `960x540`, `1360x765` |

Validation ground-truth class distribution (`33,764` total): `car` (`17,396`), `pedestrian` (`8,135`), `van` (`2,177`), `people` (`2,060`), `motorcycle` (`1,801`), `truck` (`785`), `bicycle` (`750`), `auto_rickshaw` (`408`), `bus` (`252`).

---

## 3. Evaluation Methodology

1. **Official Ultralytics Validation (`model.val`):** Executed with `imgsz=960`, `iou=0.5`, `conf=0.001`, `max_det=1000`, `rect=True`, `split='val'`, `device='cpu'` (matching `vision/training/val.py` MPS-960 safety guard). Note: Ultralytics deduplicated 1 duplicate label in `visdrone_9999987_00000_d_0000049.jpg` (`33,763` evaluated instances for `pedestrian=8,134` vs `33,764` raw).
2. **Single-Pass Cached Prediction Sweep (`model.predict`):** Executed once across all 1,607 validation images on `mps` (`34.6s`, `conf=0.001`, `iou=0.5`, `max_det=1000`, `imgsz=960`, `rect=True`) and evaluated with greedy same-class IoU ≥ 0.5 matching across 11 confidence thresholds (`0.001` to `0.50`).
3. **Max-Recall vs Deployment Metrics:** `conf=0.001` measures maximum-recall PR curve potential (producing many low-confidence FPs), whereas `conf=0.25` reflects `vision/perception/pipeline.py` default deployment behavior.

---

## 4. Overall Metrics

Saved in `validation_results/metrics/overall_metrics.csv`:

| Evaluation Mode | Conf | IoU | Precision | Recall | F1 | mAP@50 | mAP@50-95 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Ultralytics `model.val()` (Macro) | 0.001 | 0.5 | 0.3340 | 0.2578 | 0.2910 | 0.2435 | 0.1500 |
| IoU=0.5 Micro-Avg (Max Recall) | 0.001 | 0.5 | 0.1167 | 0.6485 | 0.1979 | 0.2435 | 0.1500 |
| IoU=0.5 Micro-Avg (Best F1) | 0.100 | 0.5 | 0.6262 | 0.4437 | **0.5194** | 0.2435 | 0.1500 |
| IoU=0.5 Micro-Avg (Deployment Default) | 0.250 | 0.5 | 0.7293 | 0.3754 | 0.4957 | 0.2435 | 0.1500 |

**Source-Domain Breakdown (`conf=0.25`, `iou=0.5`):**
- **DETRAC Val (1,287 CCTV images):** `TP=8,644`, `FP=3,623`, `FN=1,582` → Micro **P = 0.7047**, **R = 0.8453**, **F1 = 0.7686**
- **VisDrone Val (320 Drone images):** `TP=4,031`, `FP=1,081`, `FN=19,507` → Micro **P = 0.7885**, **R = 0.1713**, **F1 = 0.2814**

---

## 5. Per-Class Metrics

Saved in `validation_results/metrics/per_class_metrics.csv`:

| ID | Class | GT | mAP@50 | mAP@50-95 | TP (0.001) | FP (0.001) | FN (0.001) | P (0.001) | R (0.001) | TP (0.25) | FP (0.25) | FN (0.25) | P (0.25) | R (0.25) |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | `car` | 17,396 | **0.7220** | **0.4805** | 15,664 | 112,471 | 1,732 | 0.1222 | 0.9004 | 11,243 | 3,891 | 6,153 | 0.7429 | 0.6463 |
| 1 | `bus` | 252 | **0.4457** | **0.3244** | 161 | 5,153 | 91 | 0.0303 | 0.6389 | 123 | 141 | 129 | 0.4659 | 0.4881 |
| 2 | `motorcycle` | 1,801 | 0.1105 | 0.0345 | 554 | 5,744 | 1,247 | 0.0880 | 0.3076 | 20 | 13 | 1,781 | 0.6061 | 0.0111 |
| 3 | `auto_rickshaw` | 408 | 0.0655 | 0.0326 | 37 | 570 | 371 | 0.0610 | 0.0907 | 0 | 0 | 408 | 0.0000 | 0.0000 |
| 4 | `van` | 2,177 | **0.5027** | **0.3568** | 1,175 | 2,253 | 1,002 | 0.3428 | 0.5397 | 1,001 | 534 | 1,176 | 0.6521 | 0.4598 |
| 5 | `truck` | 785 | 0.0480 | 0.0280 | 170 | 4,668 | 615 | 0.0351 | 0.2166 | 2 | 2 | 783 | 0.5000 | 0.0025 |
| 6 | `bicycle` | 750 | 0.0170 | 0.0042 | 18 | 849 | 732 | 0.0208 | 0.0240 | 0 | 0 | 750 | 0.0000 | 0.0000 |
| 7 | `pedestrian` | 8,135 | 0.1942 | 0.0627 | 3,787 | 32,386 | 4,348 | 0.1047 | 0.4655 | 286 | 123 | 7,849 | 0.6993 | 0.0352 |
| 8 | `people` | 2,060 | 0.0859 | 0.0261 | 331 | 1,564 | 1,729 | 0.1747 | 0.1607 | 0 | 0 | 2,060 | 0.0000 | 0.0000 |

---

## 6. Confidence Threshold Analysis

Saved in `validation_results/metrics/confidence_threshold_analysis.csv` and plotted in `validation_results/plots/`:

| Conf | Micro P | Micro R | Micro F1 | `car` R | `bus` R | `motorcycle` R | `auto_rickshaw` R | `van` R | `truck` R | `bicycle` R | `pedestrian` R | `people` R |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.001 | 0.1167 | 0.6485 | 0.1979 | 0.9004 | 0.6389 | 0.3076 | 0.0907 | 0.5397 | 0.2166 | 0.0240 | 0.4655 | 0.1607 |
| 0.010 | 0.3375 | 0.5695 | 0.4239 | 0.8457 | 0.6032 | 0.2193 | 0.0466 | 0.5260 | 0.0994 | 0.0027 | 0.3055 | 0.1180 |
| 0.025 | 0.4555 | 0.5261 | 0.4883 | 0.8123 | 0.5952 | 0.1605 | 0.0221 | 0.5154 | 0.0459 | 0.0000 | 0.2266 | 0.0888 |
| 0.050 | 0.5442 | 0.4857 | 0.5133 | 0.7770 | 0.5754 | 0.1049 | 0.0074 | 0.5030 | 0.0268 | 0.0000 | 0.1618 | 0.0549 |
| **0.100** | **0.6262** | **0.4437** | **0.5194** | 0.7355 | 0.5357 | 0.0527 | 0.0000 | 0.4915 | 0.0140 | 0.0000 | 0.1014 | 0.0243 |
| 0.150 | 0.6732 | 0.4160 | 0.5143 | 0.7037 | 0.5119 | 0.0333 | 0.0000 | 0.4791 | 0.0076 | 0.0000 | 0.0679 | 0.0073 |
| 0.200 | 0.7031 | 0.3944 | 0.5054 | 0.6741 | 0.5079 | 0.0211 | 0.0000 | 0.4685 | 0.0025 | 0.0000 | 0.0492 | 0.0019 |
| 0.250 | 0.7293 | 0.3754 | 0.4957 | 0.6463 | 0.4881 | 0.0111 | 0.0000 | 0.4598 | 0.0025 | 0.0000 | 0.0352 | 0.0000 |
| 0.300 | 0.7530 | 0.3575 | 0.4848 | 0.6200 | 0.4444 | 0.0044 | 0.0000 | 0.4460 | 0.0000 | 0.0000 | 0.0238 | 0.0000 |
| 0.400 | 0.7936 | 0.3246 | 0.4607 | 0.5677 | 0.4246 | 0.0006 | 0.0000 | 0.4070 | 0.0000 | 0.0000 | 0.0109 | 0.0000 |
| 0.500 | 0.8288 | 0.2900 | 0.4297 | 0.5095 | 0.3929 | 0.0000 | 0.0000 | 0.3610 | 0.0000 | 0.0000 | 0.0054 | 0.0000 |

- **Best Practical Balance:** **`conf = 0.10`** maximizes micro-F1 (**0.5194**, `P=0.6262`, `R=0.4437`), whereas the default `conf = 0.25` achieves higher precision (`0.7293`) at the expense of zeroing out `auto_rickshaw`, `bicycle`, and `people`. Lowering to `0.001` collapses precision to `0.1167` (`165,658` FPs) and is unsuitable for deployment.

---

## 7. Object-Size Analysis

Evaluated using standard COCO pixel-area thresholds in original image coordinates:
- **Small:** `area < 1,024 px²` (`< 32×32`)
- **Medium:** `1,024 px² <= area < 9,216 px²` (`32×32` to `96×96`)
- **Large:** `area >= 9,216 px²` (`>= 96×96`)

| Size Bucket | GT Count | `conf=0.25` TP | `conf=0.25` FN (Missed) | `conf=0.25` P | `conf=0.25` R | `conf=0.001` R |
|---|---:|---:|---:|---:|---:|---:|
| **Small** | 20,619 | 3,034 | 17,585 | 0.5995 | **0.1471** | **0.5015** |
| **Medium** | 10,684 | 7,567 | 3,117 | 0.7729 | **0.7083** | **0.8692** |
| **Large** | 2,461 | 2,074 | 387 | 0.8207 | **0.8427** | **0.9224** |

- **Does the P2 Head Help Small Objects?** Yes, structurally: at `conf=0.001`, small-object recall reaches **0.5015** (`10,341 / 20,619`), including `2,731` small `car` TPs at `conf=0.25` (`35.4%` of small cars). However, weak class confidence scores on rare VisDrone classes prevent most small detections from surviving `conf=0.25`.

---

## 8. Apple M2 Inference Benchmark

Saved in `validation_results/inference_benchmarks/inference_benchmark.csv` (`20` warm-up + `220` timed iterations on 20 cycling validation images, `imgsz=960`, `conf=0.25`, `iou=0.5`, synchronized via `torch.mps.synchronize()`):

| Device | Load Time (s) | Avg Latency (ms) | Median (ms) | P95 (ms) | Steady-State FPS | Pre / Inf / Post (ms) | Peak RSS (MB) |
|---|---:|---:|---:|---:|---:|---|---:|
| **MPS** | 1.1470 | **20.00** | 20.00 | 20.32 | **50.00** | `0.47 / 3.40 / 15.76` | 538.81 |
| **CPU** | 0.7328 | **84.18** | 84.62 | 87.25 | **11.88** | `0.94 / 82.20 / 0.88` | 609.56 |

- **MPS Behavior:** No unsupported ops or fallback warnings occurred during `model.predict()` on `mps`. Neural network inference takes only `3.40 ms`; **`15.76 ms` (78.8%) of MPS total time is NMS/postprocessing**.

---

## 9. Visual Evaluation

All 10 annotated category samples and the 2×5 contact sheet are saved in `validation_results/visual_samples/`:
- `01_ordinary_traffic.jpg` (`detrac_MVI_40204_img00041.jpg`) — clean bounding-box fit on `car`/`van`/`bus`.
- `02_dense_traffic.jpg`, `03_small_distant_vehicles.jpg`, `08_pedestrians_and_people.jpg`, `10_missed_detection_examples.jpg` (`visdrone_0000059_01886_d_0000114.jpg`) — dense aerial scene showing small-object and pedestrian misses.
- `04_partially_occluded_vehicles.jpg` (`visdrone_0000143_01681_d_0000056.jpg`)
- `05_motorcycles.jpg`, `06_auto_rickshaws.jpg` (`visdrone_0000195_00409_d_0000128.jpg`)
- `07_buses_and_trucks.jpg`, `09_false_positive_examples.jpg` (`visdrone_0000007_04999_d_0000036.jpg`)
- `contact_sheet_visual_samples.jpg`

---

## 10. Failure Analysis

Quantified across all 1,607 validation images at `conf=0.25, iou=0.5` (`validation_results/metrics/failure_analysis_stats.json` & `validation_results/failure_cases/`):

| Failure Category | Count | Primary Cause & Classification |
|---|---:|---|
| 1. False Negatives (Total) | 21,089 | **Data + Model:** 92.5% (`19,507`) occur in dense aerial VisDrone scenes. |
| 2. False Positives (Total) | 4,704 | **Data (Annotation Mismatch):** Dominated by unannotated DETRAC objects & `van`↔`car` confusion. |
| 3. Incorrect Class Predictions | 1,361 | **Model / Semantic Overlap:** Top pairs: `van→car` (703), `car→van` (288), `truck→car` (97), `people→pedestrian` (51), `auto_rickshaw→car` (48). |
| 4. Duplicate Detections | 15 | **Inference Config (Minor):** NMS (`iou=0.5`) keeps duplicates minimal. |
| 5. Small-Object Failures (`<1024 px²`) | 17,585 | **Data + Model:** Aerial VisDrone tiny boxes below effective feature resolution at `conf=0.25`. |
| 6. Occlusion Failures (`GT IoU>=0.15`) | 7,508 | **Data + Model:** Dense platoon/crowd overlap in VisDrone. |
| 7. Low-Confidence Recoverable FNs | 9,358 | **Inference Config / Calibration:** Localized with `0.001 <= conf < 0.25` (44.4% of all FNs). |
| 8. Background Confusion FPs (`IoU<0.1`) | 3,007 | **Data (Missing Labels):** **2,821 in DETRAC** vs only **186 in VisDrone** — real unannotated vehicles/pedestrians in DETRAC. |

---

## 11. ATCS Suitability Assessment

Evaluated using `vision/training/val.py::compute_pcu_evaluation_metrics()` across `1,607` validation images (excluding `pedestrian`/`people` which have `pcu=None`):

- **PCU Compatibility (`conf=0.25`):** `total_gt_pcu = 24,801.4`, `total_pred_pcu = 17,969.5`, `net_pcu_error = -6,831.9` (**27.55% under-estimation**), `MAE per image = 7.9292 PCU`. Under-estimation is driven by missed `car` (`-2,262.0`), `truck` (`-1,952.5`), `van` (`-898.8`), `motorcycle` (`-884.0`), `auto_rickshaw` (`-489.6`), and `bicycle` (`-375.0`).
- **PCU Compatibility (`conf=0.10`):** `total_pred_pcu = 23,957.1`, `net_pcu_error = -844.3` (**3.40% net error**), `MAE per image = 7.7417 PCU` — though `car` over-predicts (`+2,427.0`) while `truck` (`-1,867.5`), `motorcycle` (`-807.0`), and `auto_rickshaw` (`-489.6`) still under-predict.
- **ATCS Readiness Verdict:** **Suitable for CCTV-angle `car`/`bus`/`van` lane detection and real-time 50 FPS M2 execution**, but **not yet suitable for multiclass Indian-road PCU estimation or `auto_rickshaw`/`motorcycle`/`truck` counting** without addressing class imbalance and domain-specific training data. (Consecutive-frame tracking stability and ground-truth queue length accuracy require dedicated video-sequence evaluation and are not claimed from single-frame validation.)

---

## 12. Limitations

1. **Cross-Dataset Annotation Asymmetry:** DETRAC lacks labels for `motorcycle`, `auto_rickshaw`, `truck`, `bicycle`, `pedestrian`, and `people`, inflating `val/cls_loss` and false-positive counts.
2. **Domain Shift:** VisDrone (`20%` of val images, `69.6%` of val GT instances) is top-down drone imagery, whereas ATCS deploys roadside/overpass cameras.
3. **Single-Frame Evaluation Only:** Validation metrics do not directly measure ByteTrack/BoT-SORT ID-switch rate or lane-queue PCU accuracy on continuous video.

---

## 13. Recommendations for the Next Experiment

1. **Class-Balanced / CCTV-Aligned Fine-Tuning:** Add roadside/CCTV-angle training data for `auto_rickshaw`, `motorcycle`, `truck`, `bicycle`, and `pedestrian` (rather than relying solely on aerial VisDrone) and apply class-weighted loss or oversampling for rare classes.
2. **Partial-Label / Ignore-Mask Handling:** Mask or weight out unannotated DETRAC categories during classification loss computation so legitimate `pedestrian`/`motorcycle` detections on DETRAC frames are not penalized as background.
3. **Class-Specific Confidence Calibration:** Evaluate per-class confidence thresholds (or focal/varifocal loss tuning) around `conf = 0.10–0.15` for `pipeline.py` once false positives are controlled, and benchmark on real ATCS intersection video with ground-truth lane counts.
