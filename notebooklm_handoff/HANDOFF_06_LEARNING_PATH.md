# 🎓 HANDOFF 06 — Lộ trình Học & Câu hỏi Gợi ý

> **Dành cho Agent:** Dùng file này để định hướng buổi học, đặt câu hỏi kiểm tra, và tổ chức flashcards. Hãy linh hoạt điều chỉnh theo tốc độ học của người dùng.

---

## 6.1 Lộ trình 7 buổi học (gợi ý)

### Buổi 1 — Tổng quan & Phần cứng (HANDOFF_01)
**Mục tiêu:** Hiểu được vấn đề và context kỹ thuật
```
→ Đọc: HANDOFF_01 toàn bộ
→ Trả lời được: 
   1. Hệ thống giải quyết vấn đề gì?
   2. NIR và thermal camera khác nhau thế nào về vật lý?
   3. Tại sao dùng RPi4 mà không phải máy tính mạnh hơn?
   4. 3 câu hỏi nghiên cứu Q1/Q2/Q3 là gì?
```

### Buổi 2 — Xử lý ảnh NIR (HANDOFF_02, §2.1–2.3)
**Mục tiêu:** Hiểu CLAHE, DCP, Bright channel
```
→ Đọc: HANDOFF_02 mục 2.1–2.3
→ Trả lời được:
   1. CLAHE khác histogram equalization thường thế nào?
   2. Dark Channel Prior dựa trên quan sát gì về ảnh ngoài trời?
   3. Bucket A kết hợp những thuật toán nào và theo thứ tự nào?
   4. Tại sao có guard "nếu quá tối thì skip DCP"?
```

### Buổi 3 — Thermal & Fusion (HANDOFF_02, §2.4–2.5)
**Mục tiêu:** Hiểu pipeline thermal và tại sao dùng linear blend
```
→ Đọc: HANDOFF_02 mục 2.4–2.5
→ Trả lời được:
   1. 3DNR EMA giải quyết loại nhiễu nào?
   2. Kalman filter estimate cái gì trong thermal?
   3. Tại sao linear blend chứ không phải Laplacian pyramid?
   4. MAD khác standard deviation thế nào và tại sao cần điều đó?
```

### Buổi 4 — Machine Learning (HANDOFF_02, §2.6 + HANDOFF_04, §4.8)
**Mục tiêu:** Hiểu toàn bộ ML pipeline từ feature extraction đến deployment
```
→ Đọc: HANDOFF_02 mục 2.6 + HANDOFF_04 mục 4.8
→ Trả lời được:
   1. Tại sao Random Forest phù hợp hơn CNN cho embedded?
   2. Isotonic calibration làm gì và tại sao cần nó?
   3. "Illumination-primary policy" trong compositor nghĩa là gì?
   4. Tại sao 12-feature model được deploy mặc dù 9-feature test tốt hơn?
   5. EMA posterior + Schmitt trigger ngăn gì?
```

### Buổi 5 — Kiến trúc Hệ thống (HANDOFF_03)
**Mục tiêu:** Hiểu thread model và thứ tự thực thi
```
→ Đọc: HANDOFF_03 toàn bộ
→ Trả lời được:
   1. Tại sao ML inference chạy trong background thread?
   2. Tại sao NIR bucket dispatch (Bước 3) chạy TRƯỚC ENV (Bước 7)?
   3. FrameCache pyramid có những levels nào và mỗi level dùng cho gì?
   4. "Control plane" và "data plane" khác nhau thế nào?
   5. Queue maxsize=2 cho ML thread — tại sao chọn 2?
```

### Buổi 6 — Hiện thực Chi tiết Buckets (HANDOFF_04)
**Mục tiêu:** Hiểu từng bucket với tất cả engineering decisions
```
→ Đọc: HANDOFF_04 mục 4.2–4.7
→ Cho mỗi bucket, trả lời:
   - Trigger (ENV class nào)?
   - Algorithm gốc nói gì?
   - Pipeline đã bỏ gì và tại sao?
   - Adaptation cụ thể (resolution, guards, parameters)?
   - Tiết kiệm được bao nhiêu ms?
```

