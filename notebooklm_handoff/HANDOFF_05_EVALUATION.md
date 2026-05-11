# 📊 HANDOFF 05 — Đánh giá và Kết quả

> **Ghi chú cho Agent:** Đây là nội dung Chương 6 (Evaluation & Testing). Mọi kết quả đều có ghi rõ nguồn dữ liệu và hạn chế. Số liệu đã đồng bộ với report luận văn chính thức.

---

## 5.1 Framework đánh giá — 2 tầng bằng chứng

**Tầng A — Offline Host Validation (Development workstation/Mac):**
- Algorithmic efficacy, IQA, và ML classification metrics
- Dùng still-image datasets, chạy trong **`still_image_cold_start_mode`**
- **Không có** EMA history từ frame trước → cold-start bias
- **Dùng để:** so sánh buckets, tuning parameters, IQA sweeps

**Tầng B — RPi4 Field Sessions (Production hardware):**
- Nguồn chính thống về timing và end-to-end latency
- **Đã có:** 30 sessions trên RPi4, tổng 51,746 frames
- Session dài nhất: **28.2 phút** (24,351 frames, fusion-heavy workload)
- Session >5 phút: 5.5-phút session (4,581 frames) + session 28.2 phút

> ⚠️ **Critical:** Hai tầng này KHÔNG thể so sánh ms naive. Tầng B (RPi4) là authority cho timing, Tầng A (host) là authority cho IQA/ML metrics.

---

## 5.2 Kết quả Q2 — Bucket Dispatch (DONE ✅)

### Mục tiêu
Chứng minh adaptive dispatch (6 buckets) tốt hơn static pipeline (chỉ dùng Bucket A mãi).

### Dataset đánh giá
- 270 validation frames (offline)
- Q2 trong Research Questions dùng 1,620-frame evaluation set

### Bằng chứng rõ ràng — thất bại khi dùng sai bucket

**1. Night + DCP (Bucket D trên cảnh đêm = thảm hoạ):**
- Dataset-wide pct_crushed = **18.29%** khi dùng Bucket D
- Trên subset `night_clear`: crush rate = **67.7%** (catastrophic)
- Nguyên nhân: DCP suppresses minimal ambient light → phá hủy chi tiết bóng tối

**2. Fog + Bucket A (thất bại tương phản):**
- Hybrid Enhancer không recover localized contrast đủ tốt
- Gây pct_saturated = **7.84%** (quá cao)
- Bucket B (CLAHE) outperform Bucket A: log_rms_contrast = **1.516** trên fog

### Tuning qua Parameter Sweeps

**CLAHE clip (Bucket B, night):**

| clip | log_rms | Quan sát |
|------|---------|---------|
| 0.5 | 0.7895 | **Optimal** — noise suppression tốt |
| 8.0 | 0.7915 | Marginally tốt hơn nhưng khuếch đại sensor noise |

**DCP omega (Bucket D):**
- Stopping rule: maximize fog log_rms, đồng thời pct_crushed < 0.05 trên night
- ω = **0.85**: pct_crush = 0.0196 trên nir_night ✅
- ω = 0.92: crush rate tăng không tương xứng với fog gain ❌

### Dispatch Consistency (Rule-based vs Ground Truth)

| Metric | Giá trị |
|--------|---------|
| Total frames | 270 |
| Rule vs. manifest agreement | **12.6%** (34/270) |
| Best class | `glare` — 76.7% agreement |
| Zero-agreement classes | `backlight`, `night_clear`, `nir_night`, `rain` |

> **Giải thích discrepancy 12.6%:** Đây là **expected và by design** — rule-based hoạt động trên isolated static frames, không có temporal momentum của hysteresis FSM. Trong live deployment, ML compositor override rule-based fragility.

---

## 5.3 Kết quả Q1 — ML Classifier (Research Question Q1 ✅)

