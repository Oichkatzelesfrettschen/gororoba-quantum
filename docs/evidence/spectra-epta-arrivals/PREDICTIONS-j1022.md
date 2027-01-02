# Predictions: J1022+1001 in the EPTA release

Recorded on 2027-01-02 UTC, before any scan of EPTA residuals. Script: [scan_j1022.py](scan_j1022.py).

## Question

In 5.6 years of NANOGrav data J1022+1001 passes its threshold as published with a peak at 30.9 days, and a sinusoid planted at 300 days comes out at 196 days ([record](../spectra-arrival-times/README.md#the-two-pulsars-that-pass-as-published)). Are these periods in the sky, or do they belong to that record? The EPTA arrivals come from other telescopes, and none is a NANOGrav arrival.

## Seen before

The NANOGrav residuals hold 1.99 microseconds at 196.2 days (statistic 16.6) and 2.37 at 30.9 days (21.7). From the times and errors of the EPTA arrivals alone, a steady signal of 1 microsecond at 196.2 days has an expected statistic of 114 in `DR2new` and 17 in `DR2full`. So 1.99 microseconds would give about 450 and 66, far over any threshold of the scan.

## Method

The scan of the [period sets](../spectra-arrival-times/PREDICTIONS-period-sets.md) with the noise of the release, a drop from 10,000 planted signals and a least statistic that 1 percent of 2,000 noise draws reach. A window is one resolution element of the NANOGrav record to each side of the period, searched on 201 frequencies. Both versions are scanned; `DR2new`, which spans 10 years and reproduces its published fit best, decides G1, G2 and G4.

## Predictions

| Id | Prediction | Counts against it |
|---|---|---|
| G1 | The statistic near 196 days stays under the least statistic in `DR2new`: the power is no steady signal | at or over it |
| G2 | The same near 30.9 days | at or over it |
| G3 | A sinusoid of 4.26 microseconds at 300 days, which NANOGrav missed twice, is named rightly in at least 95 percent of 200 phases, in both versions | fewer in either |
| G4 | The published residuals of `DR2new` get no name | a name |

G1 and G2 exclude a signal that keeps its amplitude over the years. They do not exclude one that fades, nor say what the power is. Solar wind, the leading `hypothesis:`, needs its own test.

## After the run

The first run scored G1 to G4 without the red noise of `DR2new`, which the reader passed over ([why](README.md#result)). The record is of a second run with that noise, the same seed and the same predictions. Every verdict is the same; 2.9 became 3.1 and 4.0 became 4.1.
