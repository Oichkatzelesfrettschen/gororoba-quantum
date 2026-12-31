# Predictions: uneven time series in the layered analyzer

Recorded on 2026-12-30, before any segment of the test data was scored.

## Data and method

- The daily total solar irradiance of two instruments. The noise model and the scan were chosen on TSIS-1 after 2020-03-01 (four segments of
  545 days, exploratory: thresholds 18.6 to 20.6, false alarms 1 to 2 percent, no segment above its threshold).
- Test data: SORCE before 2018-01-10, cut into ten equal spans of time. For SORCE its length, first and last day and gaps were read, and nothing else.
- Module: [series.py](../../../gororoba_quantum/spectra/series.py). Layers: a trend of degree 2, a smooth red spectrum fitted to each segment, white noise. The scan covers periods from 5 to 100 days.
- Threshold: the 99th percentile of the largest statistic in 500 draws of the fitted noise; 500 other draws test it.
- Script: [series_controls.py](series_controls.py).

## Predictions

| Id | Prediction | Counts against it |
|---|---|---|
| U1 | Agreement: on the days both instruments measured, with a trend removed from each, the scatter of the difference is at most 10 percent of the scatter of SORCE, and the highest peak of the scan lies within one resolution element in both | either missed |
| U2 | False alarms: at most 3 percent of the 500 test draws in each segment | more in any |
| U3 | False alarms with the noise fitted anew to each draw, as for data: at most 10 of 200 (20 draws in each segment) | 11 or more |
| U4 | Data as published: at most 2 of 10 segments pass | 3 or more |
| U5 | Own model: a trend moved by ten standard errors in each coefficient returns within 0.1 standard error, and the largest statistic changes by at most 1 | either missed in any segment |
| U6 | Other model, recovery: a sinusoid of 9.7 days with an expected statistic of 60, planted before the noise is fitted, is found in at least 9 of 10 segments within one resolution element | 8 or fewer |
| U7 | Other model, bias: at the planted frequency the median amplitude ratio lies in 0.85 to 1.15 | outside |
| U8 | A signal that must be lost: the same amplitude at four times the segment's span changes the largest statistic by at most 1 with the noise held | more in 2 or more segments |
| U9 | The noise layer is needed: with white noise alone at least half of the red-noise draws pass the white threshold, in each segment | fewer in any |

The adapter counts as working when U1 to U7 hold. U8 and U9 test that the scan can lose a signal and that the check of false alarms can fail.

## Replication with quantum-drawn seeds

Recorded on 2026-12-31 UTC, before the run. The first records used seeds written as dates, against the rule of this repository. The scripts now take values of a retained ANU draw, and the ten segments run once more.
The first records decide each verdict. The replication stands beside them, and a verdict that differs between the two is reported as unstable. Expected: every verdict repeats; U4 holds no draw but the threshold, and its two passes lie 1.3 and 1.5 above it, so it can change.
