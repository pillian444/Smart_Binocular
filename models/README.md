# models/ — Huấn luyện & artifact baseline

| File / thư mục | Mô tả |
| --- | --- |
| **`train_classifier.py`** | Train / CV / eval Random Forest ENV (`optical_only`, ablation, …) |
| **`baseline/`** | Bundle `.joblib` + metrics `.json` sau khi train (tạo cục bộ; có thể ignore trong git tùy policy) |

Luồng đầy đủ: [`tools/README.md`](../tools/README.md) → `split_stratified_jsonl` → `train_classifier.py`.

Lịch sử plan (indoor tạm loại, saturation, baseline): [`legacy/PLAN_INDOOR_BGR_SATURATION_TRACE.md`](../legacy/PLAN_INDOOR_BGR_SATURATION_TRACE.md).

## Feature set version

**Current:** `FEATURE_SET_OPTICAL_ONLY` = **12 features** (`nir_blue_mean_ema` added as feature #12 in Task 5).

> **Breaking change:** Existing 11-feature bundles (e.g., `rf_from_logs_baseline.json`) are
> rejected by `EnvClassifier._load` (feature_set mismatch → `available=False`). Safe degrade
> to rule-based until a 12-feature bundle is deployed.

**Retrain steps after Task 5 schema bump:**
1. `python tools/offline_pipeline.py ...` — regenerate JSONL with `nir_blue_mean_ema`.
2. `python models/train_classifier.py --mode optical_only --input data/training/...` — produces new bundle.
3. `rsync` new bundle to RPi; set `ML_MODEL_PATH` in config.

`train_classifier.py` asserts `len(feature_set) == 12` for `optical_only` mode and provides
an actionable error message if the JSONL was generated with the old 11-feature schema.
