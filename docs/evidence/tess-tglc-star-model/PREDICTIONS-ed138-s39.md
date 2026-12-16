# Predictions: 2026 ED138 control, Sector 39 alone (discriminates a field-specific from a pipeline failure)

Status: written 2026-12-10T19:06:48.915Z before any S39 pixel data is fetched or evaluated. Parent record:
PREDICTIONS-ed138-control.md (sha256 6d9425e6cab9468fb481877b5740c58b2ad226ff62c476a426733a3c05262851), whose P1-P4
definitions, frozen protocol (FROZEN-CHOICES.md) and counts-against rules carry over unchanged except where stated.

## Observation that motivates the run
S12 failed P3: reversed-time S/N 61.0 (median only) and -6.7 (TGLC), against |S/N| < 3; out-of-sample control S/N std
4.52 and 5.92, against [0.8, 1.25]. The S12 path passes 2.0 px (0.69 arcmin) from the core of NGC 6388.

## Footprint check (exploratory, measured before this record; footprint.py, Gaia DR3 count within 1 px of 8 path points)
- S12: Gaia density along the path 13.1-64.9 per px^2 (median 18.5); closest approach to NGC 6388 1.96 px.
- S39: Gaia density along the path 8.6-12.7 per px^2 (median 11.3); closest approach to NGC 6388 302 px, outside the
  140 px cutout. The owner's overturn condition (S39 also crossing a dense field) does not hold.

## Hypotheses
- H_field: the S12 failure comes from the cluster core on the path.
- H_pipe: the failure comes from the pipeline (correlated frame noise, weights fitted per image, reference medians).

## Predictions under H_field (each counts against H_field when it fails)
- F1: P3 passes in S39 for the TGLC pipeline: reversed-time |S/N| < 3 and out-of-sample control S/N std in [0.8, 1.25].
- F2: P1 S/N in [0.6, 1.4] x 5.1 = [3.1, 7.1].
- F3 (weak, labeled): the lag-1 autocorrelation of the weighted control-flux residuals falls below its S12 value 0.97.

## Decision
- F1 holds: H_field survives; S12 is excluded as a crowded-field sector, and the run proceeds to S66, S93, S104.
- F1 fails: H_pipe; rework the pipeline (owner's instruction of 2026-12-10) before any further sector, starting with
  the frame-to-frame correlation and the per-image weights.
- F2 alone failing with F1 holding: a flux-scale or sensitivity deficit; localize it through P4 before the next sector.

## Cadence
S39 has 3879 frames at 600 s. A binning choice, if any, is fixed in an addendum below before the S39 pixels are
evaluated, with its source (Han et al. 2026, arXiv 2611.18452, Sec. 2.1: 3-hour averages, residual noise within 0.3%).


## Addendum A (written 2026-12-10T19:17:17.713Z, before S39 pixels are fetched)

Protocol changes for S39 and later sectors, from the reconciliation of the agy cadence analysis
(RECONCILIATION-cadence.md). Primary estimator (scored by F1-F3):
- Frames are filtered by the frozen quality mask and joint finiteness, then averaged in fixed 3-hour clock windows
  (Han et al. 2026, arXiv 2611.18452, Sec. 2.1); a bin needs at least 3 surviving frames and never spans a gap; its
  time is the mean of its surviving frame times. The TGLC fit, the 1.5-3 d reference medians (block = 1 on bins) and
  forced photometry run on the bins.
- The Gaia DR3 source list is complete to the TGLC magnitude limit (the 50,000-row cap is lifted and the count logged).
- Weights: control-track variance scaled by the pixel noise under the ePSF at the object's position (2610.40106, Sec. 2).
Secondary estimators, reported beside the primary and not scored: frozen weights (1/variance only); stray-light bit
2048 dropped; S39 unbinned 10-min P2 with block = 18.
Added check P4_raw: 20 moving ePSF injections into the raw frames before binning, star model and reference median;
median recovery predicted in [0.85, 1.05].
Fidelity check: 3-hour binned P2 S/N within 10% of unbinned P2 S/N on S39; outside it, the later sectors use 1-hour bins.


## Addendum B (written 2026-12-10T19:19:47.517Z, before S39 pixels are fetched; supersedes the Decision above where they differ)

Addendum A changes three things at once (bins, the full Gaia list, the weights), so F1 on S39 alone no longer
separates H_field from H_pipe. The order and reading below replace the Decision section; Addendum A keeps its text.

### Step 1 (exploratory, cached S12, no download)
Run on the cached S12 pixels: the frozen pipeline; then each change alone (3-hour bins; complete Gaia list; weights
below); then all three. Score P3 (reversed-time |S/N| < 3, out-of-sample control S/N std in [0.8, 1.25]) for each.
Labeled exploratory: it chooses nothing about S39 except whether S39 runs at all (it runs in every case).

### Joint reading of S12 (revised) and S39 (revised)
- Revised S12 passes P3: the frozen pipeline was at fault (H_pipe); S39 then tests the revised pipeline in a sparse field.
- Revised S12 fails P3 and revised S39 passes: H_field (the cluster core) survives.
- Both fail: the revised pipeline still fails; rework before any further sector (owner instruction of 2026-12-10).

### Gaia source list
The 50,000 rows of S12 come from tglc's synchronous Gaia.cone_search (tglc/ffi_cut.py), capped by the archive and
ordered by distance from the cutout centre, so the outer field lost its stars. The revision uses an asynchronous job
with no row cap. Accepted only when the logged count lies in 1.6e5-3.5e5 for the cutout (2610.40106, Sec. 2); get_psf
time and peak memory are re-measured at that size.

### Weight formula (fixed here, uses no object flux)
- sigma_p^2: per-pixel variance of the residual cube, 1.4826 x MAD over the good frames (or bins) of the sector,
  excluding at each pixel the frames whose object mask (3 px) covers it.
- n_i = [ sum_p psi_{i,p}^2 / sigma_p^2 ]^(-1), with psi_i the unit-sum ePSF stamp at the object's predicted position
  in frame i (the pixel-noise variance of a forced flux there).
- var_i = s_i^2 x n_i / median_i(n_i), with s_i^2 the sample variance (ddof 1) of the forced flux over the 84 controls
  in frame i. w_i = 1 / var_i.
- The object, the 84 controls, the reversed-time track and the injections all use the same w_i.

### Binning fidelity (replaces the 10% P2 test of Addendum A)
On S39: the binned/unbinned ratio of P4_raw median recovery in [0.95, 1.05], and the binned/unbinned ratio of the
weighted control scatter in [0.85, 1.20]. Outside either band, the later sectors use 1-hour bins.

### Timing predictions (agy gemini-4-carbon-medium analysis, section D)
S39: both tiles in 45-70 s concurrently with one attempt each; Source_cut at most 250 s (re-predicted after the Gaia
change: at most 400 s); fit_psf at most 0.24 s per bin at 10 workers; peak RSS at most 2.5 GB; S39 done within 6 min of
start. Four sectors end to end: 11-12 min, target under 20 min, outer bound 1 h.
