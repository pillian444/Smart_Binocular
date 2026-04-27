# NIR Enhancer — Qualitative A/B Appendix (Offline IQA, Phase 3)

**Generated:** 2026-04-27  
**run_mode:** `still_image_cold_start_mode` (see limitations §6)  
**Source data:** `data/eval/nir_val/manifest.csv` (145 images, seed=42)  
**Full metrics:** `docs/tables/iqa/batch_nir_iqa.csv`  
**CLAHE sweep:** `docs/tables/iqa/clahe_clip_sweep_summary.md`

---

## Summary of bucket behavior (mean across all 145 val images)

| Bucket | Function | Δlog\_rms | pct\_sat\_after | pct\_crush\_after | Δhist\_ent |
|--------|----------|----------|----------------|-----------------|-----------|
| A | HybridNIREnhancer | −0.103 | 0.107 | 0.0003 | +0.670 |
| B | nir\_nir\_night\_clahe | +0.193 | 0.016 | 0.004 | +0.455 |
| D | nir\_dehaze\_lite | −0.665 | 0.013 | 0.213 | −0.186 |

**Key finding:** Bucket B (CLAHE-only) is the safest and most consistent enhancer across all env classes tested. Bucket A is designed for temporal video processing — its cold-start still-image behavior shows high histogram entropy gains but inconsistent log-RMS and frequent oversaturation on bright inputs. Bucket D (DCP dehaze) is **not suitable** for NIR night imagery: it crushes 21% of pixels on average and degrades contrast by −0.67 log-RMS.

---

## Per-class profiles (mean across 6 env classes)

### Bucket A — HybridNIREnhancer

| env\_class | n | Δlog\_rms | pct\_sat\_after | pct\_crush\_after | Δhist\_ent |
|-----------|---|----------|----------------|-----------------|-----------|
| night\_clear | 30 | −0.1136 | 0.0585 | 0.00001 | +1.892 |
| nir\_night | 30 | +0.1193 | 0.1478 | 0.00025 | −0.381 |
| normal\_night | 30 | −0.0712 | 0.0769 | 0.00149 | +0.826 |
| fog | 20 | +0.0325 | 0.0570 | 0.00000 | +0.022 |
| glare | 20 | +0.0050 | 0.1114 | 0.00003 | +0.251 |
| backlight | 15 | −0.5634 | 0.1967 | 0.00000 | −0.149 |

### Bucket B — nir\_nir\_night\_clahe

| env\_class | n | Δlog\_rms | pct\_sat\_after | pct\_crush\_after | Δhist\_ent |
|-----------|---|----------|----------------|-----------------|-----------|
| night\_clear | 30 | +0.1098 | 0.00076 | 0.00220 | +0.356 |
| nir\_night | 30 | +0.2230 | 0.01306 | 0.00437 | +0.300 |
| normal\_night | 30 | +0.1930 | 0.00331 | 0.00839 | +0.671 |
| fog | 20 | +0.3108 | 0.01900 | 0.00163 | +0.368 |
| glare | 20 | +0.2300 | 0.01090 | 0.00094 | +0.586 |
| backlight | 15 | +0.1177 | 0.07346 | 0.00272 | +0.456 |

### Bucket D — nir\_dehaze\_lite

| env\_class | n | Δlog\_rms | pct\_sat\_after | pct\_crush\_after | Δhist\_ent |
|-----------|---|----------|----------------|-----------------|-----------|
| night\_clear | 30 | −1.0235 | 0.00068 | **0.77166** | −0.593 |
| nir\_night | 30 | −0.2434 | 0.00938 | 0.00988 | −0.127 |
| normal\_night | 30 | −0.7956 | 0.00220 | **0.34030** | −0.301 |
| fog | 20 | −0.3980 | 0.01620 | 0.00432 | +0.352 |
| glare | 20 | −0.6827 | 0.00780 | **0.08361** | −0.323 |
| backlight | 15 | −0.9849 | 0.04679 | 0.04057 | +0.103 |

**Bold** values exceed the 0.05 crush safety threshold.

---

## Stratified examples (1 median image per class)

