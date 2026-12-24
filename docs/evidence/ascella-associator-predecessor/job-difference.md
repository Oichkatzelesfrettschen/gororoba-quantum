# Where the two associator-predecessor jobs differ

Jobs 00 and 01 of 2026-10-29 ran the same 32 settings on one circuit template and were served byte-identical circuits,
yet their counts are not samples of one distribution ([acquisition decomposition](../acquisition-decomposition/README.md),
chi-square 577.8 on 155 degrees of freedom). The largest part of the difference is an intermittent detector background on modes 8
to 10: it comes and goes in the first job and is present in every iteration of the repeat, whose later target settings add an excess
of open origin.

| Part of the difference | chi-square / df | Reading | Class |
| --- | --- | --- | --- |
| Clicks on the unrouted modes 4 to 11, all 32 settings | 336.7 / 32 | dark counts that switch on and off in job 00 and are present throughout job 01; a late excess in the target settings of job 01 is open | measured, with a one-circuit control |
| Routed modes, target settings | 173.7 / 80 | a two-photon visibility lower by 0.0083 +- 0.0025 on average, by different amounts in the four settings; the rest is scatter between runs, present inside each job | fit after the counts were read |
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

**The repeat is not steady either.** In job 01 the target iterations carry 29.1 clicks per 10,000 samples before iteration 10 and
48.7 from there on. The cut was read from the counts; at the best cut one step leaves a Poisson deviance of 20.5 on 14 degrees of freedom, an exponential
trend 40.9 on 14 and a constant rate 88.2 on 15. Predecessor iteration 8 falls to 13 clicks where the other fifteen hold 28 to 59.

**The schedule accounts for the pattern by predecessor.** Per 10,000 samples the target settings carry 20.1, 36.9 and 7.3 clicks after cold, hot and
wrapped predecessors in job 00, and 43.2, 42.4 and 41.8 in job 01. All four wrapped pairs of job 00 (iterations 4, 5, 12, 13, 20, 21, 28, 29) fell into quiet
stretches, and three of the four hot targets into active ones. In job 01, where every iteration has the background, the three kinds
agree. An effect of the predecessor is not needed; a small one is not excluded.

**Targets against predecessors, per shot.** Clicks per million shots, with the counting error of the ratio:

| Part | target | predecessor | ratio |
| --- | --- | --- | --- |
| job 00, iterations 0 to 9 | 24.1 | 21.4 | 1.12 +- 0.22 |
| job 00, iterations 10 to 31 | 29.3 | 31.3 | 0.94 +- 0.10 |
| job 01, iterations 0 to 9 | 35.8 | 37.0 | 0.97 +- 0.09 |
| job 01, iterations 10 to 31 | 60.8 | 45.9 | 1.32 +- 0.07 |

The first three rows fit one rate for both roles; the last rejects a rate that is constant over its part. The two roles occupy different iterations,
so a rate that changes in time could separate them as well. An exact test lets each predecessor trade places with the target after it, which allows any
change from pair to pair. From iteration 10 of job 01 on, a cut read from the counts, the target is higher in 10 of 11 pairs (p = 0.0020); over all 16
pairs of that job p is 0.019, and in job 00 it is 0.88 and 0.99. A source whose swings keep step with the alternation of the roles stays possible. Per sample the targets carry more clicks in every part, since they need 1.6 times as many shots for one kept sample. Five target
iterations of job 01 (1, 3, 5, 23 and 27) end at the cap of 1,638,400 shots with 19,776 to 20,454 samples in place of 20,480.

**The reported rates.** The rates the provider reported at plan time are 1.5 to 2.4 times higher for job 01. With a
leakage A_j common to both jobs, the fraction A_j + 2 w d_ij / T_i fits the eight job totals with one window w = 2.43 ns (deviance 4.8 on
7 degrees of freedom, 188.7 on 8 for w = 0). The rates give the relative weight of modes 8, 9 and 10. They are one
reading before the job and say nothing of the state during it, so w is no constant of the device.

The order of the iterations is the order in which the provider returns them. The retained results hold no time for each iteration.

### Tests on other jobs

Predictions were committed before the counts they concern were read, except that D1 to D3 are dated by file times alone
([D1 to D5](dark-count-predictions.md), [B1 to B3](burst-predictions.md)).

| Prediction | Outcome |
| --- | --- |
| B1: dispersion at least 2 in four other October jobs | holds: 257, 550, 8.1 and 10.3 |
| B2: below 1.5 in four November jobs, after the reported rates fell | fails: 0.8 and 1.1 in the one-photon jobs, 6.7 and 6.9 in the two CZ jobs, all of it on mode 8 |
| B3: the swings outlast one iteration in the October jobs | fails: lag-1 correlation -0.20 to -0.31 |
| D2: the dark-rate term is needed in the one-photon jobs | holds |
| D5: modes 8, 9 and 10 give one window | holds, within 4.4 % |
| D1, D3: the window of the predecessor jobs carries over to one photon | fail: 66 to 70 ns |
| D4: it carries over to two photons, 0.6 to 3.6 ns on each mode | fails as worded, by 0.09 and 0.02 ns on two modes; holds, at 3.32, 3.58 and 3.58 ns, on samples of exactly two clicks, the filter of the fit that set the limit |

