"""config.py — Configuration constants, CONFIG dict, and optimization profile resolution."""

from __future__ import annotations

import sys
import os
from pathlib import Path
from typing import Any, Dict

# ── Asset paths ───────────────────────────────────────────────────────────────
HOMOGRAPHY_PATH: Path = Path(__file__).parent / "assets" / "homography.json"


# ── Display / Tier-S constants ────────────────────────────────────────────────
DEFAULT_DISPLAY_FOV_H_DEG: float = 52.0
DEFAULT_DISPLAY_FOV_V_DEG: float = 40.0
TIER_S_DISPLAY_L_MAX: int = 240
TIER_S_DISPLAY_L_MAX_WHEN_GLARE: int = 208
TIER_S_GLARE_TEMPORAL_PREV_WEIGHT: float = 0.42


# ── Valid opt_overrides keys (used by env_presets.py for validation) ──────────
_VALID_OPT_OVERRIDES_KEYS: frozenset = frozenset({
    "nir_high_pct",
    "nir_saturate_at",
    "nir_gamma",
    "temporal_prev_weight",
    "thermal_floor",
    "thermal_fg_threshold",
    "fusion_alpha_boost",
    "display_l_max",
    "display_l_max_when_glare",
    # NIR bucket-dispatch overrides
    "nir_enhancer_clahe_clip_scale",
    "nir_enhancer_detail_strength",
    "fog_dehaze_omega",
    "rain_median_frames",
    # Thermal bilateral filter — wired via ThermalProcessor.update_runtime_params()
    "thermal_bilateral_d",
    "thermal_bilateral_sigma_color",
    "thermal_bilateral_sigma_space",
    # profile keys that may come through
    "thermal_high_pct",
    "thermal_saturate_at",
    "thermal_gamma",
    "thermal_edge_strength",
    "thermal_agc_low_pct",
    "thermal_agc_high_pct",
})


