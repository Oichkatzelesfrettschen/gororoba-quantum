# Where the two associator-predecessor jobs differ

Jobs 00 and 01 of 2026-10-29 ran the same 32 settings on one circuit template and were served byte-identical circuits,
yet their counts are not samples of one distribution ([acquisition decomposition](../acquisition-decomposition/README.md),
chi-square 577.8 on 155 degrees of freedom). This record locates the difference. It has two parts with two mechanisms, and a third share
that separates no job from the other.

| Part of the difference | chi-square / df | Reading | Class |
| --- | --- | --- | --- |
| Clicks on the unrouted modes 4 to 11, all 32 settings | 336.7 / 32 | detector dark counts: the rates reported at plan time are 1.5 to 2.4 times higher in the repeat | measured rates, one fitted constant |
| Routed modes, target settings | 173.7 / 80 | of this, 42.9 is a fall of the two-photon visibility by 0.0083 +- 0.0025; the rest, 1.66 per degree of freedom, equals the scatter among repeats inside a job, 1.74 | fit after the counts were read |
| Routed modes, predecessor settings | 30.1 / 35 | agree | control |

The three rows pool sparse outcomes separately, so they do not add to the 577.8 of the other record.

## The unrouted modes: dark counts

A sample is kept when two detectors click. One detected photon and one dark count pass that rule. For mode j and job i the
expected fraction is

    A_j + 2 w d_ij / T_i,

A_j a leakage common to both jobs, d_ij the reported dark rate, T_i the reported transmittance, 2 / T the ratio of single
detections to coincidences, and w one coincidence window. One w = 2.43 ns fits all eight modes: deviance 4.8 on 7 degrees of
freedom, against 188.7 on 8 for w = 0. Exchanged between the two jobs, the same rates give no window at all, and assigned to other modes they do not fit
(self-test). Most of the rise sits on modes 8, 9 and 10, whose reported rates go from 2,571, 3,269 and 4,479 per second to
6,203, 7,908 and 10,646.

The model was formed after these counts were read, so it was tested on other jobs
([predictions and outcomes](dark-count-predictions.md)):

- It carries over in **pattern**. The two-photon jobs of 2026-10-31 and 2026-11-09, between which the reported rates fall by
  factors of 9 to 37, give 3.42, 3.69 and 3.62 ns on modes 8, 9 and 10, equal within 4.4 % (D5 holds). In the one-photon jobs dropping the dark
  counts raises the deviance from 610 to 44,461 (D2 holds).
- It does not carry over in **size**. Three predictions fail: D4 (0.6 to 3.6 ns) by 0.09 ns, and D1 and D3, where one-photon jobs give 67
  to 70 ns. That is near the clock period, 75 ns, and fits a click accepted anywhere in the period when one click suffices; that
  reading was formed after the counts.

So the reported rates predict which modes gain clicks, and w is a constant of a job pair and not of the device. The
rates are read at plan time, minutes before the run, and the clicks on unrouted modes vary inside a job as well: 166.6 on 12 degrees of
freedom among the repeats of job 00, 50.0 on 12 in job 01.

## The routed modes: visibility, and scatter that both jobs share

Each target setting is repeated four times in a job. These repeats are the control that a comparison of jobs needs:

| | routed modes, chi-square / df |
| --- | --- |
| repeats inside job 00 | 120.5 / 60 |
| repeats inside job 01 | 88.4 / 60 |
| job against job, visibility shift removed | 130.9 / 79 |

The repeats of one setting differ by more than counting noise, by the same factor per degree of freedom as the jobs differ
from each other. Counting noise alone is the wrong null hypothesis for these jobs, and the excess of the
second and third line is one property of the device over a minute and not an event between the jobs.

What does separate the jobs is the two-photon visibility V of the law V |direct + exchange|^2 + (1 - V)(|direct|^2 +
|exchange|^2): 0.8636 in job 00 and 0.8553 in job 01. The shift, -0.0083 +- 0.0025 with the error widened by the scatter over
the 16 target iterations, lowers the contrast of every target type. The provider's own reading of the Hong-Ou-Mandel visibility is 87.42 and
87.44 % at the two plan times and 86.54 % at the next plan, 11 minutes after the repeat.

## What is settled and what is not

- **Settled.** The excess clicks outside the routed modes track the reported dark rates mode by mode. The routed distributions of the predecessor settings
  agree. The routed excess of the target settings is no larger than the excess inside a job, once a visibility shift of
  0.0083 is allowed.
- **Hypothesis.** A drift of the photon source lowered the visibility between the jobs. The provider's later read points the same
  way; no control isolates it.
- **Open.** Why the dark rates rose for these hours; what makes repeats of one setting scatter; what sets w. Time, calibration and
  sample budget changed together between the jobs, and the retained data hold no run that separates them.
- **Consequence for the reported errors.** A standard error from counting noise is too small here by a factor near
  sqrt(1.7) = 1.3 on the routed modes. The preregistered analysis widens its errors by the scatter of its
  residuals whenever that exceeds counting noise (`fit_joint_model`), so its verdicts already carry the factor its residuals show.

**Discriminating test.** Interleave the two sample budgets of one setting in one job, with a dark-rate read before and after. A
difference that follows the budget refutes the reading above; one that follows the dark-rate read supports it. It is not run and not requested.

## Replay

```sh
"$PYTHON" -B -W error scripts/ascella_predecessor_difference.py --check docs/evidence/ascella-associator-predecessor/job-difference.json
"$PYTHON" -B -W error scripts/ascella_predecessor_difference.py --self-test
```

Gates: `core-ascella-predecessor-difference` and `core-ascella-predecessor-difference-self-test`.
