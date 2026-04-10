"""nir_pipeline.py — NIR image processing pipeline: glare detection, tone mapping, HybridNIREnhancer."""

from __future__ import annotations

import math
from collections import deque
from typing import Optional, Tuple

import numpy as np
import cv2 as cv

try:
    from scipy.ndimage import minimum_filter, maximum_filter
    _HAS_SCIPY_NDIMAGE = True
except ImportError:
    _HAS_SCIPY_NDIMAGE = False

# Task 1.5: guided filter requires opencv-contrib (ximgproc)
try:
    _cv_ximgproc = cv.ximgproc  # noqa: F821
    _HAS_XIMGPROC = True
except AttributeError:
    _HAS_XIMGPROC = False


def _min_filter(arr: np.ndarray, ksize: int) -> np.ndarray:
    """Min filter: dùng scipy nếu có, fallback cv.erode."""
    if _HAS_SCIPY_NDIMAGE:
        return minimum_filter(arr, size=(ksize, ksize), mode='reflect')
    kernel = cv.getStructuringElement(cv.MORPH_RECT, (ksize, ksize))
    return cv.erode(arr.astype(np.float32), kernel)


def _max_filter(arr: np.ndarray, ksize: int) -> np.ndarray:
    """Max filter: dùng scipy nếu có, fallback cv.dilate."""
    if _HAS_SCIPY_NDIMAGE:
        return maximum_filter(arr, size=(ksize, ksize), mode='reflect')
    kernel = cv.getStructuringElement(cv.MORPH_RECT, (ksize, ksize))
    return cv.dilate(arr.astype(np.float32), kernel)


