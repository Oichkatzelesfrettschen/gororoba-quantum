# The period scan with red noise fitted over its whole band

**Red noise fitted over the whole band must be fitted together with the signal. Fitted first, it takes nearly every signal over 1,000 days for noise; fitted together, the scan names a third of the strong ones. At random periods the gain is 3 to 6 points, to 98 percent of strong signals. Both hold for noise that follows one power law. Noise with a bend passes the 1 percent bar in up to 44 percent of draws, so a name from this scan needs a check of the shape of the noise.**

## Both orders under one bar

Percent of planted signals named rightly. Both orders read the same draws with laws from the same grid, and each gets its own bar from 1,000 draws of noise fitted again. Noise is named in 0.8 to 1.2 percent of the draws.

| Strength, periods | `DR2new`, noise first | `DR2new`, together | `DR2full`, noise first | `DR2full`, together |
|---|---|---|---|---|
| 60, random | 93.5 ± 0.4 | 97.8 ± 0.3 | 94.9 ± 0.5 | 98.3 ± 0.2 |
| 40, random | 85.7 ± 0.9 | 91.3 ± 0.8 | 86.2 ± 1.0 | 91.9 ± 0.7 |
| 25, random | 54.6 ± 1.5 | 60.8 ± 1.9 | 57.2 ± 1.6 | 63.3 ± 1.6 |
| 60, over 1,000 days | 0.3 ± 0.3 | 26.0 ± 4.3 | 1.0 ± 0.6 | 32.6 ± 4.1 |
| 40, over 1,000 days | 0 | 12.6 ± 3.3 | 0.4 ± 0.2 | 18.9 ± 2.8 |
| 25, over 1,000 days | 0 | 4.1 ± 1.4 | 0.3 ± 0.2 | 9.0 ± 1.7 |

`DR2new` spans about 10 years and `DR2full` 14 to 24. A first comparison gave the joint fit 6 to 18 points at random periods. A reader found that the two bars let different shares of noise through, 0.3 and 1.1 percent: a quarter to two thirds of that gain was the bar.

## Noise of another shape

Percent of 9,600 noise draws over the 1 percent bar. A search knows no true law, so its bar comes from the power law that fits the draws best most often.

| Noise | `DR2new`, first and together | `DR2full`, first and together |
|---|---|---|
| Flat, 1e-13 | 1.2 and 1.3 | 1.3 and 1.2 |
| Bent: slope 5 and slope 0, each at 10^-13.5 | 30.5 and 44.2 | 29.6 and 39.4 |
| Cut: slope 1 at 1e-13, without waves under 300 days | 3.6 and 7.2 | 2.9 and 4.8 |

- **The rate follows the precision of the pulsar.** Under bent noise the joint fit passes 98 to 99 percent of the draws of the three most precise pulsars of `DR2new`, 3.0, 3.0 and 7.4 ns, and 0.8 to 2 percent for the three over 100 ns (rank correlation -0.98 over the 24). Precision is here the error of the weighted mean of all arrivals, 1/sqrt(sum of 1/sigma^2), with the sigma of `epta.arrivals`; under other measures of it a reader found -0.84 to -0.94. The likely reason is that one law cannot hold both parts and the sinusoid takes what it leaves; no run here tests that.
- **The published sets show no such excess:** none of the 24 passes at 1 percent. They need not have a bend of this strength.
- **With the bar of the law of the published residuals,** flat noise passes in 2.2 to 2.4 percent for the joint fit. The bar belongs to the law that the data themselves fit.

| Id, [predictions](PREDICTIONS-controls.md) | Found | Holds |
|---|---|---|
| C1, `DR2full`, 60, random: together at least 2 points more | 3.4 | yes |
| C2, `DR2full`, 60, long: at least 20 points more | 31.7 | yes |
| C3, flat noise over the bar in at most 2 percent | 1.3 at most | yes |
| C4, bent noise over the bar in more than 2 percent | 39.4 | yes |

A reader's numbers on `DR2new` and a pilot were known before, so C1 and C4 were expected. Flat noise is one of the laws of the family, so C3 could hardly fail. [Script](controls.py), records for [DR2full](controls.json) and [DR2new](controls-dr2new.json).

## Together: predictions

[Predictions](PREDICTIONS-joint.md), committed before any `DR2full` set but J1022+1001 was scanned; [script](joint_scan.py), [record](joint-scan.json).

| Id | Limit | Found | Holds |
|---|---|---|---|
| K1 | strength 60, random: at least 90 percent named rightly | 98.1 | yes |
| K2 | strength 25, random: at most 5 percent of the names wrong | 0.2 | yes |
| K3 | strength 60, long: at least 25 percent named rightly | 33.8 | yes |
| K4 | strength 60, long: at most 10 percent of the names wrong | 0 of 1,621 | yes |
| K5 | at most 2 of 24 published sets pass at 1 percent | 0 | yes |

