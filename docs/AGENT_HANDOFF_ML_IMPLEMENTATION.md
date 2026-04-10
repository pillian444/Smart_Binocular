# Handoff: ML offline ENV — prompt cho agent implement + ranh giới công việc

## Phần A — Đã làm trong repo (session chuẩn bị dataset / không conflict với code ML)

Các việc sau **đã được thực hiện hoặc chuẩn bị sẵn** để agent implement **không** cần tải lại dataset trừ khi muốn refresh:

| Việc | Chi tiết |
|------|-----------|
| Cây thư mục `data/` | Tạo cục bộ: `data/weather/...`, `data/thermal_optional/...`, `data/training/` (xem `data/README.md`) — không commit dataset |
| Script tải Kaggle | `scripts/fetch_weather_datasets.sh` — chạy **sau khi** có `~/.kaggle/kaggle.json` (hoặc biến môi trường Kaggle) |
| Trạng thái tải thực tế | **`docs/DATASET_LOCAL_STATUS.md`** (2026-04-09): đã có **MWD, Weather-Time, Weather 11-class**; layout thực tế có chỗ khác OFFLINE_ML_PLAN — đọc file đó trước khi viết loader. |
| `.gitignore` | Root: bỏ qua `data/weather/`, `data/thermal_optional/`, JSONL train, v.v. |

**Image2Weather / LLVIP / KAIST:** chưa tải — xem `DATASET_LOCAL_STATUS.md`.

**Agent implement KHÔNG sửa** `scripts/fetch_weather_datasets.sh` trừ khi contract đường dẫn đổi — ưu tiên phối hợp qua PR nhỏ.

---

## Phần B — Prompt copy-paste cho agent implement (bắt đầu code)

```text
Bạn là agent implement ML offline cho repo SmartBinocular (Python, src-layout smartbinocular/).

Mục tiêu giai đoạn này: triển khai OFFLINE ENV stack theo docs/OFFLINE_ML_PLAN.md (v3.x) — KHÔNG sửa legacy/, KHÔNG phá vỡ pipeline runtime (Picamera2/MI48) nếu chưa tới bước wire trong plan.

Phạm vi CÔNG VIỆC (theo thứ tự phụ thuộc):
1. Tạo `src/smartbinocular/feature_schema.py`: ENV_CLASSES, FeatureRecord, FEATURE_SET_* , Optional fields (thermal/motion/temporal), flags compatibility — tuân Constraint C7/C8/C10 trong plan (không impute 0; không giả temporal từ ảnh tĩnh; scaler/group theo nir_channel).
2. Tạo `src/smartbinocular/feature_extractor.py`: FeatureExtractor.extract() pure optical trước; không import hardware drivers trong unit path; dùng numpy/opencv như plan.
3. Tạo `tools/label_mapping.yaml`: map nhãn weather → ENV theo các khóa trong plan (image2weather, weather_time, mwd, weather_11class).
4. Tạo `tools/validate_schema.py`: validate JSONL vs schema.
5. Tạo `tools/offline_pipeline.py`: runners cho từng --dataset, đọc ảnh từ data/weather/... đúng layout trong plan Section 5.
6. Tạo `tools/mix_datasets.py` + `tools/check_features.py` theo plan Phase 3B-1.
7. Tạo `models/train_classifier.py` với TRAINING_MODES (optical_only baseline → models/baseline/).

Dữ liệu: đọc docs/DATASET_LOCAL_STATUS.md — ba bộ Kaggle đã có trên disk; image2weather vẫn trống. Viết offline_pipeline theo layout thực tế (ví dụ MWD: ảnh flat trong dataset2/dataset2 với prefix tên file; Weather-Time: train.json + train_images).

Đọc bắt buộc trước khi code: docs/OFFLINE_ML_PLAN.md Section 4 (schema), 5 (sources), 9 (files), constraints đầu tài liệu. Đồng bộ một dòng note sang docs/ML_HYBRID_SYSTEM_PLAN.md nếu plan yêu cầu.

Dừng trước: wire MLLogger vào main.py (chỉ làm khi các bước trên + validate_schema PASS trên JSONL mẫu).

Deliverable: code + pyproject optional deps [ml-tools] nếu chưa có; không commit dataset lớn.
```

---

## Phần C — Ranh giới trách nhiệm (tránh conflict)

| Owner | Việc |
|-------|------|
| **Maintainer / script fetch** | `scripts/fetch_weather_datasets.sh`, credentials Kaggle, giải nén và chuẩn hoá layout vào `data/weather/*`, cập nhật `docs/DATASET_LOCAL_STATUS.md` |
| **Agent implement** | Toàn bộ Python trong `src/smartbinocular/` (feature_*) và `tools/`, `models/` theo plan — **không** xóa thư mục `data/` |

Nếu layout thực tế sau giải nén **khác** ví dụ trong OFFLINE_ML_PLAN.md, agent implement **điều chỉnh reader** trong `offline_pipeline.py` HOẶC thêm bước normalize nhỏ — ghi chú trong `DATASET_LOCAL_STATUS.md`.
