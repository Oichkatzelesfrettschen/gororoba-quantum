# A fixed output correction against the calibration of the day, on Belenos

Result: relative weights of modes 16 to 19, measured once from counts on 2026-10-31, do not correct two jobs of 2026-12-14
better than dividing by the `t_out` that the platform reported that day. They come out slightly worse, by a margin that depends
on the choice of test. Both beat no correction. The rule was committed before the counts were scored
([PREDICTION.md](PREDICTION.md)); [`fixed_ratio.py`](fixed_ratio.py) recomputes [`result.json`](result.json). No job was sent.

| Correction of the December shares | Root mean square error, 20 circuits |
|---|---:|
| none | 0.0592 |
| October weights | 0.0429 |
| `t_out` of 2026-12-14 | 0.0389 |

- **P1 is refuted by its rule, narrowly.** The October weights leave 0.0040 +- 0.0018 more error than `t_out`, 2.2 jackknife
  errors.
- **P2 holds.** The October weights leave 0.0162 +- 0.0027 less error than no correction.
- Relative weights: 0.91, 1.17, 1.00, 0.94 in October; 0.84, 1.18, 0.97, 1.05 from `t_out` in December; 0.70, 1.26, 1.08, 1.06
  from the December counts.

## How firm the margin is

Exploratory: chosen after the result, most of it at the request of an outside reader (agy, Helium medium, 2026-12-30).

| Choice | October less `t_out` | Reading by the same rule |
|---|---:|---|
| each of the 28 settings alone | 0.0026 +- 0.0029 | undecided |
| first December job | 0.0036 +- 0.0019 | undecided |
| second December job | 0.0033 +- 0.0030 | undecided |
| October without its first job, which had another `t_out` | 0.0035 +- 0.0019 | undecided |
| settings of at least 500 clicks | 0.0045 +- 0.0018 | refuted |
| settings of at least 1,500 clicks | 0.0074 +- 0.0013 | refuted |

- Against the `t_out` of the day the sign is the same in every row, and the size is not settled.
- `t_out` of another date can do as well as that of the day. The two readings of 2026-10-31, four hours apart, leave 0.0363 and
  0.0447 on the December jobs, on either side of 0.0389. Less these, the October weights read +0.0067 +- 0.0016 and
  -0.0017 +- 0.0015: worse than the first and level with the second, which eight of the nine October jobs carried. The submission
  records no time at which `t_out` was measured.
- Fresh weights do best. Fitted on one December job and scored on the circuits that only the other holds, they leave 0.0293 and
  0.0347, against 0.0355 and 0.0477 for `t_out`.
- Counting alone would give 0.011. A setting keeps 0.036 after the December counts' own fit, so most of what remains is neither
  counting nor a fixed efficiency of the modes. Mesh error is the likely part and is not separated here.

## What follows

- The lead from modes 0 and 12 in October ([part E](../../sign-average-variance/README.md)), where a fixed ratio looked steadier
  than the calibration, finds no support on these modes after six weeks.
- Calibration settings inside the job help within one family of circuits. Whether such weights carry to another family is not
  tested: an error common to the December circuits would look the same as an efficiency.

- hypothesis: mesh error alone makes the October weights lose. They are fitted on October meshes and carry part of those errors into
  December, while `t_out` holds none. The gap is then no sign that an output efficiency drifted. A test needs both weights from
  one set of circuits on both dates.

## Limits

Four neighboring modes and two dates. The two December jobs ran ten minutes apart, and 6 of the 20 circuits stand in both, so the
jackknife error can be too small. The first October job was cut, lost six of its twelve settings and holds 3 percent of the clicks.

Notes on the rule. Settings that repeat a circuit inside one job are averaged as well as those across the jobs. Before the first
score existed the script changed three times: lost settings are skipped, an unseeded setting echoes seed 0, and the October photon
of the window comes from the stored operator, since `column` holds the first photon alone. The scoring rule did not change.

```sh
"$PYTHON" docs/evidence/quandela/fixed-output-ratio/fixed_ratio.py --check
```