# ===== DEFAULT OPTIMIZED CONFIG =====
CONFIG: Dict[str, Any] = {
    "homography_path": str(HOMOGRAPHY_PATH),
    "display_width": 800,
    "display_height": 480,
    "fusion_alpha": 0.55,
    "thermal_flip": False,
    "nir_rgb2bgr": False,
    "debug": False,
    "opt_profile": "handheld_pan",   # baseline | static_scan | handheld_pan | high_glare
    "opt_disable_profiles": False,
    "opt_haze_preset": False,
    "opt_disable_s6_quality_gate": False,
    "fix_nir_motion_gating": True,
    "nir_soft_motion_ratio": 0.62,
    "fix_thermal_detail_preserve": True,
    "thermal_detect_raw_mix": 0.55,
    "thermal_detail_grad_threshold": 9.0,
    "thermal_detail_threshold_relax": 3.0,
    "thermal_capture_blur_ksize": 1,  # 1 = tắt Gaussian blur ở capture thermal
    # Thermal quality (updated from 0.28 → 0.10: giảm noise reinject vào 3DNR display)
    "thermal_display_raw_mix": 0.10,
    # Thermal display edge enhancement (áp dụng sau AGC, trước colormap trong mode thermal/fusion)
    # 0.0 = tắt. 0.35 was over-sharpening sensor noise on the 80×62 source frame.
    # Reduced to 0.25: cleaner edge pop without amplifying noise.
    "thermal_display_edge_strength": 0.25,
    "thermal_detect_use_anti_glare": False,  # mặc định tắt; ENV preset glare_heavy có thể bật
    "nir_enhancer_detail_strength": 0.25,
    "nir_enhancer_clahe_clip_scale": 1.0,  # nhân clipLimit CLAHE (very_dark/dark/medium)
    # Guided filter (Task 1.5): off by default — costs 3-5 ms/frame in fusion mode.
    # Enable only when opencv-contrib (ximgproc) is installed and cross-sensor denoising
    # is needed. When False, main.py passes thermal_guide=None to nir_enhancer.process().
    "nir_guided_filter_enable": False,
    "thermal_display_agc_low_pct": 1.5,  # tăng tương phản thermal hiển thị
    "thermal_display_agc_high_pct": 99.2,
    "thermal_heatmap_agc_low_pct": 1.0,  # tăng dynamic range heatmap overlay
    "thermal_heatmap_agc_high_pct": 99.5,
    "perf_glare_lite": True,
    "perf_jerk_lite": True,
    "perf_report_interval": 180,
    "perf_benchmark_samples": 24,
    # --- Mục 4: tối ưu có thể bật ngay ---
    "opencv_num_threads": 4,
    "opencv_disable_opencl": True,
    "nir_capture_fps": 60.0,
    "nir_brightness_subsample": 4,
    "skip_thermal_reprocess_when_same_timestamp": True,
    "pause_thermal_capture_when_imx_only": True,
    "pause_nir_capture_when_thermal_only": False,
    # Phase-1 features (detection-only)
    "feature_e1_enable": True,
    "feature_e1_detect_interval": 2,
    "feature_e1_local_kernel": 5,
    "feature_e1_z_thresh": 1.25,
    "feature_e1_heat_thresh": 46.0,
    "feature_e1_min_area": 10,
    "feature_e1_raw_mix": 0.45,
    "feature_alert_enable": False,
    "feature_sector_center_deg": 6.0,
    "feature_sector_hold_frames": 8,
    # ── Lean pipeline flags (CLI args merge ở đây, default = giữ behavior hiện tại) ──
    # Các cờ này thường False; bị ghi đè bởi --pipeline lean / --no-lk / --no-e1 / --no-mad.
    "lean_disable_lk": False,   # tắt LK optical flow (~2ms/frame, chỉ dùng cho ML Phase 3+)
    "lean_disable_e1": False,   # tắt E1 anomaly detector (Laplacian z-score blobs)
    "lean_disable_mad": False,  # tắt MAD anomaly detector (robust temporal integrator)
    # [ENV] Adaptive environment presets
    "env_mode": "off",  # off | manual | auto_rule
    "env_manual_preset": "default",
    "env_fallback_preset": "default",
    "env_hysteresis_frames": 18,
    "env_auto_nir_gray_std_low": 20.0,
    "env_auto_nir_gray_std_high": 52.0,
    "nir_schmitt_raw_on": 30.0,
    "nir_schmitt_dim_on": 18.0,
    # Thermal temporal smoothing. 0.78 was too slow to respond at 9 fps (time-constant ~500 ms).
    # Reduced to 0.72 (time-constant ~360 ms): still smooth but more responsive to moving objects.
    "thermal_3dnr_alpha": 0.72,
    # Sau 3DNR, chỉ nhánh enhanced (AGC/EE) — không dùng cho detect_src / heat_map / fg_mask.
    "thermal_bilateral_display_enable": True,
    "thermal_bilateral_d": 5,
    "thermal_bilateral_sigma_color": 15.0,
    "thermal_bilateral_sigma_space": 5.0,
    # Heatmap upscale lên thermal_size trong fusion (JET overlay): cubic mượt hơn linear.
    "fusion_heatmap_interpolation": "cubic",  # "linear" | "cubic"
    # ENV auto_rule: chạy ít hơn → giảm tải song song với glare/jerk (mặc định trước đây = 10).
    "env_classification_interval": 15,
    # ── ML / ENV classifier (Phase 3A.7 — wired in main.py after offline pipeline validates) ──
    # Disabled by default; set ML_LOG_ENABLED=True to start logging feature records.
    # Do NOT enable until validate_schema.py PASS on sample JSONL (see legacy/OFFLINE_ML_PLAN.md).
    "ML_LOG_ENABLED": False,
    "ML_LOG_DIR": "logs/ml",
    "ML_LOG_INTERVAL": 5,    # log one feature record every N frames
    "ML_MODEL_PATH": None,   # str path to models/production/env_classifier.joblib, or None
    # ── ML runtime inference (Phase 3C.6 — observe-only; does NOT influence preset selection) ──
    # Predictions are written to HUD (debug only) and JSONL, but env_presets remains rule-driven.
    # Override via env vars: ML_INFERENCE_ENABLED=1 and ML_MODEL_PATH=<path>.
    # Requires ML_MODEL_PATH to be set; silently stays disabled if model file is missing.
    "ML_INFERENCE_ENABLED": False,
    "ML_INFERENCE_INTERVAL": 15,  # run inference every N frames (decoupled from ML_LOG_INTERVAL)
    # ── ML routing (Phase 3D — bucket dispatch) ──────────────────────────────
    "ml_confidence_threshold": 0.62,         # primary: minimum top-1 confidence to use ML label
    "ml_secondary_confidence_threshold": 0.20,  # secondary: minimum top-2 confidence for compositor hint; below this, top-2 is treated as noise
    # ── ML posterior EMA (Task 4) ─────────────────────────────────────────────
    # Smooths the full per-class probability vector before deriving MLTop2.
    # alpha=1.0 disables EMA (passthrough). Resolved via ENV_CLASS_TO_INT in MLInferenceThread.
    "ml_posterior_ema_alpha": 0.55,
    "ml_posterior_ema_asym": {"glare": [0.85, 0.45]},  # {class_name: [alpha_up, alpha_down]}
    # ── NIR bucket-dispatch params ────────────────────────────────────────────
    "fog_dehaze_omega": 0.85,    # Bucket D: DCP transmission factor (0.5–0.95)
    "rain_median_frames": 3,     # Bucket E: temporal median window size
    "experiment": {
        "scenario_type": "unspecified",
        "environment": "unspecified",
        "lighting_level": "unspecified",
        "operator_id": "",
        "build_label": "fusion_live_optimized",
        "notes_short": "",
    },
}


