# Pulse arrival times in the layered analyzer

`gororoba_quantum/spectra/timing.py` holds the residuals of a pulsar timing model with the model's own columns and its noise basis, takes both out together and
searches the rest for a sinusoid. PINT (`pint-pulsar` 1.1.8) reads the files and evaluates the model. [PREDICTIONS.md](PREDICTIONS.md) fixes seven
thresholds before a planted signal was scored (commit `28aa6f10e`). On two sets of ten pulsars of the NANOGrav 15-year release v2.1.0 the fit, the false alarms
and the amplitude at a known period hold. **The first scan named 34 of 40 planted periods rightly, which was too few. A second method, which names a period only when no other is open, names 93 percent of strong planted sinusoids rightly on 46 pulsars it had not seen, and about 1 percent of its names are wrong** ([period sets](#period-sets-on-46-unread-pulsars)).

## Period sets on 46 unread pulsars

**All of P1 to P9 that give a verdict hold, so by the rule set beforehand the method may name an unknown period of a sinusoid at the strength planted here.** Checks made later show three limits: without a least statistic it also names 2 percent of pure noise, its noise model lacks red noise at the short periods, and a period over 1,000 days is only roughly right. A stricter form, with a least statistic and the red noise carried on, [names 87 percent of the random periods where 90 were asked](#the-stricter-form-under-a-prediction), so it does not replace the method; its names are more often right.
The answer is every period whose statistic lies within a drop of the highest. A name is given only when all of them lie within one resolution element, 1/span in frequency, of the highest. A planted trial without a name counts as a failure.
[Predictions](PREDICTIONS-period-sets.md), [method](period_sets.py), [scorer](period_sets_score.py), records [period-sets-fresh.json](period-sets-fresh.json) (P1 to P7) and [period-sets-gaps.json](period-sets-gaps.json) (P8, P9), [runs](kaggle-period-sets/CASE.md). For each pulsar 200 trials at random frequencies and 200 at 300 days; errors come from the spread between pulsars. Percent:

| Id | Limit | Random | 300 days | Holds |
|---|---|---|---|---|
| P1, the set holds the true period | at least 95 | 98.5 +- 0.7 | 99.0 +- 0.7 | yes |
| P2, wrong among the names | at most 5 | 1.1 +- 0.5 | 0.7 +- 0.5 | yes |
| P3 and P4, named rightly | at least 90 | 92.6 +- 1.6 | 92.9 +- 2.5 | yes |
| P5, pulsars with over 10 percent wrong names in either kind | at most 1 in 10 | 2 of 46 | the same 2 | yes |
| P3a, the 36 pulsars over 6 years, named rightly | at least 95 | | 96.4 +- 1.8 | yes |
| P3b, the 9 under 5 years, named rightly | at least 50 | | 78.2 +- 9.4 | yes |
| P3b, wrong among their names | at most 5 | 2.2 +- 1.6 | 2.3 +- 2.4 | yes |
| P6, short pulsars get a name less often | at least 10 points | | 16.7 points | yes |
| P7, void | | | 24 points, no verdict | |
| P8, the gap costs names | at least 30 points, median | | 61, over 6 pulsars | yes |
| P9, the short span without the gap | under 25 points, median | | 16, over the same 6 | yes |

**The gap.** The release leaves out Arecibo data of MJD 57984 to 58447 for a faulty local oscillator. Six long pulsars hold that gap in their last 3.5 years and no gap over 250 days in their first 3.5. With it they get 0 to 46 of 200 right names, without it 101 to 181 in five and 0 in the sixth, J1741+1351, which gets 34 with the gap. Six pulsars carry P8 and P9, so the sizes are rough.

### What the predictions did not ask

A reader asked what the scan does with no signal, over the long periods and with the noise model it is given. [period_sets_checks.py](period_sets_checks.py) measures these on the same 46 pulsars ([record](period-sets-checks.json)). It is exploratory: no prediction precedes it, and the pulsars had been read.

**The red noise of the timing files does not reach the periods that are scanned.** A timing file holds red noise only where it is significant, in 20 of the 46, and then as 30 frequencies, so none at periods under 1/30 of the span. The noise chains of the release fit it for every pulsar. Three models, each scanned with nothing planted:

| Noise model | Published peaks that at most 1 percent of its draws reach | At most 5 percent |
|---|---|---|
| timing file, as used for P1 to P9 | 11 of 46 | 17 |
| red noise of the chain, 30 frequencies | 6 | 11 |
| the same power law carried to 30 days | 2, J0023+0923 and J1125+7819 | 7 |
| expected | 0.5 | 2.3 |

So 9 of the 11 high peaks are what the red noise of the chains allows once it is carried to 30 days; at the 30 frequencies alone it allows 6 of them, and J1747-4036 comes in at 1.0 percent. Two remain, at 53 and 43 days; neither is claimed as a signal. Carrying the power law past the 30 frequencies at which it was fitted is an assumption.
For the 20 pulsars whose timing file holds red noise, its amplitude and the median of the chain differ by 0.006 in the logarithm in the median, so the units agree; single pulsars differ by up to 0.85, mostly with an opposite change of the slope.

**Wrong names fall with it, in part because the planted signals of this run are larger.** With 300 sinusoids a pulsar, spread evenly in the logarithm of the period:

| Period | Named rightly, timing file | Wrong among names | Named rightly, carried to 30 days | Wrong among names | Within 10 percent of the period, both models |
|---|---|---|---|---|---|
| 30 to 100 days | 92 | 1.0 | 96 | 0.2 | 93, 96 |
| 100 to 365 days | 90 | 1.8 | 94 | 0.9 | 89, 93 |
| 365 to 1,000 days | 89 | 1.4 | 92 | 1.0 | 83, 87 |
| over 1,000 days | 90 | 0.6 | 93 | 0.2 | 62, 66 |
| all | 90.6 | 1.2 +- 0.5 | 93.8 | 0.5 +- 0.2 | |

J1730-2304, one of the two pulsars of P5, goes from 44 wrong names of 192 to 2 of 278. J0023+0923 keeps 26 of 232, and its peak stays. Both columns plant a statistic of 60 under their own model, so the amplitudes of the second are larger; its drop comes from 2,000 draws in place of 10,000.

- **"Right" means one resolution element.** At 30 days that is 0.5 to 2.4 percent of the period, by the span; near the span it is a factor of two. Over 1,000 days a third of the trials miss the period by more than 10 percent or get no name.
- **A name is not a detection.** With nothing planted the scan names a period in 2.2 percent of pure noise of the timing file's model, 5.4 in the worst pulsar. With a least statistic that 1 percent of the noise reaches (`least` in [timing.py](../../../gororoba_quantum/spectra/timing.py)) 0.6 percent get one, and the planted signals lose 2 names of 12,655.
  Under the noise of the timing file the published residuals of J1738+0333, J1918-0642 and J2043+1711 would get a name even so; under the noise carried to 30 days no pulsar does.
- **Refused periods.** Where the timing model absorbs a sinusoid, as near one year, there is no statistic. Such a period is never in the set, so a name does not exclude it.
- **Bounds.** One strength, a statistic of 60, which is well over the least statistic of 17 to 22; sinusoids alone. Weaker signals are not tested. The two Kaggle runs agree in every count and differ in the drop by at most 0.006.

### The stricter form under a prediction

[PREDICTIONS-period-sets-full-noise.md](PREDICTIONS-period-sets-full-noise.md), fixed in `ca4b2304f`, asked the same of the method with red noise to 30 days and a least statistic, at the amplitudes of the first test and with new signals in the same 46 pulsars ([script](period_sets_full_noise.py), [record](period-sets-full-noise.json)).

| Id | Limit, percent | Random | 300 days | Holds |
|---|---|---|---|---|
| Q1, the set holds the true period | at least 95 | 99.2 +- 0.5 | 99.9 +- 0.1 | yes |
| Q2, wrong among the names | at most 5 | 0.5 +- 0.3 | 0 of 8,516 | yes |
| Q3, named rightly at 300 days | at least 90 | | 92.6 +- 2.9 | yes |
| Q4, named rightly at random frequencies | at least 90 | 87.5 +- 3.2 | | **no** |
| Q5, pulsars with over 10 percent wrong names | at most 1 in 10 | 1 of 46, J0023+0923 | none | yes |
| Q6, pure noise that gets a name | at most 1 | 0.66, 1.5 in the worst pulsar | | yes |
| Q7, wrong names of J1730-2304 | at most 10 | 1 of 37 | no name given | yes |

**By its own rule the stricter form does not replace the first, since Q4 fails.** It gives 473 fewer right names of 9,200 at random frequencies, and 467 of them belong to five pulsars: J1643-1224, J1012+5307, J1730-2304, J1903+0327 and J0437-4715. Under the fuller noise the same sinusoid has a median statistic of 12 to 33 there and not 60, so it is a weak signal, and the scan mostly stays silent.
In the other 41 it names about as many as before. The wrong names of J1730-2304 in the first test, 59 of 228, become silence and not right names: at 300 days it names none of 200, so Q7 holds there without saying anything.

**Where the loss comes from.** The five have shallow red noise in the chain, slopes of 0.4 to 1.5, where the median of the other 41 is 3.1, and a shallow law carried past the 30 frequencies at which it was fitted puts much noise at short periods. J1643-1224, J1012+5307, J1903+0327 and J0437-4715 keep their names at 300 days and lose 391 at random frequencies, which points to the extrapolation; a run with the 30 frequencies alone at these amplitudes would separate it from the change of the noise values and was not made.
J1730-2304 is another case: it loses its names at 300 days too, inside the 30 frequencies, to red noise that its timing file leaves out as not significant. A fit of the red noise over the whole band would decide both.

The stricter form errs less, in 0.24 percent of its 16,603 names against 0.9 of 17,216, and names less. Neither replaces a second data set for a claim about a real pulsar. The least statistic comes from the same noise model as the scan, so it is no independent control of false names.

### Replay

```sh
"$PYTHON" period_sets_score.py period-sets-fresh.json --gaps period-sets-gaps.json
"$PYTHON" period_sets_full_noise.py --score
"$PYTHON" period_sets_checks.py --table            # with RELEASE also the red noise of timing file and chain
"$PYTHON" period_sets.py RELEASE --set fresh --trials 200 --out fresh.json   # P1 to P9, about 5 hours on 4 cores
"$PYTHON" period_sets_checks.py RELEASE
"$PYTHON" period_sets_full_noise.py RELEASE
```

[noise-chains.sha256](noise-chains.sha256) names the noise chains used. The scripts changed after the runs, in an import path and in one function taken out of a longer one. The present code gives J1843-1113 and J1946+3417 again with every count equal and the drop within 3e-11. It also writes the cuts of the first 3.5 years, which the record of P1 to P7 lacks.

## Wrong periods against the share that the fit leaves

**A period that the timing fit takes brings silence far more often than a wrong name.** Of sinusoids whose emitted strength is a statistic of 60, 3 percent get a name at the smallest share and 21 percent at the largest, and 0.6 to 0.9 percent get a wrong one in every range. The bare highest peak is wrong in 92 percent at the smallest share. Among the few names that these weak signals do get, 4 to 24 percent are wrong.

Twelve pulsars, 500 sinusoids each for every range and strength, in simulated noise ([predictions](PREDICTIONS-period-shares.md), [script](period_shares.py), [record](period-shares.json)). The share is the least part of a sinusoid's weight, over its phases, that the timing parameters leave, divided by its median over the band of the same pulsar. At that median the fit takes 73 to 99 percent, since it takes the dispersion of every epoch anew. The share counts the timing parameters alone; the strengths and the scan also take out the noise of the timing file. Percent, with the error from leaving out one pulsar at a time:

| Share from | 0 | 0.05 | 0.1 | 0.2 | 0.4 | 0.6 | 0.8 | 0.9 |
|---|---|---|---|---|---|---|---|---|
| Statistic of 60 left after the fit: wrong among names | 7.4 +- 0.7 | 0.3 +- 0.1 | 0.1 +- 0.1 | 0.2 +- 0.1 | 0.1 | 0.1 | 0.0 | 0.0 |
| the same: highest peak wrong | 13.1 +- 0.8 | 4.0 +- 0.3 | 2.5 +- 0.4 | 1.0 +- 0.1 | 0.6 +- 0.2 | 0.5 +- 0.2 | 0.4 +- 0.2 | 0.4 +- 0.1 |
| Statistic of 60 before the fit: wrong names, count of 6,000 | 40 | 42 | 36 | 49 | 44 | 57 | 44 | 46 |
| the same: names given, count | 169 | 227 | 339 | 506 | 773 | 1,028 | 1,128 | 1,251 |
| the same: wrong among names | 24 +- 11 | 19 +- 9 | 11 +- 7 | 10 +- 9 | 6 +- 4 | 6 +- 3 | 4 +- 2 | 4 +- 2 |
| the same: highest peak wrong | 92 +- 2 | 86 +- 3 | 82 +- 5 | 73 +- 6 | 64 +- 7 | 56 +- 8 | 55 +- 8 | 51 +- 8 |

| Id | Limit | Found | Holds |
|---|---|---|---|
| T1, left, names from a share of 0.1 up | at most 5 percent wrong in each range | at most 0.2 | yes |
| T2, emitted, wrong names of all trials | at most 5 percent in each range | at most 0.9 | yes, but it cannot fail in the first two ranges |
| T3, emitted, bare peak under 0.05 | at least 50 percent wrong | 92.0 | yes, but it could hardly fail |
| T4, left, names under 0.05 against 0.9 and over | wrong more often | 7.4 against 0.0 | yes |

- **T2 and T3 say less than was meant.** Fewer than 5 percent of the trials get a name in the first two ranges, so T2 holds there whatever the names say, and its 0.6 to 0.9 percent are close to the 0.6 percent that pure noise gets. T3 was to show what the fit hides, but the bare peak is wrong in 51 percent at the largest share too, since the dispersion fit weakens every period.
- **Two causes, apart.** At one strength after the fit, the names go wrong only at a share under 0.05; the bare peak improves step by step with the share. At one emitted strength the signal is weak everywhere, and more so at a small share.
- **Where the small shares lie.** On an even grid of 2,000 frequencies for each pulsar, 474 periods have a share under 0.05. In ten pulsars they lie around a year, half a year and the span. In two they also lie at the orbit that the binary model fits and at its fractions: 76.2 days and a half in J1455-3330, 175.5 days, a half and a third in J1640+2224. A scan therefore refuses a long orbit as it refuses the year.
- **The pooled rate hides the spread.** J1802-2124 and J1741+1351 give 712 of the 1,251 names of the last range and 2 of its 46 wrong ones; all 6 names of J2214+3000 are wrong. The strength belongs beside a name.
- **In microseconds.** A statistic of 60 after the fit is a sinusoid of 0.3 to 4.8 microseconds at the largest share and of 1.7 to 57 at the smallest (median amplitudes in the record).
- **Bounds.** The noise is that of the timing file, so red noise that the file leaves out is outside the test; one band, 30 days to the span; sinusoids alone. Half of the candidate periods are drawn near a year, half a year and the span, and periods of a narrow range are drawn more than once. Twelve pulsars carry the errors.
- **Two runs.** The first run, `3363b00b2`, took its seed from no registered draw. This one uses a quantum draw, and all four verdicts are the same.

Replay: `"$PYTHON" period_shares.py --score period-shares.json`; with RELEASE and `--out FILE` the whole run, about 7 minutes on 4 cores.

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
