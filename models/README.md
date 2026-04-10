# models/ — Huấn luyện & artifact baseline

| File / thư mục | Mô tả |
| --- | --- |
| **`train_classifier.py`** | Train / CV / eval Random Forest ENV (`optical_only`, ablation, …) |
| **`baseline/`** | Bundle `.joblib` + metrics `.json` sau khi train (tạo cục bộ; có thể ignore trong git tùy policy) |

Luồng đầy đủ: [`tools/README.md`](../tools/README.md) → `split_stratified_jsonl` → `train_classifier.py`.