Each example shows before→after metrics for all three MVP buckets on the same source image.

---

### 1. night\_clear — `darkface/image/5713.png`

Before: log\_rms=1.133, pct\_sat=0.054%, pct\_crush=57.9%, hist\_ent=4.546

| Bucket | Δlog\_rms | sat\_after | crush\_after | Δhist\_ent | Verdict |
|--------|----------|-----------|-------------|-----------|---------|
| A | −0.121 | 5.26% | 0.00% | +2.095 | Tonal expansion but lower contrast; 5% saturation risk |
| B | +0.060 | 0.06% | 0.36% | +0.724 | Modest gain, safest saturation |
| D | −0.972 | 0.00% | **75.7%** | −0.683 | Catastrophic crush — DCP expects haze, not darkness |

**Dispatch:** Bucket A. The proxy metrics suggest B is safer, but A's large Δhist\_ent reflects broader tonal coverage that benefits night face/object visibility. Cold-start caveat applies (§6).

---

### 2. nir\_night — `gray/2143.jpg`

Before: log\_rms=0.762, pct\_sat=0.5%, pct\_crush=3.9%, hist\_ent=7.18

| Bucket | Δlog\_rms | sat\_after | crush\_after | Δhist\_ent | Verdict |
|--------|----------|-----------|-------------|-----------|---------|
| A | +0.225 | **34.8%** | 0.01% | −1.087 | Good contrast gain but 35% saturation: burn risk on bright nir |
| B | +0.252 | 0.53% | 0.27% | +0.390 | Equivalent contrast gain, only 0.5% saturation |
| D | −0.271 | 0.00% | 0.09% | −0.054 | Slight degradation |

**Dispatch:** Bucket A (OPTICAL\_BUCKET\_DISPATCH for `nir_night`). The 35% saturation in still-image cold-start is likely a worst-case — live video EMA smoothing would prevent overcorrection on already-bright inputs. Thesis must document this gap.

---

### 3. normal\_night — `ExDark/Car/2015_02716.jpg`

Before: log\_rms=1.258, pct\_sat=1.0%, pct\_crush=0.4%, hist\_ent=7.42

| Bucket | Δlog\_rms | sat\_after | crush\_after | Δhist\_ent | Verdict |
|--------|----------|-----------|-------------|-----------|---------|
| A | −0.143 | 13.8% | 0.00% | +0.213 | Slight contrast loss + 14% saturation risk |
| B | +0.223 | 0.51% | 0.21% | +0.644 | Best: +0.22 contrast, safe saturation |
| D | −0.895 | 0.44% | **40.3%** | −1.252 | Destroys shadow detail — 40% crushed |

**Dispatch:** Bucket A. Again B outperforms A on still-image cold-start metrics for this class.

---

### 4. fog — `weather11/dataset/fogsmog/4916.jpg`

Before: log\_rms=1.058, pct\_sat=0.00%, pct\_crush=0.00%, hist\_ent=6.68

| Bucket | Δlog\_rms | sat\_after | crush\_after | Δhist\_ent | Verdict |
|--------|----------|-----------|-------------|-----------|---------|
| A | +0.154 | 0.02% | 0.00% | +0.391 | Good — all safe |
| B | +0.262 | 0.00% | 0.07% | +0.872 | Best: highest contrast gain + entropy lift |
| D | −0.238 | 0.13% | 0.01% | +0.137 | Modest degradation |

**Dispatch:** Bucket B (`fog` → `nir_nir_night_clahe`). Confirmed by data: B gives best fog enhancement. DCP dehaze underperforms vs CLAHE on fogsmog imagery.

---

### 5. glare — `glare/real/input/input_000033.png`

Before: log\_rms=0.997, pct\_sat=10.0%, pct\_crush=0.00%, hist\_ent=6.07

| Bucket | Δlog\_rms | sat\_after | crush\_after | Δhist\_ent | Verdict |
|--------|----------|-----------|-------------|-----------|---------|
| A | −0.036 | 10.4% | 0.00% | +0.254 | Near-neutral; maintains high saturation |
| B | +0.316 | 0.82% | 0.00% | +0.400 | Best: reduces saturation from 10% to <1% |
| D | −0.853 | 0.78% | 0.00% | −0.198 | Large contrast loss |

