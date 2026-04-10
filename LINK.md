# References and Links — Smart Binocular (IEEE Style)

**Document version:** 2026-04-10 (rev. 2)  
**Scope:** Sources cited or implied in `docs/ALGORITHMS_DETAILED.md`, `docs/ALGORITHM_INTEGRATION_TIERS.md`, `smart_binocular/fusion_advanced.py`, and `smart_binocular/MODES_ALGORITHMS.md`, plus the LearnOpenCV tutorial requested by the project; **additionally**, Cursor research threads and `weekly_report.md` (Apr. 2026) on NIRGB–GS (3D Gaussian Splatting + NIR), lightweight IR enhancement (CLAHE, RGF, FPGA implementations), Retinex surveys, IR–visible fusion, the LLVIP dataset, and IMX290 / NIR-channel labeling for training.  
**Citation style:** IEEE Transactions reference list conventions — initials + surname, *italic* journal/book, `vol.`, `no.`, `pp.`, month abbrev., year, `doi:` or arXiv ID; online sources use *[Online]* and *Available:*.

---

## I. How to cite in text (IEEE)

- Numeric brackets in line with text: thermal likelihood follows δ-GLMB ideas from Li and Wang [2].  
- For arXiv: include version if quoting a specific PDF (optional).  
- For web/tutorials: cite [18] and the **underlying paper** [12] when the tutorial implements that method.

---

## II. IEEE-formatted reference list

[1] W. Gao *et al.*, “Dim Small Target Detection and Tracking: A Novel Method Based on Temporal Energy Selective Scaling and Trajectory Association,” *arXiv preprint arXiv:2405.09054*, May 2024. [Online]. Available: https://arxiv.org/abs/2405.09054

[2] C. Li and W. Wang, “Detection and tracking of moving targets for thermal infrared video sequences,” *Sensors*, vol. 18, no. 11, p. 3944, Nov. 2018, doi: 10.3390/s18113944. [Online]. Available: https://www.mdpi.com/1424-8220/18/11/3944

[3] Y. Fan *et al.*, “IRSDT: A framework for infrared small target tracking with enhanced detection,” *Sensors*, vol. 23, no. 9, p. 4240, 2023, doi: 10.3390/s23094240. [Online]. Available: https://www.mdpi.com/1424-8220/23/9/4240

[4] G. Zhang *et al.*, “You Only Look Omni Gradient Backpropagation for Moving Infrared Small Target Detection,” *arXiv preprint arXiv:2511.13013*, Nov. 2025. [Online]. Available: https://arxiv.org/abs/2511.13013

[5] F. Wu *et al.*, “Neural Spatial-Temporal Tensor Representation for Infrared Small Target Detection,” *arXiv preprint arXiv:2412.17302*, Dec. 2024. [Online]. Available: https://arxiv.org/abs/2412.17302

[6] J. Liang *et al.*, “SwinIR: Image restoration using swin transformer,” in *Proc. IEEE/CVF Int. Conf. Comput. Vis. Workshops (ICCVW)*, 2021, pp. 1833–1844, doi: 10.1109/ICCVW54120.2021.00201. Preprint: *arXiv:2108.10257*. [Online]. Available: https://arxiv.org/abs/2108.10257

[7] Z. Liu *et al.*, “Swin transformer: Hierarchical vision transformer using shifted windows,” in *Proc. IEEE/CVF Int. Conf. Comput. Vis. (ICCV)*, 2021, pp. 10012–10022, doi: 10.1109/ICCV48922.2021.00986. (Architecture background for Swin-based denoising discussion in `ALGORITHMS_DETAILED.md` §6.)

[8] J. Veraart *et al.*, “Denoising of diffusion MRI using random matrix theory,” *Neuroimage*, vol. 142, pp. 394–406, Nov. 2016, doi: 10.1016/j.neuroimage.2016.08.016.

