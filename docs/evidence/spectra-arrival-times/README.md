# Pulse arrival times in the layered analyzer

`gororoba_quantum/spectra/timing.py` holds the residuals of a pulsar timing model with the model's own columns and its noise basis, takes both out together and
searches the rest for a sinusoid. PINT (`pint-pulsar` 1.1.8) reads the files and evaluates the model. [PREDICTIONS.md](PREDICTIONS.md) fixes seven
thresholds before a planted signal was scored (commit `28aa6f10e`). On ten pulsars of the NANOGrav 15-year release v2.1.0 six hold and A6, the amplitude, fails. On ten further pulsars V5, the recovery, fails with 8 of 10.

## Mechanism

A timing model absorbs part of any signal. With residuals r, white errors, model columns M and noise basis F with published variances, the
inner product `x^T C^-1 y - (x^T C^-1 B) S^-1 (B^T C^-1 y)`, B = [M F], removes what the model and the noise can explain. The statistic of a
frequency is twice the gain in log likelihood of a sine and a cosine under it. A signal in the span of M gives zero, whatever its size.

## Result

Measured data with planted signals; false alarms simulated. Record: [controls.json](controls.json), written by [arrival_controls.py](arrival_controls.py).

| Id | Threshold | Found | Holds |
|---|---|---|---|
| A1 | shifts within 0.05 standard errors of PINT's fitter, errors within 1 percent | 0.0003 standard errors, 0.002 percent, over 529 parameters | yes |
| A2 | at most 3 percent false alarms in each pulsar | 0.4 to 2.2 percent | yes |
| A3 | at most 1 of 10 published residual sets passes | 1, J0509+0856 | yes, at the limit |
| A4 | spin-down and proper motion return within 0.1 standard error; statistic moves by at most 1 | 0.0001; 0.00002 | yes |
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

The adapter is therefore not accepted as a blind search for an unknown period. At a period given beforehand its amplitude is unbiased in both sets. The cause of the two misses is open.

## What the thresholds do not show

- **The false-alarm test draws from the noise model it uses.** It checks the algebra and not whether the published noise describes the residuals. The thresholds are for one pulsar; at 1 percent each,
  one pass in ten pulsars has a chance of about 10 percent.

- **A1 and A4 share PINT's design matrix.** They test the algebra and the units, not the timing model. `tests/test_spectra_timing.py` checks the
  same algebra against a dense covariance without PINT.
- **A6 is a weak rule.** The ten ratios run from 0.78 to 2.67 and none lies between 0.94 and 1.23. The scan reads the amplitude at the highest peak, whose frequency differs from the planted one, and
  near one year the model absorbs more, so the amplitude grows (J0406+3039: peak at 325 days, ratio 2.67). At the planted frequency the median ratio over 200
  noise draws is 0.99 to 1.03 in every pulsar. An amplitude from this scan holds only at a frequency known beforehand.
- **A7 is partly built in.** The scan refuses a frequency at which the model leaves under 0.1 percent of the signal, and one year is among them. The
  unmoved statistic at the other frequencies is the independent part.
- **The model leaves little at 300 days.** 0.09 to 13 percent of the signal's weight remains, so the planted amplitudes are 3 to 36 microseconds.

## J0509+0856

This pulsar passes its threshold as published. The reading is exploratory ([follow_up.py](follow_up.py), [follow-up.json](follow-up.json)) and claims no signal. With
periods down to 10 days the highest peak is 26.9 at 28.9 days, and 4 of 4,000 noise draws reach it. Three facts speak against a periodic source:

- The pulsar has 40 observing days in 1,301 days, so a period near the monthly spacing has many aliases; peaks at 30.5, 13.7 and 18.2 days follow.
- The first half of the arrivals gives 30.9 and the second 3.5. A steady sinusoid would show in both.
- Ten pulsars were searched, so a chance near 0.001 in one is about 0.01 in the set.

`hypothesis:` a few early observing days have errors larger than the published noise model states. Check: remove one observing day at a time; a fall of the statistic below 15.9 on
the removal of one or two days supports it.

## Limits

Ten pulsars with the smallest narrowband files, so the shortest sets of the release; one planted period; the published noise parameters held
fixed; no correlation between pulsars. The search is no gravitational-wave search.

## Replay

RELEASE is the folder `NANOGrav15yr_PulsarTiming_v2.1.0` (Zenodo 16051178); the record holds the sha256 of each file read.

```sh
"$PYTHON" docs/evidence/spectra-arrival-times/arrival_controls.py RELEASE --out controls.json
"$PYTHON" docs/evidence/spectra-arrival-times/follow_up.py RELEASE controls.json --out follow-up.json
```