### Buổi 7 — Đánh giá & Kết luận (HANDOFF_05)
**Mục tiêu:** Hiểu kết quả và hạn chế một cách trung thực
```
→ Đọc: HANDOFF_05 toàn bộ
→ Trả lời được:
   1. ≤50ms/frame có đạt không? Con số nào trên RPi4?
   2. Tại sao chọn τ₁=0.62? Trade-off với abstention rate là gì?
   3. Tại sao BRISQUE không dùng làm primary IQA cho NIR night?
   4. "2 tầng bằng chứng (Tier A/B)" khác nhau thế nào và khi nào dùng tầng nào?
   5. NC1–NC5 (non-claims) là gì và tại sao ghi rõ chúng lại quan trọng?
   6. E1 là "indicator" hay "validated detector"? Sự khác biệt?
```

---

## 6.2 Câu hỏi Flashcards — Theo chủ đề

### 🔋 Hardware & Sensors
```
Q: IMX290 hoạt động dựa trên nguyên lý gì? 
A: Phản xạ NIR — cần nguồn sáng NIR 850/940nm

Q: MI48 hoạt động dựa trên nguyên lý gì?
A: Phát xạ LWIR — vật thể > 0K tự phát nhiệt, không cần nguồn sáng

Q: Độ phân giải của MI48?
A: 80×62 pixels, ~9 FPS, giao tiếp SPI + I2C

Q: Tại sao thermal resolution thấp (80×62)?
A: Microbolometer uncooled cost/complexity trade-off; spatial resolution 
   thấp được bù bởi high thermal contrast

Q: RPi4 có GPU không?
A: Không. Thuần CPU (quad-core ARM Cortex-A72). 
   Memory bandwidth là bottleneck chính.
```

### 🖼️ NIR Image Processing
```
Q: CLAHE khác HE thế nào?
A: AHE xử lý từng tile riêng (local); clip limit ngăn khuếch đại nhiễu;
   bilinear interpolation ghép mượt

Q: "Clip limit" trong CLAHE kiểm soát gì?
A: Giới hạn max histogram bin trước redistribution 
   → tradeoff noise amplification vs contrast gain

Q: DCP estimate cái gì?
A: Transmission map t(x) — độ trong suốt của không khí tại mỗi pixel

Q: Tại sao DCP cần guard "mean brightness < 0.18 → skip"?
A: DCP assumes haze-free dark channel → assumption bị vi phạm khi ảnh đêm tối
   → transmission ước tính sai → crush blacks

Q: Bucket A hoạt động ở resolution nào?
A: 320×240 (downsampled từ 640×480) để tiết kiệm CPU

Q: Guided filter dùng gì làm "guide"?
A: Thermal frame (upsampled) — thermal edges steer NIR denoising
```

### 🌡️ Thermal Processing
```
Q: EMA trong 3DNR có tác dụng gì?
A: Giảm temporal noise của microbolometer bằng weighted average qua thời gian

Q: α = 0.65 nghĩa là gì trong EMA?
A: Current frame: 65% weight; Previous EMA: 35% weight
   Cân bằng noise reduction vs responsiveness

Q: Kalman filter trong thermal background estimate gì?
A: Per-pixel background temperature (giá trị "nền" của mỗi điểm)

Q: Q=0.5, R=4.0 trong Kalman có nghĩa gì?
A: Q=process noise (background drift slowly = small)
   R=measurement noise (MI48 noise ~±2°C = larger)
   Q/R ratio = 0.125 xác định Kalman gain

Q: MAD dùng constant 0.6745 để làm gì?
A: Chuẩn hóa MAD để consistent với Gaussian std dev
   0.6745 ≈ Φ⁻¹(0.75) — inverse normal CDF

Q: E1 anomaly flag khi nào?
A: |MAD z-score| > 3.5 AND persist ≥ 3 consecutive frames
```

### 🔀 Fusion
```
Q: Homography là gì?
A: Ma trận 3×3 map pixel coordinates từ thermal → NIR frame

Q: Tại sao cần calibration?
A: NIR và thermal có FOV khác, resolution khác, và mount offset vật lý

Q: Laplacian pyramid fusion vs linear blend — chọn cái nào và tại sao?
A: Linear blend (<3ms) vì Laplacian pyramid >30ms — exceed budget RPi4

Q: fg_mask overlay trong fusion làm gì?
A: Chỉ overlay thermal HỢP với pixel có foreground (người/vật nóng)
   Background: chỉ dùng NIR (bảo toàn texture)

Q: fusion_warp_work_scale = 0.75 tiết kiệm gì?
A: Warp tại 480×360 thay 640×480 → buffer nhỏ hơn → ~15ms saved
```

