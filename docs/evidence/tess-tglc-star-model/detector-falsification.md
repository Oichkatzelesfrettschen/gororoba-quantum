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
| Bin variances at orbit gaps | measured: one bin before a 2.93 day gap carries 5.50 of the ED138 sector 66 reverse S/N of 10.13 at 3.0 day lags ([gls-window-results.md](gls-window-results.md)) | refuted: a minimum-sample rule is absent | a background-sample rule ([PREDICTIONS-gap-variance.md](PREDICTIONS-gap-variance.md)); the robust amplitude bounds one bin's influence and is scored on that reverse track |
| Flux unit across sectors | measured: the ePSF grid sums differ by 8.6 to 15.8 times between sectors ([gls-walsh/flux-scale.tsv](gls-walsh/flux-scale.tsv)) | refuted: amplitudes of different sectors share no unit | a unit-response kernel ([PREDICTIONS-flux-unit.md](PREDICTIONS-flux-unit.md)) |
| Offset null of sector 59 | measured: offset IVW S/N median -12.7 with scatter 12.3 | open: biased null | a test of a constant residual along each track |
| Known-answer controls | measured: GLS scores exist for ED138 sectors 39 and 66 only | incomplete: sectors 12, 93 and 104 are unscored under GLS | GLS runs of the held-out sectors with a combination rule fixed first; the held-out arm of the robust prediction scores them |
| Search over unknown orbits | measured: no blind-search pipeline runs the GLS detector; per-track GLS costs one patch fit per bin per track | absent | the sector 19 blind search row |
| Cayley-Dickson structures as detector inputs | measured: the Walsh sign calibration calibrates no bias (its docstring) and its rank readings bound no p-value below 8/85 over 8 looks ([gls-walsh-results.md](gls-walsh-results.md)) | unsupported: no structure of the de Marrais hierarchy has yet improved a detector score | tested one candidate at a time, each against random sign flips of equal count on held-out fields |

## Outcomes of the resolutions

Each resolution ran against a prediction committed before its run. The verdicts above stand as recorded; this section
gives what each resolution measured.

| Component | Resolution and result | State |
|---|---|---|
| Noise model of the per-track estimator | Huber M-estimate ([gls-robust-results.md](gls-robust-results.md)): offset scatter falls from 2.4 to 12.3 to 1.3 to 2.6 times the formal error; 2010 WD81 rises to 9.89, 5.89 and 5.42 (96 to 98 percent of the published S/N in sector 19, 56 to 62 percent in sectors 59 and 73); RB-1 to RB-5a hold, RB-5b fails (held-out ED138 sector 104: IVW 15.62, Huber 13.17) | resolved where bins are heavy-tailed; Huber loses up to 16 percent on near-Gaussian bins, cause open |
| Sensitivity on the known object | per-sector Huber scores 9.89, 5.89 and 5.42 ([gls-robust-results.md](gls-robust-results.md)); the three-sector combination of [gls-flux-results.md](gls-flux-results.md) (12.66 Huber, 6.53 IVW) restates those spent scores, since its rule was written with them in view | the published per-sector S/N is matched in sector 19 and not in sectors 59 and 73; a combined score on an unspent sector is open |
| Bin variances at orbit gaps | four background samples per side and a 0.1 relative floor ([gls-gap-results.md](gls-gap-results.md)): the ED138 sector 66 gap bin leaves its track and the reverse falls from 4.06 to 2.22; GV-3 fails, so small-sample variances do not explain the understated formal error | resolved for the gap defect; the scatter belongs to the estimator row |
| Flux unit across sectors | unit-response kernel ([gls-flux-results.md](gls-flux-results.md)): amplitudes 0.932, 1.071 and 0.872, chi-square 0.26 (Huber) against 104 before | resolved |
| Offset null of sector 59 | exploratory (`gls_forced_recovery.py nullcentre` on the retained `gls.npz`): the Huber offset S/N median is -0.25 where IVW gives -12.71; a constant residual along each track would shift both estimates alike, since the Huber location estimate is shift-equivariant; hypothesis: a minority of heavy-tailed bins carries the bias | the annulus-pedestal form of the constant residual is refuted by a committed prediction ([annulus-residual-results.md](annulus-residual-results.md)); the cause of the bias stays open |
| Known-answer controls | held-out ED138 sectors 12 and 104 calibrate at 6.68 and 13.17 (Huber) with reverses inside (-1, 1); sector 93's square leaves the science pixels | scored |
| Search over unknown orbits | sector 19 blind search, stage 1 ([blind-s19-results.md](blind-s19-results.md)): on the 140 pixel square the robust stack ranks 2010 WD81 first, recovers 2x injections 16 of 16 times, and finds no other peak above its reversed null | the square is 0.5 percent of the CCD; the full CCD needs a successor prediction |
| Cayley-Dickson structures as detector inputs | [cd-bridge-results.md](cd-bridge-results.md): every sign table to 256 dimensions is Hadamard, so its sign-flip null equals the Walsh family's in mean square; the tree stack is not worth building at a measured 4 minutes a search; box kites, sand mandalas and A_5 have no entry point into the detector | negative, with falsifiers recorded; the sign table's Hadamard property at every dimension stays a hypothesis |
