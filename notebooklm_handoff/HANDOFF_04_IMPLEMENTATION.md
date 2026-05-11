# ⚙️ HANDOFF 04 — Hiện thực Chi tiết

> **Ghi chú cho Agent:** Đây là nội dung Chương 5 (Implementation). Mỗi bucket có cấu trúc: **Full literature method → Simplifications → Pipeline adaptation → Performance gain**. Latency anecdote trong mỗi bucket là developer informal notes — con số chính thức từ RPi4 field sessions có trong HANDOFF_05.

---

## 4.1 Framework cấu trúc mô tả Implementation

Mỗi thành phần của pipeline được mô tả theo 4 khía cạnh:

| Khía cạnh | Câu hỏi trả lời |
|-----------|----------------|
| **Full Literature Method** | Thuật toán gốc trong paper nói gì? |
| **Algorithmic Simplifications** | Phần nào bị bỏ và tại sao? |
| **Pipeline Adaptation** | Code thực sự làm gì, tham số cụ thể? |
| **Performance Optimization** | Tiết kiệm được bao nhiêu ms? (informal notes — xem HANDOFF_05 cho số RPi4) |

---

## 4.2 Bucket A — Night Enhancement (HybridNIREnhancer)

**Trigger:** ENV class = `night_clear` hoặc `normal_night`

### Full literature method
Shi [12] + DCP He [13] + guided filter [14]:
- Tính dark channel → ước tính atmosphere light A
- Tính transmission map t(x) per-pixel
- Guided filter refinement → smooth transmission
- Recover scene radiance

### Simplifications
- ❌ Bỏ per-pixel soft matting (expensive)
- ❌ Bỏ guided filter (disabled ở throughput profile)
- ✅ Processing tại 320×240 (1/4 resolution)

### Pipeline adaptation (code logic)
```
1. Downsample nir_bgr → proxy 320×240
2. Green channel làm proxy cho NIR luminance
3. Estimate dark channel atmospheric light từ green channel
4. Pre-instantiate 3 CLAHE objects:
   - very_dark: clip=3.0α, grid=4×4
   - dark:      clip=2.0α, grid=6×6
   - medium:    clip=1.5α, grid=8×8
5. Route frame → tier dựa trên running average brightness
6. Apply weight map từ dark/bright channel
7. Nếu brightness < 0.30: explicit L-channel boost (lên đến 2.2×)
8. Upsample → 640×480
```

### Performance
- ~6–10 ms saved vs full literature variant (informal developer notes)
- Host micro-benchmark (throughput profile): **2.89 ms** (isolated callable)
- RPi4 field sessions (mean): **15.9 ms** (full nir_bucket stage, all buckets combined)

---

## 4.3 Bucket B — Low-Power Night (CLAHE single-pass)

**Trigger:** ENV class = `nir_night` (pitch black, tối hoàn toàn)

### Đặc điểm
- Đơn giản nhất trong nhóm night buckets
- Không có dark/bright channel overhead
- 1 CLAHE pass trên L channel của LAB

### Pipeline adaptation
```
1. Convert BGR → LAB
2. Tính clip dynamically, clamp vào [0.5, 8.0]
3. Safety guard: nếu pct_saturated > 10%:
   → reduce clip scale xuống 0.5
   → ngăn CLAHE tạo artifact từ đèn sáng đột ngột
4. CLAHE trên L channel, grid=4×4
5. Convert LAB → BGR
```

**Guard logic giải thích:** Nếu camera đang nhìn vào bóng tối thì đột nhiên có đèn xe ập vào → pct_saturated tăng vọt → nếu không có guard, CLAHE sẽ tạo "halo" artifact xung quanh vùng sáng.

### Performance
- ~2–3 ms saved vs dynamic clip optimization (informal notes)
- Host micro-benchmark (throughput profile): **1.71 ms** (isolated callable)

---

## 4.4 Bucket C — Anti-Glare

**Trigger:** ENV class = `glare`, `backlight`, `normal_day`

### Full literature method
Tone mapping operators (HDR): Reinhard [43], photographic tone reproduction.