The intermittence is therefore general in October and its time scale is not: stretches of several iterations in job 00, changes from
one iteration to the next in the others. The two signed-coherence jobs 02 and 03 repeat the control at a larger
scale. They ran the same 64 settings in different orders, their click fractions span factors of 219 and 146 over the iterations, and
the rank correlation between the two jobs, setting by setting, is -0.24 (read after the counts). The setting does not set the swing.

In the November CZ jobs mode 8 alone is dispersed (10.5 and 9.0, against 1.0 to 2.3 on modes 9 and 10). In the October CZ jobs all
three are (2.4 to 5.7). The November excess is a different pattern.

## The routed modes: a visibility shift that differs between settings, and scatter between runs

Each target setting runs four times in each job. Adding the four runs averages the scatter between runs and keeps any difference
that belongs to the job:

| Pooled target settings, job against job | likelihood ratio / df |
| --- | --- |
| one distribution for both jobs | 62.1 / 20 |
| one visibility shift common to the four settings, -0.0083 | 19.3 / 19 |
| a shift for each setting | 8.3 / 16 |

One number for the whole job takes up most of the difference. It is an average: the shifts of the settings are -0.0139 and -0.0108 on the route LaLb
and -0.0044 and -0.0042 on the route Lab, and they improve the fit by 11.0 on 3 degrees of freedom (p = 0.012 for counting noise, weaker
evidence under the scatter between runs shown below). That the split follows the route is a hypothesis formed after the counts: it rests on four settings, and
in each job one setting stands apart, associator Lab low in job 00 (0.8570) and control Lab high in job 01 (0.8616). V is the visibility of the law V |direct + exchange|^2 + (1 - V)(|direct|^2 +
|exchange|^2), and the distribution of each setting in job 00 is left free. With the ideal law in its place V is 0.8636 in job 00 and
0.8553 in job 01, a shift of -0.0083 +- 0.0025 with the error widened by the scatter over the 16 target iterations.

The provider read the Hong-Ou-Mandel visibility at 87.42 and 87.44 % at the two plan times and at 86.54 % at the next plan, 11 minutes after the
repeat (submission of `ascella_associator_character` job 00). That fits a photon source that drifts. Two readings of the counts do not fit a drift of one common V: the
shift differs between the settings, and, fitted alone, the four settings of job 01 give V between 0.8521 and 0.8616 (chi-square 30.8 on 3), and those of job 00 between 0.8570 and 0.8660 (12.4 on
3). The ideal law leaves something out that depends on the setting.

Single runs scatter by more than counting noise:

| Runs of one setting inside a job | job 00, 8,192 samples | job 01, 20,480 samples |
| --- | --- | --- |
| target, any predecessor | 120.5 / 60 | 88.4 / 60 |
| target, both after a cold predecessor | 43.8 / 20 | 31.8 / 20 |
| predecessor | 20.8 / 26 | 33.4 / 39 |

A fixed fractional fluctuation would show more strongly in the larger samples of job 01. It shows less, so the scatter of job 00 is the larger
one, and the two jobs share no common size of it. The predecessor circuits show none.

The same scatter accounts for what separates the jobs run by run. With one statistic for both, the likelihood ratio of the routed counts, the 16 target iterations
give 133.2 on 79 degrees of freedom between the jobs once the common visibility shift is taken out, 1.69 for each, and the runs of one setting give 208.9 on 120
inside the jobs, 1.74 for each.

## What is settled and what is not

- **Settled.** The clicks on modes 8 to 10 change with the circuit fixed. In job 00 the
  source comes and goes, in job 01 it is always present, and the schedule accounts for the pattern by predecessor. The routed distributions of the predecessor settings agree between the jobs, and those of
  the pooled target settings differ by a lower visibility, -0.0083 on average.
- **Hypothesis.** A drift of the photon source lowered the visibility. The provider's later read points the same
  way; no control isolates it, and a source alone would lower V in all four settings by one amount.
- **Open.** What drives the dark source of modes 8 to 10, whose reported rates fell between 2026-10-31 and 2026-11-06; why the target settings
  of job 01 gain more clicks per shot than the predecessors after iteration 10; what disperses mode 8
  in the November CZ jobs; whether the visibility shift belongs to the route, which needs a job that repeats both routes with the prediction fixed first; what makes runs of one target setting scatter.
- **Consequence.** Counting-noise errors are too small for single target runs, by a factor of about 1.2 in job 01 and 1.4 in job 00. The preregistered analysis
  widens its errors only when its own residuals exceed counting noise (`fit_joint_model`), which they do in job 00 (2.9 per degree of freedom) and not in job 01
  (0.85). A comparison of clicks on unrouted modes between settings of one job needs repeats of a fixed circuit spread over
  the job, as the cold predecessors are here.

## Replay

```sh
"$PYTHON" -B -W error scripts/ascella_predecessor_difference.py --check docs/evidence/ascella-associator-predecessor/job-difference.json
"$PYTHON" -B -W error scripts/ascella_predecessor_difference.py --self-test
```

Gates: `core-ascella-predecessor-difference` and `core-ascella-predecessor-difference-self-test`.
