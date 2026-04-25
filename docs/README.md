# docs/ — Tài liệu dự án

Thư mục này chứa kế hoạch **đang tham chiếu**, trạng thái dataset và ghi chú triển khai — **không** chứa hướng dẫn cài đặt chính (xem [`README.md`](../README.md) ở root).

Các plan dài / research cũ (ML hybrid, offline ML, phase 2 soft gate, trace BGR/indoor, research v1–v3), plan ML per-class **đã hoàn**, và **checklist deploy / RPi follow-up** (sau khi chạy test thiết bị) đã chuyển vào [`../legacy/`](../legacy/) — xem [`../legacy/README.md`](../legacy/README.md).

| File | Nội dung |
| --- | --- |
| [`PIPELINE_EVIDENCE_REGISTER.md`](PIPELINE_EVIDENCE_REGISTER.md) | **Thesis:** bản đồ pipeline, stage→code, gap thuật toán vs tài liệu, bảng tham số (CIT/SWEEP/SIDECAR/TEST/UNVERIFIED); frame budget có số đo từ `docs/tables/stage_timing_summary.*` khi có session RPi |
| [`RPi_RUNBOOK.md`](RPi_RUNBOOK.md) | Lệnh **rsync / SSH / chạy / metrics** lên RPi (runbook tích cực) |
| [`THESIS_IMPROVEMENT_PLAN.md`](THESIS_IMPROVEMENT_PLAN.md) | **Kế hoạch thesis night-vision đầy đủ** (Phase 1–3, **Phase 3b** pipeline RPi, post-3b + hướng dẫn agent; gồm ghi chú **sub-profiling** `fusion_composite` → `fuse_stage_timing_ms` trên RPi) |
| [`OFFLINE_IQA_EVALUATION_AGENT_SYNTHESIS.md`](OFFLINE_IQA_EVALUATION_AGENT_SYNTHESIS.md) | **Tổng hợp agent:** đánh giá NIR tĩnh / IQA ngoài đường, rủi ro R1–R7, map repo, protocol 4-metric, staged eval — bổ sung P2-A/P3-B; không thay `PIPELINE_EVIDENCE_REGISTER` cho trace chính thức |
| [`THESIS_MENTOR_REVIEW_SYNTHESIS.md`](THESIS_MENTOR_REVIEW_SYNTHESIS.md) | **Ghi chú agent (mentor):** phân tích session RPi, bottleneck, Edge Impulse, câu hỏi mở — **ý tưởng / chưa duyệt**; đối chiếu `PIPELINE_EVIDENCE_REGISTER` khi trích số |
| [`legacy/ML_PER_CLASS_CONFIDENCE_PLAN.md`](../legacy/ML_PER_CLASS_CONFIDENCE_PLAN.md) | *(Archive)* Phân tích 9 lớp → chốt τ₁/τ₂; kết quả sống trong [ML_GATE_RATIONALE](tables/ML_GATE_RATIONALE.md) + [ece_all_env_classes.md](tables/ece_all_env_classes.md) |
| [`tables/ML_GATE_RATIONALE.md`](tables/ML_GATE_RATIONALE.md) | **Giải thích đầy đủ** τ₁ (top-1) / τ₂ (top-2), calibration → ý nghĩa số, sweep vs compositor, phân vị p₂, trade-off & hạn chế; CSV [threshold_sweep](tables/threshold_sweep.csv), [secondary_threshold_sweep](tables/secondary_threshold_sweep.csv) |
| [`../legacy/DEPLOY_ML_MODEL.md`](../legacy/DEPLOY_ML_MODEL.md) | *(Archive)* Checklist deploy model inference; xem cả [`../legacy/DEPLOY_HARDENING.md`](../legacy/DEPLOY_HARDENING.md), [`../legacy/RPi_FOLLOWUP_WORK.md`](../legacy/RPi_FOLLOWUP_WORK.md) |
| [`DATASET_LOCAL_STATUS.md`](DATASET_LOCAL_STATUS.md) | Layout dataset weather trên đĩa, lệnh `offline_pipeline` tương ứng |
| [`research_report_20260415_env_policy_branching_optical_v4.md`](research_report_20260415_env_policy_branching_optical_v4.md) | Research ENV / optical bucket (v4) — align với `OPTICAL_BUCKET_DISPATCH` |
| [`research_report_20260421_thesis_improvement.md`](research_report_20260421_thesis_improvement.md) | ULTRADEEP — khoảng trống khoa học & khuyến nghị (calibration, ECE, BRISQUE, homography, test); map tài liệu IEEE → [`../LINK.md`](../LINK.md) §IX |
| [`../weekly_report/week_3.md`](../weekly_report/week_3.md) | Báo cáo tuần 3 (Apr 2026): tối ưu pipeline 3b, metrics, tài liệu |
| [`../legacy/README.md`](../legacy/README.md) | Plan & research đã archive (ML hybrid, offline ML, phase 2 soft gate, trace BGR/indoor, research v1–v3) |