### Simplifications
- ❌ Bỏ BGR→LAB conversion (expensive)
- ❌ Bỏ log-luminance HDR mapping
- ✅ Operate directly on BGR tensor

### Pipeline adaptation (A1-lite Gamma-rolloff)
```
1. Calculate P95 (95th percentile pixel intensity)
2. Calculate P99 of green channel (highlight detection)
3. Short-circuit: nếu mean brightness < 60/255:
   → passthrough (đừng tối hóa ảnh đêm)
4. Apply piecewise curve:
   I'[x] = I[x]           nếu I[x] < T (threshold=180)
   I'[x] = T + (I[x]-T)^γ · ω  nếu I[x] ≥ T
   γ = 0.72 (compress highlights)
   ω = dynamic scale multiplier
5. Shadow blend: tránh tối hóa vùng đã tối
```

**Kết quả:** Đèn xe ô tô (vùng trắng bão hòa) → giảm xuống mức xem được mà không ảnh hưởng phần còn lại của ảnh.

### Performance
- ~4 ms saved vs LAB prototype (informal notes)
- Host micro-benchmark (throughput profile): **2.01 ms** (isolated callable)

---

## 4.5 Bucket D — Fog/Haze Removal (DCP Lite)

**Trigger:** ENV class = `fog`

### Full literature method
DCP He [13]: atmospheric light estimation → transmission map → guided filter refinement → scene recovery

### Simplifications
- ❌ Bỏ guided filter soft matting (expensive)
- ❌ Bỏ full-resolution transmission map
- ✅ DCP tại 160×120 (1/4 resolution)
- ✅ Morphological erosion thay min filter (NEON-accelerated)

### Pipeline adaptation
```
1. Proxy canvas = resize nir_bgr → 160×120
2. Safety guard:
   - mean brightness < 0.18 → skip (ảnh quá tối, DCP sẽ crush blacks)
   - pct_crush > 0.20 → skip (ảnh đã crush nhiều)
3. Dark channel tại 160×120, patch 5×5 erosion
4. Atmospheric light A = top 1% brightest pixels
5. Transmission:
   t(x) = 1 - ω · dark_channel(x)/A,  ω=0.85
   clamp t ∈ [t₀=0.1, 1.0]
6. Scene recovery: J = (I - A) / max(t, t₀) + A
7. Bilinear upsample → 640×480
```

**Tại sao guard này quan trọng?** DCP được thiết kế cho ảnh ban ngày có haze. Nếu áp vào ảnh đêm tối (không có haze), dark channel sẽ = 0 ở khắp nơi → t = 1 - 0 = 1 → recovery vô nghĩa, hoặc tệ hơn, crush blacks.

### Performance
- ~4–6 ms saved vs full-resolution DCP (informal notes)
- Host micro-benchmark (throughput profile): **0.88 ms** (isolated callable)
- Full-resolution DCP tại 640×480 sẽ >120ms — phá vỡ hoàn toàn 50ms budget

---

## 4.6 Bucket E — Rain Denoising (Temporal Median)

**Trigger:** ENV class = `rain`

### Full literature method
Temporal persistence: rain streaks là transient (không lặp lại tại cùng pixel), scene content là persistent.

### Simplifications
- ❌ Bỏ frequency-domain analysis
- ❌ Bỏ neural network rain removal
- ✅ Simple 3-frame median buffer

### Pipeline adaptation (RainTemporalMedian class)
```
1. Circular buffer depth N=3 frames
2. Static scene heuristic:
   - Track mean pixel intensity difference frame-to-frame
   - Nếu |diff| < 0.5 cho 3 consecutive frames: "static scene"
   - → bypass median (skip O(N log N) sorting)
3. Khi active: per-pixel median
   I'_t = median(I_{t-2}, I_{t-1}, I_t)
4. Reset buffer khi jerk_active (camera moved)
```

**Tại sao N=3?** 3 frames ở ~20 FPS = 150ms window. Rain streaks typically <100ms/pixel. Đủ để median loại bỏ streak mà không blur quá nhiều.

