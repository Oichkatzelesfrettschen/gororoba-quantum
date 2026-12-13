# Detector and aperture review

T3 covers numerical fitting on masked observations. The reviewed
implementation a40865879 uses the protocol and correction in its two
parents. The local checks cover the real detector geometry, physical
time reversal, projection algebra and retention of missing outcomes.
Neon high times out without findings. Sonnet high reports a quota
limit. Muse supplies the adversarial review. Flint reads the
observational assumptions. DeepSeek reports a free quota limit and
SubQ supplies the mathematical reading. The readers receive source
and protocol excerpts. The numerical checks below use the raw inputs.

## Dispositions

* The offset-bypass objection fails. The final bottom coordinate
  enters on_science_pixels after the optional offset. The additional
  offset-19 test at d77995889 rejects the manually centered crop too.
  All five WCS headers use TAN without a distortion table or SIP.
  Sector 39 Horizons uses decimal degrees (first RA 267.21919).
  The other four use sexagesimal hour angles. The static solution,
  hourly interpolation and bin clock remain approximations.
* An admitted complete aperture always supplies 121 pixels and all
  the energy. On a subset the intercept requires recentering. For
  n retained pixels, energy about the complete mean equals energy
  about the subset mean plus n times the squared mean shift. The
  implemented threshold therefore bounds the usable slope denominator
  conservatively. It cannot remove support-dependent bias.
* The effective_psf module sets the grid side to 11 times 2 plus 1.
  The index x + 23 y in _target_psf_model establishes row order.
  Three background terms follow the grid. The sector 93 injection
  compares shared and variable templates. The nearest controls have
  nonzero leakage. The physical path and its reflection intersect,
  so reversal cannot supply an independent null.
* The disk at each trial time has squared radius nine. The sequence
  forms the exclusion tube. Saturation dilation spans 15 spatial rows
  in one bin. The reader rejects a persistent zero or nonfinite binned
  pixel. Neither the pooled median nor the observed masks ensure
  balanced temporal sampling. Changing the tube, weighting or null
  requires another protocol.
* A separate calculation reads all 1680 comparisons, verifies the
  offset grid, recomputes both medians and the symmetric subsets, and
  compares the six prior complete ICRF scores within 0.0001.
  Sector 93 changes sign between support rules and fails forward
  even with equal numbers on both sides. Missing comparisons retain
  NaN and the table records counts. A NaN alone cannot identify
  the cut responsible. The record withholds the blind stage.

The pinned formatter, linter and type checker pass. The final local
warning-fatal TESS suite passes 321 tests. The five-sector replay exits
zero. The end-to-end detection criterion fails. The separate injection
diagnostic initially fails while printing a variable name. Replaying
the saved kernels, masks, times and tracks gives the measurements
in support-refit.md.
