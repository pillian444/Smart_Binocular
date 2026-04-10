"""env_presets.py — Environment presets, auto-rule tag inference, and preset controller."""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Set, Tuple


def _format_env_apply_log(preset_name: str, pobj: Dict[str, Any]) -> str:
    """Một dòng gọn: preset + các override chính (không spam frame)."""
    ov = pobj.get("opt_overrides") or {}
    te = pobj.get("thermal_extra") or {}
    e1 = pobj.get("e1_overrides") or {}
    a3 = pobj.get("thermal_3dnr_alpha")
    parts: List[str] = []
    for k in (
        "nir_high_pct",
        "nir_saturate_at",
        "nir_gamma",
        "temporal_prev_weight",
        "thermal_floor",
        "thermal_fg_threshold",
        "fusion_alpha_boost",
        "display_l_max",
        "display_l_max_when_glare",
    ):
        if k in ov:
            v = ov[k]
            parts.append(f"{k}={v}" if not isinstance(v, float) else f"{k}={v:.3g}")
    if a3 is not None:
        parts.append(f"thermal_3dnr_alpha={float(a3):.2f}")
    if te.get("thermal_detect_use_anti_glare"):
        parts.append("thermal_detect_use_anti_glare=True")
    if e1:
        parts.append("e1=" + ",".join(f"{kk}={e1[kk]}" for kk in sorted(e1.keys())))
    dg = pobj.get("display_grade") or {}
    if dg:
        parts.append("display_grade=on")
    return f"[ENV] apply preset={preset_name} " + (" ".join(parts) if parts else "(defaults)")


