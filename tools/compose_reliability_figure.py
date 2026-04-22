"""compose_reliability_figure.py — P3-A: composite three per-class reliability PNGs into one figure.

Source PNGs are produced by train_classifier.py (plot_reliability_diagrams) from OOF
CV predictions at training time.  This script assembles them into a publication-ready
3-panel figure without requiring raw probability arrays.

Usage:
    python tools/compose_reliability_figure.py
    python tools/compose_reliability_figure.py --stem rf_phase1_retrain_optical12
    python tools/compose_reliability_figure.py --src models/baseline --out docs/figures/reliability_night_classes.png
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib.image as mpimg
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent

NIGHT_CLASSES = ["night_clear", "normal_night", "nir_night"]
DEFAULT_STEM = "rf_phase1_retrain_optical12"
DEFAULT_SRC = ROOT / "models" / "baseline"
DEFAULT_OUT = ROOT / "docs" / "figures" / "reliability_night_classes.png"


def compose(
    stem: str,
    src_dir: Path,
    out_path: Path,
    dpi: int = 150,
) -> None:
    pngs = [src_dir / f"{stem}_reliability_{cls}.png" for cls in NIGHT_CLASSES]
    missing = [p for p in pngs if not p.is_file()]
    if missing:
        for p in missing:
            print(f"[error] PNG not found: {p}", file=sys.stderr)
        sys.exit(1)

    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    for ax, cls, png in zip(axes, NIGHT_CLASSES, pngs):
        img = mpimg.imread(str(png))
        ax.imshow(img)
        ax.axis("off")
        ax.set_title(cls.replace("_", " ").title(), fontsize=12, pad=6)

    # suptitle before tight_layout so rect can reserve vertical space for it
    fig.suptitle(
        "Reliability Diagrams — Night-Vision ENV Classifier (OOF CV Predictions)",
        fontsize=13,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.96])

    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=dpi, bbox_inches="tight")
    plt.close(fig)
    print(f"Written: {out_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Composite reliability PNGs into a 3-panel figure")
    parser.add_argument("--stem", default=DEFAULT_STEM, help="Bundle filename stem (no extension)")
    parser.add_argument("--src", type=Path, default=DEFAULT_SRC, help="Directory containing source PNGs")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help="Output PNG path")
    parser.add_argument("--dpi", type=int, default=150)
    args = parser.parse_args()
    compose(args.stem, args.src, args.out, dpi=args.dpi)


if __name__ == "__main__":
    main()
