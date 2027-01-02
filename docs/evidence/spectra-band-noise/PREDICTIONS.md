# Predictions: the period scan with red noise fitted over its whole band

Recorded on 2027-01-02 UTC, before any trial and before any EPTA pulsar but J1022+1001 was scanned. Script: [band_scan.py](band_scan.py).

## Question

NANOGrav fits red noise at 30 frequencies, and its law carried to 30 days missed the bar at random periods: 87.5 percent named rightly for 90 ([record](../spectra-arrival-times/README.md#the-stricter-form-under-a-prediction)). Does a law fitted over the whole band do it, for strong and for weaker signals, on data not scanned before?

## Method

- **Data:** the 24 pulsars of `DR2new` of the EPTA release besides J1022+1001, 9 to 10 years each. Their residuals were fitted for the timing and never scanned. Most are NANOGrav pulsars too; the telescopes and the arrivals are others.
- **Noise:** white, dispersion and scattering noise as the release gives them. Its red noise is left out, and a power law on waves of 1 cycle in the span to 30 days takes its place, at its greatest likelihood ([band_noise.py](../../../gororoba_quantum/spectra/band_noise.py)).
- **Trials:** sinusoids in the published residuals, with an expected statistic of 60, 40 and 25 under the law fitted to the published residuals. For each strength 200 at frequencies even in the band and 200 at periods even in the logarithm from 1,000 days to the span. The law is fitted again in every trial, with the sinusoid in place, since a search of real data has no other choice.
- **A name** needs all periods within the drop to lie in one resolution element and the highest statistic over the least one. Drop (signals of 60) and least statistic (1 percent of the noise) come from 2,000 draws each under the law of the published residuals. 400 further noise draws, each with a fit of its own, count false names.
- **Open peaks:** J0023+0923 at 53 days and J1125+7819 at 43 days in NANOGrav, with the same fit in place of the noise of the timing file.
- **Errors** leave out one pulsar at a time.

## Predictions

| Id | Prediction | Counts against it |
|---|---|---|
| B1 | Strength 60, random: at least 90 percent of the trials are named rightly | fewer |
| B2 | Strength 60, random: at most 5 percent of the names are wrong | more |
| B3 | Strength 25, random: at most 10 percent of the names are wrong | more |
| B4 | At most 2 percent of the noise draws get a name | more |
| B5 | At most 2 of the 24 published sets pass at 1 percent | 3 or more, for which the chance is under 0.3 percent if the noise model is right |
| B6 | Strength 60, long periods: fewer than 75 percent are named within 10 percent of the period, since one element is then a large part of the period | 75 or more |
| B7 | Both open peaks still pass at 1 percent: a power law cannot take a single line | either falls |

## What speaks against B1

The fit with the signal in place can take part of it. A reader of the EPTA page planted a slow sinusoid, fitted the 30 red-noise frequencies again, and the statistic fell tenfold. A law over the whole band has the same two parameters and more frequencies to answer for, so it should swell less. If B1 fails for this, the median law of the trials shows it.