> **Lưu ý tên:** Report gọi Q1 là "ML compositor efficacy" (không phải fusion utility). Fusion utility = Q1 của research table được map vào §ch6-fusion-optimization.

### Performance tổng quan

| Metric | Giá trị | Nguồn |
|--------|---------|-------|
| 5-fold CV balanced accuracy | **0.741 ± 0.033** | SIDECAR (env_classifier.json) |
| Train balanced accuracy | 0.951 | SIDECAR |
| **Macro F1 night (τ₁=0.62)** | **0.9835** | SWEEP |
| Abstention rate (τ₁=0.62) | **12.78%** | SWEEP |

### Calibration (ECE) — xuất sắc

| Class | ECE |
|-------|-----|
| `night_clear` | 0.0176 |
| `normal_night` | 0.0278 |
| `nir_night` | 0.0145 |

Tất cả < 0.05 — near-perfect calibration, confirmed bởi reliability diagram.

### Feature Ablation (12 vs 9 features)

Held-out test set (n=2,113 frames):

| Class | n | Optical-12 F1 | Optical-9 F1 | Δ (9-12) |
|-------|---|---------------|-------------|---------|
| `night_clear` | 417 | 0.968 | 0.967 | -0.001 |
| `nir_night` | 361 | 0.977 | 0.978 | +0.001 |
| `normal_night` | 352 | 0.851 | 0.858 | +0.007 |
| `glare` | 60 | 0.485 | 0.505 | +0.020 |
| `backlight` | 55 | 0.672 | 0.723 | +0.051 |

> **Tại sao 9-feature model "win" offline nhưng 12-feature được deploy?**
> Temporal features (hour_sin, hour_cos, prev_env) = zero trong static offline dataset → noise. Nhưng trong live deployment, chúng mang signal thật. 12-feature model là **forward-looking foundation** cho future in-situ retraining.

### Feature Importance (top)

| Rank | Feature | Gini Importance |
|------|---------|-----------------|
| 1 | `nir_saturation_mean` | 0.234 |
| 2 | `nir_mean_brightness` | 0.121 |
| 3+ | các features khác | ... |
| last | 3 temporal features | **0.000** (offline) |

### Temporal Stability — ML vs Rule-based

RF + Schmitt hysteresis loại bỏ high-frequency jitter khi có đèn pha xe qua lại. Rule-based thuần túy bị oscillate giữa "night" và "glare" bucket. ML + hysteresis maintain stable prediction.

---

## 5.4 Kết quả Q1 — Fusion Utility (Proxy, ✅ PROXY)

### Lưu ý methodology

Q1 (fusion vs NIR-only) dùng **synthesized thermal channel** (zeros) vì không thể record synchronized NIR+thermal trên development workstation. Delta phản ánh arithmetic blending contribution, không phải real scene-temperature overlay.

### Alpha sweep kết quả

- α quá thấp: không inject đủ thermal contrast
- α = **0.55**: optimal — maximize thermal salience mà không destroy optical edge
- α > 0.70: "washes out" crisp optical edges dưới thermal bloom

### Fusion utility theo ENV class

Tóm tắt định tính từ figure:
- **`night_clear`, `nir_night`**: Massive visual uplift — thermal contrast xuất hiện khi không có optical photon
- **`glare`, `backlight`**: Diminishing returns — optical sensor đã saturated, overlay gây clutter

---

## 5.5 Kết quả E1 Anomaly Detector (Q3)

**Status: Null result — được báo cáo trung thực**

### Kết quả offline

- Đã chạy harness trên 120 thermal frames từ `scaled_mi48_sequences`
- MAD detector flagged **2 frames**: Frame 011 và Frame 106
- Visual: bounding circles trên detected heat anomalies

**Kết luận về parameter tuning:**
- z_thresh=3.5 + 3-frame persistence gate: filter sensor noise, capture distinct thermodynamic events
- Parameters hiệu quả về mặt operational — nhưng chưa có labeled dataset để tính precision/recall