### 🤖 Machine Learning
```
Q: Tại sao RF phù hợp hơn MobileNet-v2 cho RPi4?
A: RF: ~7ms inference, ~1.5MB, không cần GPU
   MobileNet-v2: ~80ms inference → vượt 50ms budget

Q: Isotonic calibration giải quyết vấn đề gì?
A: RF raw probabilities thường miscalibrated (overconfident near 0,1)
   Isotonic regression fit monotone mapping p_raw → p_cal

Q: ECE < 0.05 có nghĩa gì?
A: Expected Calibration Error thấp → probabilities well-calibrated
   "95% confident" thực sự đúng ~95% lần

Q: τ₁ = 0.62 dùng để làm gì?
A: Threshold abstention: nếu RF confidence < 0.62 → skip ML, dùng rule-based

Q: Tại sao "illumination-primary" trong compositor?
A: Night/day illumination ổn định hơn weather conditions
   → khi biết "đêm", không nhảy sang "fog mode" chỉ vì 1 frame phát hiện sương

Q: N_confirm = 3 trong Schmitt trigger nghĩa là gì?
A: Class mới phải giữ nguyên ≥ 3 consecutive frames để commit state change
   → tránh single-frame noise làm flip ENV class
```

### 📈 Evaluation
```
Q: Macro F1 night = 0.9835 nghĩa là gì?
A: F1 score trung bình cho night classes = 0.9835/1.0 = rất tốt
   Hầu như không miss classify đêm thành ngày hay sương mù

Q: Abstention rate = 12.78% nghĩa là gì?
A: 12.78% frames, ML confidence < τ₁ → không predict, dùng rule-based
   Acceptable: rule-based fallback đủ reliable

Q: Tại sao offline IQA ≠ live behavior?
A: Offline: still images, EMA không có history → cold-start
   Live: EMA đã warm up, temporal features có giá trị thật

Q: "Domain gap" trong context này là gì?
A: Training data = visible-light images
   Deployment = NIR camera images (khác statistics)
   → potential accuracy drop chưa được measured

Q: Tại sao BRISQUE không dùng làm primary IQA?
A: BRISQUE trained on natural visible-light images
   NIR night violates assumptions: nén dynamic range, non-Gaussian noise
```

---

## 6.3 Câu hỏi Thách thức (Advanced)

### Level 2 — Phân tích Trade-off
```
1. "Nếu tăng 3DNR α từ 0.65 lên 0.90, hệ thống thay đổi thế nào? 
    Lợi gì? Hại gì?"

2. "Tại sao không dùng CNN để classify ENV thay vì RF? 
    Điều kiện nào thì CNN có thể phù hợp?"

3. "Bucket F (transition) tốn chi phí gấp đôi (run A + C). 
    Có cách nào khác handle transition không tốn kém như vậy?"

4. "Để cải thiện từ ~48ms xuống 40ms, bạn sẽ tối ưu stage nào trước?
    Hint: xem stage timing table trong HANDOFF_05 — dominant cost là gì?"

5. "fusion_warp_work_scale = 0.75 tiết kiệm ~15ms nhưng giảm resolution.
    Làm thế nào quantify được chất lượng giảm bao nhiêu?"
```

### Level 3 — Thiết kế
```
6. "Queue maxsize=2 cho ML thread — nếu đổi thành maxsize=5 thì sao?
    Nếu maxsize=1 thì sao?"

7. "E1 anomaly detector dùng threshold z_thresh=3.5. 
    Nếu tăng lên 5.0: false positive giảm nhưng detection giảm không?"

8. "Tại sao không dùng thermal features trong RF classifier?
    Nếu add 2-3 thermal features vào model, cần thay đổi gì?"

9. "Bạn sẽ thiết kế labeling pipeline cho E1 như thế nào để 
    có thể tính precision/recall?"

10. "Nếu KAIST multispectral pedestrian dataset có aligned NIR+thermal,
     bạn sẽ dùng nó cho training RF như thế nào?"
```

---

## 6.4 Ôn tập Nhanh — Mind Map