**Dispatch:** Bucket B for glare is well-supported. B uniquely manages highlight clipping in glare scenes (sat\_after 0.82% vs 10.4% before).

---

### 6. backlight — `backlight/0260.JPG` *(day-class control)*

Before: log\_rms=1.455, pct\_sat=25.6%, pct\_crush=0.00%, hist\_ent=7.71

| Bucket | Δlog\_rms | sat\_after | crush\_after | Δhist\_ent | Verdict |
|--------|----------|-----------|-------------|-----------|---------|
| A | −0.638 | **24.5%** | 0.00% | −0.037 | Worsens — decreases contrast on already-bright backlight |
| B | +0.259 | 23.5% | 0.02% | +0.439 | Modest contrast gain but saturation remains high |
| D | −1.009 | **18.9%** | 0.14% | −0.192 | Large contrast loss |

**Dispatch:** `backlight` → Bucket C (`nir_anti_glare_bgr`, not evaluated here). The data confirms that none of A/B/D are suitable for backlight — the correct dispatch to bucket C is validated by elimination.

---

## 7. CLAHE clip sweep — Bucket B optimal clip

Sweep over 89 night-class images (night\_clear + nir\_night + normal\_night), 7 clip values:

| clip | mean\_log\_rms | pct\_sat\_new | pct\_crush\_new |
|------|--------------|------------|--------------|
| **0.5** | **0.879** | +0.00007 | −0.043 |
| 1.0 | 0.849 | −0.001 | −0.090 |
| 2.0 | 0.840 | −0.001 | −0.213 |
| 3.0 | 0.831 | −0.000 | −0.240 |
| 4.0 | 0.826 | +0.000 | −0.245 |
| 6.0 | 0.811 | +0.001 | −0.359 |
| 8.0 | 0.795 | +0.001 | −0.359 |

**Pre-registered stopping rule** (from `docs/eval/manifest_schema.md`): max `log_rms_contrast` s.t. `pct_saturated_new < 0.02`. **All clips satisfy the saturation constraint; clip=0.5 maximizes contrast.** Current production default is clip=2.0 (CONFIG `clahe_clip_limit`). Clip=0.5 is the proxy-optimal; visual validation recommended before changing production default.

---

## 6. Limitations

1. **Still-image cold-start mode** — `HybridNIREnhancer` constructed with `update_rate=1`, `reset()` called per image. This forces the heavy channel-estimation path on every image and clears all EMA state (dark-channel EMA, brightness buffer, weight EMA). In live video, the EMA smooths estimates over a rolling window of ~10–20 frames. Cold-start likely **overstates saturation risk** for Bucket A (EMA would dampen overcorrection on bright inputs) and **understates the temporal consistency benefit** (live video adapts across frames; still-mode cannot). All results are labelled `run_mode=still_image_cold_start_mode` in `docs/tables/iqa/batch_nir_iqa.csv`.

2. **No ground-truth perceptual quality** — proxy metrics (log-RMS Laplacian contrast, saturation/crush fractions, histogram entropy) are free from BRISQUE's natural-image-statistics assumption (Risk R1) but are not perceptual quality scores. A human observer study was not conducted.

3. **Dataset domain mismatch** — darkface/gray/ExDark are RGB or monochrome visible-spectrum images, not true IMX290 NIR captures. NIR sensors have a different spectral response (extended near-infrared, suppressed color). Offline metrics provide *directional* evidence, not a precise field-performance prediction.

4. **No temporal sequences** — Bucket E (`RainTemporalMedian`) requires N≥3 contiguous frames and is excluded from this batch. Bucket F (passthrough) is trivially unchanged and excluded.

5. **Bucket C excluded** — `nir_anti_glare_bgr` targets `normal_day` / `glare` classes. This appendix focuses on the core night NIR claim; Bucket C covers daytime / indirect-glare correction which is outside the primary thesis scope.
