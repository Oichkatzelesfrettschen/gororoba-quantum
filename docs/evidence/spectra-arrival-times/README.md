# Pulse arrival times in the layered analyzer

`gororoba_quantum/spectra/timing.py` holds the residuals of a pulsar timing model with the model's own columns and its noise basis, takes both out together and
searches the rest for a sinusoid. PINT (`pint-pulsar` 1.1.8) reads the files and evaluates the model. [PREDICTIONS.md](PREDICTIONS.md) fixes seven
thresholds before a planted signal was scored (commit `28aa6f10e`). On ten pulsars of the NANOGrav 15-year release v2.1.0 six hold and A6, the amplitude, fails. On ten further pulsars V5, the recovery, fails with 8 of 10.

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

The adapter is therefore not accepted as a blind search for an unknown period. Read at a period given beforehand, the amplitude meets 0.9 to 1.1 in both sets (medians 0.997 and 1.037, single pulsars 0.85 to 1.15).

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

J0509+0856 passes in the first set and J1022+1001 in the second. Neither is a claim. Exploratory record: [one-day-out.json](one-day-out.json), written by [one_day_out.py](one_day_out.py).

| Pulsar | Highest peak | Threshold | Lowest and next lowest with one session left out | Steady sinusoids with as large a gap between the two | With the red component of the release's noise chain |
|---|---|---|---|---|---|
| J0509+0856, 38 sessions | 25.7 at 30.5 d | 15.9 | 13.3 (MJD 57902), 21.6 | 2 of 107 | 11.4 at 30.5 d |
| J1022+1001, 55 sessions | 21.7 at 30.9 d | 17.6 | 15.3 (MJD 57808), 18.8 | 13 of 101 | 21.2 at 51.1 d |

- **J0509+0856:** one session carries most of the peak, more than a steady sinusoid of that height would allow in 98 percent of cases. The noise chain of the release also holds a flat red component (log10 amplitude -12.2, slope 0.5)
  that the parameter file leaves out, and with it the peak falls to 11.4; the threshold was not drawn anew for that noise.
- **J1022+1001:** the drop is no evidence, since leaving out the worst of 55 sessions lowers a steady sinusoid as far in 30 percent of cases. The peak stays unexplained. One pass in ten at 1 percent each has a chance of about 10 percent.

A reader found the session and the chain, and a later one the selection effect. The earlier reading to 10 days is in [follow-up.json](follow-up.json); its shares of the signal left were computed with the faulty form.

## The two misses of V5

Exploratory. Both signals pass the threshold, at the wrong period: J1745+1017 at 226 days (32.6 against 19.7) and J1022+1001 at 196 days (64.8 against 17.6). Their models leave 0.06 and 0.26 percent
of a 300-day sinusoid. For J1745+1017 the floor refuses every grid period from 262 to 332 days, so the scan cannot answer there. `hypothesis:` the detection survives a small share and the period does not.
Check: plant at periods over a range of shares and plot the period error against the share.

## Limits

- No pulsar of the first set has red noise in its parameter file, so that part of the model is untested on it.
- A4 fits the moved model with the unmoved design matrix, which is the linear case.
- A7 reads the highest peak alone.
- "An expected statistic of 60" is the signal part, averaged over phase; noise adds 2.
- The seeds of the scripts are dated literals and not quantum draws, against the rule of this repository. They stay, since a new seed after the result would be a choice.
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

`controls.json` and `follow-up.json` need the scan of commit `380b033d7`.
