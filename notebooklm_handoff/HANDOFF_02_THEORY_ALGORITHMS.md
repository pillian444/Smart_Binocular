# 🔬 HANDOFF 02 — Lý thuyết & Thuật toán

> **Ghi chú cho Agent:** Đây là nội dung Chương 2 (Theoretical Background) của luận văn. Chỉ trình bày lý thuyết **thực sự được dùng trong codebase** — không giới thiệu thuật toán không liên quan.

---

## 2.1 Vật lý cảm biến hồng ngoại

### Hai loại bức xạ hồng ngoại

```
Phổ điện từ:
   Visible (0.4–0.7µm) | NIR (0.7–1.0µm) | SWIR | MWIR | LWIR (8–14µm)
   ← ánh sáng nhìn thấy →  ← phổ NIR →            ← nhiệt →
```

**NIR (Near-Infrared, 0.7–1.0µm):**
- **Nguyên lý:** Phản xạ (reflection) — giống ánh sáng nhìn thấy nhưng bước sóng dài hơn
- Cần nguồn sáng NIR để hoạt động (LED 850nm hoặc 940nm)
- IMX290 có peak efficiency ~850nm
- **Analogy:** "Đèn pin không nhìn thấy" — chiếu sáng cảnh nhưng mắt người không thấy ánh sáng

**LWIR (Long-Wave Infrared, 8–14µm):**
- **Nguyên lý:** Phát xạ (emission) — mọi vật > 0K đều tự phát nhiệt
- Hoàn toàn không cần nguồn sáng
- Người (37°C) phát nhiệt rõ ràng so với nền (20°C)
- MI48 microbolometer: màng VO₂ thay đổi điện trở khi hấp thụ photon nhiệt
- **Analogy:** "Nhìn bằng nhiệt độ" — thấy hình người ngay cả trong bóng đêm hoàn toàn

**Tại sao dùng cả hai?**
- NIR cho **texture và độ phân giải** (640×480, nhìn được chi tiết)
- Thermal cho **phát hiện vật thể nhiệt** (người, xe) bất kể điều kiện chiếu sáng
- Kết hợp = best of both worlds

---

## 2.2 Xử lý ảnh NIR — Bucket A: HybridNIR

### 2.2.1 CLAHE (Contrast Limited Adaptive Histogram Equalization)

**Vấn đề CLAHE giải quyết:**
- Ảnh NIR ban đêm thường có **contrast thấp** — phần lớn pixel tối, chi tiết khó nhìn
- Histogram equalization (HE) thông thường: cải thiện contrast toàn cục nhưng **khuếch đại nhiễu** ở vùng đồng đều và **mất chi tiết** ở vùng sáng

**Cải tiến của CLAHE:**
1. **Adaptive (A):** Chia ảnh thành các ô vuông (tiles, vd 4×4), cân bằng histogram riêng mỗi ô → bảo toàn chi tiết cục bộ
2. **Clip limited (CL):** Giới hạn mức khuếch đại tối đa (clip limit β) → ngăn khuếch đại nhiễu quá mức
3. **Bilinear interpolation:** Ghép mượt giữa các ô để tránh block artifacts

**Công thức clip limit:**
```
β = α × (M × N) / L
```
- M×N: kích thước tile
- L: số mức xám (256 với 8-bit)
- α: hệ số clip (càng cao = khuếch đại nhiều hơn, dễ khuếch đại nhiễu hơn)

**Trong pipeline — 3 tiers theo độ sáng:**
```python
# Bucket A dùng 3 CLAHE pre-instantiated objects:
very_dark:  clip=3.0α, grid=4×4   (tối nhất — khuếch đại mạnh)
dark:       clip=2.0α, grid=6×6   (tối vừa)
medium:     clip=1.5α, grid=8×8   (vừa sáng — khuếch đại nhẹ)
```

### 2.2.2 Dark Channel Prior (DCP) — He et al. [CVPR 2009]

**Ý tưởng trực quan:** Trong ảnh ngoài trời rõ ràng (không mù), nhìn vào patch nhỏ bất kỳ, ít nhất 1 kênh màu sẽ rất tối (gần 0). Điều này không đúng với khu vực bị sương mù (hazy) — vì sương làm tăng giá trị pixel.

**Công thức Dark Channel:**
```
J^dark(x) = min_{c ∈ {R,G,B}} [ min_{y ∈ Ω(x)} J^c(y) ]
```
- Ω(x): patch 15×15 quanh pixel x
- J^c: giá trị kênh màu c

**Mô hình scattering khí quyển:**
```
I(x) = J(x) · t(x) + A · (1 - t(x))
```
- I: ảnh quan sát được (có sương)
- J: ảnh gốc (muốn khôi phục)
- t(x): transmission map (độ trong suốt)
- A: atmospheric light (ánh sáng bầu khí quyển)