def _opt_log(enabled: bool, msg: str) -> None:
    if enabled:
        print(f"[opt] {msg}")


def _configure_opencv_runtime(cfg: Dict[str, Any]) -> None:
    """Tối ưu runtime OpenCV.

    ``opencv_num_threads > 0`` → ``cv.setNumThreads(n)`` để các op TBB/OpenMP
    dùng rõ ràng tới N lõi trên Pi 4.

    ``opencv_disable_opencl`` (mặc định True): tắt OpenCL — VideoCore không có
    OpenCL compute chuẩn cho cv; tránh overhead kiểm tra thiết bị mỗi lần gọi.
    """
    import cv2 as cv
    n = int(cfg.get("opencv_num_threads", 4))
    if n > 0:
        cv.setNumThreads(n)
    if bool(cfg.get("opencv_disable_opencl", True)):
        try:
            cv.ocl.setUseOpenCL(False)
        except Exception:
            pass


def resolve_optimization_profile(profile: str, haze_preset: bool, profiles_enabled: bool) -> Dict[str, Any]:
    """Resolve opt profile dict from profile name, haze_preset flag, and enabled flag."""
    baseline: Dict[str, Any] = {
        "name": "baseline",
        "nir_high_pct": 95.0,
        "nir_saturate_at": 233.0,
        "nir_gamma": 0.72,
        "thermal_high_pct": 99.0,
        "thermal_saturate_at": 240.0,
        "thermal_gamma": 0.74,
        "display_l_max": int(TIER_S_DISPLAY_L_MAX),
        "display_l_max_when_glare": int(TIER_S_DISPLAY_L_MAX_WHEN_GLARE),
        "temporal_prev_weight": float(TIER_S_GLARE_TEMPORAL_PREV_WEIGHT),
        "fusion_alpha_boost": 0.0,
        "thermal_floor": 2.0,
        "thermal_fg_threshold": 18.0,
        "thermal_edge_strength": 0.2,
        "thermal_agc_low_pct": 2.0,
        "thermal_agc_high_pct": 98.0,
    }
    if not profiles_enabled:
        profile = "baseline"
    p = profile.strip().lower()
    if p == "static_scan":
        baseline.update(
            {
                "name": "static_scan",
                "display_l_max": 236,
                "display_l_max_when_glare": 200,
                "temporal_prev_weight": 0.50,
                "nir_gamma": 0.70,
            }
        )
    elif p == "handheld_pan":
        baseline.update(
            {
                "name": "handheld_pan",
                "display_l_max": 242,
                "display_l_max_when_glare": 210,
                "temporal_prev_weight": 0.34,
                "nir_high_pct": 96.0,
                "nir_saturate_at": 236.0,
            }
        )
    elif p == "high_glare":
        baseline.update(
            {
                "name": "high_glare",
                "display_l_max": 232,
                "display_l_max_when_glare": 194,
                "temporal_prev_weight": 0.48,
                "nir_high_pct": 93.0,
                "nir_saturate_at": 228.0,
                "thermal_saturate_at": 236.0,
            }
        )
    else:
        baseline["name"] = "baseline"

    if haze_preset:
        baseline.update(
            {
                "fusion_alpha_boost": 0.12,
                "thermal_floor": 4.0,
                "thermal_fg_threshold": 20.0,
                "thermal_edge_strength": 0.14,
                "thermal_agc_low_pct": 1.0,
                "thermal_agc_high_pct": 96.0,
            }
        )
    return baseline
