# 📖 HANDOFF 01 — Tổng quan Dự án SmartBinocular

## 1. Bối cảnh và Vấn đề

### 1.1 Đặt vấn đề

Thiết bị quan sát ban đêm truyền thống có nhiều hạn chế:

| Loại thiết bị | Nguyên lý | Hạn chế |
|---------------|-----------|---------|
| Ống nhòm thường | Khuếch đại ánh sáng khả kiến | Vô dụng khi trời tối hoàn toàn |
| Gen 1/2/3 NV | Khuếch đại photon NIR thụ động | Đắt tiền, cần ánh sáng tối thiểu |
| Camera nhiệt đơn | Phát xạ nhiệt LWIR | Độ phân giải thấp (80×62), thiếu texture |
| Camera NIR đơn | Phản xạ NIR | Phụ thuộc nguồn sáng, bị lóa đèn |

**Gap (khoảng trống):** Chưa có hệ thống nhúng nhỏ gọn **kết hợp cả NIR lẫn thermal** chạy trên phần cứng giá rẻ (Raspberry Pi), với xử lý ảnh thích ứng theo môi trường và ML phân loại tự động.

### 1.2 Đề tài giải quyết gì?

**SmartBinocular** là prototype hệ thống ống nhòm thông minh:
- Kết hợp camera NIR (IMX290) + cảm biến nhiệt (MI48 Senxor)
- Chạy real-time trên Raspberry Pi 4B (không GPU)
- Tự động nhận diện môi trường (đêm, sương mù, mưa, lóa đèn...) và chọn thuật toán xử lý ảnh phù hợp
- Hiển thị ảnh fusion NIR+thermal trên màn hình 800×480

> ⚠️ **Đây là prototype nghiên cứu học thuật**, không phải sản phẩm quân sự thương mại hoàn chỉnh.

---

## 2. Ba câu hỏi nghiên cứu (Q1–Q3)

| ID | Câu hỏi | Đánh giá | Kết quả |
|----|---------|---------|--------|
| **Q1** | NIR–thermal fusion có cải thiện IQA so với NIR-only? | Alpha sweep, IQA delta (proxy, synthesized thermal) | ✅ PROXY — directional evidence |
| **Q2** | Bucket dispatch A–F có tốt hơn fixed Bucket A? | Per-class IQA trên 1,620-frame eval set | ✅ DONE |
| **Q3** | E1 MAD anomaly indicator có phải validated detector? | Precision/recall trên labeled frames | ❌ Null result — no labels |

---

## 3. Phần cứng hệ thống

### 3.1 Raspberry Pi 4B (Processing Unit)

```
CPU:   ARM Cortex-A72 quad-core @ 1.8 GHz
SIMD:  NEON instruction set (CLAHE, blur, warp được tăng tốc)
RAM:   4 GB LPDDR4
GPU:   KHÔNG có — thuần CPU
Ràng buộc: Bandwidth bộ nhớ là bottleneck chính
           Không dùng CNN nặng; ưu tiên classical CV + lightweight ML
```

### 3.2 Camera NIR — IMX290

```
Loại:       Sony IMX290 CMOS, dải phổ mở rộng đến NIR
Độ phân giải: 640×480 pixels
Frame rate:  Lên đến 60 FPS
Giao tiếp:  CSI-2 ribbon (via Picamera2/libcamera)
Đặc điểm:   Peak quantum efficiency ~850nm
             Nhạy cảm NIR không cần làm lạnh
             Suy giảm SNR khi không có nguồn sáng NIR
```

**Ý nghĩa vật lý:** NIR camera hoạt động theo nguyên tắc **phản xạ** — cần có nguồn sáng NIR (LED 850nm hoặc 940nm) để vật thể phản xạ lại. Không có nguồn sáng = không có ảnh.

### 3.3 Cảm biến Thermal — Senxor MI48

```
Loại:       Microbolometer uncooled array (LWIR 8–14 µm)
Độ phân giải: 80×62 pixels
Frame rate:  ~9 FPS
Giao tiếp:  SPI + I2C control channel
Đặc điểm:   Phát hiện nhiệt độ vật thể, KHÔNG cần nguồn sáng
             Xuất 14-bit raw data → normalize 8-bit
             Gặp nhiễu 1/f, temporal noise
```

**Ý nghĩa vật lý:** Thermal camera hoạt động theo nguyên tắc **phát xạ** — mọi vật thể trên 0K đều phát nhiệt. Người ở 37°C phát nhiệt rõ ràng, hoàn toàn độc lập với ánh sáng.

### 3.4 Màn hình

```
5" HDMI display, 800×480 pixels
```

### 3.5 Sơ đồ kết nối phần cứng

