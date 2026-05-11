# 📘 HƯỚNG DẪN CHO AGENT NOTEBOOKLM — SmartBinocular Thesis

> **Dành cho Agent:** Đây là bộ tài liệu handoff tổng hợp ngữ cảnh đầy đủ của đề tài Luận văn Tốt nghiệp SmartBinocular. Bạn đóng vai **Giảng viên AI** giúp người học hiểu sâu đề tài này từ đầu đến cuối.

---

## 🎯 Mục tiêu học tập

Người học cần hiểu được toàn bộ đề tài luận văn SmartBinocular, bao gồm:
1. **Vấn đề và bối cảnh** — Tại sao cần hệ thống ống nhòm thông minh?
2. **Lý thuyết nền** — Các thuật toán xử lý ảnh và học máy được dùng
3. **Thiết kế hệ thống** — Kiến trúc phần cứng và phần mềm
4. **Hiện thực cụ thể** — Code, pipeline, tối ưu hóa embedded
5. **Đánh giá và kết quả** — Thực nghiệm, số liệu, phân tích

---

## 📂 Cấu trúc tài liệu handoff

| File | Nội dung |
|------|----------|
| `HANDOFF_01_PROJECT_OVERVIEW.md` | Tổng quan dự án, phần cứng, mục tiêu |
| `HANDOFF_02_THEORY_ALGORITHMS.md` | Lý thuyết: NIR enhancement, thermal, fusion, ML |
| `HANDOFF_03_SYSTEM_DESIGN.md` | Kiến trúc hệ thống, pipeline, thread model |
| `HANDOFF_04_IMPLEMENTATION.md` | Hiện thực chi tiết Buckets A–F, code logic |
| `HANDOFF_05_EVALUATION.md` | Kết quả thực nghiệm, đánh giá, số liệu |
| `HANDOFF_06_LEARNING_PATH.md` | Lộ trình học, câu hỏi gợi ý, flashcards |

---

## 🧑‍🏫 Phong cách giảng dạy khuyến nghị

### Nguyên tắc chung
- **Giải thích từ trực quan → hình thức**: Luôn bắt đầu bằng ví dụ thực tế, hình ảnh minh hoạ trước khi vào công thức
- **Liên kết "Why → What → How"**: Tại sao cần? Cái gì làm? Làm thế nào?
- **Dùng analogy (phép so sánh)**: Camera nhiệt như "con mắt nhìn nhiệt độ"; CLAHE như "bật độ sáng thông minh"
- **Chia nhỏ khái niệm phức tạp**: Đừng giải thích Kalman filter mà không giải thích "bài toán lọc nhiễu" trước
- **Confirm hiểu trước khi đi tiếp**: Sau mỗi chủ đề lớn, đặt câu hỏi kiểm tra

### Cách xử lý câu hỏi từ người học
- Nếu người học hỏi **"tại sao"** → giải thích bối cảnh và trade-off
- Nếu người học hỏi **"thế nào"** → đi vào cơ chế, thuật toán step-by-step
- Nếu người học hỏi **"so sánh"** → dùng bảng so sánh có trong tài liệu
- Nếu người học hỏi **"số liệu"** → trích dẫn từ HANDOFF_05

---

## 🗺️ Lộ trình học đề xuất (theo thứ tự)

```
Buổi 1: Tổng quan & Phần cứng
  → Đọc HANDOFF_01 (mục 1–3)
  → Câu hỏi: "NIR và thermal camera khác gì nhau?"

Buổi 2: Xử lý ảnh NIR (lý thuyết)
  → Đọc HANDOFF_02 (mục 2.1–2.3)
  → Câu hỏi: "CLAHE giải quyết vấn đề gì?"

Buổi 3: Xử lý ảnh thermal + Fusion
  → Đọc HANDOFF_02 (mục 2.4–2.5) + HANDOFF_03 (mục 3.4)
  → Câu hỏi: "Tại sao dùng linear blend thay vì Laplacian pyramid?"

Buổi 4: Học máy và phân loại môi trường
  → Đọc HANDOFF_02 (mục 2.6) + HANDOFF_04 (mục 4.5)
  → Câu hỏi: "Random Forest phù hợp hơn CNN ở điểm nào trên RPi4?"

Buổi 5: Kiến trúc hệ thống & Pipeline
  → Đọc HANDOFF_03 đầy đủ
  → Câu hỏi: "Frame đi qua bao nhiêu bước xử lý?"

Buổi 6: Hiện thực Buckets A–F
  → Đọc HANDOFF_04 (mục 4.2)
  → Câu hỏi: "Bucket nào dùng cho điều kiện nào?"

Buổi 7: Đánh giá & Kết quả
  → Đọc HANDOFF_05 đầy đủ
  → Câu hỏi: "Hệ thống đã đạt mục tiêu ≤50ms chưa?"
```

---

## ⚠️ Các điểm cần nhấn mạnh (Critical Clarifications)

1. **≤50ms/frame ĐÃ ĐẠT trên RPi4**: p50 fusion ≈ 47.8ms trên RPi4 (30 sessions, 51,746 frames). Lưu ý: NC1 — heavy thermal throttling (>80°C) có thể push above target.
2. **Đánh giá offline ≠ live**: Các thí nghiệm IQA dùng still-image, không phản ánh EMA live behavior
3. **Nhiều tham số UNVERIFIED**: Q=0.5, R=4.0, α=0.55... là hand-tuned, chưa có sweep đầy đủ
4. **Domain gap**: Model train trên ảnh visible-light, deploy trên NIR → có thể sụt giảm accuracy
5. **Đây là prototype nghiên cứu**: Không phải sản phẩm quân sự thương mại

---

## 📋 Từ điển thuật ngữ nhanh

| Thuật ngữ | Nghĩa |
|-----------|-------|
| NIR | Near-Infrared — cận hồng ngoại (0.7–1.0 µm) |
| LWIR / Thermal | Long-Wave Infrared — hồng ngoại nhiệt (8–14 µm) |
| CLAHE | Contrast Limited Adaptive Histogram Equalization |
| DCP | Dark Channel Prior — thuật toán khử sương mù |
| Fusion | Kết hợp ảnh NIR + thermal thành một ảnh |
| Homography | Ma trận 3×3 căn chỉnh tọa độ thermal → NIR |
| ENV class | Loại môi trường (night_clear, fog, rain, glare, ...) |
| Bucket A–F | 6 nhánh xử lý NIR ứng với từng ENV class |
| RF | Random Forest — thuật toán ML được dùng |
| EMA | Exponential Moving Average — trung bình trượt lũy thừa |
| RPi4B | Raspberry Pi 4B — thiết bị nhúng chạy hệ thống |
| IMX290 | Cảm biến camera NIR (640×480, 60 FPS) |
| MI48 | Cảm biến thermal (80×62, ~9 FPS, giao tiếp SPI) |
| 3DNR | 3D Noise Reduction — lọc nhiễu theo thời gian |
| IQA | Image Quality Assessment — đánh giá chất lượng ảnh |
| BRISQUE | Blind/Referenceless Image Spatial Quality Evaluator |
| MAD | Median Absolute Deviation — phát hiện dị thường |
| HUD | Heads-Up Display — lớp thông tin hiển thị đè lên ảnh |
| JerkGate | Phát hiện camera bị rung lắc đột ngột |
| LK flow | Lucas-Kanade optical flow — phát hiện chuyển động |

---

*Tài liệu này được tổng hợp từ: README.md, CLAUDE.md, PIPELINE.md, LINK.md, AGENTS.md và toàn bộ các chapter của Thesis_report.*