```
SmartBinocular
│
├── PHẦN CỨNG
│   ├── RPi4B (CPU only, NEON SIMD)
│   ├── IMX290 NIR (640×480, 60fps, CSI-2)
│   └── MI48 Thermal (80×62, 9fps, SPI)
│
├── 3 CHẾ ĐỘ
│   ├── Mode 1 — NIR only
│   ├── Mode 2 — Thermal only
│   └── Mode 3 — Fusion (NIR + Thermal)
│
├── NIR PIPELINE (6 Buckets)
│   ├── A — HybridNIREnhancer (night) — 2.89ms host
│   ├── B — CLAHE single-pass (pitch black) — 1.71ms host
│   ├── C — Anti-glare / tone mapping — 2.01ms host
│   ├── D — DCP lite (fog) — 0.88ms host
│   ├── E — Temporal median (rain) — 1.30ms host
│   └── F — Alpha blend transition
│
├── THERMAL PIPELINE
│   ├── 3DNR EMA (α=0.65)
│   ├── Kalman BG (Q=0.5, R=4.0)
│   ├── AGC + Edge + Colormap (display)
│   └── MAD anomaly E1
│
├── FUSION
│   ├── Homography H alignment
│   └── Linear blend (α=0.55, fg_mask mode)
│
├── ML PIPELINE
│   ├── 12 optical features
│   ├── Random Forest (200 trees)
│   ├── Isotonic calibration (ECE<0.05)
│   ├── EMA posterior (α=0.55)
│   ├── Schmitt hysteresis (N=3)
│   └── Background thread (queue=2)
│
└── KẾT QUẢ (RPi4 field sessions, 51,746 frames)
    ├── NFR-P1: Fusion ≤50ms — p50 = 47.8ms ✅ MET
    ├── NFR-P2: NIR-only — p50 = 14.3ms ✅ MET
    ├── NFR-A1: Balanced acc = 0.741 ✅ MET
    ├── NFR-A2: Night F1 = 0.984 ✅ MET
    ├── FPS mean 16.9, CV 17% ✅ Stable
    ├── Q1: Fusion α=0.55 optimal (proxy) ✅
    ├── Q2: Bucket dispatch vs static ✅ Proven
    └── Q3: E1 indicator only (null result)
```

---

## 6.5 Các nguồn tham khảo quan trọng (IEEE style)

Khi Agent giải thích lý thuyết, có thể trích dẫn:

| Thuật toán | Tác giả | Ref | Năm |
|-----------|---------|-----|-----|
| CLAHE | Zuiderveld | [15] | 1994 |
| Dark Channel Prior | He, Sun, Tang | [13][36][37] | 2009/2011 |
| Bright/Dark Channel Night | Shi et al. | [12] | 2018 |
| Guided Filter | He, Sun, Tang | [14] | 2010 |
| Kalman Filter | Kalman R.E. | [11] | 1960 |
| MAD robust outlier | Leys et al. | [67] | 2013 |
| Random Forest | Breiman | [63] | 2001 |
| Isotonic calibration | Niculescu-Mizil | [66] | 2005 |
| Lucas-Kanade flow | Lucas, Kanade | [59] | 1981 |
| Schmitt trigger | Schmitt O.H. | [61] | 1938 |
| BRISQUE | Mittal et al. | [69] | 2012 |

---

## 6.6 Câu hỏi Kiểm tra Cuối khóa

```
1. Vẽ sơ đồ pipeline từ sensor capture đến cv.imshow(), 
   liệt kê 15 bước theo thứ tự.

2. Giải thích tại sao NIR bucket (Bước 3) chạy trước ENV (Bước 7).

3. So sánh Bucket A và Bucket D về: 
   algorithm, resolution, guard conditions, và latency.

4. Thesis ghi NFR-P1 "Met" với p50 ≈ 47.8ms trên RPi4.
   Tại sao đây là "design estimate" chứ không phải "hard contractual requirement"?
   Heavy thermal throttling (>80°C) ảnh hưởng thế nào?

5. Mô tả đầy đủ ML pipeline: từ feature extraction → RF predict 
   → calibration → compositor → ENV class.

6. Giải thích 3 yếu tố ngăn ML classifier oscillate.

7. Thermal foreground mask được tạo ra như thế nào 
   và dùng để làm gì trong fusion?

8. Tại sao không thể dùng BRISQUE để đánh giá NIR night quality?
   Metric nào phù hợp hơn?

9. Liệt kê 5 tham số UNVERIFIED và giải thích 
   tại sao không verify được.

10. Nếu system deploy ra thực địa với RPi4, 
    3 điều gì cần validate nhất?
```

---

*Bộ handoff files hoàn chỉnh — sẵn sàng upload lên NotebookLM.*