def build_env_presets() -> Dict[str, Any]:
    """Preset môi trường: chỉ override các tham số đã chuẩn hóa."""
    return {
        "default": {
            "label": "default",
            "opt_overrides": {},
            "thermal_extra": {},
            "e1_overrides": {},
            "display_grade": {},
            "thermal_3dnr_alpha": None,
        },
        "night": {
            "label": "night",
            "opt_overrides": {
                "temporal_prev_weight": 0.50,
                "display_l_max": 236,
                "display_l_max_when_glare": 200,
                "nir_gamma": 0.70,
            },
            "thermal_extra": {},
            "e1_overrides": {
                "feature_e1_z_thresh": 1.05,
                "feature_e1_min_area": 8,
            },
            "display_grade": {"brightness": 0.04, "contrast": 1.05, "saturation": 1.0, "warmth": 0.0,
                               "shadows": 0.0, "highlights": 0.0},
            "thermal_3dnr_alpha": 0.72,
        },
        "low_light": {
            "label": "low_light",
            "opt_overrides": {
                "temporal_prev_weight": 0.46,
                "display_l_max": 238,
                "display_l_max_when_glare": 204,
            },
            "thermal_extra": {},
            "e1_overrides": {
                "feature_e1_z_thresh": 1.1,
                "feature_e1_min_area": 8,
            },
            "display_grade": {"brightness": 0.05, "contrast": 1.06, "saturation": 1.0, "warmth": 0.0,
                               "shadows": 0.0, "highlights": 0.0},
            "thermal_3dnr_alpha": 0.68,
        },
        "glare_heavy": {
            "label": "glare_heavy",
            "opt_overrides": {
                "display_l_max": 232,
                "display_l_max_when_glare": 194,
                "temporal_prev_weight": 0.48,
                "nir_high_pct": 93.0,
                "nir_saturate_at": 228.0,
            },
            "thermal_extra": {"thermal_detect_use_anti_glare": True},
            "e1_overrides": {
                "feature_e1_z_thresh": 1.55,
            },
            "display_grade": {"brightness": -0.03, "contrast": 0.94, "saturation": 0.92, "warmth": 0.0,
                               "shadows": 0.0, "highlights": -0.05},
            "thermal_3dnr_alpha": None,
        },
        "backlight": {
            "label": "backlight",
            "opt_overrides": {
                "nir_high_pct": 92.0,
                "nir_saturate_at": 226.0,
                "display_l_max": 234,
                "display_l_max_when_glare": 196,
            },
            "thermal_extra": {},
            "e1_overrides": {"feature_e1_z_thresh": 1.45},
            "display_grade": {"brightness": 0.02, "contrast": 1.08, "saturation": 0.95, "warmth": 0.02,
                               "shadows": 0.02, "highlights": -0.03},
            "thermal_3dnr_alpha": None,
        },
        "fog": {
            "label": "fog",
            "opt_overrides": {
                "fusion_alpha_boost": 0.12,
                "thermal_floor": 4.0,
                "thermal_fg_threshold": 20.0,
            },
            "thermal_extra": {},
            "e1_overrides": {
                "feature_e1_z_thresh": 1.08,
                "feature_e1_min_area": 10,
            },
            "display_grade": {"brightness": 0.0, "contrast": 1.12, "saturation": 0.9, "warmth": 0.0,
                               "shadows": 0.0, "highlights": 0.0},
            "thermal_3dnr_alpha": 0.58,
        },
        "haze": {
            "label": "haze",
            "opt_overrides": {
                "fusion_alpha_boost": 0.06,
                "thermal_floor": 3.5,
                "thermal_fg_threshold": 19.0,
            },
            "thermal_extra": {},
            "e1_overrides": {"feature_e1_z_thresh": 1.15},
            "display_grade": {"brightness": 0.0, "contrast": 1.1, "saturation": 0.93, "warmth": 0.0,
                               "shadows": 0.0, "highlights": 0.0},
            "thermal_3dnr_alpha": 0.60,
        },
        "high_contrast": {
            "label": "high_contrast",
            "opt_overrides": {
                "display_l_max": 238,
                "display_l_max_when_glare": 206,
            },
            "thermal_extra": {},
            "e1_overrides": {"feature_e1_z_thresh": 1.35},
            "display_grade": {"brightness": 0.0, "contrast": 1.0, "saturation": 1.05, "warmth": 0.0,
                               "shadows": 0.0, "highlights": 0.0},
            "thermal_3dnr_alpha": None,
        },
        "cluttered_bg": {
            "label": "cluttered_bg",
            "opt_overrides": {},
            "thermal_extra": {},
            "e1_overrides": {
                "feature_e1_z_thresh": 1.65,
                "feature_e1_min_area": 16,
            },
            "display_grade": {},
            "thermal_3dnr_alpha": None,
        },
        "clear_day": {
            "label": "clear_day",
            "opt_overrides": {
                "temporal_prev_weight": 0.34,
                "display_l_max": 242,
                "display_l_max_when_glare": 210,
                "nir_high_pct": 96.0,
                "nir_saturate_at": 236.0,
            },
            "thermal_extra": {},
            "e1_overrides": {},
            "display_grade": {"brightness": 0.0, "contrast": 1.0, "saturation": 1.08, "warmth": 0.0,
                               "shadows": 0.0, "highlights": 0.0},
            "thermal_3dnr_alpha": 0.62,
        },
        "indoor": {
            "label": "indoor",
            "opt_overrides": {
                "temporal_prev_weight": 0.40,
                "display_l_max": 240,
            },
            "thermal_extra": {},
            "e1_overrides": {"feature_e1_z_thresh": 1.2},
            "display_grade": {"brightness": 0.0, "contrast": 1.03, "saturation": 1.05, "warmth": 0.015,
                               "shadows": 0.0, "highlights": 0.0},
            "thermal_3dnr_alpha": None,
        },
        "night_fog": {
            "label": "night_fog",
            "opt_overrides": {
                "temporal_prev_weight": 0.48,
                "display_l_max": 234,
                "display_l_max_when_glare": 198,
                "fusion_alpha_boost": 0.10,
                "thermal_floor": 4.0,
                "thermal_fg_threshold": 19.0,
                "nir_gamma": 0.70,
            },
            "thermal_extra": {},
            "e1_overrides": {
                "feature_e1_z_thresh": 1.0,
                "feature_e1_min_area": 8,
            },
            "display_grade": {"brightness": 0.04, "contrast": 1.1, "saturation": 0.95, "warmth": 0.0,
                               "shadows": 0.0, "highlights": 0.0},
            "thermal_3dnr_alpha": 0.65,
        },
        "day_glare": {
            "label": "day_glare",
            "opt_overrides": {
                "display_l_max": 230,
                "display_l_max_when_glare": 192,
                "temporal_prev_weight": 0.46,
                "nir_high_pct": 92.0,
                "nir_saturate_at": 227.0,
            },
            "thermal_extra": {},
            "e1_overrides": {"feature_e1_z_thresh": 1.5},
            "display_grade": {"brightness": -0.04, "contrast": 0.93, "saturation": 0.9, "warmth": 0.0,
                               "shadows": 0.0, "highlights": 0.0},
            "thermal_3dnr_alpha": None,
        },
        "low_light_cluttered": {
            "label": "low_light_cluttered",
            "opt_overrides": {
                "temporal_prev_weight": 0.44,
                "display_l_max": 236,
            },
            "thermal_extra": {},
            "e1_overrides": {
                "feature_e1_z_thresh": 1.45,
                "feature_e1_min_area": 14,
            },
            "display_grade": {"brightness": 0.04, "contrast": 1.05, "saturation": 1.0, "warmth": 0.0,
                               "shadows": 0.0, "highlights": 0.0},
            "thermal_3dnr_alpha": 0.66,
        },
        "backlight_high_contrast": {
            "label": "backlight_high_contrast",
            "opt_overrides": {
                "nir_high_pct": 91.0,
                "nir_saturate_at": 225.0,
                "display_l_max": 232,
                "display_l_max_when_glare": 190,
            },
            "thermal_extra": {},
            "e1_overrides": {"feature_e1_z_thresh": 1.5},
            "display_grade": {"brightness": 0.0, "contrast": 1.06, "saturation": 0.94, "warmth": 0.02,
                               "shadows": 0.0, "highlights": 0.0},
            "thermal_3dnr_alpha": None,
        },
    }


