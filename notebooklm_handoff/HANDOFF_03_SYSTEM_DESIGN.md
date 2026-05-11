# 🏗️ HANDOFF 03 — Kiến trúc Hệ thống & Pipeline

## 3.1 Tổng quan kiến trúc

### Hai mặt phẳng (planes)

```
┌─────────────────────────────────────────────────────────┐
│                   CONTROL PLANE (ENV)                    │
│  Rule-based / ML → ENV class → opt_cfg_runtime          │
│  (điều khiển HOW to process, không xử lý pixel trực tiếp) │
└─────────────────────────────────────────────────────────┘
              ↓ cấu hình                 ↓ bucket select
┌─────────────────────────────────────────────────────────┐
│                   DATA PLANE (Pixels)                    │
│  S1 Capture → S2 Gate → S3 Cache → S7 NIR Bucket       │
│  S4 Thermal → S5 Motion → S8 Compositor → S10 Post      │
└─────────────────────────────────────────────────────────┘
```

**Điểm then chốt:** `_stable_env_class` (kết quả ENV của frame N) được dùng để chọn NIR bucket ở **frame N+1**. Điều này tránh circular dependency trong một frame.

---

## 3.2 Thread Model — 4 Luồng Song Song

```
┌─────────────────────────────────────────────────────────────┐
│                    Thread Background                         │
│  ┌───────────────┐  ┌───────────────┐  ┌──────────────────┐ │
│  │  NIRCapture   │  │ThermalCapture │  │ MLInferenceThread│ │
│  │  (daemon)     │  │  (daemon)     │  │   (daemon)       │ │
│  │  Picamera2    │  │  MI48 SPI     │  │  RF predict      │ │
│  └───────┬───────┘  └───────┬───────┘  └────────┬─────────┘ │
└──────────│──────────────────│───────────────────│───────────┘
           │ buffer            │ buffer             │
           ↓                  ↓          put_nowait↑  get() ↓
┌─────────────────────────────────────────────────────────────┐
│                   Main Loop Thread                           │
│  get_latest() → process → put_nowait(features) → display   │
└─────────────────────────────────────────────────────────────┘
                                    ↑
                              queue(maxsize=2)
```

### Luồng NIRCapture
- Daemon thread, không block main loop
- Picamera2 API, CSI-2 bus, 60 FPS
- Buffer latest frame → `get_latest()` từ main
- **Pause** khi thermal-only mode (tiết kiệm CPU)
- **Không pause** nếu ML inference đang dùng optical features

### Luồng ThermalCapture
- Daemon thread, SPI + I2C control
- 9 FPS, xuất 14-bit → normalize 8-bit
- `get_latest()` + `get_last_mono()` (reuse frame nếu cùng timestamp)

### Luồng MLInferenceThread
- Non-blocking: main **không đợi** ML result
- Queue `maxsize=2`: nếu đầy → bỏ frame (lấy mới nhất)
- Mỗi `ML_INFERENCE_INTERVAL` frames (default 15), main gửi feature vector
- Thread nhận, RF predict, cập nhật `MLSharedResult`
- Main đọc `MLSharedResult.get()` trong khối S6 (ENV)

**Tại sao thiết kế này?** Nếu ML predict synchronous: 7ms × mỗi frame = ~15% CPU budget bị chiếm. Background thread: overhead gần như 0ms trên main loop.

---

## 3.3 Thứ tự thực thi trong Main Loop (15 bước)

