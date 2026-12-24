# Where the two associator-predecessor jobs differ

Jobs 00 and 01 of 2026-10-29 ran the same 32 settings on one circuit template and were served byte-identical circuits,
yet their counts are not samples of one distribution ([acquisition decomposition](../acquisition-decomposition/README.md),
chi-square 577.8 on 155 degrees of freedom). The largest part of the difference is an intermittent detector background on modes 8
to 10: it was on for part of the first job and for all of the repeat.

| Part of the difference | chi-square / df | Reading | Class |
| --- | --- | --- | --- |
| Clicks on the unrouted modes 4 to 11, all 32 settings | 336.7 / 32 | dark counts that switch on and off in job 00 and stay on in job 01 | measured, with a one-circuit control |
| Routed modes, target settings | 173.7 / 80 | 42.9 of it is a two-photon visibility lower by 0.0083 +- 0.0025; the rest, 1.66 per degree of freedom, is no larger than the scatter inside a job | fit after the counts were read |
| Routed modes, predecessor settings | 30.1 / 35 | agree | control |

The three rows pool sparse outcomes separately, so they do not add to the 577.8 of the other record. All numbers are in
[job-difference.json](job-difference.json).

## The unrouted modes: an intermittent dark source

**The control.** The eight cold predecessors of a job are one circuit with one set of phases. Their samples with a click on modes 8 to 10:

| Iteration | 2 | 6 | 10 | 14 | 18 | 22 | 26 | 30 | dispersion |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| job 00, 8,192 samples each | 2 | 2 | 22 | 1 | 8 | 35 | 37 | 1 | 17.9 |
| job 01, 20,480 samples each | 54 | 28 | 52 | 41 | 45 | 59 | 46 | 43 | 2.0 |

A dispersion of 1 is counting noise. On modes 4 to 7 the same iterations give 2.1 and 0.7. The circuit is fixed and the count changes from 1 to
37, so the change belongs to the time and not to the setting. Over the whole of job 00 the clicks are high in iterations 7 to 11,
17 and 22 to 27 and near zero between.

**The pattern by predecessor is a product of the schedule.** The clicks after cold and wrapped predecessors rise from job 00 to
job 01 and those after hot ones do not. All four wrapped pairs of job 00 (iterations 4, 5, 12, 13, 20, 21, 28, 29) fell into quiet
stretches, and three of the four hot targets into active ones. In job 01, where the source stays on, the three classes agree. No
effect of the predecessor is needed.

**Targets against predecessors.** In job 01 the target iterations carry 1.98 times the click fraction of the predecessor iterations. A
kept sample needs two detectors; when two photons leave by one mode only one fires, which lowers the signal and not the dark
counts. The fitted visibility puts the ratio at 1.87.

**The reported rates.** The rates the provider reported at plan time are 1.5 to 2.4 times higher for job 01. With a
leakage A_j common to both jobs, the fraction A_j + 2 w d_ij / T_i fits the eight job totals with one window w = 2.43 ns (deviance 4.8 on
7 degrees of freedom, 188.7 on 8 for w = 0). The rates give the relative weight of modes 8, 9 and 10. They are one
reading before the job and say nothing of the state during it, so w is no constant of the device.

### Tests on other jobs

Predictions were committed before the counts they concern were read, except that D1 to D3 are dated by file times alone
([D1 to D5](dark-count-predictions.md), [B1 to B3](burst-predictions.md)).

| Prediction | Outcome |
| --- | --- |
| B1: dispersion at least 2 in four other October jobs | holds: 257, 550, 8.1 and 10.3 |
| B2: below 1.5 in four November jobs, after the reported rates fell | fails: 0.8 and 1.1 in the one-photon jobs, 6.7 and 6.9 in the two CZ jobs |
| B3: the swings outlast one iteration in the October jobs | fails: lag-1 correlation -0.20 to -0.31 |
| D2: the dark-rate term is needed in the one-photon jobs | holds |
| D5: modes 8, 9 and 10 give one window | holds, within 4.4 % |
| D1, D3, D4: the window of the predecessor jobs carries over | fail: 66 to 70 ns for one photon; two modes above the limit by 0.09 and 0.02 ns for two |

The intermittence is therefore general in October and its time scale is not: stretches of several iterations in job 00, changes from
one iteration to the next in the others. The two signed-coherence jobs 02 and 03 repeat the control at a larger
scale. They ran the same 64 settings in different orders, their click fractions span factors of 219 and 146 over the iterations, and
the rank correlation between the two jobs, setting by setting, is -0.24 (read after the counts). The setting does not set the swing.

## The routed modes: visibility, and scatter that both jobs share

| Same block and route | chi-square / df |
| --- | --- |
| job against job, visibility shift removed | 130.9 / 79 |
| inside a job, any predecessor | 209.0 / 120 |
| inside a job, both runs after a cold predecessor | 75.5 / 40 |

Two runs of one target setting inside a job, with the same predecessor, differ by more than counting noise, 1.9 per degree of freedom.
The jobs differ from each other by no more than that, 1.7. Counting noise alone is the wrong null hypothesis for the target settings.
The runs of the predecessor circuits, 54.2 on 65, show no excess.

What does separate the jobs is the two-photon visibility V of the law V |direct + exchange|^2 + (1 - V)(|direct|^2 +
|exchange|^2): 0.8636 in job 00 and 0.8553 in job 01. The shift, -0.0083 +- 0.0025 with the error widened by the scatter over
the 16 target iterations, lowers the contrast of every target type. The provider read the Hong-Ou-Mandel visibility at 87.42 and
87.44 % at the two plan times and at 86.54 % at the next plan, 11 minutes after the repeat.

## What is settled and what is not

- **Settled.** The clicks on modes 8 to 10 change with the circuit fixed. Their job difference is the share of the job for which the source
  was on, and the pattern by predecessor follows from the schedule. The routed distributions of the predecessor settings agree.
- **Hypothesis.** A drift of the photon source lowered the visibility between the jobs. The provider's later read points the same
  way; no control isolates it.
- **Open.** What drives the dark source of modes 8 to 10, whose reported rates fell between 2026-10-31 and 2026-11-06; whether the
  clicks of the November CZ jobs have the same origin; what makes runs of one target setting scatter.
- **Consequence.** Counting-noise errors are too small on the target settings, by about sqrt(1.7) = 1.3. The preregistered analysis
  widens its errors by the scatter of its residuals whenever that exceeds counting noise (`fit_joint_model`), so its verdicts already
  carry the factor its residuals show. A comparison of clicks on unrouted modes between settings of one job needs repeats of a fixed circuit spread over
  the job, as the cold predecessors are here.

## Replay

```sh
"$PYTHON" -B -W error scripts/ascella_predecessor_difference.py --check docs/evidence/ascella-associator-predecessor/job-difference.json
"$PYTHON" -B -W error scripts/ascella_predecessor_difference.py --self-test
```

Gates: `core-ascella-predecessor-difference` and `core-ascella-predecessor-difference-self-test`.
