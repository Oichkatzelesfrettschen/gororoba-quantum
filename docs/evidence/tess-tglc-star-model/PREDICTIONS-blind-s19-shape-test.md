# Prediction record: point-source shape test of stage 3 peaks

Written before any stamp is computed. The segment test of
[PREDICTIONS-blind-s19-ccd-stage3-vetting.md](PREDICTIONS-blind-s19-ccd-stage3-vetting.md) has no power on this cube:
both null controls spread over six segments like real bodies (SV-3). The stage 3 results name a point-source shape
test as the next discriminator. This record fixes that test, its power check and the verdict it may give on the
candidate at raw (117, 1901).

## Mechanism and expectation

A track stack of the residual cube puts a moving point source into one ePSF-shaped spot. A matched filter selects a
noise peak whose expected residual stamp, under white noise, is proportional to the filter kernel itself, so on average
a white-noise peak shows the ePSF shape too. Only noise that is not white (persistent structure, correlated residuals of
the star model) can give null peaks another shape. The test therefore has power only if the null tail comes from such
structure.

## Inputs

- The stage 3 binned cube, star-model mosaic and ePSF grids of the stage 2 scratch tree; background `V2k30`
  (`stage3_background`), as in `blind_s19_ccd_vet.py`.
- Null group: the 64 reversed per-core maxima of statistic `snr` in
  [blind-s19-ccd-stage3/peaks-reverse.tsv.gz](blind-s19-ccd-stage3/peaks-reverse.tsv.gz) (rank 1 per core), each
  stamped in its time-reversed cube on its own trial track.
- Injection group: every row of [blind-s19-ccd-stage3/injections-grid.tsv](blind-s19-ccd-stage3/injections-grid.tsv)
  with `peak_score` between 5.5 and 9.0 (74 tracks over 33 to 80 au), injected into its forward core exactly as the
  grid pass injected it and stamped on its injected track.
- The candidate: core 0,7, forward cube, its admitted track.

## Statistic

The stamp is the inverse-variance-weighted mean of the background-subtracted residual over the bins the track covers,
9 by 9 pixels centred on the track's pixel. The primary statistic is the width sigma of a circular Gaussian with free
amplitude, width, constant background and centre (the centre bounded to 1 px of the stamp centre), fitted by weighted
least squares with the per-pixel variance 1 / (summed weight). Secondary, descriptive only: the reduced chi-square of
an ePSF fit (amplitude and constant, the ePSF of the nearest tile) and the centroid offset.

## Predictions

- SH-1 (power): the area under the ROC curve of sigma between the injection group and the null group lies below
  0.75; the test is powerless here, since a white-noise peak carries the kernel's shape. Against it: AUC at or above
  0.75, which means the null tail comes from non-white structure of another shape.
- SH-2 (control): the injection group's median sigma lies within 0.25 px of the ePSF's own Gaussian-equivalent width
  (the same fit applied to the noiseless ePSF of each injection's tile). Against it: a median off by more, which means
  the stamp or the fit misplaces the source and SH-1 decides nothing.
- Verdict on the candidate, only when SH-1 fails and SH-2 holds: point-like if its sigma lies inside the central 90
  percent of the injection group's sigma, and null-like if it lies outside that interval and inside the null group's
  central 90 percent. Otherwise the test gives no verdict.
- The probe takes no random input, so no seed.
