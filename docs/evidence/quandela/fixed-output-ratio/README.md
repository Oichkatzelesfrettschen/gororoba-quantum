# A fixed output correction against the calibration of the day, on Belenos

Result: relative weights of modes 16 to 19 measured from counts on 2026-10-31 correct two jobs of 2026-12-14 worse than
dividing by the `t_out` that the platform reported that day. Both beat no correction. The rule was committed before the
counts were scored ([PREDICTION.md](PREDICTION.md)); [`fixed_ratio.py`](fixed_ratio.py) recomputes
[`result.json`](result.json). No job was sent for it.

| Correction of the December shares | Root mean square error, 20 circuits |
|---|---:|
| none | 0.0592 |
| October weights | 0.0429 |
| `t_out` of 2026-12-14 | 0.0389 |
| fresh weights, fitted on one December job and applied to the other | 0.0287 and 0.0334 |

- **P1 is refuted.** The October weights leave 0.0040 +- 0.0018 more error than `t_out`, 2.2 jackknife errors. The margin is
  small: the two jobs ran ten minutes apart, and 6 of the 20 circuits stand in both.
- **P2 holds.** The October weights leave 0.0162 +- 0.0027 less error than no correction.
- The relative weights read 0.91, 1.17, 1.00, 0.94 in October, against 0.84, 1.18, 0.97, 1.05 from `t_out` in December and
  0.70, 1.26, 1.08, 1.06 from the December counts. `t_out` names the same lowest and highest mode and has too small a spread here.
- Exploratory, chosen after the result: without circuits below 500 or 1,500 clicks the difference of P1 is 0.0045 and
  0.0074, so the two settings of few clicks do not make it.

## What follows

- The lead from modes 0 and 12 in October ([part E](../../sign-average-variance/README.md)), where the fixed ratio looked
  steadier than the calibration, does not carry over to these modes and this gap of six weeks.
- Weights fitted on counts of the same day do best, 0.029 and 0.033. The comparison is exploratory and favorable to them,
  since the jobs share circuits, so part of a mesh error common to both is taken for an efficiency.
- A later case that needs shares to better than about 0.04 needs its own calibration settings, on circuits other than those it
  reads.

## Limits

Four neighboring modes, two dates, one calibration reading in December. The October fit pools nine jobs under two readings of
`t_out`. Mesh error is present in both dates and is not separated from efficiency. The first October job was cut and lost six
of its twelve settings.

Corrections to the script before the first score existed: lost settings are skipped, an unseeded setting echoes seed 0, and the
October photon of the window comes from the stored operator, since `column` holds the first photon alone. The scoring rule did
not change.

```sh
"$PYTHON" docs/evidence/quandela/fixed-output-ratio/fixed_ratio.py --check
```
