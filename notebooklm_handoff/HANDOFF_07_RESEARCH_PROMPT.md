# SmartBinocular — Research Agent Prompt

**Vai trò:** Bạn là Research Agent về Computer Vision + Embedded Systems. Đọc các bài báo gốc bên dưới, tổng hợp contribution chính, phương pháp, hạn chế, và cách SmartBinocular adapt lại. Luôn liên kết paper với Bucket/Module cụ thể trong pipeline.

**Format output mỗi paper:** `[XX] Tên | Core idea | Adaptation trong SmartBinocular | Câu hỏi kiểm tra`

---

## TIER 1 — CORE (đọc kỹ toàn bộ)

**NIR Enhancement — Bucket A**
- [12] Shi et al. *EURASIP 2018* — Bright/Dark Channel Night: https://jivp-eurasipjournals.springeropen.com/articles/10.1186/s13640-018-0251-4 → Foundation HybridNIREnhancer. Hiểu: (1) Bright channel prior khác dark channel thế nào? (2) Weight map kết hợp 2 channel ra sao? → Dự án: green channel làm NIR proxy, 320×240, bỏ soft-matting.
- [13][36][37] He, Sun, Tang *CVPR 2009 / TPAMI 2011* — Dark Channel Prior: https://doi.org/10.1109/CVPR.2009.5206515 | https://doi.org/10.1109/TPAMI.2011.195 → Foundation Bucket A + Bucket D. Hiểu: scattering model I=J·t+A(1−t); tại sao dark channel ≈ 0 ở outdoor; failure mode với ảnh đêm tối → Bucket D: 160×120 proxy, ω=0.85, early-exit guard khi mean<0.18.
- [14] He et al. *ECCV 2010* — Guided Image Filtering: doi:10.1007/978-3-642-15561-1_6 → Edge-preserving smoothing dùng thermal làm guide. Hiểu: linear model q=aI+b; tại sao guided filter preserve edges tốt hơn bilateral?
- [15] Zuiderveld *Graphics Gems IV 1994* — CLAHE → Dùng trong Bucket A, B. Hiểu: clip limit redistributes histogram thế nào; tile size trade-off; bilinear interpolation tránh block artifacts.
- [38] Tarel & Hautière *ICCV 2009* — Fast Visibility Restoration: https://doi.org/10.1109/ICCV.2009.5459251 → Alternative dehazing context cho Bucket D.

**Thermal Processing**
- [11] Kalman *J. Basic Eng. 1960* + [73] Welch & Bishop *Tutorial 2006*: https://www.cs.unc.edu/~welch/media/pdf/kalman_intro.pdf → KalmanThermalBackground (Q=0.5, R=4.0, P₀=100). Hiểu: Q vs R ratio ý nghĩa gì; tại sao P₀ cao giúp converge nhanh; với MI48 noise ~±2°C, R=4.0 hợp lý vì sao?
- [67] Leys et al. *J. Exp. Social Psych. 2013* — MAD Outlier Detection: doi:10.1016/j.jesp.2013.03.013 → E1 anomaly detector, constant 0.6745. Hiểu: tại sao MAD robust hơn std dev; 0.6745 = Φ⁻¹(0.75) từ đâu; threshold 3.5 nghĩa gì thống kê?

**Machine Learning Pipeline**
- [63] Breiman *Mach. Learn. 2001* — Random Forests: https://doi.org/10.1023/A:1010933404324 → ENV classifier 9 classes. Hiểu: bagging + random feature selection tại sao cộng hưởng tốt; OOB error; Gini importance cho feature selection.
- [66] Niculescu-Mizil & Caruana *ICML 2005* — Probability Calibration → Justify isotonic calibration. Hiểu: tại sao RF overconfident near 0/1; isotonic regression là monotone non-decreasing mapping; ECE < 0.05 đọc thế nào.
- [74] scikit-learn — Calibration docs: https://scikit-learn.org/stable/modules/calibration.html → CalibratedClassifierCV(method='isotonic', cv='prefit').
- [61] Schmitt *J. Sci. Instrum. 1938* — Schmitt Trigger: doi:10.1088/0950-7671/15/1/305 → Hysteresis FSM N_confirm=3. Hiểu: upper/lower threshold tạo hysteresis zone ngăn oscillation.

