# Prediction: decorrelated background for the stage 3 detector (selection on reversed and injected data)

Committed before any variant runs. Stage 2 ([blind-s19-ccd-results.md](blind-s19-ccd-results.md)) closes as run; this
record opens a successor detector and touches no stage 2 verdict.

## Observation (measured on core 4,1, time-reversed cube, stage 2 cleaner)

- A fixed trial (no tangential velocity, 40 and 80 au) gives a robust score map of mean 1.03 and standard deviation
  2.2 to 2.5 over the core's 65,536 pixels; the same map with each bin's score image multiplied by a fixed Walsh sign
  ((-1)^popcount(t AND 0b1011011)) has mean -0.01 and standard deviation 0.71.
- The per-pixel autocorrelation of psi(z/s) inside an orbit is 0.60 at a lag of one bin (3 h) and 0.24 at 11 bins.
- The per-bin variance of psi(z/s) over kappa is 1.008.

Hypothesis: the window background (samples 1.5 to 5 days away) leaves residual sky and star-model variations that last
hours to days, and a track moving 0.2 to 0.75 pixel per bin sums them coherently; that widens and shifts the null
(stage 2 R = 13.3 where independent bins over 6.7e10 trials per pass give about 6.6) and buries bodies below 2010 WD81's flux.

## Variants

All act on the stage 2 `clean_cube` residual of a core's square, then recompute the variance per pixel as
(1.4826 MAD over the square's bins)^2 with the stage 2 relative floor 0.1, then the stage 2 matched filter and Huber
score.

- V0: stage 2 (window variance, no further step).
- V0v: stage 2 residual with the per-pixel variance over all bins (isolates the variance change).
- V1: subtract, per bin, the median of a 31 by 31 pixel box (a point source covers under 1 percent of it).
- V2k: subtract the projection of each pixel's series onto the top k temporal singular vectors of the square's
  residual (NaN set to zero, k = 3, 10, 30).
- V3: V1 then V2 with the k that V2 selects.

## Selection data and metric

- Cores 4,1, 1,6, 6,6 and 3,3, each time-reversed; no forward cube enters the selection.
- Null: the fixed-trial robust map at 40 and 80 au over the core; its mean m and standard deviation s.
- Signal: 16 tracks per core at core offsets on a 4 by 4 lattice (32 + 64 i, 32 + 64 j), a flux of 1.43 e/s (2010 WD81)
  through the unit-sum kernel, no tangential velocity, distances cycling 35, 50, 70 and 90 au, injected before
  `clean_cube`; each scored on its own track (forced) and as the largest trial-grid score within 2 pixels.
- Metric: the median over the 64 injected tracks of (forced score - m) / s, the injected significance.
- Selection: the variant with the largest metric, provided its fixed-trial s is at most 1.5 and |m| at most 0.3;
  otherwise V0 stays and the record reports the failure.

## Predictions

- PV-1: V0 has metric between 3 and 7 and s between 2 and 3 on every core.
- PV-2: at least one of V1, V2k, V3 halves s (to at most 1.5) and keeps at least 70 percent of V0's median forced score,
  so its metric is at least 1.4 times V0's.
- PV-3: V2 with k = 30 removes more injected signal than k = 10 (lower median forced score).

The selected variant becomes the stage 3 detector, searched forward, reversed and with flux injections over all 64 cores
under the stage 2 admission rule with its own R, by a record committed before that search.
