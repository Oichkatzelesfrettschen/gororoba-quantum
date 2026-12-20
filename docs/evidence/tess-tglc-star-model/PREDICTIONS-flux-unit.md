# Prediction: a flux unit shared by the 2010 WD81 sectors (MATH-414)

Committed before any run of the normalized kernel.

## Change

`gls_track_amplitudes` scales each bin's sampled ePSF kernel to sum to one, so the per-bin amplitude is the source
flux inside the 11 by 11 footprint in the cube's unit. Before the change the amplitude carried the arbitrary scale of
the tglc ePSF grid, whose sums are 1.82e5, 2.87e6 and 3.35e5 in sectors 19, 59 and 73
([gls-walsh/flux-scale.tsv](gls-walsh/flux-scale.tsv)). Normalized runs write `gls-flux.npz`, beside the retained
`gls.npz` of the earlier records.

## Inputs and commands

The retained sector 19, 59 and 73 inputs of the 2010 WD81 forced recovery (tiles, Gaia cones and the JPL tables of
tno2_forced_recovery.py) on the compute workstation:

    gls_forced_recovery.py tno2 OUT SECTOR                    # for 19, 59, 73 -> OUT/SECTOR/gls-flux.npz
    gls_forced_recovery.py fluxcombine OUT/19/gls-flux.npz OUT/59/gls-flux.npz OUT/73/gls-flux.npz

## Baseline

The unnormalized forward IVW amplitudes are 2.04375e-5, 1.4917e-6 and 1.04249e-5; times the grid sums they give
3.72, 4.28 and 3.49 (flux-scale.tsv). The calibrated forward scores of the retained runs are, IVW, 5.17, 2.49 and 3.36,
and Huber, 9.89, 5.89 and 5.42 ([gls-robust/spent.tsv](gls-robust/spent.tsv)).

## Predictions

- FU-1 (unit). The sampled kernel at integer phase holds one grid cell in four of a 2x oversampled grid, so its sum is
  near a quarter of the grid sum. The normalized forward IVW amplitude of each sector then lies within 10 percent of a
  quarter of the baseline product: 0.93, 1.07 and 0.87 in the cube's unit.
- FU-2 (scores). Normalization rescales each bin by its sampled-kernel sum, which varies only with the subpixel phase,
  so each calibrated forward score, IVW and Huber, moves by less than 0.3 from the baseline.
- FU-3 (combination). With a shared unit, the corrected amplitudes of the three sectors agree within their calibrated
  errors: for each estimator, fluxcombine's chi-square stays below 5.99 (2 degrees of freedom, 95 percent) and the
  combined score reaches at least 0.9 of sqrt(sum z^2), which is 6.65 for IVW and 12.73 for Huber at the baseline
  scores.
- FU-4 (regression). The test `test_track_amplitudes_carry_a_flux_unit_independent_of_grid_scale` fails on the
  parent commit's `gls_photometry.py` and passes on the change.

## What counts against

- FU-1 fails when a sector's amplitude leaves its 10 percent band: the sampled sum is not a quarter of the grid sum,
  or the grid's normalization varies within a sector.
- FU-2 fails when a score moves by 0.3 or more: the sampled sum varies along the track enough to reweight the bins.
- FU-3 fails when a chi-square reaches 5.99 or a ratio falls below 0.9: the sectors' fluxes disagree beyond the
  calibrated errors, through the unit, the offset calibration, or a real change of the source.
- FU-4 fails when the test passes on the parent: it does not guard the unit.
