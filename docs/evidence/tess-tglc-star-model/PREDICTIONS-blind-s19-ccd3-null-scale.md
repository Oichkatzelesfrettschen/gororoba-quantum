# Prediction record: the empirical null at the CCD 3 core 5,7 peak

Written before the probe [blind_s19_ccd3_null_scale.py](blind_s19_ccd3_null_scale.py) runs. The stage 3 snr statistic
divides each pixel's robust score, after subtracting a null mean, by a null scale that `empirical_null` in
[blind_search_ccd.py](blind_search_ccd.py) estimates from 24 random trial tracks, pooled over 101 x 101 pixels. The
core 5,7 forward peak (raw 1433, 1998; 36.3 au) has robust 10.001 and snr 7.657, a ratio of 1.306; the reversed peaks
that set R = 7.167 have ratios of 1.483 (core 0,4) and 1.563 (core 1,3, robust 10.020, snr 6.410)
([peaks-forward.tsv.gz](blind-s19-ccd3/V4/peaks-forward.tsv.gz), [peaks-reverse.tsv.gz](blind-s19-ccd3/V4/peaks-reverse.tsv.gz)).
The adversarial review of the in-sector vetting (PR 1332) names two readings: the core is quieter, so snr ranks it
correctly, or 24 tracks underestimate its null scale and snr overstates it.

## Points and draws

The probe rebuilds each core's V4 cube, trial tracks and GPU stack through `search_core` and evaluates
`empirical_null` at five pixels: the core 5,7 forward snr peak; the core 5,7 rank-1 reversed snr peak (1557, 1995,
snr 5.879); and the three largest reversed snr peaks, cores 0,4 (196, 1158, 7.167), 6,5 (1758, 1428, 6.912) and 5,2
(1496, 640, 6.718). At each pixel it draws the registered 24 tracks (seed 50013), five further draws of 24 tracks and
one draw of 200 tracks. The six fresh draws take seeds 11 to 15 of the QRNG ledger draw
[draw-2026-12-21T032937Z.json](../anu_qrng/draw-2026-12-21T032937Z.json) (the five 24-track draws) and index 11 again
for the 200-track draw; indices 0 to 10 serve other records. Each point keeps its registered robust score; only the
null changes.

## Predictions

- NS-0 (calibration): the registered draw reproduces each point's registered snr within 0.001. Otherwise the probe
  does not replicate the search and nothing else is read.
- NS-1 (stability): at the core 5,7 forward pixel, the five fresh 24-track null scales have a standard deviation of at
  most 5 percent of their mean, and the 200-track scale lies within 5 percent of the registered scale. Against it: a
  spread above 5 percent, which makes the 24-track snr a noisy ranking at the margin of 0.49 by which the peak clears R.
- NS-2 (ordering): under the 200-track draw the core 5,7 forward snr exceeds the snr of each of the three reversed
  points under their own 200-track draws. This is the quieter-core reading. Against it: any of the three reversed
  points at or above the forward peak, which means the peak's excess over R comes from the 24-track estimate.

## Consequence

With NS-0 holding and NS-2 failing, the cross-sector fetch for core 5,7 is not run and the results say the in-sector
exceedance does not survive a larger null. With NS-2 holding, the cross-sector phase proceeds. Neither outcome tests
for a body: both concern the calibration of the statistic that selected the peak.

## Limits

The probe evaluates the null at fixed pixels. Under a different draw a core's reversed maximum can move to another
pixel, and the other 59 reversed cores are not recomputed, so NS-2 compares the forward peak with the three largest
reversed points rather than with a recomputed R.
