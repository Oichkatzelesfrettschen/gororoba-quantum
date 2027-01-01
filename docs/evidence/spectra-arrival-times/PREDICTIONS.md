# Predictions: arrival times of pulsars in the layered analyzer

Recorded on 2026-12-30, before any planted signal was scored. Three pulsars (J0931-1902, J1453+1902, J2033+1734) were loaded first to learn the
file format; their weighted scatter and reduced chi-square were seen, and no scan was run.

## Question

The analyzer of `gororoba_quantum/spectra` reads spectra. Does its rule, a layer tested once with a signal from its own model and once with a signal from another,
carry over to arrival times? The module is [timing.py](../../../gororoba_quantum/spectra/timing.py), the script [arrival_controls.py](arrival_controls.py).

## Method

- Data: the ten pulsars with the smallest narrowband files of the NANOGrav 15-year release v2.1.0 (Zenodo 16051178), with the published
  timing and noise parameters. PINT 1.1.8 reads them. The rule fixes the ten before a scan.
- Layers: timing parameters (flat prior), correlated noise (its published variances), white noise. The scan covers one cycle in the span to one in 30 days.
- Threshold: the 99th percentile of the largest statistic in 500 noise draws of the pulsar; 500 other draws test it.
- **Own model:** the spin-down rate F1 and the ecliptic or equatorial proper motion are moved by ten standard errors in the parameter file. The
  analyzer fits them back. The scan must not react.
- **Other model:** a sinusoidal delay at a period of 300 days is added to the arrival times themselves, with the amplitude that gives an expected statistic of 60. No timing model holds it.
- **A signal that must be lost:** the same amplitude at 365.25 days, which the position of the pulsar absorbs.

## Predictions

| Id | Prediction | Counts against it |
|---|---|---|
| A1 | Agreement: the parameter shifts agree with PINT's generalized least-squares fitter within 0.05 standard errors, the errors within 1 percent, for every free parameter of the ten | any parameter outside |
| A2 | False alarms: the second 500 draws pass the threshold in at most 3 percent of cases for each pulsar | more in any |
| A3 | Data as published: at most 1 of the 10 passes its threshold | 2 or more |
| A4 | Own model: F1 and proper motion return within 0.1 standard error of the fit without the shift, and the largest statistic changes by at most 1 | either missed in any pulsar |
| A5 | Other model, recovery: at least 9 of 10 pass, with the frequency within one resolution element (1/span) | 8 or fewer |
| A6 | Other model, bias: the median ratio of found to planted amplitude lies in 0.9 to 1.1 | outside |
| A7 | At one year at most 2 of 10 pass within one resolution element of the planted frequency | 3 or more |

A fail of A1 stops the reading of the others. The adapter counts as working when A1 to A6 hold; A7 tests that the scan can report a loss.

## Second set, after an error in the scan

Recorded on 2026-12-31 UTC, before the second set was read. A reader found that `Scan.kept`, the share of a sinusoid that the model leaves, ignored the
cross term of its two quadratures. The floor of 0.1 percent therefore passed frequencies below it. The predictions above stay as they are, and the first ten pulsars
are read again with the corrected share; the reader's own run of that gives a median ratio of 0.878, so A6 is expected to fail.

The cause is the method and not the bound: the scan reads the amplitude at the highest peak, not at the planted frequency. The revised method reads it at a period given
beforehand. It is tested on the next ten pulsars by file size, without the two among them that were loaded while the module was written.

| Id | Prediction | Counts against it |
|---|---|---|
| V1 to V5 | as A1 to A5, on the second set | as there |
| V6 | At the planted period the median ratio of found to planted amplitude lies in 0.9 to 1.1 | outside |
| V7 | as A7, on the second set | as there |

One draw scatters by about 13 percent at the planted strength, so the median of ten scatters by about 5 and an unbiased reading misses V6 in about 1 case of 20. The same correction reaches the
scan of the uneven series; its first run ended before the correction and was not read.

## Replication with quantum-drawn seeds

Recorded on 2026-12-31 UTC, before the run. The first records used seeds written as dates, against the rule of this repository. The scripts now take values of a retained ANU draw, and both sets run once more.
The first records decide each verdict. The replication stands beside them, and a verdict that differs between the two is reported as unstable. Expected: the verdicts of the fits and of A7 and V7 repeat, since they hardly depend on the draw; A6, V5 and V6 can change, since each rests on ten phases.
