# Expected Calibration Error — Night Classes

Source: `models/baseline/rf_phase1_retrain_optical12.json` (`ece_by_night_class`).
ECE computed from OOF cross-validation predictions via isotonic calibration (10 bins, uniform width).

| Class | ECE |
|---|---|
| `night_clear` | 0.0186 |
| `normal_night` | 0.0289 |
| `nir_night` | 0.0163 |

All three night classes achieve ECE < 0.03, indicating that the calibrated predicted probabilities
closely match observed outcome frequencies on held-out CV folds.
The chosen confidence gate (`ml_confidence_threshold = 0.62`) is defended in the threshold sweep
table (`threshold_sweep.csv`).
