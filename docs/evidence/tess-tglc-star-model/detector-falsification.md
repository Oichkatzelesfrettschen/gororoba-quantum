# Falsification of the claim that the TESS moving-object detector is optimized

Claim under test (owner request, 2026-12-20): the finding algorithms, methods and mathematics are optimized from
first principles. Each row below states one component, the evidence that bears on it and the row or change that
resolves it. Evidence classes: **measured** (a committed table), **derived** (algebra stated here), **reported**
(a cited publication).

## Verdicts

| Component | Evidence | Verdict | Resolution |
|---|---|---|---|
| Sensitivity on the known object | measured: GLS calibrated forward scores of 2010 WD81 are 5.17, 2.49 and 3.36 in sectors 19, 59 and 73 ([gls-walsh/scores.tsv](gls-walsh/scores.tsv)); reported: Han et al. (arXiv:2611.18452v1, Table 2) give blind local S/N 10.1, 9.7 and 8.8 | refuted: the detector extracts 26 to 51 percent of the published S/N | the rows below |
| Noise model of the per-track estimator | measured: the formal IVW S/N of the forward track is 19.7, 18.0 and 13.1 (30.3 and 44.1 for ED138 39 and 66), and the offset scatter is 3.9, 12.3 and 4.2 times the formal error (3.1 and 5.2 for ED138); bin residuals of the 84 offset tracks, each normalized by its formal error about its track's weighted mean, have robust scale 1.12 to 1.54 but excess kurtosis 14 to 280, with 1.4 to 4.4 percent of bins beyond 5 robust standard deviations (exploratory, retained `gls.npz` of the five fields) | refuted: the inverse-variance mean is the maximum-likelihood estimator only for Gaussian bins, and a few contaminated bins set each offset track's score | robust per-track amplitude, [PREDICTIONS-robust-amplitude.md](PREDICTIONS-robust-amplitude.md) |
| Shared time systematics as the source of the scatter | derived: a track's IVW amplitude is its bin series projected on the constant vector under the inverse-variance inner product, so removing time modes shared by the tracks changes every amplitude only by the mode's weighted mean, which the offset median subtracts up to the spread of the track weights | refuted as a remedy | none: the scatter is track-specific, which the tail measurement above locates |
| Bin variances at orbit gaps | measured: one bin before a 2.93 day gap carries 5.50 of the ED138 sector 66 reverse S/N of 10.13 at 3.0 day lags ([gls-window-results.md](gls-window-results.md)) | refuted: a minimum-sample rule is absent | MATH-411; the robust amplitude bounds one bin's influence and is scored on that reverse track |
| Flux unit across sectors | measured: the ePSF grid sums differ by 8.6 to 15.8 times between sectors ([gls-walsh/flux-scale.tsv](gls-walsh/flux-scale.tsv)) | refuted: amplitudes of different sectors share no unit | MATH-414 |
| Offset null of sector 59 | measured: offset IVW S/N median -12.7 with scatter 12.3 | open: biased null | MATH-412 |
| Known-answer controls | measured: GLS scores exist for ED138 sectors 39 and 66 only | incomplete: sectors 12, 93 and 104 are unscored under GLS | MATH-413; the held-out arm of the robust prediction scores them |
| Search over unknown orbits | measured: no blind-search pipeline runs the GLS detector; per-track GLS costs one patch fit per bin per track | absent | the sector 19 blind search row |
| Cayley-Dickson structures as detector inputs | measured: the Walsh sign calibration calibrates no bias (its docstring) and its rank readings bound no p-value below 8/85 over 8 looks ([gls-walsh-results.md](gls-walsh-results.md)) | unsupported: no structure of the de Marrais hierarchy has yet improved a detector score | tested one candidate at a time, each against random sign flips of equal count on held-out fields |
