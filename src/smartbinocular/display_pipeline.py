"""display_pipeline.py — Display post-processing: luminance cap, color grading, temporal glare blend."""

from __future__ import annotations

from typing import Optional

import numpy as np
import cv2 as cv


def display_luminance_cap_bgr(frame_bgr: np.ndarray, l_max: int = 240) -> np.ndarray:
    """Trần độ sáng kênh L (LAB) — giảm chói màn Tier S4.

    Kept for backward compatibility. Use display_grade_and_cap_bgr for new code.
    """
    if frame_bgr is None or frame_bgr.size == 0:
        return frame_bgr
    lab = cv.cvtColor(frame_bgr, cv.COLOR_BGR2LAB)
    l, a, b = cv.split(lab)
    l2 = np.minimum(l.astype(np.int32), int(l_max)).astype(np.uint8)
    return cv.cvtColor(cv.merge([l2, a, b]), cv.COLOR_LAB2BGR)


def display_color_grade_bgr(
    frame_bgr: np.ndarray,
    *,
    brightness: float = 0.0,
    contrast: float = 1.0,
    saturation: float = 1.0,
    warmth: float = 0.0,
    shadows: float = 0.0,
    highlights: float = 0.0,
) -> np.ndarray:
    """[ENV] Display path only — một pass LAB nhẹ (Pi4-safe).

    Kept for backward compatibility. Use display_grade_and_cap_bgr for new code.

    - brightness: dịch L theo [-0.12, 0.12] * 255
    - contrast: co giãn L quanh 128
    - saturation: scale a,b quanh 128
    - warmth: dịch a (LAB)
    - shadows / highlights: nhẹ (lift shadow / nén highlight trên L)
    """
    if frame_bgr is None or frame_bgr.size == 0:
        return frame_bgr
    if (
        abs(brightness) < 1e-6
        and abs(contrast - 1.0) < 1e-6
        and abs(saturation - 1.0) < 1e-6
        and abs(warmth) < 1e-6
        and abs(shadows) < 1e-6
        and abs(highlights) < 1e-6
    ):
        return frame_bgr
    lab = cv.cvtColor(frame_bgr, cv.COLOR_BGR2LAB)
    l, a, b = cv.split(lab)
    lf = l.astype(np.float32)
    if abs(shadows) > 1e-6:
        mask = np.clip((128.0 - lf) / 128.0, 0.0, 1.0)
        lf = lf + shadows * 40.0 * mask
    if abs(highlights) > 1e-6:
        hm = np.clip((lf - 200.0) / 55.0, 0.0, 1.0)
        lf = lf - highlights * 35.0 * hm
    lf = lf + brightness * 255.0
    lf = (lf - 128.0) * float(contrast) + 128.0
    lf = np.clip(lf, 0.0, 255.0)
    af = a.astype(np.float32)
    bf = b.astype(np.float32)
    af = (af - 128.0) * float(saturation) + 128.0 + warmth * 40.0
    bf = (bf - 128.0) * float(saturation) + 128.0
    out = cv.cvtColor(
        cv.merge([lf.astype(np.uint8), np.clip(af, 0, 255).astype(np.uint8), np.clip(bf, 0, 255).astype(np.uint8)]),
        cv.COLOR_LAB2BGR,
    )
    return out


def display_grade_and_cap_bgr(
    frame_bgr: np.ndarray,
    *,
    l_max: int = 240,
    brightness: float = 0.0,
    contrast: float = 1.0,
    saturation: float = 1.0,
    warmth: float = 0.0,
    shadows: float = 0.0,
    highlights: float = 0.0,
) -> np.ndarray:
    """Single BGR↔LAB pass: color grading + luminance cap combined.

    Replaces sequential display_color_grade_bgr() + display_luminance_cap_bgr().
    Saves ~1 BGR↔LAB round trip on 800×480 per frame.

    - brightness: dịch L theo [-0.12, 0.12] * 255
    - contrast: co giãn L quanh 128
    - saturation: scale a,b quanh 128
    - warmth: dịch a (LAB)
    - shadows / highlights: nhẹ (lift shadow / nén highlight trên L)
    - l_max: trần L (Tier S4 luminance cap)
    """
    if frame_bgr is None or frame_bgr.size == 0:
        return frame_bgr
    lab = cv.cvtColor(frame_bgr, cv.COLOR_BGR2LAB)
    l, a, b = cv.split(lab)
    lf = l.astype(np.float32)
    if abs(shadows) > 1e-6:
        mask = np.clip((128.0 - lf) / 128.0, 0.0, 1.0)
        lf = lf + shadows * 40.0 * mask
    if abs(highlights) > 1e-6:
        hm = np.clip((lf - 200.0) / 55.0, 0.0, 1.0)
        lf = lf - highlights * 35.0 * hm
    lf = lf + brightness * 255.0
    lf = (lf - 128.0) * float(contrast) + 128.0
    lf = np.minimum(lf, float(l_max))
    lf = np.clip(lf, 0.0, 255.0)
    af = (a.astype(np.float32) - 128.0) * float(saturation) + 128.0 + warmth * 40.0
    bf = (b.astype(np.float32) - 128.0) * float(saturation) + 128.0
    return cv.cvtColor(
        cv.merge([
            lf.astype(np.uint8),
            np.clip(af, 0, 255).astype(np.uint8),
            np.clip(bf, 0, 255).astype(np.uint8),
        ]),
        cv.COLOR_LAB2BGR,
    )


class DisplayTemporalGlareBlend:
    """Tier S3: làm mượt khung hiển thị khi có highlight mạnh; reset khi Jerk."""

    def __init__(self, prev_weight: float = 0.42):
        self.prev_weight = float(prev_weight)
        self._prev: Optional[np.ndarray] = None

    def process(self, frame_bgr: np.ndarray, apply_blend: bool, reset: bool) -> np.ndarray:
        if frame_bgr is None:
            return frame_bgr
        if reset:
            self._prev = None
        if not apply_blend:
            self._prev = frame_bgr.copy()
            return frame_bgr
        if self._prev is None or self._prev.shape != frame_bgr.shape:
            self._prev = frame_bgr.copy()
            return frame_bgr
        a0 = 1.0 - self.prev_weight
        out = cv.addWeighted(frame_bgr, a0, self._prev, self.prev_weight, 0)
        self._prev = out.copy()
        return out