```
Bước  1 — S2: get_latest() NIR + thermal, gate theo mode
Bước  2 — S3: build_frame_cache() → tạo pyramid (nir_320, nir_160, nir_small)
Bước  3 — S7a: NIR bucket dispatch (dùng _stable_env_class từ FRAME TRƯỚC)
Bước  4 — S4: ThermalProcessor.process() (hoặc reuse nếu cùng timestamp)
Bước  5 — S5: JerkGate.update() + LK optical flow (nếu không lean)
Bước  6 — Load nir_gray_cache, glare metrics cho ENV
Bước  7 — S6: ENV classification
             ├── Đọc MLSharedResult.get() (auto_rule mode)
             ├── compose_env_from_ml_top2() HOẶC infer_env_tags()
             ├── EnvPresetController.update() → stable env
             └── merge_opt_cfg() → opt_cfg_runtime
Bước  8 — Log ML feature JSONL (mỗi ML_LOG_INTERVAL frames)
Bước  9 — put_nowait(features) → ML inference queue
Bước 10 — E1/MAD anomaly detection (nếu bật)
Bước 11 — fps_counter.tick() → compositor S8
Bước 12 — S8/S9: Compositor theo mode (imx / thermal / fusion)
Bước 13 — S10: Post-processing (temporal blend → shake → LAB grade)
Bước 14 — E1 blob vẽ lên output + sector alert
Bước 15 — S11: HUD overlay → cv.imshow()
```

**Điểm quan trọng:**
- Bước 3 (NIR bucket) chạy **TRƯỚC** Bước 7 (ENV) → dùng ENV của frame trước
- Bước 10 (E1) chạy **TRƯỚC** Bước 15 (HUD) nhưng **SAU** Bước 7 (ENV)

---

## 3.4 S3 — FrameCache: Kim Tự Tháp Ảnh

```
nir_bgr (640×480)
    │
    ├── pyrDown → nir_320 (320×240)    ← dùng cho NIR processing
    │       │
    │       └── pyrDown → nir_160 (160×120)  ← dùng cho LK optical flow
    │                     (skip nếu lean mode)
    │
    ├── resize → nir_small + nir_gray  ← dùng cho ML features, ENV
    │            (64×64 hoặc 128×128)
    │
    └── nir_full (full reference)

thermal_raw (80×62)
    └── thermal_80 (copy đồng bộ)
```

**Lý do xây pyramid:** Nhiều stage cần resolution khác nhau. Tính 1 lần, chia sẻ cho tất cả consumer.

---

## 3.5 S6 — ENV Classification (Control Plane chi tiết)

```
MLSharedResult.get()          Rule-based stats
      (top1, top2, proba)      (EMA brightness, glare)
            │                         │
            ↓                         ↓
    compose_env_from_ml_top2()  infer_env_tags_auto_rule()
            │                         │
            └──────────┬──────────────┘
                       ↓
                 desired class/preset
                       │
              EnvPresetController.update()
              (Schmitt trigger hysteresis)
                       │
                  stable preset
                       │
              merge_opt_cfg_with_preset()
              apply_secondary_hint()
                       │
                opt_cfg_runtime  ←── dùng NGAY frame này
                _stable_env_class ←── dùng cho NIR bucket FRAME SAU
```

**3 env_mode:**
- `off`: Luôn dùng `normal_night`, bucket A — safe fallback
- `manual`: Người dùng set preset qua keyboard
- `auto_rule`: Rule-based + ML compose (production mode)

---

## 3.6 S7 — NIR Bucket Dispatch

```python
# Bảng dispatch đầy đủ
OPTICAL_BUCKET_DISPATCH = {
    "night_clear":  "A",   # HybridNIREnhancer
    "normal_night": "A",   # HybridNIREnhancer
    "nir_night":    "B",   # CLAHE-only
    "fog":          "D",   # DCP lite
    "rain":         "E",   # Temporal median
    "glare":        "C",   # Anti-glare
    "backlight":    "C",   # Anti-glare
    "normal_day":   "C",   # Anti-glare (passthrough)
    "transition":   "F",   # Alpha blend A+C
}
```

**Nếu `nir_optical_lite=True`:** Chuyển sang bảng rút gọn cho throughput mode.

---

## 3.7 S8/S9 — Compositor (3 modes)

### Mode IMX
```
nir_raw HOẶC nir_enhanced
    └── glare check (nếu anti_glare_enabled)
    └── resize → display_size (800×480)
    └── out
```

### Mode Thermal
```
thermal_raw HOẶC thermal_denoised
    └── AGC (percentile stretch)
    └── edge enhancement (Laplacian)
    └── colormap (TURBO)
    └── rotate 180°
    └── resize → display_size
    └── out
```