ENV_PRESETS: Dict[str, Any] = build_env_presets()

# [ENV] Priority đơn nhãn (khi không khớp compound)
_ENV_SINGLE_PRIORITY: Tuple[str, ...] = (
    "glare_heavy",
    "backlight_high_contrast",
    "backlight",
    "fog",
    "haze",
    "night",
    "low_light",
    "cluttered_bg",
    "high_contrast",
    "clear_day",
    "indoor",
)


def select_env_preset_from_tags(tags: Set[str]) -> str:
    """Chọn một preset từ tập tag; ưu tiên cặp ghép rồi priority đơn."""
    if not tags:
        return "default"
    if "night" in tags and "fog" in tags:
        return "night_fog"
    if "clear_day" in tags and "glare_heavy" in tags:
        return "day_glare"
    if "low_light" in tags and "cluttered_bg" in tags:
        return "low_light_cluttered"
    if "backlight" in tags and "high_contrast" in tags:
        return "backlight_high_contrast"
    for key in _ENV_SINGLE_PRIORITY:
        if key in tags:
            return key
    return "default"


def infer_env_tags_auto_rule(
    *,
    nir_b_ema: Optional[float],
    is_night_mode: bool,
    nir_gray_std: Optional[float],
    glare_nir: bool,
    haze_config_on: bool,
    std_low: float,
    std_high: float,
) -> Set[str]:
    """Rule-based nhẹ: không ML; std tính trên gray downscale."""
    tags: Set[str] = set()
    if haze_config_on:
        tags.add("fog")
    if is_night_mode:
        tags.add("night")
    if nir_b_ema is not None:
        if not is_night_mode and nir_b_ema < 38.0:
            tags.add("low_light")
        if nir_b_ema >= 95.0:
            tags.add("clear_day")
    if glare_nir:
        tags.add("glare_heavy")
    if nir_gray_std is not None:
        if nir_gray_std < std_low:
            tags.add("haze")
        elif nir_gray_std > std_high:
            tags.add("cluttered_bg")
        if 35.0 <= nir_gray_std <= std_high and nir_b_ema is not None and 40.0 <= nir_b_ema <= 90.0:
            tags.add("high_contrast")
    # Heuristic backlight: sáng đuôi nhưng trung bình không cực cao
    if glare_nir and nir_b_ema is not None and 45.0 <= nir_b_ema < 85.0:
        tags.add("backlight")
    if nir_b_ema is not None and 55.0 <= nir_b_ema < 88.0 and not is_night_mode and not glare_nir:
        tags.add("indoor")
    return tags


