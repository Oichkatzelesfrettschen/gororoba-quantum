# A fixed output correction against the calibration of the day, on Belenos

Result: undecided. Relative weights of modes 16 to 19, measured once from counts on 2026-10-31, correct two jobs of 2026-12-14
neither better nor worse, within the errors, than dividing by the `t_out` that the platform reported that day. Both beat no
correction. The rule was committed before the counts were scored ([PREDICTION.md](PREDICTION.md));
[`fixed_ratio.py`](fixed_ratio.py) recomputes [`result.json`](result.json). No job was sent.

| Correction of the December shares | Root mean square error, 22 circuits |
|---|---:|
| none | 0.0621 |
| October weights | 0.0479 |
| `t_out` of 2026-12-14 | 0.0450 |

- **P1 is undecided.** The October weights leave 0.0029 +- 0.0035 more error than `t_out`, below one jackknife error. The
  predicted advantage does not show.
- **P2 holds.** The October weights leave 0.0142 +- 0.0029 less error than no correction.
- Relative weights: 0.91, 1.17, 1.00, 0.94 in October; 0.84, 1.18, 0.97, 1.05 from `t_out` in December; 0.70, 1.26, 1.08, 1.06
  from the December counts.

Correction of this record: an earlier version read P1 as refuted, 0.0040 +- 0.0018 over 20 circuits. It took settings of equal
ideal shares for one circuit and so averaged two pairs of different circuits of the second job. In one pair, `energy_0_1` and
`energy_1_1` with 131 and 260 clicks, the errors have opposite signs and partly cancel. The hosted review of the pull request
found it. The rule counts each distinct circuit once, and a circuit is now known by its parameters.

## Other choices of the test

Exploratory: chosen after the first result was read, most of them at the request of an outside reader (agy, Helium medium,
2026-12-30).

| Choice | October less `t_out` | Reading by the same rule |
|---|---:|---|
| each of the 28 settings alone | 0.0026 +- 0.0029 | undecided |
| first December job | 0.0036 +- 0.0019 | undecided |
| second December job | 0.0019 +- 0.0051 | undecided |
| October without its first job, which had another `t_out` | 0.0025 +- 0.0034 | undecided |
| settings of at least 500 clicks | 0.0045 +- 0.0018 | refuted |
| settings of at least 1,500 clicks | 0.0072 +- 0.0013 | refuted |

- The sign is the same in every row. The two cuts on clicks go against the October weights; they were chosen after the result, so
  they are a lead and no verdict. The cut at 500 drops only `energy_0_1` and `energy_1_1`; without them the error of
  the difference falls from 0.0035 to 0.0018.
- `t_out` of another date can do as well as that of the day. The two readings of 2026-10-31, four hours apart, leave 0.0425 and
  0.0496 on the December jobs, on either side of 0.0450. Less these, the October weights read +0.0054 +- 0.0018 and
  -0.0017 +- 0.0022. The submission records no time at which `t_out` was measured.
- Fresh weights do best. Fitted on one December job and scored on the circuits that only the other holds, they leave 0.0447 and
  0.0347, against 0.0494 and 0.0477 for `t_out`. No error was computed for these differences.
- Counting alone would give 0.011. A setting keeps 0.036 after the December counts' own fit, so most of what remains is neither
  counting nor a fixed efficiency of the modes. Mesh error is the likely part and is not separated here.

## What follows

- The lead from modes 0 and 12 in October ([part E](../../sign-average-variance/README.md)), where a fixed ratio looked steadier
  than the calibration, finds no support on these modes after six weeks, and no refutation.
- Calibration settings inside the job help within one family of circuits. Whether such weights carry to another family is not
  tested: an error common to the December circuits would look the same as an efficiency.
- hypothesis: mesh error hides any difference of this size. The October weights are fitted on October meshes and carry part of
  those errors into December, while `t_out` holds none. A test needs both weights from one set of circuits on both dates.

## Limits

Four neighboring modes and two dates. The two December jobs ran ten minutes apart, and 6 of the 22 circuits stand in both, so the
jackknife error can be too small. The first October job was cut, lost six of its twelve settings and holds 3 percent of the clicks.

Before the first score existed the script changed three times: lost settings are skipped, an unseeded setting echoes seed 0, and
the October photon of the window comes from the stored operator, since `column` holds the first photon alone.

```sh
"$PYTHON" docs/evidence/quandela/fixed-output-ratio/fixed_ratio.py --check
```