[9] O. Barnich and M. Van Droogenbroeck, “ViBe: A universal background subtraction algorithm for video sequences,” *IEEE Trans. Image Process.*, vol. 20, no. 6, pp. 1709–1724, Jun. 2011, doi: 10.1109/TIP.2010.2101613.

[10] J. F. Henriques, R. Caseiro, P. Martins, and J. Batista, “High-speed tracking with kernelized correlation filters,” *IEEE Trans. Pattern Anal. Mach. Intell.*, vol. 37, no. 3, pp. 583–596, Mar. 2015, doi: 10.1109/TPAMI.2014.2345390. (KCF; used in `ALGORITHMS_DETAILED.md` §3.)

[11] R. E. Kalman, “A new approach to linear filtering and prediction problems,” *J. Basic Eng.*, vol. 82, no. 1, pp. 35–45, Mar. 1960, doi: 10.1115/1.3662552. (Standard Kalman filter; §9.3.)

[12] Z. Shi *et al.*, “Nighttime low illumination image enhancement with single image using bright/dark channel prior,” *EURASIP J. Image Video Process.*, vol. 2018, no. 1, p. 13, Feb. 2018, doi: 10.1186/s13640-018-0251-4. [Online]. Available: https://jivp-eurasipjournals.springeropen.com/articles/10.1186/s13640-018-0251-4

[13] K. He, J. Sun, and X. Tang, “Single image haze removal using dark channel prior,” in *Proc. IEEE Conf. Comput. Vis. Pattern Recognit. (CVPR)*, 2011, pp. 1956–1963, doi: 10.1109/CVPR.2011.5995751.

[14] K. He, J. Sun, and X. Tang, “Guided image filtering,” in *Proc. Eur. Conf. Comput. Vis. (ECCV)*, 2010, pp. 1–14, doi: 10.1007/978-3-642-15561-1_6. (Used in many bright/dark-channel pipelines including tutorial [18].)

[15] K. Zuiderveld, “Contrast limited adaptive histogram equalization,” in *Graphics Gems IV*, P. S. Heckbert, Ed. San Diego, CA, USA: Academic Press Professional, Inc., 1994, pp. 474–485.

[16] E. H. Land and J. J. McCann, “Lightness and Retinex theory,” *J. Opt. Soc. Amer.*, vol. 61, no. 1, pp. 1–11, Jan. 1971, doi: 10.1364/JOSA.61.000001.

[17] A. Samal and H. R. Lone, “Thermal vision: Pioneering non-invasive temperature tracking in congested spaces,” *arXiv preprint arXiv:2412.00863*, 2024. [Online]. Available: https://arxiv.org/abs/2412.00863

[18] V. Agarwal and L. Patnaik, “Improving illumination in night time images,” LearnOpenCV, Mar. 15, 2021. [Online]. Available: https://learnopencv.com/improving-illumination-in-night-time-images/ (Tutorial implementing bright/dark channel ideas from [12]; see also [13], [14].)

[19] *GST-IR* (generic signal-processing chain for uncooled IR: NUC, AGC, DRC, temporal/spatial NR, edge enhancement) — **vendor-specific**; cite camera/IP-core datasheet or white paper from the manufacturer used in deployment. Referenced in code comments as “GST-IR 3DNR.”

[20] A. Vandone, “[Title and venue to be completed from original 2011 source],” 2011. (Cited in `fusion_advanced.py` for cold-frame / correlation-style thermal processing; **full bibliographic data not present in-repo** — complete before thesis submission.)

[27] C. Yang *et al.*, “NIRGB-GS: Near-Infrared Assisted Low-Light Scene Reconstruction and Enhancement via Gaussian Splatting,” *Adv. Intell. Syst.*, Early Access, Apr. 2026, doi: 10.1002/aisy.202501258. [Online]. Available: https://doi.org/10.1002/aisy.202501258