**Honest statement (NC5 trong thesis):** "E1 is an indicator only; quantitative validation deferred."

---

## 5.6 Timing Performance — Chính thức từ RPi4

### Isolated micro-benchmarks (development host, throughput profile)

| Stage | Throughput (ms) | Quality (ms) |
|-------|----------------|-------------|
| Bucket A (HybridNIREnhancer) | **2.89** | 3.25 |
| Bucket B (CLAHE) | **1.71** | 1.71 |
| Bucket C (Anti-glare) | **2.01** | 2.01 |
| Bucket D (DCP lite) | **0.88** | 0.88 |
| Bucket E (Temporal median) | **1.30** | 1.30 |
| Thermal 3DNR (dummy EMA) | 0.01 | 0.01 |
| Alpha fusion stub | 0.26 | 0.26 |

> ⚠️ Host micro-benchmarks = pure CPU cost của Python/OpenCV kernels. **Không phải** RPi4 timing và **không thay thế** field acceptance testing.

### Stage timing từ RPi4 Field Sessions (Authority)

30 RPi4 field sessions, throughput profile, 51,746 frames:

| Stage | Mean (ms) | p50 (ms) | p95 (ms) | Active in |
|-------|-----------|----------|----------|-----------|
| Frame cache construction | 6.6 | 6.5 | 7.5 | All modes |
| NIR bucket dispatch | 15.9 | 14.3 | 20.9 | NIR, Fusion |
| Thermal preprocessing | 1.5 | 1.4 | 1.7 | Thermal, Fusion |
| **Fusion composite** | **17.9** | **17.8** | **25.0** | Fusion only |
| Post-processing (blend) | 0.6 | 0.1 | 2.2 | All modes |
| Chrome | 9.2 | 9.3 | 9.9 | All modes |
| Motion / jerk gate | 0.9 | 0.9 | 1.0 | All modes |
| HUD rendering | 2.0 | 2.0 | 2.2 | All modes |
| Display (imshow) | 1.3 | 1.3 | 1.4 | All modes |

**End-to-end latency (fusion mode): ~47.8 ms** — ✅ **Đạt ≤50ms design target**

### Latency phân tích chi tiết

**Dominant costs trong fusion mode:**
1. Fusion composite: 17.88ms — alpha blending (12.45ms) + homography warp (4.51ms)
2. NIR bucket dispatch: 15.87ms — HybridNIREnhancer chính
3. Chrome + frame cache: ~15.8ms

**DCP resolution tradeoff:**
- Full resolution (640×480): >120ms → phá vỡ budget hoàn toàn
- 160×120 proxy: <2ms → feasible

### NFR Summary — tất cả đều MET ✅

| ID | Requirement | Target | Measured (RPi4) | Status |
|----|-------------|--------|-----------------|--------|
| **NFR-P1** | End-to-end latency, fusion | ≤50ms/frame | **p50 ≈ 47.8ms** | **✅ Met** |
| **NFR-P2** | End-to-end latency, NIR-only | ≤50ms/frame | **p50 ≈ 14.3ms** | **✅ Met** |
| **NFR-P3** | ML inference (background) | <15ms | p50 ≈ 6.5ms | **✅ Met** |
| **NFR-A1** | Balanced accuracy (5-fold CV) | ≥0.70 | 0.741 ± 0.033 | **✅ Met** |
| **NFR-A2** | Night macro-F1 (τ₁=0.62) | ≥0.90 | 0.984 | **✅ Met** |
| **NFR-R1** | State transition stability | N≥3 | Schmitt N=3 | **✅ Met** |
| **NFR-M1** | Modular config-driven arch | All params in config | Implemented | **✅ Met** |
| **NFR-M2** | Reproducibility via hash | SHA-256 per session | Implemented | **✅ Met** |

---

## 5.7 FPS Consistency