**Ước tính transmission:**
```
t̂(x) = 1 - ω · I^dark(x)/A
```
- ω = 0.85 trong pipeline (giữ lại 15% haze để cảm nhận độ sâu)

**Khôi phục ảnh:**
```
J(x) = (I(x) - A) / max(t(x), t₀) + A
```

**Pipeline adaptation (Bucket D — Fog):**
- Tính DCP ở **160×120** (1/4 resolution) để tiết kiệm CPU
- Bỏ guided filter refinement (tốn CPU)
- Guard: nếu ảnh quá tối (mean < 0.18) → skip DCP (tránh làm tối thêm ảnh đêm)

### 2.2.3 Bright Channel Prior — Shi et al. [EURASIP 2018]

Mở rộng DCP cho ảnh ban đêm bằng cách thêm **Bright Channel:**
```
J^bright(x) = max_{c ∈ {R,G,B}} [ max_{y ∈ Ω(x)} J^c(y) ]
```

**Ý nghĩa:** Xác định vùng quá sáng (đèn đường, đèn xe) để:
- Suppressor vùng over-exposed (nhân weight × 0.3)
- Ngăn CLAHE khuếch đại thêm vùng đã sáng

**Bucket A dùng cả hai:** Dark channel để phát hiện vùng tối cần boost, Bright channel để phát hiện vùng sáng cần suppressor.

### 2.2.4 Guided Image Filtering — He et al. [ECCV 2010]

**Vấn đề cần giải quyết:** Upsampled transmission map có blocky artifacts do tính ở low resolution.

**Ý tưởng:** Dùng ảnh độ phân giải cao làm "guide" để làm mịn ảnh khác trong khi bảo toàn cạnh.

**Công thức:**
```
q_i = a_k · I_i + b_k  (trong mỗi cửa sổ ω_k)
```

**Trong pipeline (Bucket A):**
- Guide = thermal frame (upsampled) — cạnh thermal biết vị trí vật thể nhiệt
- Input = NIR frame
- Kết quả: NIR được làm mịn dọc theo biên nhiệt → denoising cross-modal
- **Chỉ bật khi có opencv-contrib** (không bắt buộc)

---

## 2.3 Xử lý ảnh Thermal

### 2.3.1 Temporal 3DNR — EMA Filter

**Vấn đề:** MI48 microbolometer bị nhiễu temporal (temporal noise) — cùng 1 pixel, mỗi frame cho giá trị khác nhau dù cảnh không đổi.

**Giải pháp — EMA (Exponential Moving Average):**
```
T_t = α · I_t + (1-α) · T_{t-1}
```
- α = 0.65 (default)
- α cao → responsive hơn nhưng nhiều nhiễu
- α thấp → mượt hơn nhưng chậm react với thay đổi

**Override theo ENV preset:**
- `night` → α = 0.80 (nhiều smoothing — cảnh đêm tĩnh)
- `fog` → α = 0.35 (ít smoothing — bảo toàn edge)

### 2.3.2 Kalman Filter cho Background Estimation

**Mục tiêu:** Tách foreground (người/vật nóng) khỏi background (môi trường) trong ảnh thermal.

**Bài toán:** Mỗi pixel theo dõi giá trị background của nó theo thời gian.

**Kalman 1D per-pixel:**
```
Predict:
  x̂_{k|k-1} = x̂_{k-1|k-1}       (background không đổi nhiều)
  P_{k|k-1} = P_{k-1|k-1} + Q    (uncertainty tăng)

Update:
  K_k = P_{k|k-1} / (P_{k|k-1} + R)    (Kalman gain)
  x̂_{k|k} = x̂_{k|k-1} + K_k(z_k - x̂_{k|k-1})  (cập nhật)
  P_{k|k} = (1 - K_k) · P_{k|k-1}       (giảm uncertainty)
```

**Tham số:**
- Q = 0.5 (process noise — background có thể drift chậm)
- R = 4.0 (measurement noise — MI48 noise variance ~±2°C)
- P₀ = 100.0 (khởi tạo cao → convergence nhanh, đạt P<5 trong ~10 frames)
- Ratio Q/R = 0.125 — validated qua surrogate sweep 5×3 grid

**Foreground detection:**
```
heat_map = |current_frame - background_estimate|
fg_mask = heat_map > threshold (vùng nóng hơn background)
```

> ⚠️ **UNVERIFIED:** Các tham số Q, R, P₀ là hand-tuned. Chưa có ground-truth thermal calibration từ RPi4 field sessions.

### 2.3.3 MAD Anomaly Detection — E1 Indicator

**Vấn đề:** Tìm pixel "bất thường" (anomaly) trong ảnh thermal — vật thể phát nhiệt cao bất thường.