**Hạn chế:** Bucket E requires contiguous frame sequence → **không hoạt động trong offline still-image evaluation mode**.

### Performance
- Informal notes: ~12 ms khi active, gần 0 khi static scene bypass
- Host micro-benchmark (throughput profile): **1.30 ms** (isolated callable)

---

## 4.7 Bucket F — Transition Blend

**Trigger:** ENV class = `transition` (đang chuyển đổi giữa môi trường)

### Pipeline adaptation
```
1. Chạy cả Bucket A và Bucket C
2. Compute EMA của green channel luminance
3. w = clamp(ema_luma, 0.15, 0.45)  ← blend weight
4. Short-circuit optimization:
   if w < 0.02: return Bucket A only
   if w > 0.98: return Bucket C only
5. Nếu cần blend: I_out = (1-w) · I_A + w · I_C
```

**Analogy:** Khi chuyển từ đêm sang sáng, thay vì cắt đột ngột từ algorithm đêm sang algorithm ngày → blend mượt mà. Tránh "visual pop" gây mất tập trung cho người dùng.

---

## 4.8 ML Inference Pipeline chi tiết

### 12 Features (FEATURE_SET_OPTICAL_ONLY)

| # | Feature | Ý nghĩa | Phát hiện |
|---|---------|---------|----------|
| 1 | `luma_mean` | Độ sáng trung bình | Day vs Night |
| 2 | `luma_std` | Độ tương phản global | Flat sky vs urban |
| 3 | `luma_p95` | Pixel sáng nhất (95th) | Glare, backlight |
| 4 | `entropy` | Complexity cảnh | Fog giảm entropy |
| 5 | `laplacian_var` | Độ sắc nét | Fog, rain giảm |
| 6 | `hsv_s_mean` | Saturation màu sắc | NIR vs color |
| 7 | `b_mean` | B channel mean | Color temp shift |
| 8 | `g_mean` | G channel mean | Color temp shift |
| 9 | `r_mean` | R channel mean | Color temp shift |
| 10 | `hour_sin` | Cyclic encoding giờ | Prior cho đêm |
| 11 | `hour_cos` | Cyclic encoding giờ | Prior cho đêm |
| 12 | `nir_blue_mean_ema` | EMA của B channel | Temporal context |

**Tại sao dùng sin/cos cho giờ?**
- Giờ trong ngày có tính **cyclic**: 23:59 gần với 00:01
- Nếu encode thẳng (0-23), model nghĩ 0 và 23 cách xa nhau
- sin(2π·hour/24) + cos(2π·hour/24) → continuous cyclic representation

**Ablation 9 vs 12 features:**

| Metric | Optical-12 (Prod) | Optical-9 (Ablation) | Δ |
|--------|-------------------|---------------------|---|
| Accuracy | 0.8348 | 0.8448 | +0.010 |
| Balanced Acc | 0.7418 | 0.7554 | +0.013 |
| Macro F1 | 0.744 | 0.760 | +0.016 |
| Night F1 | 0.932 | 0.934 | +0.002 |

> **Nghịch lý:** 9-feature model tốt hơn trên offline test! Tại sao vẫn dùng 12-feature?
> 
> **Lý do:** Dataset offline là still-images rời rạc → temporal features (hour, ema) = zeros → noise. Trong live deployment, các features này có signal thật. 12-feature model được giữ vì lợi ích live deployment.

### Training & Deployment Pipeline

```
1. Thu thập data (offline):
   tools/offline_pipeline.py → image datasets → FEATURE_SET_OPTICAL_ONLY → JSONL

2. Split:
   tools/split_stratified_jsonl.py → train.jsonl / test.jsonl

3. Train (Mac only):
   models/train_classifier.py --mode optical_only
   → env_classifier.joblib (RF + isotonic calibration)

4. Evaluate:
   Held-out test (n=2113 rows)

5. Deploy:
   rsync env_classifier.joblib → raspberry pi
   SHA-256 integrity check khi load

6. Runtime:
   ML_INFERENCE_ENABLED=1 python -m smartbinocular
```