- **Long periods differ by pulsar:** 176 of 200 in J1713+0747 and 16 of 200 in J1730-2304. A steep law and a slow sinusoid are nearly the same over a span of a few periods, and the loss is the price of not calling one the other.
- **The two open peaks of NANOGrav** stay under the bar: J0023+0923 at 53 days has p = 0.10 and J1125+7819 at 43 days p = 0.73. They are strong only if the noise of the timing file is complete. The scan neither confirms them nor shows that they are noise.
- **K1, K2 and K4 had wide margins:** the earlier fit had named 92.1 percent of the strong random periods on fewer years, 0.2 percent of the weak ones wrongly, and the pilot no long one wrongly. K3 was the open one.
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
| B4 | at most 2 percent of the noise draws named | 0.27 | yes, and it could hardly fail: the bar comes from draws under a fixed law, which a fit only lowers |
| B5 | at most 2 of 24 published sets pass at 1 percent | 0 | yes |
| B6 | strength 60, long periods: under 75 percent within 10 percent of the period | 0 | yes, for another reason than the one given |
| B7 | both open peaks of NANOGrav still pass at 1 percent | J0023+0923 p = 0.085, J1125+7819 p = 0.67 | **no** |

### What the fit does to a signal

Read after the run, so these are explanations and no tests ([script](open_peaks.py), [record](open-peaks.json)).

- **Long periods.** The median highest statistic is 11.7, 11.7 and 11.4 for planted strengths of 60, 40 and 25 (medians over the 24 medians of the pulsars): it does not grow with the signal. The fitted slope steepens to about 4 and the law takes the sinusoid. B6 expected names that are too coarse; there are none at all. A reader found exceptions outside this test: in `DR2full` and for signals of 150 and more J1012+5307 and J1713+0747 do get names near 1,000 days, and the table on top has up to 1 percent.
- **Random periods.** The law takes part of the signal too: a planted 60 reads 37 in the median of the pulsars, a planted 25 reads 20.
- **The bar is too strict here.** Noise drawn and fitted again passes the least statistic in 0.31 percent of the draws, not in 1, because the bar comes from draws under a fixed law.
- **B7 does not show that the two peaks are noise.** Its reason, "a power law cannot take a single line", is wrong: a flat law takes part of any line. J0023+0923 reads 30.2 at the open peak of 53 days without red noise and 13.9 under the fitted law. With that peak taken out first the law still gains 7.4 in log-likelihood, so there is flat noise beside it, and the peak reads 21.0 under the law that is left, against 20.8, the bar of the law fitted with the peak in place. The law that is left has no bar of its own here, so this passes no test. Its highest peak without red noise is another one, 34.6 at 49 days, which falls to 7.7. For J1125+7819 at 43 days the numbers are 20.9, 9.1, a gain of 3.7, and 12.0.
- **The search for the law was repaired after this record.** Against strong shallow noise it could stop up to 15 in log-likelihood short of the best law, and it began no search at a flat one. With the repair the same test names 92.0, 79.0 and 43.1 percent, and B1 to B7 come out as before ([record](band-scan-repaired.json), search of `7e3901a35`). A replay at `e9f23ccdb` gives every count again and the statistics to 3e-6. [band-scan.json](band-scan.json) is the run that the predictions judge, made with the earlier form at `4f0349979`.

## What remains

- **A model of the noise with two parts,** a power law and a flat one, or one amplitude for each frequency, tested against bent noise before this scan is used for a claim. Two readers each tried the first on one pulsar, without a record here: with a flat part beside the power law, bent noise passed the bar in 0 of 40 draws of J1713+0747, where one law let 38 pass, and in 2 of 60 draws of J1909-3744, where one law fitted first let 36 pass.
- **The grid of laws** stands up to 0.42 in log-likelihood under the best law on these pulsars (J1012+5307 in `DR2full`, by three readers; 0.30 at most in `DR2new`). Both terms of the joint statistic use it, so a statistic near the bar can move by up to 0.84. Whether that makes a name has no record here.
- **Read no absence of a period over 1,000 days** without the share named in that pulsar.

## J1022+1001: a refit with a record

The [EPTA page](../spectra-epta-arrivals/README.md) gives what readers found when they planted the 196-day signal and fitted the red noise again. [refit_j1022.py](refit_j1022.py) repeats it over eight phases, with the red noise alone fitted at its 30 frequencies ([record](refit-j1022.json)). At 196 days the statistic falls from 393 to 531 down to 39 to 46, and at 30.9 days from 1,742 to 2,081 down to 1,661 to 1,979.

## Replay

```sh
"$PYTHON" band_scan.py EPTA NANOGRAV --out band-scan.json
"$PYTHON" band_scan.py --score band-scan.json
"$PYTHON" joint_scan.py EPTA NANOGRAV --card --out joint-scan.json
"$PYTHON" joint_scan.py EPTA NANOGRAV --card --version DR2new --out joint-scan-dr2new.json
"$PYTHON" joint_scan.py --score joint-scan.json
"$PYTHON" controls.py EPTA --version DR2full --card --out controls.json
"$PYTHON" controls.py EPTA --version DR2new --card --out controls-dr2new.json
"$PYTHON" controls.py --score controls-dr2new.json controls.json
"$PYTHON" refit_j1022.py EPTA --out refit-j1022.json
"$PYTHON" open_peaks.py NANOGRAV --out open-peaks.json
```

"Noise first" took 13 minutes on two processes, "together" 16 minutes with the card, and 10 on `DR2new`; the controls took 28 and 13. The card gives the numbers of the processor to 2e-13. A repeat with the repaired search changes counts of the noise-first record by a few trials in 200.