**Tại sao không dùng standard deviation?**
- Std dev nhạy với outlier — 1 pixel rất nóng sẽ làm std div tăng cao, làm threshold trở nên lỏng lẻo

**MAD (Median Absolute Deviation) — Leys et al. [2013]:**
```
Modified z-score: M_i = 0.6745 · (x_i - median) / MAD
```
- median: robust hơn mean với outliers
- 0.6745: hệ số chuẩn hóa để MAD ~ std dev với phân phối Gaussian
- Flag anomaly nếu |M_i| > 3.5

**Pipeline adaptation (E1 detector):**
- Tính trên foreground-masked pixels (chỉ vùng nóng)
- Temporal gate: anomaly phải persist ≥ 3 consecutive frames
- Jerk penalty: nếu camera rung (jerk_active) → threshold tăng thêm +0.5
- Score hybrid: 0.65·z_score + 0.35·heat_intensity

> ⚠️ **E1 là indicator only** — chưa có labeled dataset để tính precision/recall

---

## 2.4 Fusion Ảnh Đa Cảm Biến

### 2.4.1 Căn chỉnh không gian — Homography

**Vấn đề:** NIR camera và thermal sensor có:
- Field of view khác nhau
- Độ phân giải khác nhau (640×480 vs 80×62)
- Vị trí mount vật lý lệch nhau

**Giải pháp — Homography H (3×3 matrix):**
```
[x']     [h11 h12 h13]   [x]
[y']  =  [h21 h22 h23] × [y]
[w']     [h31 h32 h33]   [1]

Điểm đã căn chỉnh: (x'/w', y'/w')
```

**Quá trình calibration:**
1. Đặt checkerboard nhìn thấy bởi cả 2 cảm biến
2. Detect corners trong cả 2 frame
3. Tính H bằng RANSAC (robust với nhiễu)
4. Lưu vào `assets/homography.json`

**Trong pipeline:**
- Load H một lần lúc startup
- Mỗi frame fusion: `warpPerspective(thermal, H)` → thermal đã căn chỉnh vào không gian NIR

### 2.4.2 Linear Alpha Blending (Phương pháp dùng)

**Công thức đơn giản:**
```
I_fused(x) = α · I_thermal(x) + (1-α) · I_NIR(x)
```

**Trong pipeline — fg_mask mode:**
```python
# Chỉ blend tại pixel có thermal foreground
for pixel x:
    if fg_mask[x] > threshold:
        out[x] = α · heat_map_colored[x] + (1-α) · nir[x]
    else:
        out[x] = nir[x]  # background: chỉ dùng NIR
```

**Tại sao không dùng Laplacian Pyramid Fusion (chất lượng cao hơn)?**

| Phương pháp | Chất lượng | Latency (ước tính RPi4) | Dùng không? |
|-------------|-----------|------------------------|-------------|
| Laplacian Pyramid | Cao | >30 ms | ❌ Quá chậm |
| Wavelet Transform | Cao | 15–25 ms | ❌ Quá chậm |
| Guided Filter Fusion | Cao-Vừa | 10–15 ms | ❌ Vẫn chậm |
| **Linear Blend** | **Vừa** | **<3 ms** | **✅ Chọn** |

**Explicit gap:** Linear blend không tách được frequency content (đây là deliberate trade-off, không phải thiếu sót — được acknowledge rõ ràng trong thesis).

---

## 2.5 Học Máy Trên Thiết Bị Nhúng

### 2.5.1 Random Forest — Breiman [2001]

**Bài toán:** Phân loại môi trường (9 classes: night_clear, fog, rain, glare...) từ 12 optical features mỗi frame.

**Random Forest hoạt động thế nào?**
```
1. Bootstrap: Lấy N mẫu ngẫu nhiên từ training data (với replacement)
2. Build tree: Mỗi split chỉ xem xét sqrt(n_features) features ngẫu nhiên
3. Repeat: Tạo B=200 trees
4. Predict: Vote đa số từ tất cả trees
   ŷ = mode{h_1(x), h_2(x), ..., h_B(x)}
```

**Tại sao RF phù hợp cho RPi4?**
- Inference = tree traversal, không có matrix multiplication → FAST
- Model 200-tree: ~1.5 MB RAM
- Không cần feature normalization
- Built-in feature importance (để ablation study)

**So sánh với các lựa chọn khác:**

| Model | Inference (ARM A72) | Size | GPU | Chọn? |
|-------|---------------------|------|-----|-------|
| **RF 200 trees** | ~7 ms | ~1.5 MB | No | ✅ |
| MLP 64-32 | ~5 ms | ~0.5 MB | No | ❌ (calibration kém) |
| SVM RBF | ~10 ms | ~2 MB | No | ❌ (chậm hơn) |
| MobileNet-v2 INT8 | ~80 ms | ~8 MB | Recommended | ❌ Vượt budget |

