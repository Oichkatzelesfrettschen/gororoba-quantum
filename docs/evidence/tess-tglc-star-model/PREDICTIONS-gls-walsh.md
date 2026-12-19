# Predictions: GLS-Walsh forced photometry along 2010 WD81

Exploratory: sectors 19, 59 and 73 of 2010 WD81 already carry the forced-recovery scores of
[tno2-forced-recovery.md](tno2-forced-recovery.md), so a pass here is an exploratory result on spent sectors and
never a confirmatory detection. Written before gls_forced_recovery.py runs on any field.

## Inputs and statistic

- Fields: 2010 WD81 sectors 19, 59 and 73 (the retained squares of tno2-forced-inputs.tsv) and the ED138 controls
  in sectors 39 and 66 (V 19.6, published S/N 5.1 and 14.6).
- Star model: the TGLC fit of tno2_forced_recovery.py (get_psf factor 2, fit_cube power 1.4), masked pixels NaN.
- Photometry: `tess.gls_photometry.gls_track_stack` with its defaults (background window 1.5 to 5.0 days,
  exclusion radius 3, partial support allowed) on the forward path, the time-reversed path and 84 offset tracks
  8 to 48 pixels to each side along the path normal (the OFFSETS of tno2_forced_recovery.py).
- Per track: the inverse-variance S/N (IVW amplitude over its standard error) and the Walsh high-sequency S/N.
- Calibrated score of a field: (S/N of the forward track - median of the 84 offset S/N) / (1.4826 MAD of the 84
  offset S/N); the same for the reversed track. The three-sector combination concatenates the bins of the three
  sectors per track (`multisector_ivw_combine`) and scores it the same way.

## Predictions

- G-W1, variance model: the robust scatter (1.4826 MAD) of the 84 offset IVW S/N exceeds 2 in every field, because
  the per-pixel variance ignores spatially correlated star-subtraction residual. Against: a robust scatter in
  [0.7, 1.5] in at least three of the five fields.
- G-W2, Walsh null: the robust scatter of the offset Walsh high-sequency S/N exceeds 1.5 in every field, since its
  controls see neither a constant bias nor the correlation of shared background bins. Against: at most 1.5 in at
  least three fields.
- G-W3, calibration: the ED138 calibrated forward score exceeds 3 and its calibrated reverse lies within (-3, 3) in
  sectors 39 and 66. Against: the condition fails in both sectors.
- G-W4, TNO-2: the calibrated forward score lies below 3 in each of sectors 19, 59 and 73 and in the three-sector
  combination. Against: a calibrated forward score above 3 with a calibrated reverse inside (-3, 3).
