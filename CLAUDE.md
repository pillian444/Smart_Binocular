# SmartBinocular — Agent Context

## What This Project Is

Real-time night-vision binocular system running on **Raspberry Pi 4B** (CPU-only, no GPU/NPU).
Fuses NIR camera (IMX290, 640×480, up to 60 FPS) + thermal sensor (Senxor MI48, 80×62, ~9 FPS)
into a single enhanced display with motion detection, environment classification, and HUD overlay.

## Hardware Constraints

- RPi4B quad-core ARM Cortex-A72 @ 1.8 GHz, NEON SIMD, 4 GB RAM
- Budget: ≤50 ms/frame end-to-end
- OpenCV NEON-accelerated ops (blur, warp, CLAHE) are cheap; memory bandwidth is the bottleneck
- No heavy CNNs; prefer classical CV, signal processing, lightweight ML (Random Forest, small MLP)

## Repository Layout

```
root/
  README.md             ← user-facing setup, hardware, pipeline overview
  CLAUDE.md             ← this file (may be gitignored in some clones)
  pyproject.toml        ← package definition, entry points, dependencies
  src/
    smartbinocular/
      __init__.py
      __main__.py       ← enables: python -m smartbinocular
      main.py           ← pipeline entry point, orchestrates all modules
      config.py         ← runtime config, hardware params, pipeline tuning knobs
      hardware.py       ← camera (Picamera2/libcamera) + thermal (MI48 SPI) drivers
      thermal_pipeline.py  ← thermal preprocessing, background subtraction, Kalman BG model
      nir_pipeline.py      ← optical buckets A–F + HybridNIREnhancer (night paths)
      feature_schema.py    ← ENV_CLASSES, FEATURE_SET_* for ML training/inference
      ml_inference.py      ← background RF inference, MLSharedResult
      display_pipeline.py  ← fusion blend, HUD overlay, display grading
      motion.py            ← sparse LK optical flow, jerk detection
      env_presets.py       ← environment classification FSM (NIGHT, GLARE, FOG, INDOOR, etc.)
      metrics.py           ← FPS, latency, session logging, JSON metrics export
      utils.py             ← FPSCounter, StreamSkewQualityGate, shared helpers
  docs/
    README.md               ← index of markdown docs in this folder
    research_report_*_optical_v4.md ← current ENV/optical policy reference
  legacy/
    fusion_live_optimized.py  ← archived 3585-line monolith, DO NOT IMPORT
    README.md                 ← archived plans + research v1–v3; what is stale vs worth reading
    ML_HYBRID_SYSTEM_PLAN.md, OFFLINE_ML_PLAN.md, … ← moved from docs/
```

## Pipeline Data Flow

```
[MI48 SPI 80×62 ~9 FPS]        [IMX290 Picamera2 640×480 up to 60 FPS]
        ↓                                        ↓
ThermalProcessor                       HybridNIREnhancer
  • Kalman BG model (vectorized)         • Adaptive CLAHE
  • Soft Gaussian fg mask                • Guided filter denoise
  • MAD anomaly scoring (E1)             • Laplacian pyramid prep
        ↓                                        ↓
                    Fusion blend (Laplacian pyramid)
                    display_grade_and_cap_bgr()
                              ↓
                         HUD overlay
                       cv2.imshow()
                              ↓
                    metrics.finalize() → JSONL log
```

## Module Responsibilities (Quick Reference)

| Module | Responsibility | Key Classes |
| --- | --- | --- |
| `main.py` | Orchestrates frame loop, owns FrameCache | `main()` |
| `config.py` | All tuning constants, hardware addresses | `CONFIG` dict |
| `hardware.py` | Camera/thermal init and frame capture | `CameraManager`, `ThermalManager` |
| `thermal_pipeline.py` | Thermal preprocessing, bg model | `ThermalProcessor` |
| `nir_pipeline.py` | Optical bucket dispatch (A–F), NIR processors | `OPTICAL_BUCKET_DISPATCH`, `HybridNIREnhancer`, bucket helpers |
| `ml_inference.py` | RF load/infer in daemon thread | `EnvClassifier`, `MLInferenceThread`, `MLSharedResult` |
| `feature_schema.py` | ENV taxonomy + feature set definitions | `ENV_CLASSES`, `FEATURE_SET_OPTICAL_ONLY` |
| `display_pipeline.py` | Fusion, grading, HUD | `display_grade_and_cap_bgr()` |
| `motion.py` | Sparse optical flow, stabilization | `MotionDetector` |
| `env_presets.py` | Environment FSM, preset switching | `EnvPresetController` |
| `metrics.py` | FPS, latency tracking, session export | `MetricsCollector` |
| `utils.py` | Shared helpers, FPS counter | `FPSCounter`, `StreamSkewQualityGate` |

## Entry Points

```bash
# Install in editable mode (required for src-layout imports)
pip install -e .

# Run
python -m smartbinocular
# or
smartbinocular
```

## Testing

```bash
pip install -e ".[ml-tools]"   # optional: sklearn/joblib for ML tests & offline training
pip install pytest             # if not already in your environment
pytest tests/
```

