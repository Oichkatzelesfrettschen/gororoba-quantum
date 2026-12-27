# Belenos default mitigation: what the retained runs show

**The retained runs answer the question for 2026-11-28 and not for today's server.** On 2026-11-28 the server's default divided each mode's count by the
relative output transmission (`t_out`) of the calibration read at submission, and renormalized. The retained `[]` job
of that night shows it. Belenos declares the same default, DetectorBalancing, on 2026-12-22 and 2026-12-27. Not
established: whether the server software since December still divides this way (the surface reads give
`mosaiq-belenos` 2.9.5 on 2026-11-27 and 2.10.1.1 on 2026-12-22). The
[mitigation-pair case](../../design/belenos-mitigation-pair-case.md) tests that.

Everything here is **exploratory**: the counts and policies were retained and partly read before [retained.py](retained.py)
ran. It writes [result.json](result.json), and `--check` replays it. Counts are measured; the division by `t_out` is
inferred from them.

## The default is a division by t_out

Fit of log(default share over `[]` share) on `c - k log t_out`, over the modes holding 0.005 or more:

| Retained pair | Modes | k | chi squared with t_out | without |
|---|---:|---:|---:|---:|
| off-cone 2026-11-28, mesh 500c4fab (read before the prediction) | 5 | 0.97 ± 0.03 | 2.6 | 904 |
| off-cone 2026-11-28, mesh 29dc6ef8 | 15 | 1.02 ± 0.06 | 15.3 | 301 |
| bdsc tc, 2026-10-21 | 3 | 0.67 ± 0.75 | 0.1 | 0.9 |
| bdsc mm, 2026-10-21 | 5 | 0.57 ± 0.42 | 2.1 | 4.0 |

The routing of 29dc6ef8 was lost in all three off-cone jobs; a factor on each mode reads through that. The two default
jobs bracket the `[]` job and agree on mesh 500c4fab within 0.937 to 1.006. The bdsc pairs cannot separate k 1 from 0.

A state with zero clicks, which a redrawn count can hold, appears in 13 of 316 `qpu:belenos` settings that omitted the
key and in none of 701 that sent `[]`. Five runs were not read.

## The mesh error, by mode

Dark modes are every mode but 20 and 21. Error is the one-click share less the served mesh's ideal, here 0, so it is
the share. Mesh 14a96ca6 / 29dc6ef8, as served (default applied):

| Mode | 2026-10-18 | 2026-11-28 | 2026-12-22 |
|---:|---|---|---|
| 5 | 0.0362 / 0.0404 | 0.0000 / 0.0001 | 0.0000 / 0.0000 |
| 14 | 0.0033 / 0.0027 | 0.0023 / 0.0021 | 0.0027 / 0.0020 |
| 19 | 0.0025 / 0.0025 | 0.0031 / 0.0020 | 0.0026 / 0.0022 |
| 22 | 0.0267 / 0.0268 | 0.0376 / 0.0362 | 0.0222 / 0.0218 |
| 23 | 0.0139 / 0.0127 | 0.0187 / 0.0171 | 0.0123 / 0.0121 |
| all dark | 0.095 / 0.098 | 0.064 / 0.060 | 0.042 / 0.040 |

- December on November, all dark modes: correlation 0.997 / 0.996, slope 0.61 / 0.62. The computation of 2026-12-23
  replays.
- Modes 22 and 23 hold 88 % / 89 % of November's dark light. Their slope is 0.60 / 0.62. The other dark modes have
  slope 0.96 ± 0.16 / 1.03 ± 0.11: the shrinkage sits in the two modes beside the lit pair.
- The two meshes' patterns correlate at 0.996 to 0.999 on each date, so they are one line of evidence.
- October's pattern correlates with November's at 0.59 / 0.53 only, because of modes 0, 1, 5 and 9.

**Conditional on unchanged detectors.** If `t_out` moved between dates through its own calibration while the detectors
stayed, taking the division back out by each date's `t_out` compares the dates:

| Quantity, 14a96ca6 / 29dc6ef8 | 2026-10-18 | 2026-11-28 | 2026-12-22 |
|---|---|---|---|
| all dark light | 0.060 / 0.058 | 0.059 / 0.055 | 0.046 / 0.044 |

November on October then reads slope 1.05 / 1.01 and correlation 0.998, against 0.57 / 0.47 and 0.59 / 0.53 as served,
and December on November 0.73 / 0.75. If instead `t_out` followed real changes of the detectors, a division cancels them,
the served values are already comparable, and the December factor on modes 22 and 23 is 0.60 / 0.62. The retained
counts do not separate the two: the dark modes favor the first, the lit modes below favor neither. A job today tests
today's default and recovers nothing about November.

## The lit modes

Share of mode 20 over mode 21, mesh 14a96ca6 / 29dc6ef8 (the ideal is 1.000 on both):

| Date | as served | with the division undone | `t_out[21] / t_out[20]` |
|---|---|---|---:|
| 2026-10-18 | 1.317 / 1.313 | 0.687 / 0.685 | 1.917 |
| 2026-11-28 | 1.434 / 1.472 | 1.120 / 1.150 | 1.279 |
| 2026-12-22 | 1.251 / 1.250 | 1.130 / 1.130 | 1.107 |