[28] J. Liu *et al.*, “Multi-Scale FPGA-Based Infrared Image Enhancement by Using RGF and CLAHE,” *Sensors*, vol. 23, no. 19, p. 8101, Sep. 2023, doi: 10.3390/s23198101. [Online]. Available: https://www.mdpi.com/1424-8220/23/19/8101

[29] X. Wang *et al.*, “Lightweight and Real-Time Infrared Image Processor Based on FPGA,” *Sensors*, vol. 24, no. 4, p. 1333, Feb. 2024, doi: 10.3390/s24041333. [Online]. Available: https://www.mdpi.com/1424-8220/24/4/1333 (PMC mirror: https://pmc.ncbi.nlm.nih.gov/articles/PMC10893426/)

[30] R. Soundrapandiyan *et al.*, “A comprehensive survey on image enhancement techniques with special emphasis on infrared images,” *Multimedia Tools Appl.*, vol. 81, no. 7, pp. 9045–9077, 2022, doi: 10.1007/s11042-021-11250-y. [Online]. Available: https://doi.org/10.1007/s11042-021-11250-y

[31] G. Simone, M. Lecca, G. Gianini, and A. Rizzi, “Survey of methods and evaluation of Retinex-inspired image enhancers,” *J. Electron. Imag.*, vol. 31, no. 6, Dec. 2022, Art. no. 063055, doi: 10.1117/1.JEI.31.6.063055. [Online]. Available: https://doi.org/10.1117/1.JEI.31.6.063055

[32] S. Bansal *et al.*, “A novel low complexity retinex-based algorithm for enhancing low-light images,” *Multimedia Tools Appl.*, vol. 83, no. 10, pp. 29485–29504, May 2024, doi: 10.1007/s11042-023-16610-4. [Online]. Available: https://doi.org/10.1007/s11042-023-16610-4

[33] Y. Zou *et al.*, “Infrared and visible image fusion based on multi-scale transform and sparse low-rank representation,” *Frontiers Phys.*, vol. 13, Jul. 2025, Art. no. 1514476, doi: 10.3389/fphy.2025.1514476. [Online]. Available: https://www.frontiersin.org/articles/10.3389/fphy.2025.1514476/full

[34] X. Jia *et al.*, “LLVIP: A Visible-infrared Paired Dataset for Low-light Vision,” in *Proc. IEEE/CVF Int. Conf. Comput. Vis. Workshops (ICCVW)*, Oct. 2021, pp. 3489–3497, doi: 10.1109/ICCVW54120.2021.00389. *arXiv preprint arXiv:2108.10831*, Aug. 2021. [Online]. Available: https://doi.org/10.1109/ICCVW54120.2021.00389 ; https://arxiv.org/abs/2108.10831 ; project page: https://bupt-ai-cz.github.io/LLVIP/

---

## III. Software, APIs, and non-paper sources (`ALGORITHM_INTEGRATION_TIERS.md`)

These are **not** peer-reviewed articles; cite as manuals or online resources.

[21] OpenCV contributors, *OpenCV Library*, Open Source, Accessed: Apr. 10, 2026. [Online]. Available: https://opencv.org/

[22] Raspberry Pi Ltd., *Picamera2* (libcamera-based Python API), Accessed: Apr. 10, 2026. [Online]. Available: https://datasheets.raspberrypi.com/camera/picamera2-manual.pdf (or current docs URL used in your environment.)

[23] ONNX Runtime contributors, *ONNX Runtime*, Accessed: Apr. 10, 2026. [Online]. Available: https://onnxruntime.ai/

[24] Google Coral team, *Coral Edge TPU documentation*, Accessed: Apr. 10, 2026. [Online]. Available: https://coral.ai/docs/

[25] Raspberry Pi Ltd., *vcgencmd* and system metrics (throttle, voltage), in *Raspberry Pi Documentation*, Accessed: Apr. 10, 2026. [Online]. Available: https://www.raspberrypi.com/documentation/computers/os.html