class EnvPresetController:
    """Hysteresis / debounce: giữ preset ổn định, tránh nhảy từng frame."""

    def __init__(
        self,
        *,
        fallback: str,
        hysteresis_frames: int,
    ):
        self.fallback = str(fallback) if fallback else "default"
        self.hysteresis_frames = int(max(1, hysteresis_frames))
        self.stable_name: str = self.fallback
        self._candidate: Optional[str] = None
        self._streak: int = 0

    def reset(self) -> None:
        self.stable_name = self.fallback
        self._candidate = None
        self._streak = 0

    def update(self, desired: str) -> str:
        d = desired if desired in ENV_PRESETS else self.fallback
        if d == self.stable_name:
            self._candidate = None
            self._streak = 0
            return self.stable_name
        if self._candidate != d:
            self._candidate = d
            self._streak = 1
        else:
            self._streak += 1
        if self._streak >= self.hysteresis_frames:
            self.stable_name = d
            self._candidate = None
            self._streak = 0
        return self.stable_name


def merge_opt_cfg_with_preset(opt_cfg_base: Dict[str, Any], preset_name: str) -> Dict[str, Any]:
    """Gộp opt_cfg_base (đã có profile + haze) với opt_overrides của preset.

    Validates override keys against _VALID_OPT_OVERRIDES_KEYS; warns on unknown keys.
    """
    from config import _VALID_OPT_OVERRIDES_KEYS
    merged = dict(opt_cfg_base)
    p = ENV_PRESETS.get(preset_name) or ENV_PRESETS["default"]
    overrides = p.get("opt_overrides", {})
    invalid = set(overrides) - _VALID_OPT_OVERRIDES_KEYS
    if invalid:
        print(f"[ENV] WARN: unknown opt_overrides keys in '{preset_name}': {invalid}")
    merged.update({k: v for k, v in overrides.items() if k in _VALID_OPT_OVERRIDES_KEYS})
    return merged


def apply_e1_overrides(det: Any, overrides: Dict[str, Any]) -> None:
    if not overrides:
        return
    if "feature_e1_z_thresh" in overrides:
        det.z_thresh = float(overrides["feature_e1_z_thresh"])
    if "feature_e1_heat_thresh" in overrides:
        det.heat_thresh = float(overrides["feature_e1_heat_thresh"])
    if "feature_e1_min_area" in overrides:
        det.min_area = int(overrides["feature_e1_min_area"])
    if "feature_e1_raw_mix" in overrides:
        import numpy as np
        det.raw_mix = float(np.clip(float(overrides["feature_e1_raw_mix"]), 0.0, 1.0))
    if "feature_e1_local_kernel" in overrides:
        k = int(max(3, int(overrides["feature_e1_local_kernel"])))
        if k % 2 == 0:
            k += 1
        det.local_kernel = k


def snapshot_e1_defaults(det: Any) -> Dict[str, Any]:
    return {
        "feature_e1_z_thresh": float(det.z_thresh),
        "feature_e1_heat_thresh": float(det.heat_thresh),
        "feature_e1_min_area": int(det.min_area),
        "feature_e1_raw_mix": float(det.raw_mix),
        "feature_e1_local_kernel": int(det.local_kernel),
    }


def restore_e1_from_snapshot(det: Any, snap: Dict[str, Any]) -> None:
    apply_e1_overrides(det, snap)