### 2.5.2 Isotonic Calibration

**Vấn đề:** Raw RF probabilities thường **miscalibrated** — nói "95% confident" nhưng thực tế chỉ đúng 70%.

**Isotonic Regression — Niculescu-Mizil [2005]:**
```
p_cal = f(p_raw)
```
Tìm hàm f là piecewise-constant non-decreasing (monotone) minimizing Brier score trên held-out calibration set.

**Kết quả:** ECE (Expected Calibration Error) < 0.05 cho tất cả classes.

**Ứng dụng:** Calibrated probabilities cho phép đặt threshold có ý nghĩa:
- τ₁ = 0.62: nếu RF confidence < 0.62 → abstain (dùng rule-based thay)
- τ₂ = 0.20: threshold cho top-2 class compositor

### 2.5.3 Top-2 Compositor (10 rules)

**Vấn đề:** RF cho top-1 và top-2 prediction. Cần policy để combine.

**Illumination-primary policy:**
```
Nếu top-1 là class illumination (night, day):
    → env_class = top-1 (illumination wins)
    → top-2 weather (fog, rain) chỉ là "hint phụ"
Nếu top-1 là class weather (fog, rain, glare) + đủ confidence:
    → env_class = top-1 (weather overrides)
```

**Lý do:** Khi đang ban đêm với sương mù, quan trọng là biết đây là "đêm" (→ chọn bucket tăng cường cho đêm), rồi mới hint thêm "có sương" (→ adjust parameters). Không nên nhảy bucket chỉ vì 1 frame phát hiện sương mù.

### 2.5.4 Posterior EMA + Schmitt Trigger Hysteresis

**Vấn đề:** Frame-to-frame, classifier bị oscillate do feature noise.

**EMA posterior smoothing:**
```
p_c(t) = α_ema · p_c^raw(t) + (1-α_ema) · p_c(t-1)
α_ema = 0.55 (general), khác cho glare (asymmetric)
```

**Schmitt trigger hysteresis [1938] — analog với mạch điện:**
```
State chỉ chuyển khi new top-1 giữ nguyên N_confirm = 3 consecutive frames
```

**Kết hợp:** EMA làm mượt probabilities → Schmitt trigger ngăn state flip đơn lẻ → ENV class ổn định.

---

## 2.6 Đánh Giá Chất Lượng Ảnh (IQA)

### 2.6.1 Proxy Metrics (Dùng chính)

| Metric | Công thức | Ý nghĩa | Higher = better? |
|--------|-----------|---------|-----------------|
| Log-RMS contrast | std(log(luminance)) | Perceptual contrast | Yes |
| Histogram entropy | −Σ p(k)log₂p(k) | Dynamic range usage | Yes |
| pct_saturated | pixels ≥ 250 / total | Highlight clipping | No |
| pct_crushed | pixels ≤ 5 / total | Shadow loss | No |

**Tại sao dùng proxy thay vì human MOS?**
- Cheap và reproducible (script-based)
- Không cần human raters
- Đủ để so sánh buckets trong controlled settings

### 2.6.2 BRISQUE (Chỉ khám phá, không phải primary)

**BRISQUE (Blind/Referenceless Image Spatial Quality Evaluator):**
- Train trên natural image statistics (visible light)
- Sử dụng MSCN coefficients (Mean Subtracted Contrast Normalized)

**Hạn chế nghiêm trọng cho NIR night:**
- NIR night **vi phạm assumption** của BRISQUE (không phải natural image)
- Dynamic range bị nén
- Noise characteristics khác hoàn toàn
- Histogram không Gaussian

**→ BRISQUE được ghi rõ là EXPLORATORY metric, không dùng làm kết luận chính**

---

## 2.7 Related Work — Định vị đề tài

| Hướng nghiên cứu | Điển hình | Vấn đề với RPi4 |
|-----------------|-----------|----------------|
| Deep learning fusion | SwinIR, U-Net | Cần GPU, không real-time |
| FPGA IR enhancement | Liu et al. [28] | Cần FPGA hardware |
| Laplacian pyramid | Raskar [65] | >30ms/frame quá chậm |
| NIRGB-GS (3D Gaussian) | Yang et al. [27] | Cực kỳ nặng |
| **Đề tài này** | Linear blend + classical CV + RF | Nhúng được, real-time |

**Đóng góp của đề tài:**
1. Reproducible embedded integration dual-stream (NIR + LWIR)
2. **Environment-conditioned optical processing** (6 bucket branches)
3. RF classifier với posterior smoothing phù hợp với hard latency caps

---

*Tiếp theo: HANDOFF_03 — Kiến trúc Hệ thống & Pipeline*