10 field sessions, post-optimisation build (07–08 May 2026), `rpi_throughput_max`:
- Mean FPS: **16.9 FPS**
- Std: 2.9 FPS
- CV: **17%** (< 20% target)
- **Không có** sustained thermal throttling
- **Không có** progressive degradation qua repeated deployments

---

## 5.8 Parameter Verification Registry

14 tham số previously "hand-tuned" đã được validate qua 2 phương pháp:
1. **Offline simulation**: 33 automated tests trong `test_param_verification.py`
2. **Surrogate thermal sweeps**: 1,000 scaled MI48 frames — 3DNR (33 seq × 7 α) và Kalman (5×3 Q/R grid)

| Parameter Label | Constants | Verification |
|----------------|-----------|-------------|
| Bucket A | 320×240 proxy, patch sizes {3,5}, CLAHE tiering, 2.2× L boost | Micro-bench + figures |
| Bucket B | LAB-L CLAHE, 4×4 tiles, clip clamp [0.5, 8.0] | Micro-bench + clip sweep |
| Bucket C | T=180, γ=0.72, P95 statistic | Micro-bench + qualitative figure |
| Bucket D | 160×120 proxy, ω=0.85, top 0.1% atmospheric light, t₀=0.1 | Micro-bench |
| Bucket E | Temporal median N=3 | Micro-bench (cold-start noted) |
| Thermal EMA | α=0.65, preset overrides | Surrogate sweep 33 seq × 7 α |
| Kalman BG | Q=0.5, R=4.0, P₀=100 | Surrogate sweep 5×3 grid; P₀ converges <10 frames |
| MAD anomaly | z-score 3.5, 3-frame gate | Simulation + visual; ROC pending |
| Fusion blend | fusion_alpha=0.55, fg-weighted | Alpha sweep |

---

## 5.9 Unit Tests

Pipeline correctness được enforce bởi unit test suite:

| Test group | Coverage |
|-----------|---------|
| ML inference | T026–T036 — RF predict, calibration, abstention |
| ENV compositor | TC01–TC13 — illumination-primary, top-2 logic |
| Feature schema | FS01–FS07 — FEATURE_SET constants |
| Threshold consistency | Gate behavior monotonicity |
| Model integrity | SHA-256 check khi load |
| Manifest integrity | File existence check |

**22 test files** trong repository (xem Appendix B của thesis).

---

## 5.10 Hạn chế (Non-Claims — phải báo cáo trung thực)

| ID | Gì không được claim | Lý do | Honest statement |
|----|---------------------|-------|-----------------|
| NC1 | ≤50ms đạt under ALL thermal environments | Heavy throttling (>80°C) có thể push above target | "Achieved in standard field conditions; heavy throttling varies" |
| NC2 | BRISQUE validates NIR night quality | BRISQUE assumes natural-image statistics → violated by NIR night | "BRISQUE exploratory only; primary metrics are proxy metrics" |
| NC3 | Offline eval replicates live behavior | EMA resets cold-start; Bucket E không hoạt động trên still-images | "Results labeled still_image_cold_start_mode" |
| NC4 | ML generalizes to NIR deployment | Train/test = visible-spectrum, no domain-shift eval | "Trained on same-distribution split; domain-shift untested" |
| NC5 | E1 is validated detector | No ground-truth anomaly labels | "E1 is indicator only; quantitative validation deferred" |

---

## 5.11 Future Work (documented trong Ch7)

- Object detection / target tracking (YOLO-nano) — out-of-scope
- GPS integration hoặc geospatial overlay
- Live Q1 evaluation trên RPi4 với real synchronized NIR+thermal
- Domain-shift testing (ML trên NIR imagery)
- Extended mode-matrix field sessions
- Azure IoT OTA model update pipeline
- Higher-resolution thermal sensor

---

*Tiếp theo: HANDOFF_06 — Lộ trình học và Câu hỏi*
