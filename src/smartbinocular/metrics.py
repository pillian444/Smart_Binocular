"""metrics.py — Session metrics, run manifests, and experiment context for thesis logging."""

from __future__ import annotations

import json
import math
import os
import platform
import time
import uuid
from collections import deque
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


_METRICS_SCHEMA_VERSION = "1.2-opt"

# Public aliases
SCHEMA_VERSION = _METRICS_SCHEMA_VERSION


def _metrics_write_json(path: str, data: Dict[str, Any]) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


# Public alias
write_metrics_json = _metrics_write_json


def _metrics_mean(xs: List[float]) -> float:
    return float(sum(xs) / len(xs)) if xs else 0.0


def _metrics_std_sample(xs: List[float]) -> float:
    n = len(xs)
    if n < 2:
        return 0.0
    m = sum(xs) / n
    v = sum((x - m) ** 2 for x in xs) / (n - 1)
    return float(math.sqrt(v))


def metrics_write_run_manifest(
    path: str,
    *,
    session_id: str,
    homography_path: str,
    display_size: tuple,
    fov_deg: tuple,
    tier_s_flags: Dict[str, Any],
    extra: Optional[Dict[str, Any]] = None,
) -> None:
    import subprocess

    git_rev = None
    _git_cwd = os.path.dirname(os.path.abspath(homography_path))
    try:
        git_rev = (
            subprocess.check_output(
                ["git", "rev-parse", "--short", "HEAD"],
                cwd=_git_cwd,
                stderr=subprocess.DEVNULL,
                timeout=2,
            )
            .decode()
            .strip()
        )
    except (subprocess.SubprocessError, FileNotFoundError, OSError):
        pass

    data: Dict[str, Any] = {
        "schema_version": _METRICS_SCHEMA_VERSION,
        "kind": "run_manifest",
        "session_id": session_id,
        "timestamp_iso": time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime()),
        "unix_time": time.time(),
        "homography_file": homography_path,
        "display_px": [int(display_size[0]), int(display_size[1])],
        "fov_deg": {"horizontal": float(fov_deg[0]), "vertical": float(fov_deg[1])},
        "tier_s_integrated": tier_s_flags,
        "git_revision": git_rev,
        "platform": platform.platform(),
    }
    if extra:
        data["extra"] = extra
    _metrics_write_json(path, data)