```
         ┌─────────────────────────┐
         │      Raspberry Pi 4B    │
         │                         │
IMX290 ──┤ CSI-2 ribbon           │
(NIR)    │                         │──── HDMI ──── 800×480 Display
         │                         │
MI48 ────┤ SPI + I2C              │
(Thermal)│                         │
         └─────────────────────────┘
```

---

## 4. Ba chế độ hoạt động

| Chế độ | Phím | Nguồn ảnh | Mô tả |
|--------|------|-----------|-------|
| **Mode 1 — IMX** | `1` | NIR camera | NIR đơn thuần, có tăng cường |
| **Mode 2 — Thermal** | `2` | MI48 sensor | Nhiệt đơn thuần, 3DNR + colormap |
| **Mode 3 — Fusion** | `3` | NIR + Thermal | Kết hợp cả hai, heatmap đè lên NIR |

### Mode 1 — NIR chi tiết
- Schmitt trigger dựa trên EMA brightness: nếu sáng ≥ 30 → raw; nếu tối ≤ 18 → enhanced
- Hysteresis ngăn flickering ở ranh giới
- Khi enhanced: HybridNIREnhancer (Dark/Bright Channel + CLAHE + sharpen)

### Mode 2 — Thermal chi tiết
1. Temporal 3DNR (EMA filter, giảm nhiễu)
2. Background model (warmup 40 frames, Kalman adaptive)
3. AGC (percentile stretch)
4. Edge enhancement (Laplacian)
5. Colormap (TURBO preferred)

### Mode 3 — Fusion chi tiết
- NIR làm background
- Thermal heatmap: warped qua homography H → overlay lên NIR
- Blend chỉ trên foreground mask pixels (từ Kalman background model)
- Alpha điều chỉnh bằng phím `+`/`-`

---

## 5. Thông số hiệu năng — từ RPi4 Field Sessions

**Data source:** 30 sessions, 51,746 frames, throughput profile

| Stage | Mean (ms) | p50 (ms) | p95 (ms) |
|-------|-----------|----------|----------|
| Frame cache | 6.6 | 6.5 | 7.5 |
| NIR bucket dispatch | 15.9 | 14.3 | 20.9 |
| Thermal preprocessing | 1.5 | 1.4 | 1.7 |
| Fusion composite | 17.9 | 17.8 | 25.0 |
| Chrome + HUD | ~11.2 | ~11.3 | ~12.1 |

**End-to-end fusion mode: ~47.8 ms** → ✅ **ĐẠT ≤50ms design target** (p50 trên RPi4)

---

## 6. Cấu trúc phần mềm

```
src/smartbinocular/
├── main.py              ← Entry point, vòng lặp pipeline chính
├── config.py            ← 60+ tham số cấu hình, optimization profiles
├── hardware.py          ← ThermalCaptureThread, NIRCaptureThread
├── mi48_driver.py       ← SPI driver cấp thấp cho MI48
├── thermal_pipeline.py  ← ThermalProcessor: 3DNR, Kalman BG, AGC, MAD
├── nir_pipeline.py      ← HybridNIREnhancer, Buckets A–F
├── feature_extractor.py ← Trích xuất 12 optical features cho ML
├── feature_schema.py    ← ENV_CLASSES, FEATURE_SET_OPTICAL_ONLY
├── ml_inference.py      ← EnvClassifier, MLInferenceThread (background RF)
├── display_pipeline.py  ← LAB grade, L-cap, temporal glare
├── motion.py            ← JerkGate, LK optical flow, shake reducer
├── metrics.py           ← FPS, stage timing, session JSON export
├── env_presets.py       ← 14 ENV presets, hysteresis FSM
└── utils.py             ← FPSCounter, FrameCache, StreamSkewQualityGate
```

---

## 7. Phân loại môi trường (9 ENV classes)

| ENV Class | Điều kiện | Bucket NIR |
|-----------|-----------|------------|
| `night_clear` | Đêm, trời quang | **A** — HybridNIREnhancer |
| `normal_night` | Đêm thông thường | **A** — HybridNIREnhancer |
| `nir_night` | Tối hoàn toàn | **B** — CLAHE đơn |
| `fog` | Sương mù | **D** — DCP dehaze |
| `rain` | Mưa | **E** — Temporal median |
| `glare` | Lóa đèn | **C** — Anti-glare |
| `backlight` | Ngược sáng | **C** — Anti-glare |
| `normal_day` | Ban ngày | **C** — Anti-glare (passthrough) |
| `transition` | Chuyển tiếp | **F** — Alpha blend |

---

*Tiếp theo: HANDOFF_02 — Lý thuyết và Thuật toán*