> **Note:** Use `.venv/bin/python` (Python 3.12 via uv) — system Python 3.14 has a scipy
> binary incompatibility (`_PyUnstable_Object_IsUniquelyReferenced`) that breaks ML tests.
> `.venv/bin/python -m pytest tests/` is always safe.

## ENV + ML (current implementation)

**Activate ML inference:**
```bash
ML_INFERENCE_ENABLED=1 ML_MODEL_PATH=models/baseline/<bundle>.joblib python -m smartbinocular
```
**Switch `env_mode`** (in `config.py` CONFIG dict or env var):
- `env_mode: "off"` — always uses `normal_night` → Bucket A (default, safe)
- `env_mode: "auto_rule"` — rule-based heuristic; if ML enabled + confident, ML drives ENV
- `env_mode: "manual"` — stays on the preset set via keyboard

- **`nir_pipeline.py`**: `OPTICAL_BUCKET_DISPATCH` maps each stabilized `ENV_CLASS` to buckets A–F. Full `HybridNIREnhancer` runs only for `night_clear` / `normal_night`; fog, rain, transition, etc. use lighter fixed paths (see `CHANGELOG.md` and `docs/research_report_*_env_policy_branching_optical_v4.md`).
- **`ml_inference.py`**: loads the RF from `ML_MODEL_PATH` (enable with `ML_INFERENCE_ENABLED`); inference runs on a **background thread** on an interval (`ML_INFERENCE_INTERVAL`, default every 15 frames). Bundle must match **`FEATURE_SET_OPTICAL_ONLY`** — **12** optical features (see `feature_schema.py`; feature #12 is `nir_blue_mean_ema`). `MLInferenceThread` applies `MLPosteriorEMA` (general α=0.55, asymmetric glare α) before posting `MLTop2` to `MLSharedResult`.
- **`main.py`**: with `env_mode=auto_rule`, high-confidence ML predictions drive desired env class (`ml_confidence_threshold=0.62`). `compose_env_from_ml_top2` implements the illumination-primary + weather-hint-overlay policy (10-rule compositor; invariant: when night or `normal_day` is top-1, env_class stays with illumination). Rule-based `infer_env_tags_auto_rule` is fallback when ML confidence is below threshold or ML is disabled.

## ML integration — extensions & research (see `legacy/ML_HYBRID_SYSTEM_PLAN.md`)

Additional hook locations planned or partial — not a checklist of “missing wiring” for the baseline pipeline:

1. **`thermal_pipeline.py`** — ML-refined anomaly scoring after `ThermalProcessor.process()`
2. **`nir_pipeline.py`** — ML-guided CLAHE clip inside `HybridNIREnhancer` (bucket A only)
3. **`env_presets.py`** — deeper fusion of rule tags + ML inside `EnvPresetController` (beyond current `auto_rule` routing)
4. **`display_pipeline.py`** — ML-driven fusion alpha after blend
5. **`main.py`** — E1 / anomaly gates using ML confidence

## Development Notes for Agents

- All imports are absolute: `from smartbinocular.config import ...`
- Phase 1 (pipeline optimizations) is defined in `legacy/ML_HYBRID_SYSTEM_PLAN.md` — 11 tasks (historical checklist; verify against `docs/CHANGELOG.md` if present)
- Phase 1 must be complete before any ML training work begins
- The `legacy/` folder is read-only archival (monolith + old plans) — never import pipeline code from it
- Target: ≤50 ms/frame total; profile before optimizing

## ML Thread Concurrency Model

The ML classifier is **non-blocking**: each frame extracts the **12-feature** optical vector (`FEATURE_SET_OPTICAL_ONLY`, incl. `nir_blue_mean_ema`) and posts it to a background daemon thread; the pipeline immediately continues using the **last known env label** (stale-safe by design). Never add synchronous waits on the ML thread inside the frame loop.

## NIR path and cost

Optical processing is **bucket-dispatched** by stabilized `ENV_CLASS` — not a single `HybridNIREnhancer` path for every frame. Only bucket **A** uses full `HybridNIREnhancer`; bright/day classes use anti-glare or passthrough (buckets B–F), which is the practical replacement for “skip NIR when bright” heuristics. See `OPTICAL_BUCKET_DISPATCH` in `nir_pipeline.py`.

## Heuristic Layer Status

Per accuracy testing, `normal_night` and `night_clear` ML classification is already reliable
(high accuracy). The heuristic pre-filter layer before ML may be unnecessary for those classes.
`phase_bright` (bright/day confusion) is the current weak point to watch.

## Offline Training Pipeline

- `tools/offline_pipeline.py` — converts session JSONL logs → ML training features
- `data/training/` — training data: `from_logs_train.jsonl`, `from_logs_test.jsonl`, `merged_logs_ml.jsonl`
- `models/baseline/rf_from_logs_baseline.json` — current baseline Random Forest model
- Retrain on Mac, deploy `.json` model to RPi4 via rsync

<!-- gitnexus:start -->
# GitNexus — Code Intelligence

Index: **smartBinocular** (1127 symbols, 2531 relationships, 51 execution flows).
Run `npx gitnexus analyze` after commits to refresh. Skills: `.claude/skills/gitnexus/`.
**Always** run `gitnexus_impact` before editing any symbol; `gitnexus_detect_changes` before committing.
<!-- gitnexus:end -->
