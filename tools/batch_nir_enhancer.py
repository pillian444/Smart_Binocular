"""batch_nir_enhancer.py — Offline still-image IQA for NIR buckets A, B, D.

Routes each image through the bucket dispatcher and measures proxy IQA metrics
(log_rms_contrast, pct_saturated, pct_crushed, hist_entropy, local_contrast_std).

IMPORTANT — still_image_cold_start_mode:
    HybridNIREnhancer (Bucket A) is stateful: frame_count gates the heavy channel-
    estimation path at frame_count % update_rate == 0. This tool forces update_rate=1
    and calls reset() per image so every image uses the heavy path. This does NOT
    replicate live-video temporal EMA behavior. All output is labelled
    run_mode=still_image_cold_start_mode.

Excluded buckets:
    C (normal_day / glare — not core thesis night claim)
    E (RainTemporalMedian — requires a frame sequence, not a single still)
    F (nir_transition_blend — passthrough, trivially unchanged)

Usage:
    python tools/batch_nir_enhancer.py \\
        --manifest data/eval/nir_val/manifest.csv \\
        --bucket A \\
        --out docs/tables/iqa/batch_nir_iqa.csv

    # Run all MVP buckets at once:
    python tools/batch_nir_enhancer.py \\
        --manifest data/eval/nir_val/manifest.csv \\
        --bucket A B D \\
        --out docs/tables/iqa/batch_nir_iqa.csv

Manifest CSV format (required columns): path, env_class
Optional columns: label (alias for env_class), split
"""

from __future__ import annotations

import argparse
import csv
import os
import sys
import time
from pathlib import Path

import cv2 as cv
import numpy as np

# Ensure src/ is importable when run from repo root.
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from _iqa_metrics import compute_iqa_metrics  # type: ignore[import]
from smartbinocular.nir_pipeline import (
    HybridNIREnhancer,
    nir_nir_night_clahe,
    nir_dehaze_lite,
)

_MVP_BUCKETS = {"A", "B", "D"}
_BUCKET_LABELS = {
    "A": "HybridNIREnhancer",
    "B": "nir_nir_night_clahe",
    "D": "nir_dehaze_lite",
}

_OUTPUT_FIELDS = [
    "path", "env_class", "bucket", "bucket_fn", "run_mode",
    "before_log_rms_contrast", "before_pct_saturated", "before_pct_crushed",
    "before_hist_entropy", "before_local_contrast_std",
    "after_log_rms_contrast", "after_pct_saturated", "after_pct_crushed",
    "after_hist_entropy", "after_local_contrast_std",
    "proc_ms",
]


def _load_manifest(path: str) -> list[dict]:
    rows = []
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Accept both 'path' and 'image_path' as the image column.
            img_path = row.get("path") or row.get("image_path", "")
            env = row.get("env_class") or row.get("label", "unknown")
            if img_path:
                rows.append({"path": img_path, "env_class": env})
    return rows


def _load_gray_bgr(img_path: str) -> tuple[np.ndarray, np.ndarray] | None:
    bgr = cv.imread(img_path, cv.IMREAD_COLOR)
    if bgr is None:
        return None
    gray = cv.cvtColor(bgr, cv.COLOR_BGR2GRAY)
    return gray, bgr


def _process_bucket_a(bgr: np.ndarray, enhancer: HybridNIREnhancer) -> np.ndarray:
    enhancer.reset()
    return enhancer.process(bgr)


def _process_bucket_b(bgr: np.ndarray) -> np.ndarray:
    return nir_nir_night_clahe(bgr)


def _process_bucket_d(bgr: np.ndarray) -> np.ndarray:
    return nir_dehaze_lite(bgr)