def _nir_mean_brightness_bgr(nir_bgr: np.ndarray, subsample: int) -> float:
    """Ước lượng độ sáng trung bình NIR cho Schmitt / HUD.

    k = 1: giữ hành vi cũ (mean trên full-resolution gray).
    k > 1: resize về ~(w/k)×(h/k) rồi mean — giảm ~k² phép trên pixel.
    """
    k = int(subsample)
    if k <= 1:
        return float(np.mean(cv.cvtColor(nir_bgr, cv.COLOR_BGR2GRAY)))
    h, w = nir_bgr.shape[:2]
    tw = max(1, w // k)
    th = max(1, h // k)
    small = cv.resize(nir_bgr, (tw, th), interpolation=cv.INTER_AREA)
    return float(np.mean(cv.cvtColor(small, cv.COLOR_BGR2GRAY)))


def _nir_gray_std_quick(nir_bgr: np.ndarray, max_side: int = 128) -> float:
    g = cv.cvtColor(nir_bgr, cv.COLOR_BGR2GRAY)
    h, w = g.shape[:2]
    m = max(h, w)
    if m > max_side:
        s = max_side / float(m)
        g = cv.resize(g, (max(1, int(w * s)), max(1, int(h * s))), interpolation=cv.INTER_AREA)
    return float(np.std(g.astype(np.float32)))


def _nir_gray_for_stats(frame_bgr: np.ndarray, max_side: int = 112) -> np.ndarray:
    gray = cv.cvtColor(frame_bgr, cv.COLOR_BGR2GRAY)
    h, w = gray.shape[:2]
    m = max(h, w)
    if m <= max_side:
        return gray
    scale = max_side / float(m)
    sw, sh = max(1, int(w * scale)), max(1, int(h * scale))
    return cv.resize(gray, (sw, sh), interpolation=cv.INTER_AREA)


def _percentile_u8_from_hist(hist: np.ndarray, pct: float) -> float:
    """Ước lượng percentile cho ảnh uint8 bằng histogram (nhanh hơn np.percentile cho frame nhỏ)."""
    total = int(hist.sum())
    if total <= 0:
        return 0.0
    p = float(np.clip(pct, 0.0, 100.0))
    rank = int(math.ceil((p / 100.0) * total)) - 1
    rank = max(0, min(rank, total - 1))
    cdf = np.cumsum(hist)
    idx = int(np.searchsorted(cdf, rank, side="left"))
    return float(idx)


def _nir_glare_metrics_from_gray(
    gray_u8: np.ndarray,
    *,
    high_pct: float = 95.0,
    saturate_at: float = 233.0,
    use_fast: bool = True,
) -> Tuple[bool, bool, float, float, float]:
    if use_fast:
        hist = np.bincount(gray_u8.ravel(), minlength=256).astype(np.int32)
        p_hi = _percentile_u8_from_hist(hist, high_pct)
        p99 = _percentile_u8_from_hist(hist, 99.0)
        mx = float(np.max(gray_u8))
    else:
        g = gray_u8.astype(np.float32)
        p_hi = float(np.percentile(g, high_pct))
        p99 = float(np.percentile(g, 99.0))
        mx = float(np.max(g))
    need = bool(p_hi >= saturate_at or p99 >= 242.0 or mx >= 249.0)
    hud = bool(p_hi >= 248.0 or (p99 >= 254.0 and mx >= 254.0))
    return need, hud, p_hi, p99, mx


def nir_compute_gray_cached(
    nir_bgr: np.ndarray,
    subsample: int = 4,
    max_side: int = 128,
) -> Tuple[np.ndarray, float]:
    """Compute downscaled gray once; return (gray_small, mean_brightness).

    Standardizes to max_side=128 for use in std/glare, also returns brightness.
    The brightness uses subsample for speed (same as _nir_mean_brightness_bgr).
    """
    k = max(1, int(subsample))
    h, w = nir_bgr.shape[:2]
    # Resize to max_side for std/glare usage
    m = max(h, w)
    if m > max_side:
        scale = max_side / float(m)
        tw, th = max(1, int(w * scale)), max(1, int(h * scale))
    else:
        tw, th = w, h
    small = cv.resize(nir_bgr, (tw, th), interpolation=cv.INTER_AREA)
    gray = cv.cvtColor(small, cv.COLOR_BGR2GRAY)
    brightness = float(np.mean(gray))
    return gray, brightness


def nir_glare_allowed(
    nir_brightness_mean: float,
    nir_raw_threshold: float,
    is_night_mode: bool,
    *,
    display_raw: bool = False,
) -> bool:
    """NIR anti-glare chỉ khi cảnh sáng / flare; night grayscale → không (tránh báo giả sau enhance).

    ``display_raw``: đang hiển thị buffer raw → luôn cho phép.
    """
    if display_raw or nir_brightness_mean >= nir_raw_threshold:
        return True
    return not is_night_mode


def nir_glare_eval(
    frame_bgr: np.ndarray,
    *,
    high_pct: float = 95.0,
    saturate_at: float = 233.0,
    use_fast: bool = True,
) -> Tuple[bool, bool]:
    g = _nir_gray_for_stats(frame_bgr)
    need, hud, _p_hi, _p99, _mx = _nir_glare_metrics_from_gray(
        g,
        high_pct=high_pct,
        saturate_at=saturate_at,
        use_fast=use_fast,
    )
    return need, hud


def nir_highlight_need_compress(
    frame_bgr: np.ndarray,
    high_pct: float = 95.0,
    saturate_at: float = 233.0,
) -> bool:
    need, _hud = nir_glare_eval(
        frame_bgr,
        high_pct=high_pct,
        saturate_at=saturate_at,
        use_fast=True,
    )
    return need


def nir_glare_hud_should_show(frame_bgr: np.ndarray) -> bool:
    _need, hud = nir_glare_eval(
        frame_bgr,
        high_pct=95.0,
        saturate_at=233.0,
        use_fast=True,
    )
    return hud


def nir_anti_glare_should_apply_bgr(
    frame_bgr: np.ndarray,
    high_pct: float = 95.0,
    saturate_at: float = 233.0,
) -> bool:
    return nir_highlight_need_compress(frame_bgr, high_pct, saturate_at)


def nir_a1_lite_tone_map_bgr(
    frame_bgr: np.ndarray,
    gamma: float = 0.72,
    roll_t: float = 0.92,
    roll_scale: float = 0.38,
    shadow_floor: float = 0.17,
    shadow_ceil: float = 0.48,
) -> np.ndarray:
    """A1-lite tone mapping."""
    gray = cv.cvtColor(frame_bgr, cv.COLOR_BGR2GRAY).astype(np.float32)
    g0 = np.clip(gray / 255.0, 1e-6, 1.0)
    g = np.power(g0, gamma)
    g = np.where(g > roll_t, roll_t + (g - roll_t) * roll_scale, g)
    ratio = np.clip(g / g0, 0.0, 1.55)
    span = max(shadow_ceil - shadow_floor, 1e-6)
    w = np.clip((g0 - shadow_floor) / span, 0.0, 1.0)
    ratio_eff = 1.0 + w * (ratio - 1.0)
    return np.clip(frame_bgr.astype(np.float32) * ratio_eff[..., None], 0, 255).astype(np.uint8)


def nir_anti_glare_bgr(
    frame_bgr: np.ndarray,
    high_pct: float = 95.0,
    saturate_at: float = 233.0,
    gamma: float = 0.72,
) -> np.ndarray:
    """C4 NIR: cổng nén + A1-lite một pass; không CLAHE sau nén."""
    if not nir_highlight_need_compress(frame_bgr, high_pct, saturate_at):
        return frame_bgr
    return nir_a1_lite_tone_map_bgr(frame_bgr, gamma=gamma)


class HybridNIREnhancer:
    """NIR pipeline: Dark/Bright Channel + Atmosphere Light + Adaptive CLAHE + detail.
    Khi tối (night mode): chuyển grayscale (SNR boost sqrt(3)) + brightness boost mạnh."""

    def __init__(
        self,
        proc_w: int = 320,
        proc_h: int = 240,
        patch_size: int = 5,
        update_rate: int = 8,
        *,
        detail_strength: float = 0.25,
        clahe_clip_scale: float = 1.0,
    ):
        self.proc_w = proc_w
        self.proc_h = proc_h
        self.patch = patch_size if patch_size % 2 == 1 else patch_size + 1
        self.update_rate = update_rate

        self.frame_count = 0
        self.last_A = np.array([0.7, 0.7, 0.7], dtype=np.float32)
        self.last_weight = None
        self.A_buffer: deque = deque(maxlen=10)
        self.A_buffer.append(self.last_A)
        self.brightness_buffer: deque = deque(maxlen=15)
        self.is_night_mode = False
        self._night_hyst = False
        self._night_hyst_ready = False

        _cs = float(np.clip(float(clahe_clip_scale), 0.25, 2.0))
        # Three fixed CLAHE objects selected by brightness — matches night_vision.py pattern.
        # Pre-created once, reused every frame; no per-frame clip recalculation.
        self.clahe_levels = {
            "very_dark": cv.createCLAHE(clipLimit=3.0 * _cs, tileGridSize=(4, 4)),
            "dark": cv.createCLAHE(clipLimit=2.0 * _cs, tileGridSize=(6, 6)),
            "medium": cv.createCLAHE(clipLimit=1.5 * _cs, tileGridSize=(8, 8)),
        }
        self.detail_strength = float(max(0.0, detail_strength))
        self.min_boost = 1.1
        self.max_boost = 1.8
        self.p = 0.05

    def _compute_channels(self, I_float: np.ndarray):
        min_ch = np.min(I_float, axis=2)
        max_ch = np.max(I_float, axis=2)
        dark = _min_filter(min_ch, self.patch)
        bright = _max_filter(max_ch, self.patch)
        return dark, bright

    def _estimate_atmosphere(self, I_float: np.ndarray, bright_map: np.ndarray) -> np.ndarray:
        threshold = np.quantile(bright_map, 1 - self.p)
        mask = bright_map >= threshold
        if np.any(mask):
            A = np.mean(I_float[mask], axis=0)
        else:
            idx = np.argmax(bright_map)
            y, x = np.unravel_index(idx, bright_map.shape)
            A = I_float[y, x]
        A = np.clip(A, 0.2, 0.9)
        if len(self.A_buffer) > 0:
            A = 0.7 * A + 0.3 * np.mean(self.A_buffer, axis=0)
        return A

    def _make_weight_map(self, dark_map: np.ndarray, bright_map: np.ndarray, A: np.ndarray) -> np.ndarray:
        weight = 1.0 - dark_map
        weight += 0.5 * np.abs(bright_map - np.mean(A))
        weight[bright_map > 0.7] *= 0.3
        weight = np.clip(weight, 0, 1)
        weight = cv.GaussianBlur(weight.astype(np.float32), (5, 5), 1.0)
        return weight

    def _apply_clahe_boost(
        self,
        bgr_small: np.ndarray,
        weight_map: Optional[np.ndarray],
        avg_brightness: float,
        *,
        is_night_mode: bool = False,
        cur_bright: float = 0.0,
    ) -> np.ndarray:
        """Single LAB pass: CLAHE + weight-map boost + unsharp + optional night-mode boost.

        CLAHE selection follows night_vision.py: 3 fixed pre-created objects selected by
        avg_brightness. No per-frame entropy computation (entropy mode removed to reduce
        ~0.2 ms/frame overhead and match the simpler, predictable cost of night_vision.py).

        Night-mode brightness boost is merged into this pass (eliminates the extra
        BGR→LAB→BGR round-trip that followed _apply_clahe_boost in the old code).
        """
        lab = cv.cvtColor(bgr_small, cv.COLOR_BGR2LAB)
        l, a, b = cv.split(lab)

        # Select CLAHE by brightness — identical to night_vision.py logic.
        if avg_brightness < 0.25:
            clahe = self.clahe_levels["very_dark"]
            base_boost = self.max_boost
        elif avg_brightness < 0.45:
            clahe = self.clahe_levels["dark"]
            base_boost = (self.max_boost + self.min_boost) / 2
        else:
            clahe = self.clahe_levels["medium"]
            base_boost = self.min_boost

        l_enh = clahe.apply(l).astype(np.float32) / 255.0
        if weight_map is not None:
            wm = cv.resize(weight_map, (l_enh.shape[1], l_enh.shape[0])) if weight_map.shape != l_enh.shape else weight_map
            l_enh = l_enh * (1.0 + (base_boost - 1.0) * wm)

        if self.detail_strength > 0:
            blur = cv.GaussianBlur(l_enh, (3, 3), 0.5)
            l_enh = l_enh + self.detail_strength * (l_enh - blur)

        # Night-mode brightness boost merged here — avoids second BGR↔LAB round-trip.
        if is_night_mode:
            night_boost = 2.2 if cur_bright < 0.15 else (1.6 if cur_bright < 0.25 else 1.3)
            l_enh = l_enh * night_boost

        l_out = np.clip(l_enh * 255, 0, 255).astype(np.uint8)
        return cv.cvtColor(cv.merge([l_out, a, b]), cv.COLOR_LAB2BGR)

    def _color_correct(self, bgr: np.ndarray, A: np.ndarray) -> np.ndarray:
        """30% shift về atmosphere light."""
        f = bgr.astype(np.float32) / 255.0
        avg = np.mean(f, axis=(0, 1))
        f += (A - avg) * 0.3
        return np.clip(f * 255, 0, 255).astype(np.uint8)

    def process(
        self,
        frame: np.ndarray,
        thermal_guide: Optional[np.ndarray] = None,
        precomputed_small: Optional[np.ndarray] = None,
    ) -> np.ndarray:
        """Xử lý 1 frame NIR. Khi tối: grayscale (3ch merge tăng SNR) + brightness boost.

        thermal_guide: raw thermal 80×62 for guided filter (Task 1.5). Optional.
        precomputed_small: pre-downscaled 320×240 BGR from FrameCache (Task 1.10). Optional.
        """
        orig_h, orig_w = frame.shape[:2]
        if precomputed_small is not None and precomputed_small.shape[:2] == (self.proc_h, self.proc_w):
            small = precomputed_small
        else:
            small = cv.resize(frame, (self.proc_w, self.proc_h))

        # Task 1.5: guided filter — upsampled thermal as guide for NIR denoising.
        # Requires opencv-contrib (ximgproc). Gracefully skipped if not available.
        if _HAS_XIMGPROC and thermal_guide is not None:
            guide_up = cv.resize(
                thermal_guide if thermal_guide.dtype == np.uint8
                else np.clip(thermal_guide, 0, 255).astype(np.uint8),
                (self.proc_w, self.proc_h),
                interpolation=cv.INTER_LINEAR,
            )
            guide_gray = cv.cvtColor(guide_up, cv.COLOR_GRAY2BGR) \
                if guide_up.ndim == 2 else guide_up
            # Apply guided filter on BGR small; radius=8, eps=1e-4 (~0.01²)
            small = cv.ximgproc.guidedFilter(
                guide=guide_gray, src=small, radius=8, eps=1e-4
            )

        self.frame_count += 1
        gray_small = cv.cvtColor(small, cv.COLOR_BGR2GRAY)
        cur_bright = float(np.mean(gray_small)) / 255.0
        self.brightness_buffer.append(cur_bright)
        # Schmitt quanh 0.45: tránh bật/tắt grayscale khi sáng lỡ cỡ
        _off, _on = 0.48, 0.40
        if not self._night_hyst_ready:
            self._night_hyst = cur_bright < 0.45
            self._night_hyst_ready = True
        elif self._night_hyst:
            if cur_bright > _off:
                self._night_hyst = False
        else:
            if cur_bright < _on:
                self._night_hyst = True
        self.is_night_mode = self._night_hyst

        if self.is_night_mode:
            small = cv.cvtColor(gray_small, cv.COLOR_GRAY2BGR)

        I_float = small.astype(np.float32) / 255.0

        need_update = (
            self.frame_count % self.update_rate == 0
            or self.last_weight is None
            or len(self.brightness_buffer) < 5
        )

        if need_update:
            dark, bright = self._compute_channels(I_float)
            A = self._estimate_atmosphere(I_float, bright)
            weight = self._make_weight_map(dark, bright, A)
            self.last_A = A
            self.last_weight = weight
            self.A_buffer.append(A)
        else:
            weight = self.last_weight

        avg_b = float(np.mean(self.brightness_buffer)) if self.brightness_buffer else cur_bright
        enhanced = self._apply_clahe_boost(
            small, weight, avg_b,
            is_night_mode=self.is_night_mode,
            cur_bright=cur_bright,
        )
        enhanced = self._color_correct(enhanced, self.last_A)

        return cv.resize(enhanced, (orig_w, orig_h))
