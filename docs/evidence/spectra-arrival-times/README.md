# Pulse arrival times in the layered analyzer

`gororoba_quantum/spectra/timing.py` holds the residuals of a pulsar timing model with the model's own columns and its noise basis, takes both out together and
searches the rest for a sinusoid. PINT (`pint-pulsar` 1.1.8) reads the files and evaluates the model. [PREDICTIONS.md](PREDICTIONS.md) fixes seven
thresholds before a planted signal was scored (commit `28aa6f10e`). On two sets of ten pulsars of the NANOGrav 15-year release v2.1.0 the fit, the false alarms
and the amplitude at a known period hold. **The first scan named 34 of 40 planted periods rightly, which was too few. A second method, which names a period only when no other fits as well, names 93 percent rightly on 46 pulsars it had not seen, and about 1 percent of its names are wrong** ([period sets](#period-sets-on-46-unread-pulsars)).

## Period sets on 46 unread pulsars

**All predictions that give a verdict hold, so the method is accepted for naming an unknown period, at the strength planted here and for periods from 30 days to the span.** The answer is every period whose statistic lies within a drop of the highest; a name is given only when they all lie within one resolution element. A trial without a name counts as a failure.
[Predictions](PREDICTIONS-period-sets.md), [method](period_sets.py), [scorer](period_sets_score.py), records [period-sets-fresh.json](period-sets-fresh.json) (P1 to P7) and [period-sets-gaps.json](period-sets-gaps.json) (P8, P9), [runs](kaggle-period-sets/CASE.md). For each pulsar 200 trials at random periods and 200 at 300 days; errors are the spread between pulsars.

| Id | Limit | Random periods | 300 days | Holds |
|---|---|---|---|---|
| P1, the set holds the true period | at least 95 percent | 98.5 +- 0.7 | 99.0 +- 0.7 | yes |
| P2, wrong among the names | at most 5 percent | 1.1 | 0.7 | yes |
| P3 and P4, named rightly | at least 90 percent | 92.6 +- 1.6 | 92.9 +- 2.5 | yes |
| P5, pulsars with over 10 percent wrong names | at most 1 in 10 | | 2 of 46: J1730-2304 and J0023+0923 | yes |
| P3a, the 36 pulsars over 6 years | at least 95 percent | | 96.4 +- 1.8 | yes |
| P3b, the 9 pulsars under 5 years | at least 50 percent, at most 5 wrong | | 78.2 +- 9.4; 2.3 wrong | yes |
| P6, short pulsars get a name less often | at least 10 points | | 16.7 | yes |
| P7, void | | | 24 points, reported without a verdict | |
| P8, the gap | at least 30 points in the median | | 61, over 6 pulsars | yes |
| P9, the span without the gap | under 25 points in the median | | 16, over the same 6 | yes |

- **What decides is the coverage, and first the gap.** The release leaves out Arecibo data of MJD 57984 to 58447 for a faulty local oscillator. Six long pulsars whose last 3.5 years hold that gap and whose first 3.5 years hold none over 250 days get 0 to 46 of 200 right names with it and 101 to 181 without.
  Six pulsars carry P8 and P9, so their sizes are rough.
- **Two weak pulsars.** J1730-2304 (3.4 years) gets 33 wrong names of 90 at 300 days, J0023+0923 (9.0 years) 26 of 137. In these two the set holds the true period in only 69 to 86 percent of the trials, and in no other pulsar under 96 percent. The drop is drawn from the release's noise model, and the published residuals of both hold a peak that this model rarely gives (below). That is part of the cause and not all of it, since nine others hold such a peak and get no wrong name at 300 days.
- **The noise model of the release is too quiet for a quarter of the pulsars.** With nothing planted, 11 of the 46 have a highest peak that at most 1 percent of 1,000 draws from their own noise model reach, where half a pulsar is expected, and 18 reach 5 percent ([record](published-peaks.json), [script](published_peaks.py); exploratory, no prediction).
  The periods run from 33 to 2,827 days and are not shared. The excess may be noise that the model leaves out or a signal; this scan does not separate them, and none is claimed. A false-alarm rate drawn from the release's model is therefore too low for real residuals, and a period named in them needs a second data set.
- **Bounds.** One strength, an expected statistic of 60; sinusoids alone; the noise model of the release. A signal that is no sinusoid, and a weaker one, are not tested. The two kernels agree in every count and differ in the drop by at most 0.006.

## Mechanism

A timing model absorbs part of any signal. With residuals r, white errors, model columns M and noise basis F with published variances, the
inner product `x^T C^-1 y - (x^T C^-1 B) S^-1 (B^T C^-1 y)`, B = [M F], removes what the model and the noise can explain. The statistic of a
frequency is twice the gain in log likelihood of a sine and a cosine under it. A signal in the span of M gives zero, whatever its size.

## Result

Measured data with planted signals; false alarms simulated. Record: [controls-corrected.json](controls-corrected.json), written by [arrival_controls.py](arrival_controls.py).

| Id | Threshold | Found | Holds |
|---|---|---|---|
| A1 | shifts within 0.05 standard errors of PINT's fitter, errors within 1 percent | 0.0005 standard errors, 0.002 percent, over 529 parameters | yes |
| A2 | at most 3 percent false alarms in each pulsar | 0.4 to 2.2 percent | yes |
| A3 | at most 1 of 10 published residual sets passes | 1, J0509+0856 | yes, at the limit |
| A4 | spin-down and proper motion return within 0.1 standard error; statistic moves by at most 1 | 0.0002; 0.00002 | yes |
| A5 | at least 9 of 10 sinusoids at 300 days found | 10, each within 0.34 of a resolution element | yes |
| A6 | median amplitude ratio 0.9 to 1.1 | 0.878; the first run gave 0.910 with an error in the scan | **no** |
| A7 | at most 2 of 10 found at one year | 0; the largest statistic moves by at most 0.15 | yes |

## Correction and second set

A reader found that the share of a sinusoid the model leaves ignored the cross term of its two quadratures, so the floor passed frequencies below it. With the correct
share A6 fails ([controls-corrected.json](controls-corrected.json)). [controls.json](controls.json) is the first run. The second set ([controls-second.json](controls-second.json)) was predicted in `08bffa0fe`.

| Id | Found | Holds |
|---|---|---|
| V1, V2, V4, V7 | 0.007 standard errors; at most 1.6 percent; 0.006 and 0.03; 0 of 10 | yes |
| V3 | 1 of 10 passes as published, J1022+1001 | yes, at the limit |
| V5 | 8 of 10 found, where 9 were asked | **no** |
| V6 | median ratio 1.037 at the planted period, over 0.85 to 1.12 | yes |

The first scan is therefore not accepted as a blind search for an unknown period. Read at a period given beforehand, the amplitude meets 0.9 to 1.1 in both sets (medians 0.997 and 1.037, single pulsars 0.85 to 1.15).

## Replication with quantum-drawn seeds

The first records used seeds written as dates. A second run of both sets ([first](controls-replication.json), [second](controls-second-replication.json)) was announced in `06850d230`. The first records decide; a verdict that changes is unstable.

| Id | First record | Replication | Reading |
|---|---|---|---|
| A5, recovery | 10 of 10, holds | 8 of 10, fails | unstable |
| A6, amplitude at the peak | 0.878, fails | 1.014, holds | unstable |
| V5, recovery | 8 of 10, fails | 8 of 10, fails | fails |
| V6, amplitude at the known period | 1.037, holds | 1.017, holds | holds |
| A1 to A4, A7, V1 to V4, V7 | hold | hold; the largest move of the one-year statistic is 0.16, against 0.15 before | hold |

## What the thresholds do not show

- **The false-alarm test draws from the noise model it uses.** It checks the algebra and not whether the published noise describes the residuals. The thresholds are for one pulsar; at 1 percent each,
  one pass in ten pulsars has a chance of about 10 percent.
- **A1 and A4 share PINT's design matrix.** They test the algebra and the units, not the timing model. `tests/test_spectra_timing.py` checks the
  same algebra against a dense covariance without PINT.
- **A6 is a weak rule.** The ten ratios run from 0.69 to 2.67 and none lies between 0.94 and 1.23. The scan reads the amplitude at the highest peak, whose frequency differs from the planted one, and
  near one year the model absorbs more, so the amplitude grows (J0406+3039: peak at 325 days, ratio 2.67). At the planted frequency the median ratio over 200
  noise draws is 0.99 to 1.03 in every pulsar. An amplitude from this scan holds only at a frequency known beforehand.
- **A7 is partly built in.** The scan refuses a frequency at which the model leaves under 0.1 percent of the signal, and the grid periods beside one year are among them in every pulsar. The
  unmoved statistic at the other frequencies is the independent part.
- **The model leaves little at 300 days.** 0.07 to 13 percent of the signal's weight remains in the first set, so the planted amplitudes are 3 to 36 microseconds.

## The two pulsars that pass as published

J0509+0856 passes in the first set and J1022+1001 in the second. Neither is a claim. Exploratory records: [first](one-day-out.json) and [replication](one-day-out-replication.json), pooled in the counts, written by [one_day_out.py](one_day_out.py).

| Pulsar | Highest peak | Threshold | Lowest and next lowest with one session left out | Steady sinusoids with as large a gap between the two | With the red component of the release's noise chain |
|---|---|---|---|---|---|
| J0509+0856, 38 sessions | 25.7 at 30.5 d | 15.9 | 13.3 (MJD 57902), 21.6 | 2 of 208 | 11.4 at 30.5 d |
| J1022+1001, 55 sessions | 21.7 at 30.9 d | 17.6 | 15.3 (MJD 57808), 18.8 | 17 of 206 | 21.2 at 51.1 d |

- **J0509+0856:** one session carries most of the peak, more than a steady sinusoid of that height would allow in 99 percent of cases. The noise chain of the release also holds a flat red component (log10 amplitude -12.2, slope 0.5)
  that the parameter file leaves out, and with it the peak falls to 11.4; the threshold was not drawn anew for that noise.
- **J1022+1001:** the drop is no evidence, since leaving out the worst of 55 sessions lowers a steady sinusoid as far in 29 percent of cases. The peak stays unexplained. One pass in ten at 1 percent each has a chance of about 10 percent.

A reader found the session and the chain, and a later one the selection effect. With periods down to 10 days the highest peak of J0509+0856 is 26.9 at 28.9 days ([follow-up.json](follow-up.json)); 4 and 1 of 4,000 noise draws reach it in two runs.

## The misses

Exploratory. All six stand above the threshold at a wrong period:

| Pulsar | Record | Statistic, threshold | Period found | Share of a 300-day sinusoid left |
|---|---|---|---|---|
| J1745+1017 | second set, both runs | 32.6 and 29.6; 19.7 and 19.5 | 226 d in both | 0.06 percent |
| J1022+1001 | second set, both runs | 64.8 and 60.1; 17.6 and 19.6 | 196 d in both | 0.26 percent |
| J1630+3734 | first set, replication | 34.1; 15.6 | 55 d | 0.59 percent |
| J0509+0856 | first set, replication | 93.4; 16.8 | 558 d | 0.90 percent |

For J1745+1017 the floor refuses every grid period from 262 to 332 days, so the scan cannot answer there. J0614-3329 is a near case: its planted period is itself below the floor (0.07 percent) and it is found at the
next grid period, 294 days. All six misses lie among the 18 plantings whose model leaves under 1 percent of a 300-day sinusoid, and none among the 22 above. The small share is not enough by itself: 12 of the 18 are found, and J1630+3734 and
J0509+0856 are found in one run and missed in the other at the same share. `hypothesis:` below 1 percent the rest looks alike at several periods, and the noise and phase of a draw decide which one is highest.
Check: plant at periods over a range of shares, many draws each, and plot the rate of wrong periods against the share.

## Limits

- No pulsar of the first set has red noise in its parameter file, so that part of the model is untested on it.
- A4 fits the moved model with the unmoved design matrix, which is the linear case.
- A7 reads the highest peak alone.
- "An expected statistic of 60" is the signal part, averaged over phase; noise adds 2.
- The first records used seeds written as dates; the replication uses a retained quantum draw.
- The statistic is the single-pulsar F-statistic known from pulsar timing arrays; `enterprise_extensions` holds another implementation. It is not installed here.
- Times are the topocentric days of the arrival files; the difference from barycentric time is under 0.01 day.


Ten pulsars with the smallest narrowband files, so the shortest sets of the release; one planted period; the published noise parameters held
fixed; no correlation between pulsars. The search is no gravitational-wave search.

## Replay

RELEASE is the folder `NANOGrav15yr_PulsarTiming_v2.1.0` (Zenodo 16051178); the record holds the sha256 of each file read.

```sh
"$PYTHON" docs/evidence/spectra-arrival-times/arrival_controls.py RELEASE --out controls-corrected.json
"$PYTHON" docs/evidence/spectra-arrival-times/arrival_controls.py RELEASE --second --out controls-second.json
"$PYTHON" docs/evidence/spectra-arrival-times/one_day_out.py RELEASE J0509+0856 J1022+1001 --out one-day-out.json
```

The scripts give the replication records. The first records need commit `08bffa0fe`, and `controls.json` needs `380b033d7`.

Before commit `e7c6fb7df` the simulated noise followed the hash seed of the process, since PINT orders the epoch-noise columns by it. The thresholds and false-alarm shares of the records therefore repeat only within their simulation error.
A replay of all 40 planted trials with a fixed order, both seeds and both sets of ten, changes no period and no planted statistic by more than 1 part in 100,000: 34 periods are right, and all 40 pass the new thresholds, which move by up to 2.2 in the replication records. `one-day-out.json` was not replayed.