@dataclass
class ThesisRunMetrics:
    """Gom thống kê theo frame; ``finalize()`` xuất báo cáo phiên."""

    session_id: str = ""
    homography_path: str = ""
    display_size: tuple = (0, 0)
    fusion_alpha: float = 0.55
    nir_schmitt_raw_on: float = 30.0
    nir_schmitt_dim_on: float = 18.0
    nir_b_ema_coef: float = 0.18
    experiment_context: Dict[str, Any] = field(default_factory=dict)
    optimization_config: Dict[str, Any] = field(default_factory=dict)

    t0: float = field(default_factory=time.perf_counter)
    frame_count: int = 0
    frames_by_mode: Dict[str, int] = field(default_factory=dict)
    fps_samples: deque = field(default_factory=lambda: deque(maxlen=900))
    nir_brightness_samples: deque = field(default_factory=lambda: deque(maxlen=2000))
    jerk_frames: int = 0
    glare_nir_frames: int = 0
    glare_th_frames: int = 0
    night_mode_frames: int = 0
    thermal_not_ready_frames: int = 0
    stream_skew_ms_samples: deque = field(default_factory=lambda: deque(maxlen=1200))
    skew_quality_counts: Dict[str, int] = field(default_factory=lambda: {"GOOD": 0, "DEGRADED": 0, "BAD": 0})

    def record_frame(
        self,
        *,
        mode: str,
        fps: float,
        nir_brightness: Optional[float] = None,
        nir_use_raw_auto: Optional[bool] = None,
        is_night_mode: bool = False,
        jerk_active: bool = False,
        glare_nir: bool = False,
        glare_th: bool = False,
        thermal_is_ready: bool = True,
        stream_skew_ms: Optional[float] = None,
        skew_quality: Optional[str] = None,
    ) -> None:
        self.frame_count += 1
        self.frames_by_mode[mode] = self.frames_by_mode.get(mode, 0) + 1
        self.fps_samples.append(float(fps))
        if nir_brightness is not None:
            self.nir_brightness_samples.append(float(nir_brightness))
        if is_night_mode and mode in ("imx", "fusion"):
            self.night_mode_frames += 1
        if jerk_active:
            self.jerk_frames += 1
        if glare_nir:
            self.glare_nir_frames += 1
        if glare_th:
            self.glare_th_frames += 1
        if not thermal_is_ready and mode in ("thermal", "fusion"):
            self.thermal_not_ready_frames += 1
        if stream_skew_ms is not None:
            self.stream_skew_ms_samples.append(float(stream_skew_ms))
        if skew_quality in self.skew_quality_counts:
            self.skew_quality_counts[skew_quality] += 1

    def build_capture_meta(
        self,
        *,
        image_filename: str,
        trigger: str,
        mode: str,
        fps: float,
        alpha: float,
        nir_brightness: Optional[float] = None,
        nir_b_ema: Optional[float] = None,
        nir_use_raw_auto: Optional[bool] = None,
        show_raw_toggle: bool = False,
        is_night_mode: bool = False,
        jerk_active: bool = False,
        glare_nir: bool = False,
        glare_th: bool = False,
        tags_hud: Optional[List[str]] = None,
        bearing_h_deg: Optional[float] = None,
        bearing_v_deg: Optional[float] = None,
        stream_skew_ms: Optional[float] = None,
        skew_quality: Optional[str] = None,
    ) -> Dict[str, Any]:
        d: Dict[str, Any] = {
            "schema_version": _METRICS_SCHEMA_VERSION,
            "kind": "capture",
            "session_id": self.session_id,
            "trigger": trigger,
            "timestamp_iso": time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime()),
            "unix_time": time.time(),
            "image_file": image_filename,
            "mode": mode,
            "display_px": [int(self.display_size[0]), int(self.display_size[1])],
            "fusion_alpha": float(alpha),
            "fps_instant": round(float(fps), 3),
            "homography_file": self.homography_path,
            "nir_mean_gray": None if nir_brightness is None else round(float(nir_brightness), 4),
            "nir_brightness_ema": None if nir_b_ema is None else round(float(nir_b_ema), 4),
            "nir_use_raw_auto": nir_use_raw_auto,
            "show_raw_manual": bool(show_raw_toggle),
            "nir_night_mode": bool(is_night_mode),
            "d2_jerk_active": bool(jerk_active),
            "glare_nir_hud": bool(glare_nir),
            "glare_thermal_hud": bool(glare_th),
            "hud_tags": tags_hud or [],
            "platform": platform.platform(),
            "experiment_context": self.experiment_context,
            "optimization_config": self.optimization_config,
        }
        if bearing_h_deg is not None:
            d["bearing_offset_h_deg"] = round(float(bearing_h_deg), 4)
        if bearing_v_deg is not None:
            d["bearing_offset_v_deg"] = round(float(bearing_v_deg), 4)
        if stream_skew_ms is not None:
            d["nir_thermal_stream_skew_ms"] = round(float(stream_skew_ms), 3)
        if skew_quality is not None:
            d["nir_thermal_skew_quality"] = str(skew_quality)
        return d

    def finalize(self) -> Dict[str, Any]:
        t1 = time.perf_counter()
        dur = t1 - self.t0
        fps_list = list(self.fps_samples)
        nir_list = list(self.nir_brightness_samples)
        n = max(1, self.frame_count)
        skew_list = list(self.stream_skew_ms_samples)
        return {
            "schema_version": _METRICS_SCHEMA_VERSION,
            "kind": "session_summary",
            "software": "fusion_live_optimized",
            "session_id": self.session_id,
            "session_start_perf_s": self.t0,
            "duration_wall_s": round(dur, 3),
            "frames_total": self.frame_count,
            "frames_by_mode": dict(self.frames_by_mode),
            "fps_mean": round(_metrics_mean(fps_list), 3) if fps_list else 0.0,
            "fps_std_sample": round(_metrics_std_sample(fps_list), 3) if fps_list else 0.0,
            "fps_sample_count": len(fps_list),
            "homography_file": self.homography_path,
            "display_px": [int(self.display_size[0]), int(self.display_size[1])],
            "fusion_alpha_config": float(self.fusion_alpha),
            "nir_pipeline": {
                "schmitt_raw_on": self.nir_schmitt_raw_on,
                "schmitt_dim_on": self.nir_schmitt_dim_on,
                "brightness_ema_coef": self.nir_b_ema_coef,
            },
            "nir_brightness_mean": round(_metrics_mean(nir_list), 4) if nir_list else None,
            "nir_brightness_std": round(_metrics_std_sample(nir_list), 4) if len(nir_list) > 1 else None,
            "nir_brightness_sample_count": len(nir_list),
            "rate_jerk_frames": round(self.jerk_frames / n, 5),
            "rate_glare_nir_frames": round(self.glare_nir_frames / n, 5),
            "rate_glare_thermal_frames": round(self.glare_th_frames / n, 5),
            "rate_nir_night_mode_frames": round(self.night_mode_frames / n, 5),
            "thermal_warmup_frames_observed": self.thermal_not_ready_frames,
            "nir_thermal_stream_skew_ms_mean": round(_metrics_mean(skew_list), 4) if skew_list else None,
            "nir_thermal_stream_skew_ms_std": round(_metrics_std_sample(skew_list), 4) if len(skew_list) > 1 else None,
            "nir_thermal_stream_skew_sample_count": len(skew_list),
            "nir_thermal_skew_quality_counts": dict(self.skew_quality_counts),
            "experiment_context": self.experiment_context,
            "optimization_config": self.optimization_config,
            "platform": platform.platform(),
        }

    def summary_line(self, report: Optional[Dict[str, Any]] = None) -> str:
        r = report if report is not None else self.finalize()
        return (
            f"[metrics] frames={r['frames_total']} duration_s={r['duration_wall_s']:.1f} "
            f"fps_mean={r['fps_mean']:.1f}±{r['fps_std_sample']:.2f} "
            f"jerk_rate={r['rate_jerk_frames']:.3f} glare_nir_rate={r['rate_glare_nir_frames']:.3f}"
        )


def build_experiment_context(cfg: Dict[str, Any]) -> Dict[str, Any]:
    exp = cfg.get("experiment", {}) if isinstance(cfg, dict) else {}
    return {
        "scenario_type": str(exp.get("scenario_type", "unspecified")),
        "environment": str(exp.get("environment", "unspecified")),
        "lighting_level": str(exp.get("lighting_level", "unspecified")),
        "operator_id": str(exp.get("operator_id", "")),
        "build_label": str(exp.get("build_label", "fusion_live_optimized")),
        "notes_short": str(exp.get("notes_short", "")),
    }
