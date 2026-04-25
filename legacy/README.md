# legacy/

Tổng quan repo: [`README.md`](../README.md).

Hành vi và kiến trúc **hiện tại** của pipeline: [`README.md`](../README.md), [`docs/THESIS_IMPROVEMENT_PLAN.md`](../docs/THESIS_IMPROVEMENT_PLAN.md), [`weekly_report/week_3.md`](../weekly_report/week_3.md), [`CLAUDE.md`](../CLAUDE.md), [`CHANGELOG.md`](../docs/CHANGELOG.md). Các file trong thư mục này là **mã hoặc tài liệu lưu trữ** — không dùng làm spec điều hành trừ khi đã đối chiếu lại với code.

---

## `fusion_live_optimized.py`

Bản monolith gốc (~3585 dòng). Đã refactor toàn bộ sang cấu trúc module ở `src/smartbinocular/`. **Không import** từ file này; giữ để diff / tham chiếu lịch sử.

**Thay thế bởi:** `main.py`, `config.py`, `hardware.py`, `thermal_pipeline.py`, `nir_pipeline.py`, `display_pipeline.py`, `motion.py`, `metrics.py`, `env_presets.py`, `utils.py`, và các module ML (`ml_inference.py`, …).

---

## Archived planning & research (moved từ `docs/`)

Các file dưới đây từng nằm trong `docs/`. Được chuyển vào `legacy/` vì **lẫn trạng thái cũ** (preset/Schmitt/feature count/artifact train) với kế hoạch dài hạn; phần còn **đúng với implement hiện tại** nên tìm trong [`CLAUDE.md`](../CLAUDE.md) và (nếu có) [`docs/CHANGELOG.md`](../docs/CHANGELOG.md) trước.

| File | Phần đã lỗi thời / không còn khớp code | Phần vẫn đáng đọc lại / tham khảo |
| --- | --- | --- |
| **`ML_PER_CLASS_CONFIDENCE_PLAN.md`** | §7 đã thực hiện (retrain 2026-04); ngưỡng và ECE nay được tổng hợp trong [`docs/PIPELINE_EVIDENCE_REGISTER.md`](../docs/PIPELINE_EVIDENCE_REGISTER.md) và [`docs/tables/ML_GATE_RATIONALE.md`](../docs/tables/ML_GATE_RATIONALE.md). | Lịch sử quyết định hai scalar toàn cục; bảng ECE / sweep còn ở `docs/tables/`. |
| **`ML_HYBRID_SYSTEM_PLAN.md`** | Mục “current state” đầu tài liệu (không ML, Schmitt, 14 preset, v.v.); nhiều bảng phase/task so với pipeline hiện tại (bucket optical A–F, ML wired). | Ràng buộc hệ thống (≤50 ms/frame, không CNN trong hot path), triết lý rule + ML, ý tưởng nghiên cứu (Laplacian fusion, E1, logging), roadmap dài hạn như **ý tưởng** không phải trạng thái repo. |
| **`OFFLINE_ML_PLAN.md`** | Tên artifact / phase (ví dụ `rf_optical_only.joblib`, bảng tiến độ 2026-04) có thể khác baseline hiện tại trong `models/baseline/` và `data/training/`. | Nguyên tắc **C1–C10**, optical-first, không impute feature, schema JSONL; quy trình dataset → train như **khung suy nghĩ** (đối chiếu lại file và lệnh thực tế trong repo). |
| **`PHASE2_SOFT_GATE.md`** | Checklist nợ D1–D7 có thể đã xử lý một phần; định nghĩa “Phase 3” theo plan cũ. | **Biên bản quyết định:** vì sao chấp nhận soft gate trước khi mở rộng ML/logging; liên kết tới exit criteria “cứng” trong plan dài nếu cần báo cáo sau này. |
| **`PLAN_INDOOR_BGR_SATURATION_TRACE.md`** | Cột trạng thái (planned/done/partial) có thể lệch sau các PR; link README cũ. | **Lịch sử thay đổi:** map file cho BGR vs gray, indoor tạm loại khỏi mix, `nir_saturation_mean`, baseline retrain — hữu ích khi đọc commit hoặc debug dataset. |
| **`research_report_20260415_env_classification_fusion_policy.md`** | Giả định cảm biến / ngữ cảnh sớm hơn lần đọc code; taxonomy chưa khớp `ENV_CLASSES` (đã ghi trong các bản sau). | Khung phân loại ENV + fusion ở mức ý tưởng; so sánh với báo cáo codebase-aligned. |
| **`research_report_20260415_env_classification_fusion_policy_ultradeep.md`** | Rất dài; một phần taxonomy “bịa” so với code (đã ghi trong v3). | Giải thích sâu, tài liệu tham khảo; dùng khi cần bối cảnh, không dùng làm spec implement. |
| **`research_report_20260415_env_policy_codebase_aligned_v3.md`** | Đã được **`research_report_20260415_env_policy_branching_optical_v4.md`** (trong `docs/`) bổ sung/thay thế cho chính sách optical theo bucket. | Bước trung gian “đọc repo trước khi v4”; ghi chú so sánh với bản fusion policy trước đó. |
| **`DEPLOY_ML_MODEL.md`** | Checklist cũ; artifact/lệnh cụ thể cần đối chiếu `models/README.md` + production bundle hiện tại. | Quy trình train → rsync `joblib` + sidecar, observe-only, gate τ₁/τ₂. |
| **`DEPLOY_HARDENING.md`** | N/A | `uv sync --frozen`, registry, JSONL hygiene, **§8** `display_luma_cap_glare_gate` / S4. |
| **`RPi_FOLLOWUP_WORK.md`** | “Việc còn lại” sau khi chạy xong thực tế sẽ lệch; phần timing/sweep nên thấy số ở `docs/tables/` + register. | Bảng công việc chỉ trên thiết bị; bổ sung lịch sử thesis/audit. |

**Research ENV/optical đang dùng làm tham chiếu hiện tại (vẫn trong `docs/`):**

- [`docs/research_report_20260415_env_policy_branching_optical_v4.md`](../docs/research_report_20260415_env_policy_branching_optical_v4.md)

---

## Liên kết trong repo

Các đường dẫn `docs/ML_HYBRID_SYSTEM_PLAN.md`, `docs/OFFLINE_ML_PLAN.md`, cùng checklist deploy/RPi follow-up (`DEPLOY_*.md`, `RPi_FOLLOWUP_WORK.md`), v.v. đã được cập nhật trỏ tới `legacy/…` nơi thích hợp. Comment trong code trích dẫn **C1–C10** hoặc constraint offline vẫn giữ ý nghĩa; khi cần đọc đầy đủ, mở bản tương ứng trong thư mục này. Runbook RPi tích cực: [`../docs/RPi_RUNBOOK.md`](../docs/RPi_RUNBOOK.md).