### Mode Fusion (phức tạp nhất)
```
NIR at work size (resize → _nw_fuse × _nh_fuse)
                    │
Thermal:            │
  heat_map → AGC → colormap → rotate 180°
  fg_mask → rotate 180°
                    │
  stack [heat_color, fg_mask] → single warpPerspective(H)
    (warp 4 channels cùng lúc — tối ưu)
                    │
  GaussianBlur(fg_mask)  ← softens edges
                    │
  alpha_runtime × blended_mask + NIR
                    │
  resize → display_size
                    │
  out
```

**work-scale optimization:** `fusion_warp_work_scale = 0.75` → warp tại 480×360 thay vì 640×480 → tiết kiệm ~15ms/frame.

---

## 3.8 S10 — Post-Processing

```
out (từ S8/S9)
    │
    ├─[if imx/fusion + temporal_on]── DisplayTemporalGlareBlend
    │   IIR smoothing khi glare detected
    │   prev_weight = 0.42
    │   Reset khi có motion (jerk)
    │
    ├── DisplayShakeReducerLite
    │   Blend hoặc shift output khi jerk_active
    │   display_shake_mode: off|blend|shift
    │
    └── display_grade_and_cap_bgr() [full mode]
        HOẶC display_luminance_cap_bgr() [luma_only mode]
        
        full: BGR → LAB → cap L channel ≤ 220 → BGR
        luma_only: nhanh hơn, chỉ giảm brightness khi cần
```

**Tại sao cap L channel?** Màn hình 800×480 đặt gần mắt người. Flash trắng đột ngột (vd xe ô tô pha đèn) sẽ phá hủy dark adaptation của mắt. Capping ở L=220 bảo vệ điều này.

---

## 3.9 Optimization Profiles

| Profile | Use case | Điều chỉnh chính |
|---------|----------|-----------------|
| `quality` | Offline eval, demo | Full pipeline, LK flow, LAB grading đầy đủ |
| `throughput` | Embedded RPi4 | Bỏ LK, NIR patch size 5→3, luma-only grading, no guided filter |
| `raw` | Sensor diagnostic | Bỏ tất cả enhancement, raw sensor feed |

---

## 3.10 Configuration Profiles (CONFIG dict)

**60+ parameters được quản lý trong `config.py`:**

```python
# Ví dụ key parameters
CONFIG = {
    # Hardware
    "nir_width": 640, "nir_height": 480,
    "thermal_width": 80, "thermal_height": 62,
    
    # Pipeline
    "env_mode": "auto_rule",  # off|manual|auto_rule
    "fusion_warp_work_scale": 0.75,
    
    # ML
    "ml_confidence_threshold": 0.62,  # τ₁
    "ml_inference_interval": 15,      # frames
    
    # Display
    "display_l_max": 220,             # L-cap
    "display_grade_mode": "luma_only",# throughput
    
    # Env
    "nir_schmitt_raw_on": 30.0,      # brightness threshold
    "nir_schmitt_dim_on": 18.0,
}
```

---

## 3.11 Hot-swap Blacklist (an toàn runtime)

Một số parameter **không được thay đổi** sau khi init:
- Sensor resolutions (gây buffer dimension mismatch)
- Framerates (gây timing issues)
- Homography path

Nếu cố gán → runtime exception → pipeline không crash giữa chừng.

---

## 3.12 Session Metrics Output

Cuối mỗi session, export JSON vào thư mục metrics:

```json
{
  "stage_timing_ms": {
    "framecache": {"mean": 6.6, "p50": 6.5, "p95": 7.5},
    "nir_bucket": {"mean": 15.9, "p50": 14.3, "p95": 20.9},
    "fusion_composite": {"mean": 17.9, "p50": 17.8, "p95": 25.0}
  },
  "env_distribution": {"normal_night": 0.72, "night_clear": 0.21},
  "ml_hit_rate": 0.87,
  "pipeline_config_sha256": "abc123..."
}
```

`pipeline_config_sha256` đảm bảo reproducibility — biết chính xác config nào tạo ra session này.

---

*Tiếp theo: HANDOFF_04 — Hiện thực Chi tiết Buckets A–F*