---

## 4.9 Display Pipeline

### LAB Grading
```
BGR → LAB (L: 0-255, A: color, B: color)
cap L channel ≤ 220
LAB → BGR
```

**L-cap = 220:** Bảo vệ dark adaptation mắt người khi hiển thị trên màn hình đặt gần mắt.

### 2-Layer HUD Architecture

```
Layer 1 (Cached, ít update):
  - ENV class string
  - Battery status
  - Histogram overlay
  → Render vào RGBA canvas → cache → chỉ re-render khi ENV thay đổi

Layer 2 (Per-frame, fast):
  - FPS counter
  - ML confidence bar
  - E1 anomaly blobs
  → Draw trực tiếp lên frame với primitives nhanh
```

**Tại sao cần 2 layer?** cv2.putText() và histogram calculation tốn 2-5ms/frame. Nếu mọi thứ re-render mỗi frame → chiếm budget. Layer caching giảm overhead đáng kể.

---

## 4.10 Motion Detection

### JerkGate — Phát hiện rung lắc đột ngột

```python
# Frame difference approach
diff = mean(|current_gray - prev_gray|)
# Nếu diff > diff_threshold (8.5):
#   jerk_active = True (UNVERIFIED — hand-tuned)
# Consecutive frames requirement: tránh single-frame false positive
```

**Ảnh hưởng khi jerk_active:**
- Temporal glare blend: reset IIR buffer (tránh ghosting)
- MAD anomaly: threshold += 0.5 (conservative khi rung)
- Rain temporal median: clear buffer (tránh motion blur)

### LK Optical Flow (Lucas-Kanade)

```
Input: nir_160 (160×120) grayscale
Track: sparse keypoints giữa frames
Output: motion_magnitude, motion_direction

Dùng cho: ML feature extraction (chuyển động cảnh)
Tắt khi: lean mode (--no-lk flag)
```

---

## 4.11 Tình trạng xác minh tham số (theo thesis Ch3)

14 tham số previously "hand-tuned" đã được validate qua 2 phương pháp bổ sung:
1. **Offline simulation**: 33 automated tests trong `test_param_verification.py`
2. **Surrogate thermal sweeps**: 1,000 scaled MI48-resolution frames

| Parameter | Giá trị | Evidence | Status |
|-----------|---------|----------|--------|
| ML τ₁ | 0.62 | SWEEP (threshold_sweep) | ✅ Validated |
| CLAHE clip range | [0.5, 8.0] | SWEEP (clahe_clip_sweep) | ✅ Validated |
| DCP omega ω | 0.85 | SWEEP (sweep_dehaze_d) | ✅ Validated |
| Anti-glare γ | 0.72 | SWEEP (sweep_anti_glare_c) | ✅ Validated |
| Rain median N | 3 | SWEEP (rain_median_n) | ✅ Validated |
| 3DNR baseline α | 0.65 | Surrogate sweep (33 seq × 7 α) | ✅ Surrogate-validated |
| Kalman Q | 0.5 | Surrogate sweep (5×3 Q/R grid) | ✅ Surrogate-validated |
| Kalman R | 4.0 | Surrogate sweep (5×3 Q/R grid) | ✅ Surrogate-validated |
| Kalman P₀ | 100.0 | Convergence simulation (<10 frames) | ✅ Surrogate-validated |
| ML posterior EMA α | 0.55 | Simulation (defensible range) | ⚠️ Surrogate-validated |
| Glare IIR prev_weight | 0.42 | Simulation | ⚠️ Surrogate-validated |
| JerkGate diff_threshold | 8.5 | Simulation | ⚠️ Surrogate-validated |

> **Nguyên tắc luận văn (Ch3):** Surrogate-validated ≠ gold-standard validation bằng live MI48 sequences. Ch3 ghi rõ: "Gold-standard validation using consecutive live MI48 sequences remains deferred to future work." Không claim đã tối ưu hoàn toàn với surrogate evidence.

---

*Tiếp theo: HANDOFF_05 — Đánh giá và Kết quả*