Prediction 7 is **falsified**: the served ratio moved by 1.09 / 1.12 from October to November against a predicted 0.667.
Its premise, unchanged raw counts under a changed `t_out`, is not supported, so its December factors (0.865 and 0.78)
are withdrawn. The December over November ratio, 0.872 ± 0.019 / 0.850 ± 0.020, decides nothing about the default.

## October's packets

On 2026-10-18 `t_out` reads about 5 on modes 0 to 11 and 190 to 400 on the lit modes. Taken back through it, the 57
counts of 16 or more on modes 0, 1, 5 and 9 of job-16 have a median of 1.13 clicks and a minimum of 0.74; 32 lie
between 0.6 and 1.4. The smallest served count is 33. This fits the "0 or at least 32" law of the off-cone case: one
click, divided by a small `t_out`. It also fits the law's absence on 2026-11-28, when `t_out` was flat. Prediction 6's
second condition cannot fail (its windows overlap from n = 2), so only its median was tested.

## What this changes

- A count of a default job of 2026-11-28 is divided by `t_out` and redrawn. Compare dates on `[]` jobs, or state which
  assumption about the detectors a corrected comparison makes.
- "DetectorBalancing is the identity" holds for the offline replay at unit efficiency, not for the server.
- A division predicts a default over `[]` dark light near 0.89 on modes 22 and 23 in the pair. The factor 1.3 would not
  be reached.

## Outcome of the predictions

Predictions 1 (0.55 to 0.70) and 4 (modes 22 and 23; 22 holds under 0.005 on 29dc6ef8, so only 23 was read, 1.26) were
not falsified. Prediction 2 (October above 0.9) failed. Prediction 3's band holds on the point estimates (1.06, 1.09,
1.02, 0.92), but the bdsc intervals reach 1.52, and its stated reason, identity, is false. Prediction 5 held on mesh
29dc6ef8.

## Predictions, 2026-12-27, as committed before each read

7. **December, on the lit modes** (committed before modes 20 and 21 were compared across dates; the `t_out` values
   were read). A division puts `t_out[21] / t_out[20]` into the served share of mode 20 over mode 21: 1.917 in October,
   1.279 in November, 1.107 in December. With the chip otherwise stable, each mesh's served ratio moves by 0.667 from
   October to November (the control of stability), and from November to December by 0.865 if December divided or 0.78
   if it did not. **Falsifier of the division in December:** the November to December factor lies nearer 0.78 than
   0.865, or the October to November control misses 0.667 by more than the difference of the two cases, 0.08.


Read already, so no test: every retained request on meshes 14a96ca6 and 29dc6ef8 omits the `mitigations` key except
off-cone job-01, and among `qpu:belenos` results a mode held with zero clicks appears only where the key was omitted.

1. **Mesh error.** Outside the two brightest ideal modes of each served mesh, the errors of 2026-11-28 and 2026-12-22
   correlate above 0.99, and December's are 0.55 to 0.70 times November's (the unscripted computation of 2026-12-23 read
   0.997 and 0.996, slopes 0.61 and 0.62).
2. **October.** Unread as an error pattern. Guess: it correlates with November's above 0.9.
3. **Policy contrast.** In each retained pair of jobs that differ in the key alone, the light outside the two brightest
   ideal modes, default over `[]`, lies between 1/1.3 and 1.3. The source predicts this: DetectorBalancing with
   unit-efficiency threshold detectors is the identity on one-click states. **Falsifier:** a ratio outside that band
   in a pair whose same-policy control lies inside it.

4. **Weight of each mode** (added after predictions 1 to 3 ran, before this read). Balancing is a factor on each
   mode, whatever state the chip is in, so the three off-cone jobs of 2026-11-28 read it through their lost routing.
   On mesh 29dc6ef8 the share of each mode that holds 0.005 or more, the two default jobs over the `[]` job, lies
   between 1/1.3 and 1.3 on modes 22 and 23. **Falsifier:** either mode outside that band while the two default jobs
   agree with each other inside it.

5. **What the weight is** (post hoc: seen in the weights of mesh 500c4fab, where the default over `[]` ratios follow
   one over the `t_out` of the calibration read at submission). Test on data not yet set against `t_out`: on mesh
   29dc6ef8, and in the two paired jobs of 2026-10-21, the logarithm of the default over `[]` share of a mode falls
   on `c - k log t_out` with `k` between 0.7 and 1.3. **Falsifier:** `k` outside that band by more than two standard
   errors.

6. **October's packets** (post hoc). On 2026-10-18 `t_out` reads about 5 on modes 0 to 11 and 200 to 400 on modes 12
   to 23, so a division by it turns one click on a low mode into about fifty. Prediction, before the counts were set
   against it: in belenos_mesh job-16, each count of 16 or more on modes 0, 1, 5 and 9, multiplied by `t_out` and
   scaled back to the job's samples, lies between 0.6 n and 1.4 n for a whole number n of clicks, mostly n = 1.
   **Falsifier:** the median of those values lies outside 0.6 to 2.4, or under 80 % of them fall in such a window.

**Stop rule.** If prediction 3 holds on every retained pair, the retained runs answer the question of the job and no job
is written.
