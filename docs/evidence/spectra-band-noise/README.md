# The period scan with red noise fitted over its whole band

**Red noise fitted over the whole band must be fitted together with the signal. Fitted first, it takes the signal for noise: every one over 1,000 days, and part of the others. Fitted together, the scan names 98 percent of strong signals at random periods and a third of those over 1,000 days. Of 3,113 names at the weakest strength 5 are wrong, and fewer at the others.**

## Both fits

Percent of planted signals named rightly.

| Strength, periods | Noise first, `DR2new` | Together, `DR2new` | Together, `DR2full` |
|---|---|---|---|
| 60, random | 92.1 ± 0.6 | 97.9 ± 0.3 | 98.1 ± 0.3 |
| 40, random | 79.5 ± 1.7 | 91.9 ± 0.8 | 92.8 ± 0.6 |
| 25, random | 43.9 ± 2.0 | 61.6 ± 2.1 | 64.8 ± 1.5 |
| 60, over 1,000 days | 0 | 27.8 ± 4.2 | 33.8 ± 4.0 |
| 40, over 1,000 days | 0 | 13.4 ± 2.9 | 20.2 ± 2.7 |
| 25, over 1,000 days | 0 | 4.2 ± 1.4 | 9.8 ± 1.8 |

`DR2new` spans about 10 years and `DR2full` 14 to 24. The first two columns share their data, so the gain comes from the fit and not from the span. The middle column ([record](joint-scan-dr2new.json)) was run after the predicted one, to separate the two; it tests nothing. No published set passes at 1 percent in any of the three scans.

## Together: predictions

[Predictions](PREDICTIONS-joint.md), committed before any of these 24 sets was scanned; [script](joint_scan.py), [record](joint-scan.json).

| Id | Limit | Found | Holds |
|---|---|---|---|
| K1 | strength 60, random: at least 90 percent named rightly | 98.1 | yes |
| K2 | strength 25, random: at most 5 percent of the names wrong | 0.2 | yes |
| K3 | strength 60, long: at least 25 percent named rightly | 33.8 | yes |
| K4 | strength 60, long: at most 10 percent of the names wrong | 0 of 1,621 | yes |
| K5 | at most 2 of 24 published sets pass at 1 percent | 0 | yes |

- **Long periods differ by pulsar:** 176 of 200 in J1713+0747 and 16 of 200 in J1730-2304. A steep law and a slow sinusoid are nearly the same over a span of a few periods, and the loss is the price of not calling one the other.
- **The two open peaks of NANOGrav** stay under the bar: J0023+0923 has p = 0.10 and J1125+7819 p = 0.73. They are strong only if the timing file's noise is complete. The scan neither confirms them nor shows that they are noise.
- **Noise passes the bar in 1.26 percent of the draws,** for 1 by construction.

## Noise first: the earlier test

[Predictions](PREDICTIONS.md), committed before any trial; [script](band_scan.py), [record](band-scan.json); the fit is [band_noise.py](../../../gororoba_quantum/spectra/band_noise.py). The data are the 24 pulsars of `DR2new` besides J1022+1001, read as in the [EPTA record](../spectra-epta-arrivals/README.md), 200 trials for each pulsar, strength and kind.

### Trials

Percent, with errors that leave out one pulsar at a time.

| Strength, periods | Named | Named rightly | Wrong among the names |
|---|---|---|---|
| 60, random | 92.2 ± 0.6 | 92.1 ± 0.6 | 0.1 ± 0.1 |
| 40, random | 79.6 ± 1.7 | 79.5 ± 1.7 | 0.1 ± 0.1 |
| 25, random | 44.0 ± 2.0 | 43.9 ± 2.0 | 0.2 ± 0.2 |
| 60, 40 and 25, over 1,000 days | 0 | 0 | no names |

### Predictions

| Id | Limit | Found | Holds |
|---|---|---|---|
| B1 | strength 60, random: at least 90 percent named rightly | 92.1 | yes |
| B2 | strength 60: at most 5 percent of the names wrong | 0.1 | yes |
| B3 | strength 25: at most 10 percent of the names wrong | 0.2 | yes |
| B4 | at most 2 percent of the noise draws named | 0.27 | yes |
| B5 | at most 2 of 24 published sets pass at 1 percent | 0 | yes |
| B6 | strength 60, long periods: under 75 percent within 10 percent of the period | 0 | yes, for another reason than the one given |
| B7 | both open peaks of NANOGrav still pass at 1 percent | J0023+0923 p = 0.085, J1125+7819 p = 0.67 | **no** |

### What the fit does to a signal

Read after the run, so these are explanations and no tests ([script](open_peaks.py), [record](open-peaks.json)).

- **Long periods.** The median highest statistic is 11.7, 11.7 and 11.4 for planted strengths of 60, 40 and 25: it does not grow with the signal. The fitted slope steepens to about 4 and the law takes the whole sinusoid. B6 expected names that are too coarse; there are none at all.
- **Random periods.** The law takes part of the signal too: a planted 60 reads 37 in the median, a planted 25 reads 20.
- **The bar is too strict here.** Noise drawn and fitted again passes the least statistic in 0.31 percent of the draws, not in 1, because the bar comes from draws under a fixed law.
- **B7 does not show that the two peaks are noise.** Its reason, "a power law cannot take a single line", is wrong: a flat law takes part of any line. At the highest peak of J0023+0923, 49 days, the statistic is 34.6 without red noise and 7.8 under the fitted law. With the peak taken out first, the law gains only 2.4 in log-likelihood for its two parameters, and under that law the peak reads 15.8 for a bar of 20.8. For J1125+7819 the numbers are 20.9, 9.1, a gain of 3.7, and 11.7.

## What remains

- **Long periods under other noise.** The trials draw the noise from a power law. Noise of another shape, such as a law with a bend, is untested.
- **Read no absence of a period over 1,000 days from either scan** without the share named in that pulsar.

## J1022+1001: a refit with a record

The [EPTA page](../spectra-epta-arrivals/README.md) gives what readers found when they planted the 196-day signal and fitted the red noise again. [refit_j1022.py](refit_j1022.py) repeats it over eight phases, with the red noise alone fitted at its 30 frequencies ([record](refit-j1022.json)). At 196 days the statistic falls from 393 to 531 down to 39 to 46, and at 30.9 days from 1,742 to 2,081 down to 1,661 to 1,979.

## Replay

```sh
"$PYTHON" band_scan.py EPTA NANOGRAV --out band-scan.json
"$PYTHON" band_scan.py --score band-scan.json
"$PYTHON" joint_scan.py EPTA NANOGRAV --card --out joint-scan.json
"$PYTHON" joint_scan.py EPTA NANOGRAV --card --version DR2new --out joint-scan-dr2new.json
"$PYTHON" joint_scan.py --score joint-scan.json
"$PYTHON" refit_j1022.py EPTA --out refit-j1022.json
"$PYTHON" open_peaks.py NANOGRAV --out open-peaks.json
```

"Noise first" took 13 minutes on two processes, "together" 16 minutes with the card, and 10 on `DR2new`. The card gives the numbers of the processor to 2e-13.
