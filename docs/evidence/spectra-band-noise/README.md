# The period scan with red noise fitted over its whole band

**A law of red noise fitted over the whole band names 92 percent of strong signals at random periods, over the bar of 90 that a law from 30 frequencies missed. The same fit is blind to periods over 1,000 days: there it takes the signal for noise, at every strength tried.**

[Predictions](PREDICTIONS.md), committed before any trial; [script](band_scan.py), [record](band-scan.json); the fit is [band_noise.py](../../../gororoba_quantum/spectra/band_noise.py). The data are the 24 pulsars of `DR2new` besides J1022+1001, read as in the [EPTA record](../spectra-epta-arrivals/README.md), 200 trials for each pulsar, strength and kind.

## Trials

Percent, with errors that leave out one pulsar at a time.

| Strength, periods | Named | Named rightly | Wrong among the names |
|---|---|---|---|
| 60, random | 92.2 ± 0.6 | 92.1 ± 0.6 | 0.1 ± 0.1 |
| 40, random | 79.6 ± 1.7 | 79.5 ± 1.7 | 0.1 ± 0.1 |
| 25, random | 44.0 ± 2.0 | 43.9 ± 2.0 | 0.2 ± 0.2 |
| 60, 40 and 25, over 1,000 days | 0 | 0 | no names |

## Predictions

| Id | Limit | Found | Holds |
|---|---|---|---|
| B1 | strength 60, random: at least 90 percent named rightly | 92.1 | yes |
| B2 | strength 60: at most 5 percent of the names wrong | 0.1 | yes |
| B3 | strength 25: at most 10 percent of the names wrong | 0.2 | yes |
| B4 | at most 2 percent of the noise draws named | 0.27 | yes |
| B5 | at most 2 of 24 published sets pass at 1 percent | 0 | yes |
| B6 | strength 60, long periods: under 75 percent within 10 percent of the period | 0 | yes, for another reason than the one given |
| B7 | both open peaks of NANOGrav still pass at 1 percent | J0023+0923 p = 0.085, J1125+7819 p = 0.67 | **no** |

## What the fit does to a signal

Read after the run, so these are explanations and no tests ([script](open_peaks.py), [record](open-peaks.json)).

- **Long periods.** The median highest statistic is 11.7, 11.7 and 11.4 for planted strengths of 60, 40 and 25: it does not grow with the signal. The fitted slope steepens to about 4 and the law takes the whole sinusoid. B6 expected names that are too coarse; there are none at all.
- **Random periods.** The law takes part of the signal too: a planted 60 reads 37 in the median, a planted 25 reads 20.
- **The bar is too strict here.** Noise drawn and fitted again passes the least statistic in 0.31 percent of the draws, not in 1, because the bar comes from draws under a fixed law.
- **B7 does not show that the two peaks are noise.** Its reason, "a power law cannot take a single line", is wrong: a flat law takes part of any line. At the highest peak of J0023+0923, 49 days, the statistic is 34.6 without red noise and 7.8 under the fitted law. With the peak taken out first, the law gains only 2.4 in log-likelihood for its two parameters, and under that law the peak reads 15.8 for a bar of 20.8. For J1125+7819 the numbers are 20.9, 9.1, a gain of 3.7, and 11.7.

## What remains

- **Fit the law and the sinusoid together.** The statistic is then twice the gain in log-likelihood of both over the law alone, and the bar comes from noise that is fitted in each draw. It should give back the part that the law takes, except where a period and a steep law are the same thing over ten years. That needs a prediction of its own and other seeds.
- **Until then** use this fit for periods under 1,000 days, and read no absence of a longer period from it.

## Replay

```sh
"$PYTHON" band_scan.py EPTA NANOGRAV --out band-scan.json
"$PYTHON" band_scan.py --score band-scan.json
"$PYTHON" open_peaks.py NANOGRAV --out open-peaks.json
```

The run took 13 minutes on two processes, 24 of processor time.