**Fusion**
- [65] Raskar et al. *NPAR 2004* — Image Fusion: https://doi.org/10.1145/987657.987669 → Linear alpha blend foundation; explicit gap vs Laplacian pyramid.
- [33] Zou et al. *Frontiers Phys. 2025* — Multi-scale Sparse Fusion: https://www.frontiersin.org/articles/10.3389/fphy.2025.1514476/full → State-of-art contrast; tại sao không dùng trên RPi4?

---

## TIER 2 — IMPORTANT (abstract + methodology)

- [43] Reinhard et al. *ACM TOG 2002* Tone mapping: https://doi.org/10.1145/566654.566575 → Bucket C anti-glare context.
- [48] Kang et al. *IEEE TIP 2012* Rain removal: https://doi.org/10.1109/TIP.2011.2179070 → Bucket E temporal median alternative.
- [59] Lucas & Kanade *1981* Optical Flow: https://www.ri.cmu.edu/pub_files/pub3/lucas_bruce_1981_2/lucas_bruce_1981_2.pdf → JerkGate + motion detection. Brightness constancy assumption; pyramidal LK.
- [69] Mittal et al. *IEEE TIP 2012* BRISQUE: doi:10.1109/TIP.2012.2214050 → Tại sao không phù hợp NIR night (violates natural image statistics).
- [77] Zhang et al. *AI Review 2025* IR-Visible Fusion Survey: https://doi.org/10.1007/s10462-025-11426-0 → Current landscape; embedded feasibility.
- [34] Jia et al. *ICCVW 2021* LLVIP Dataset: https://arxiv.org/abs/2108.10831 → 30,976 aligned NIR+thermal pairs; domain gap visible→NIR.
- [72] Hwang et al. *CVPR 2015* KAIST Pedestrian: doi:10.1109/CVPR.2015.7299082 → Future thermal classifier training benchmark.

---

## TIER 3 — CONTEXT (abstract only)

- [9] ViBe background subtraction (vs Kalman: memory-heavy, multi-sample) | [28] FPGA IR Enhancement: https://www.mdpi.com/1424-8220/23/19/8101 | [27] NIRGB-GS 3DGS: https://doi.org/10.1002/aisy.202501258 (out-of-scope RPi4) | [71] SMOTE class imbalance | [64] scikit-learn: https://jmlr.org/papers/v12/pedregosa11a.html

---

## 10 CÂU HỎI KIỂM TRA (tự trả lời sau khi đọc)

1. Tại sao dark channel của outdoor haze-free image ≈ 0? Breakdown thế nào với ảnh đêm?
2. Q=0.5 vs R=4.0 trong Kalman: ratio 0.125 nghĩa gì về trust measurement vs prediction?
3. Constant 0.6745 trong MAD đến từ đâu về mặt thống kê Gaussian?
4. Tại sao RF isotonic calibration cần "monotone non-decreasing" constraint?
5. Guided filter: tại sao linear model q=aI+b trong cửa sổ nhỏ đủ để preserve edges?
6. BRISQUE violates gì khi áp NIR night imagery? Metric nào phù hợp hơn?
7. Schmitt trigger: upper vs lower threshold tạo hysteresis ra sao — analogy với N_confirm=3?
8. Laplacian pyramid vs linear blend: frequency content khác nhau thế nào?
9. LK optical flow brightness constancy assumption bị vi phạm khi nào?
10. DCP ω=0.85 (không phải 1.0): giữ lại 15% haze có tác dụng perceptual gì?
