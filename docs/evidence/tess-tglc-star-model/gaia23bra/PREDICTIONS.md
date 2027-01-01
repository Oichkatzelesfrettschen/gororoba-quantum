# Gaia23bra retrospective split

[Harris et al.](https://arxiv.org/abs/2607.01853) supply both times.
This [test](RESULT.md) cannot establish a blind detection. Archive
headers, times, flags and catalog positions were inspected before
this plan. No cutout or alert photometry has been scored.

Use BTJD 3050.88 to choose the largest positive projected entry
score among one-sided exponential tails of 0.04, 0.10 and 0.20 days.
Reverse that shape for exit at 3059.22. Freeze the center. Reserve
plus or minus 1.5 days about exit from all training, including the
reference, noise and smooth single-lens fit. Allow separate gains and
offsets for Gaia and TESS. Never use the Gaia points to fill TESS gaps.

Use a training reference, a per-frame spatial kernel fitted outside
the source, the camera 3 CCD 2 response and a free background. Mask
bad flags, nonfinite cells, download edges and the missed FFI. Compare
the brightest catalog neighbor within 0.006 degree, four axial offsets
at three pixels, reversed time, negative signal, plus/minus 0.75 day
and post-download controls. Use unbinned data, local linear nuisance
projection, a training lag-one noise model and at least 300 cadences
per 1.2-day window. Test diagonal noise separately.

Expect positive scores at both published centers. Require exit score
above 3 and above all temporal and displaced controls for a candidate.
Require a better spatial match than the bright neighbor and a positive
conditional score above 3 after separating the neighbor for attribution.
Record failures. These thresholds have no calibrated false alarm rate.
Retain full classical contrasts and bound error from adjacent-pair
averaging by the product of discarded norms after whitening. No circuit
selection follows from this replay.
