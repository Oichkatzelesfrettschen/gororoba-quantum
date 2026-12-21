# Prediction (draft): fast-mover search of sector 19 camera 1 CCD 4

Draft for the launcher to fix. Every numeric target marked "proposed" is a starting value, and no search runs under this
record yet. Stage 2's and stage 3's records keep their bytes. The table is
[trailing-table.tsv](fast-movers/trailing-table.tsv), written by [fast_mover_trailing.py](fast_mover_trailing.py)
(analytic; the closed forms agree with lattice sums to 8e-7; Gaussian PSF sigma 0.8 px from Han et al., 1.0 px as the
sensitivity, the median second moment of the stage 2 ePSF tiles).

## What the table shows (opposition, sigma 0.8 px, maximum apparent rate)

| r (au) | rate (arcsec/h) | extent over 25 d (px) | 30 min: trail (px), point, trailed | 3 h: trail (px), point, trailed | velocity radius over 25 d (px) | tracks, about |
|---|---|---|---|---|---|---|
| 5 | 13.6 to 60.3 | 1724 | 1.44, 0.937, 0.941 | 8.62, 0.329, 0.543 | 668 | 1.4 million |
| 9 | 9.8 to 27.2 | 777 | 0.65, 0.987, 0.987 | 3.88, 0.667, 0.749 | 249 | 195,000 |
| 15 | 6.7 to 14.4 | 412 | 0.34, 0.996, 0.996 | 2.06, 0.878, 0.891 | 110 | 38,000 |
| 20 | 5.3 to 10.2 | 293 | 0.24, 0.998, 0.998 | 1.46, 0.934, 0.939 | 70 | 16,000 |
| 30 | 3.8 to 6.4 | 183 | 0.15, 0.999, 0.999 | 0.92, 0.973, 0.974 | 38 | 4,400 |

The track count per distance is pi times the squared velocity radius, at one pixel of end-point spacing over the sector
(`velocity_grid`); stage 2 holds about 1,100 per distance. At quadrature the maximum rate is the escape speed over the
geocentric distance alone (7.8 arcsec/h at 9 au against 27.2), the minimum rate is 0, and the 25-day linear-motion
residual is 28 px at 9 au (a parabolic reflex that `apparent_radec` follows exactly). The sagitta of the track in the
tangent plane is 0 for in-plane motion and at most 0.4 px at 9 au at opposition. Two consequences:

- Beyond 15 au the 3 h bin and the point kernel keep at least 0.88 of the S/N at every rate; trailing is no obstacle
  there. Inside 9 au a 3 h bin keeps 0.33 to 0.67 with the point kernel, so those distances need the 30 min cadence.
- The 80-column margin of `MARGIN_COLUMNS` fits a track extent of 143 columns (30 au). The extent grows to 183, 293 and
  412 px at 30, 20 and 15 au, and to 777 and 1724 px at 9 and 5 au, so the margin is the binding constraint.

## Detector

- Rate range (proposed): heliocentric distance 9 to 30 au, from the minimum to the maximum rate of the table at each
  distance, escape speed `sqrt(2 GM / r)` at the geocentric distance plus 1 au as in `velocity_grid`. Inside 9 au is a
  second stage that waits on this one's timing.
- Cadence (proposed): 30 min frames for 9 to 15 au, the 3 h bin for 15 to 30 au, so the largest trail stays under 2.1
  px in each.
- Kernel (proposed): the point-source ePSF filter for trails under 1 px, and for longer ones the ePSF convolved with a
  uniform segment of the track's per-cadence trail along its apparent direction. The table prices the choice: at 15 au
  in a 3 h bin the trail-matched kernel keeps 0.891 against 0.878, and at 9 au 0.749 against 0.667.
- Margins (proposed): the track extent at the distance's maximum rate, rounded up to a multiple of 8 px: 296 columns at
  20 au, 416 at 15 au, 784 at 9 au, in place of 80, with the row margin left open: 2010 WD81 moves 2 rows over the sector, and the launcher
  fixes the row margin from the Horizons tracks of the catalogued bodies.
- Null (proposed): a frame-permutation null in place of time reversal. `reversal_null_guard` proves a reversed search
  null only for bodies at 30 au and beyond, so a reversed pass at 9 to 30 au can stack a bound orbit. A permutation of the bin order, drawn within each TESS orbit, leaves every per-frame image intact and breaks every
  coherent track at any distance. The threshold R_perm is the largest normalized peak of the pooled permuted passes over
  the 64 cores, with the number of permutations and the seeds drawn from the QRNG ledger at the launch (not drawn
  here), and at least 8.
- Admission, vetting, the empirical normalization and the orbit split are those of stage 3.

## Predictions (proposed)

- F-1 (null): R_perm lies between 5.5 and 9, as R3 did (7.013).
- F-2 (flux completeness at the threshold R_perm, injections of the 1.43 e/s flux through the trailed ePSF at 9, 15
  and 20 au): at least 90 percent at 2 times, 70 percent at 1 times, 20 percent at 0.5 times; at 9 au the 3 h bin is
  excluded by the table (0.67 of S/N).
- F-3 (regression): 2003 VS2, 2010 WD81 and Chaos, at 30 au and beyond, give the stage 3 normalized peak within 15
  percent.
- F-4 (new reach): an injection at 15 au at 2 times 1.43 e/s that stage 3's 80-column margin crops is recovered.

## First timed test: core 5,1, one body, before any CCD run

Core (5,1) holds 2010 VE253 at column 1425.06, row 388.95 (known-bodies.tsv: V 22.68, heliocentric 18.67 au,
geocentric 17.71 au; the 17.7 au quoted for it is the geocentric distance). Its stage 2 predicted score is 3.7, below
R and R3, so the body is a bound, not a blind recovery.

- Input: core (5,1) of the stage 3 binned cube; the trailed kernel at the body's rate (Horizons track, 3 h trail about 1.6
  px at 18.7 au, point fraction about 0.91); the new margins.
- Measure: wall time of one core's pass on the workstation at the 9 to 30 au grid (proposed ceiling 20 minutes), the
  normalized score on the Horizons track, and the largest normalized peak of the core.
- Prediction (proposed): the score on the track lies in [0.6, 1.4] times 3.7 times 0.91 = 3.4, and the blind peak stays
  below R_perm. Against it: a score above R_perm means the stage 2 flux scale underestimates the body, and a score
  below 0.6 times 3.4 means the kernel or the margin loses it.
- Control (proposed): the same pass on the time-permuted cube gives a track score inside the permuted null's 2 sigma.
- Stop: no CCD pass starts until this test's time, track score and null are recorded.
