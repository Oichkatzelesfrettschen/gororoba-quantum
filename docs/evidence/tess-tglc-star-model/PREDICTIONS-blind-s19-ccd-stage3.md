# Prediction: stage 3 blind search of sector 19 camera 1 CCD 4

Committed with the code that runs it and before any stage 3 pass exists. Stage 2's records keep their bytes.

## Detector

- Background: variant V2k30 of [background-selection-results.md](background-selection-results.md): the stage 2
  window residual (bins 1.5 to 5 days away, at least 4 on each side), less its projection onto the top 30 temporal
  singular vectors of each core's square, with the per-pixel variance (1.4826 MAD over bins)^2 floored at 0.1 of its
  median (`stage3_background` in blind_search_ccd.py).
- Score: the stage 2 matched filter, Huber robust score and track grid (14 distances, about 15,930 distinct integer
  tracks per core), stacked by the fused kernel (`fused_search`), which reproduces stage 2's peak lists row for row.
- Normalization: the empirical random-path null (`empirical_null`): 24 tracks drawn from the core's grid (seed 0),
  their robust scores pooled within 50 pixels; the normalized score is (robust - local mean) / local scale, and peaks
  are found on it (statistic `snr`).
- Passes: forward, time-reversed and flux injections (`search3 BINNED OUT MODE`), over all 64 cores; admission by
  `admit3` with R3 the largest reversed normalized peak, vetting by the stage 2 orbit split on the robust scale.

## Predictions

- S3-1 (null): R3 lies between 5.5 and 9.
- S3-2 (flux completeness, threshold R3): 2 times 1.43 e/s at least 90 percent; 1 times at least 70 percent (stage
  2: 54); 0.5 times (0.72 e/s, near 2010 WD81's measured 0.81 e/s) at least 20 percent (stage 2: 0).
- S3-3 (known bodies; regression, not blind, since their stage 2 scores are seen): 2003 VS2, 2010 WD81 and Chaos each
  give a forward normalized peak within 2 px above R3.
- S3-4: 2018 RW137 and 143991 stay below R3 (their spots and fluxes in [detection-budget.md](detection-budget.md)).
- S3-5 (uniformity): the coefficient of variation of the 64 per-core reversed maxima falls below stage 2's.

Against the detector: S3-2's 1 times line at or below 54 percent means the background and normalization bring no
completeness over stage 2. An uncatalogued forward peak above R3 is a candidate only; a claim of a new object needs the
orbit split, a segment-consistency test and an independent sector or archival detection, none of which this pass
supplies.
