# Results: background selection for the stage 3 detector

Scores [PREDICTIONS-decorrelated-background.md](PREDICTIONS-decorrelated-background.md) and
[PREDICTIONS-han-background.md](PREDICTIONS-han-background.md) on their selection data: cores 4,1, 1,6, 6,6 and 3,3 of
sector 19 camera 1 CCD 4, time-reversed, 16 injected tracks per core at 1.43 e/s. Workstation run (RTX 4090 Laptop,
torch 2.16.0+cu132), search code at f6f97a814; selection scripts and logs stay in the run's scratch directory.

## Per-core measurements

s and m are the standard deviation and mean of the fixed-trial robust score at 40 and 80 au over the core; F is the
median forced score of the injected tracks; sig is the median of (F - m) / s.

| Variant | 4,1 s / sig | 1,6 s / sig | 6,6 s / sig | 3,3 s / sig | max s | max m | median F | metric |
|---|---|---|---|---|---|---|---|---|
| V0 (stage 2) | 2.38 / 4.43 | 1.93 / 7.10 | 2.27 / 5.03 | 2.44 / 4.79 | 2.44 | 1.01 | 12.23 | 4.91 |
| V0v | 2.39 / 4.55 | 1.95 / 7.21 | 2.45 / 4.53 | 3.01 / 3.90 | 3.01 | 1.18 | 12.27 | 4.54 |
| V1 | 2.16 / 5.87 | 1.81 / 8.51 | 2.14 / 6.33 | 2.17 / 5.93 | 2.17 | 0.16 | 13.30 | 6.13 |
| V2k3 | 2.29 / 4.80 | 1.52 / 9.79 | 2.10 / 5.57 | 2.23 / 4.46 | 2.29 | 1.21 | 12.38 | 5.18 |
| V2k10 | 1.53 / 7.37 | 1.16 / 11.90 | 1.49 / 7.45 | 2.91 / 3.14 | 2.91 | 0.83 | 11.44 | 7.41 |
| V2k30 | 0.80 / 9.06 | 0.81 / 13.34 | 0.72 / 8.69 | 0.86 / 7.50 | 0.86 | 0.12 | 6.78 | 8.88 |
| V3k10 | 1.33 / 8.62 | 1.10 / 13.03 | 1.32 / 8.91 | 1.87 / 5.97 | 1.87 | 0.33 | 11.92 | 8.76 |
| V4 | 1.60 / 8.36 | 1.40 / 11.28 | 1.65 / 8.75 | 1.63 / 8.80 | 1.65 | 0.15 | 14.41 | 8.78 |
| V4w | 1.79 / 7.94 | 1.51 / 10.81 | 1.80 / 8.26 | 1.83 / 8.10 | 1.83 | 0.09 | 14.89 | 8.18 |

## Verdicts

| Prediction | Result | Verdict |
|---|---|---|
| PV-1: V0 metric 3 to 7 and s 2 to 3 on every core | core 1,6: metric 7.10, s 1.93; the other three inside | misses on core 1,6 |
| PV-2: one of V1, V2k, V3 reaches s at most 1.5, keeps 70 percent of V0's forced score and 1.4 times its metric | V3k10: median s 1.33, 97 percent, 1.78 times, but s 1.87 on core 3,3; V2k30: s at most 0.86 on every core, 55 percent | holds for V3k10 on the median over cores; misses on every core (the record names no scope) |
| PV-3: k = 30 removes more injected signal than k = 10 | median F 6.78 against 11.44 | holds |
| PH-1: V4 s at most 1.5 on every core | 1.40 to 1.65 | misses |
| PH-2: V4 metric at least 1.4 times V0's | 8.78 against 4.91, 1.79 times | holds |
| PH-3: V4w within 10 percent of V4 | 8.18 against 8.78, 6.8 percent | holds |

**Selection.** V2k30 is the one variant with s at most 1.5 and |m| at most 0.3, on every core and on the median, and it
has the largest metric (8.88); the rule selects it under either reading. V4 (8.78) and V3k10 (8.76) follow within 1.2
percent and keep twice the injected score; their combination with fewer temporal modes is a successor test on fresh
data, not a revision of this selection.

## Mechanism of the null (exploratory, core 4,1 reversed)

A phase-randomized surrogate of the stage 2 residual that keeps every pixel's temporal power spectrum and every
cross-spectrum (one random phase per frequency shared by all pixels) has fixed-trial widths 2.22 and 2.23, against
2.21 and 2.52 for the data: the width is second-order, a Gaussian correlated background, which temporal modes remove.
The data's tail is heavier than the surrogate's (99.9th percentiles 8.30 and 8.61 against 6.58 and 6.77; maxima 9.98
and 11.03 against 8.43 and 8.17), so localized artifacts add the tail, and the data's mean of +1.0 against the
surrogate's -0.07 is a non-Gaussian (skewed) residual under the Huber function. A surrogate with independent phases
per pixel reads 2.72 and 2.73.