def _run_bucket(bucket: str, bgr: np.ndarray, enhancer: HybridNIREnhancer) -> tuple[np.ndarray, float]:
    t0 = time.perf_counter()
    if bucket == "A":
        out = _process_bucket_a(bgr, enhancer)
    elif bucket == "B":
        out = _process_bucket_b(bgr)
    elif bucket == "D":
        out = _process_bucket_d(bgr)
    else:
        raise ValueError(f"Unsupported MVP bucket: {bucket}")
    ms = (time.perf_counter() - t0) * 1000.0
    return out, ms


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True, help="CSV with columns: path, env_class")
    parser.add_argument("--bucket", nargs="+", choices=list(_MVP_BUCKETS), default=list(_MVP_BUCKETS),
                        help="Buckets to run (A B D; default: all)")
    parser.add_argument("--out", default=None, help="Append results to this CSV file")
    parser.add_argument("--proc-w", type=int, default=320, help="HybridNIREnhancer proc width")
    parser.add_argument("--proc-h", type=int, default=240, help="HybridNIREnhancer proc height")
    parser.add_argument("--dry-run", action="store_true", help="Process first 10 images only")
    args = parser.parse_args()

    manifest = _load_manifest(args.manifest)
    if not manifest:
        print(f"ERROR: no rows found in manifest {args.manifest}", file=sys.stderr)
        sys.exit(1)

    if args.dry_run:
        manifest = manifest[:10]
        print(f"[dry-run] Processing {len(manifest)} images", file=sys.stderr)

    # One enhancer per run — reset() is called per image inside _process_bucket_a.
    # update_rate=1 ensures heavy path always runs (no frame_count gating).
    enhancer = HybridNIREnhancer(
        proc_w=args.proc_w,
        proc_h=args.proc_h,
        update_rate=1,  # still_image_cold_start_mode: always run heavy path
    )

    buckets = args.bucket
    print(f"[batch_nir_enhancer] {len(manifest)} images × {len(buckets)} buckets "
          f"= {len(manifest) * len(buckets)} rows  run_mode=still_image_cold_start_mode",
          file=sys.stderr)

    out_rows = []
    for entry in manifest:
        img_path = entry["path"]
        env_class = entry["env_class"]

        loaded = _load_gray_bgr(img_path)
        if loaded is None:
            print(f"  SKIP (cannot read): {img_path}", file=sys.stderr)
            continue
        gray_before, bgr = loaded
        metrics_before = compute_iqa_metrics(gray_before)

        for bucket in buckets:
            try:
                out_bgr, proc_ms = _run_bucket(bucket, bgr, enhancer)
            except Exception as exc:
                print(f"  ERROR bucket {bucket} on {img_path}: {exc}", file=sys.stderr)
                continue

            gray_after = cv.cvtColor(out_bgr, cv.COLOR_BGR2GRAY)
            metrics_after = compute_iqa_metrics(gray_after)

            row = {
                "path": img_path,
                "env_class": env_class,
                "bucket": bucket,
                "bucket_fn": _BUCKET_LABELS[bucket],
                "run_mode": "still_image_cold_start_mode",
                "before_log_rms_contrast": metrics_before["log_rms_contrast"],
                "before_pct_saturated": metrics_before["pct_saturated"],
                "before_pct_crushed": metrics_before["pct_crushed"],
                "before_hist_entropy": metrics_before["hist_entropy"],
                "before_local_contrast_std": metrics_before["local_contrast_std"],
                "after_log_rms_contrast": metrics_after["log_rms_contrast"],
                "after_pct_saturated": metrics_after["pct_saturated"],
                "after_pct_crushed": metrics_after["pct_crushed"],
                "after_hist_entropy": metrics_after["hist_entropy"],
                "after_local_contrast_std": metrics_after["local_contrast_std"],
                "proc_ms": round(proc_ms, 3),
            }
            out_rows.append(row)

    if not out_rows:
        print("No output rows produced.", file=sys.stderr)
        sys.exit(1)

    writer = csv.DictWriter(sys.stdout, fieldnames=_OUTPUT_FIELDS)
    writer.writeheader()
    writer.writerows(out_rows)

    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        write_header = not out_path.exists()
        with open(out_path, "a", newline="") as f:
            w = csv.DictWriter(f, fieldnames=_OUTPUT_FIELDS)
            if write_header:
                w.writeheader()
            w.writerows(out_rows)
        print(f"\nWrote {len(out_rows)} rows to {out_path}", file=sys.stderr)

    # Per-bucket summary to stderr
    from collections import defaultdict
    by_bucket: dict = defaultdict(list)
    for r in out_rows:
        by_bucket[r["bucket"]].append(r)
    print("\n--- per-bucket summary ---", file=sys.stderr)
    for b, rows in sorted(by_bucket.items()):
        delta_contrast = [r["after_log_rms_contrast"] - r["before_log_rms_contrast"] for r in rows]
        mean_delta = sum(delta_contrast) / len(delta_contrast)
        pct_sat_mean = sum(r["after_pct_saturated"] for r in rows) / len(rows)
        print(f"  Bucket {b} ({_BUCKET_LABELS[b]}): n={len(rows)} "
              f"Δlog_rms={mean_delta:+.4f}  pct_sat_after={pct_sat_mean:.4f}", file=sys.stderr)


if __name__ == "__main__":
    main()
