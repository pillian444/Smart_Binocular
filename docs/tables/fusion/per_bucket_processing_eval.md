# Per-Bucket Processing Evaluation

| processing_bucket | processing_bucket_source | status | n | metric_tier | pairing_tier | input_data_type | fusion_source | caveat |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| night_hybrid_enhance | algorithm_forced | measured | 584 | Tier 2 | frame_strict | paired NIR video + thermal display/heatmap-like video | none | offline forced bucket; not runtime bucket performance |
| nir_mono_clahe | algorithm_forced | measured | 584 | Tier 2 | frame_strict | paired NIR video + thermal display/heatmap-like video | none | offline forced bucket; not runtime bucket performance |
| highlight_tone_map | algorithm_forced | measured | 584 | Tier 2 | frame_strict | paired NIR video + thermal display/heatmap-like video | none | offline forced bucket; not runtime bucket performance |
| fog_dehaze_lite | algorithm_forced | measured | 584 | Tier 2 | frame_strict | paired NIR video + thermal display/heatmap-like video | none | offline forced bucket; not runtime bucket performance |
| rain_temporal_median | unknown | not measured | 0 | Tier 3 |  |  | none | rain_temporal_median requires sequence/rain evidence; not measured on this paired set. |
| dawn_dusk_blend | unknown | missing evidence | 0 | Tier 3 |  |  | none | No paired samples or explicit metadata for this processing bucket. |
