# Thesis Open Questions — Frozen Scope

**Version:** 1.0 — 2026-04-27  
**Status:** Frozen. These three questions define the measurable thesis claims. Do not add questions
after Phase 1 begins without updating the evidence register and re-aligning the evaluation protocol.

Source: `docs/THESIS_MENTOR_REVIEW_SYNTHESIS.md` §A (executive summary gaps).

---

## Q1 — Does fused display improve a defined task over NIR-only?

**Claim under investigation:** The NIR + thermal fusion composite (`mode = "fusion"`) produces
better task performance than NIR-alone (`mode = "nir"`) on a specified detection or recognition task.

**Why it matters:** `fusion_alpha = 0` is **not** a valid NIR-only baseline — fusion arithmetic
still runs and `fusion_alpha_boost` presets can shift the alpha at runtime. The correct ablation
arm is `--mode nir` (`main.py:1283–1315`), which bypasses the entire fusion composite block.

**Measurement protocol (Phase 5.1):**
- Pick one defined task on held-out scenes (e.g. E1 anomaly detections per minute, or a
  50-frame hand-labeled detection set).
- Run the same recorded sequence twice: `--mode fusion` and `--mode nir`, with the same
  `pipeline_config_sha256` to ensure identical configuration.
- Report per-task metric + `stage_timing_ms` deltas.

**Defensible null result:** "Fusion adds thermal overlay at a latency cost of X ms with no
measurable detection improvement on the test set" is a valid thesis contribution, provided
the test protocol is defined and the measurement is honest.

---

## Q2 — Does A–F bucket dispatch improve quality over a fixed single path?

**Claim under investigation:** ENV-class-driven optical bucket selection (A–F dispatch via
`OPTICAL_BUCKET_DISPATCH`) produces better NIR image quality or pipeline efficiency than routing
all frames through a single fixed bucket (e.g. Bucket A for all ENV classes).

**Measurement protocol (Phase 5.2):**
- Add `BUCKET_OVERRIDE` env var honored at `nir_pipeline.py:resolve_optical_bucket` (or equivalent
  config key in `RPI_THROUGHPUT_MAX_DEFAULTS`).
- Lock all frames to Bucket A; re-run the same recording.
- Compare: offline IQA metrics from `tools/batch_nir_enhancer.py` (stratified by ENV class) +
  ML confidence stability + `nir_bucket` stage timing mean and σ.

**Non-claim:** This does not claim optimal bucket parameters per ENV class — only that dispatch
outperforms or matches a fixed Bucket A path on the current thresholds.

---

## Q3 — Is E1 a validated detector, or an anomaly indicator?

**Claim under investigation:** The MAD-based thermal anomaly detector (`thermal_pipeline.py:
ThermalMADAnomalyDetector`) produces E1 alerts with measurable precision/recall on a ground-truth
labeled set.

**Decision gate (Phase 5.3):**
- If ≥50 labeled frames of `fusion_captures/` are hand-annotated: compute precision/recall vs
  MAD detector output → defensible detection claim.
- If labeling is not feasible before defense: demote E1 to "anomaly indicator, not validated
  detector" in the thesis. This is the explicit fallback — do not claim detection performance
  without labels.

**Minimum defensible framing (fallback):** "E1 outputs a thermal anomaly score; the MAD 0.6745
constant and z-threshold 3.5 are from [67] Leys 2013; no precision/recall evaluation was
performed on this dataset." This is honest and citable.

---

## What this thesis does NOT claim

*(Pre-registered non-claims — see also `docs/eval/manifest_schema.md`)*

1. **≤50 ms/frame steady-state.** Measured `fusion_composite` p50 ≈ 72 ms (Mac host) and mean
   ~6.3 FPS (RPi4, `session_20260425-211623.json`). The thesis frames this as "optimization target
   not yet met" and presents Phase 2 post-optimization measurements.

2. **Optimal CLAHE clip per bucket.** Bucket B sweep (Phase 3.5) gives evidence for the range
   [0.5, 8.0]; it does not claim the chosen value minimizes a ground-truth perceptual metric.

3. **Multi-scale fusion parity.** The pipeline uses `addWeighted` scalar blend — a known
   simplification of [65] Raskar pyramid fusion (explicitly documented in §C.3 of the evidence
   register).

4. **BRISQUE as a primary IQA metric.** BRISQUE assumes natural image statistics; NIR night
   imagery violates those assumptions (Risk R1 in `docs/OFFLINE_IQA_EVALUATION_AGENT_SYNTHESIS.md`).
   BRISQUE is logged as an exploratory column only.

5. **HybridNIREnhancer quality on still images equals in-pipeline behavior.** The batch tool uses
   `update_rate=1` and `reset()` per image — a "still_image_cold_start_mode" that does not
   replicate temporal EMA state from live video.