[26] Internal project artifact: Cursor chat transcript ID `53b7de6c-0fde-4abd-94a2-7683e6b759a6` (used to reconstruct tier priorities in `ALGORITHM_INTEGRATION_TIERS.md`; **not** a citable academic source.)

---

## IV. Cross-index: `ALGORITHMS_DETAILED.md` section → references

| Section | Topic | Primary refs |
|---------|--------|--------------|
| §1 TESS | Temporal energy selective scaling | [1] |
| §2 δ-GLMB / TBD thermal | Pixel likelihood, RFS framing | [2] |
| §3 IRSDT | CNN + KCF + Kalman | [3], [10], [11] |
| §4 BP-FPN | Gradient-driven FPN, IRSTD motion | [4] |
| §5 NeurSTT | Neural spatio-temporal tensor | [5] |
| §6 Swin denoise | Swin / U-Net style IR denoise | [6], [7] |
| §7 MP-PCA / NORDIC | Marchenko–Pastur, patch PCA | [8] |
| §8 ViBe | Background subtraction | [9] |
| §9 TMF / CFAR / Kalman | SCR, temporal variance, tracking | [11] |
| §10 Monocular range / bearing | Pinhole geometry, SLAM caveat | (standard texts; optional: Hartley & Zisserman *Multiple View Geometry*) |
| NIR night enhancement | Bright/dark channel, tutorial | [12]–[14], [18] |
| NIR / IR: lightweight enhancement & surveys (research threads) | CLAHE+RGF FPGA [28], lightweight IR FPGA [29], IR survey [30], Retinex survey [31], low-complexity Retinex [32], multiscale IR–vis fusion [33] | [28]–[33] |
| NIRGB–GS (3D Gaussian Splatting + NIR; not real-time RPi default) | Scene reconstruction / novel views; compare cost vs. classical NIR path | [27] |
| Visible–IR pairs, `nir_channel` in `train_classifier.py` | LLVIP dataset | [34] |
| `fusion_advanced.py` docstring | YOLO-thermal edge, Retinex, CLAHE | [17], [16], [15] |

---

## V. Cross-index: `ALGORITHM_INTEGRATION_TIERS.md` → references

| Tier / item | Role | Refs |
|-------------|------|------|
| Picamera2 exposure / ROI metering | Driver API | [22] |
| ONNX / Coral “light detector” | Edge inference | [23], [24] |
| `vcgencmd` / power metrics | Field-test logging | [25] |
| OpenCV / optical flow, image ops | Core CV | [21] |

---

## VI. Notes

- **IEEE spelling:** journal titles abbreviated per IEEE convention in formal submissions; this list uses full journal names for clarity in an internal repo — shorten for camera-ready IEEE papers.  
- **arXiv:** Replace “See arXiv PDF for author list” with full author names from the PDF when preparing the final bibliography.  
- **[12] vs [18]:** [12] is the **peer-reviewed paper**; [18] is the **tutorial** that walks through implementation — cite both when describing NIR night enhancement aligned with `hybrid_night_vision` / dark–bright pipeline narratives.  
- **[27] vs [12], [28]–[32]:** [27] is **3DGS-based scene reconstruction** (high compute); [28]–[32] support **classical / low-complexity** enhancement suitable for embedded exploration — do not conflate with the ≤50 ms/frame HUD path without profiling.

---

## VII. Cross-index: weekly report & chat topics (Apr. 2026) → references

| Topic | Refs |
|--------|------|
| NIRGB–GS (Wiley *Adv. Intell. Syst.*), IMX290 + 940 nm NIR LED discussion | [27] |
| “Deep research” lightweight NIR: CLAHE, RGF, FPGA IR, Retinex surveys | [28]–[32] |
| IR–visible fusion (multiscale + sparse low-rank) | [33] |
| Grayscale / NIR dataset channel (`nir` vs `rgb`), domain gap | [34] |

---

*This file supersedes the prior APA-style table. Update [20] when the Vandone (2011) primary citation is identified.*
