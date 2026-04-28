# Phase 3 Run Manifest

Index of every dated eval CSV. Each row includes the git commit hash and manifest SHA-256 at run time.
Raw per-image CSVs (>5 MB) are gitignored; aggregated summaries are committed.

| CSV | git | manifest_sha | note |
|-----|-----|-------------|------|
| docs/tables/iqa/raw/mis_dispatch_matrix.csv | f71e50f | manifest_v2 | Round 0: baseline 6×9 mis-dispatch matrix, pre-guard, manifest_v2 |
| round_2026-04-28.csv | f1a3c48 | 5f9aecb5e1ea | Round 1: M3/M4 tuning — A ds=0.35 night_clear, B clip=0.5 nir_night, C high_pct=90 glare/backlight, D omega=0.92 fog |
