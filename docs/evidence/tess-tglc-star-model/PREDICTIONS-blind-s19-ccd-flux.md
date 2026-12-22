# Prediction: flux-calibrated injections for the sector 19 camera 1 CCD 4 blind search (IN-2)

Committed before the flux-calibrated injection pass runs. It replaces the completeness line IN-1 of
[PREDICTIONS-blind-s19-ccd.md](PREDICTIONS-blind-s19-ccd.md), which keeps its bytes and its recorded deviation.

## Why IN-1 does not measure completeness

- The ePSF grid of each tile is scaled by the tile's brightest star: `tess.star_source` sets `tess_flux_ratio` to
  flux over the largest flux in the frame. The centre-kernel sums of the 225 tile grids run from 6.4e4 to 9.3e6, median
  3.5e5. An amplitude times the grid is a fraction of that star's flux, so IN-1's amplitudes of 2, 1 and 0.5 times
  2.0437e-5 inject a different flux in every tile.
- The constant 2.0437e-5 was measured in the cone of the TNO-2 forced recovery, in units of that cone's brightest star.
- Measured on 2010 WD81's own track in core 1,6 (exploratory, CPU, `clean_cube` with the stage 2 rule): copies
  injected 12 to 48 rows from the real track score 17.6 to 19.1 at 0.25 to 2 times the constant, at the Huber ceiling
  c sum sqrt(W) / sqrt(kappa sum W), near 18 to 19 for 159 supported bins; copies at 0.025 to 0.035 times the
  constant score 14.4 to 14.6, as the real body does (14.61); empty controls at 6 and 18 rows score -2.8 to 1.9.
- The tile of core 1,6 has a centre-kernel sum of 2.334e6, so 2010 WD81 carries 1.19 to 1.67 e/s, taken as 1.43 e/s.
  The TESS zero point gives about 0.95 e/s at V = 21.3.

## Injection

- Flux in e/s times the grid's centre kernel scaled to unit sum, through the stage 1 `inject`.
- 256 tracks, four per core at core offsets (40, 128), (128, 40), (216, 128) and (128, 216), none within 64 pixels of an
  IN-1 position, with fluxes of 2, 1, 1 and 0.5 times 1.43 e/s, distances cycling 40, 60, 80 and 33 au, and no
  tangential velocity.
- The same search, null and threshold: a track counts as recovered by a forward robust peak within 2 pixels of its t0
  position above R = 13.309, the largest reversed robust peak of the stage 2 run.

## Predictions

- IN-2a: at 2 times the WD81 flux, at least 85 percent recovered.
- IN-2b: at 1 times, 40 to 90 percent recovered; 2010 WD81 itself scores 14.61, 1.3 above R, and the per-core reversed
  maxima run from 9.7 to 13.3.
- IN-2c: at 0.5 times, at most 25 percent recovered; a copy at 0.015 times the constant (0.52 e/s) scored 12.0 and one
  at 0.01 times (0.35 e/s) 7.8.
- IN-2d: the 1x recovery falls with the core's reversed maximum: the recovered 1x tracks sit in cores whose median
  reversed maximum is lower than that of the missed ones.

A result outside a range is a recorded deviation. The completeness at 1x sets the magnitude to which the search would
have found an object like 2010 WD81 anywhere on the CCD.
