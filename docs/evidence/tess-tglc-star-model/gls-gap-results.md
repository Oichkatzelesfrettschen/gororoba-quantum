# Results: a minimum background-sample rule and a sized variance floor

Scored against [PREDICTIONS-gap-variance.md](PREDICTIONS-gap-variance.md), committed with the rule at 995fce0e7 before
any run of it. Runs: `gls_forced_recovery.py tno2|ed138 ... T_MAX gls-gap` at 995fce0e7 on the compute
workstation (sector 19 and ED138 sector 39 under a 2 GB cap; the rest under the workstation lease), then `robust` and
`contrib`. Tables: [gls-gap/robust.tsv](gls-gap/robust.tsv) and [gls-gap/contrib.txt](gls-gap/contrib.txt). The
commit also carries the unit-response kernel of the flux-unit change, which moves calibrated scores by at most 0.134
([gls-flux-results.md](gls-flux-results.md)), so the comparison with the unnormalized baseline holds to that margin.

## Measurements (IVW calibrated scores; baseline in parentheses)

| Run | null scatter | forward | reverse | top-5 share sum of the scored track |
|---|---|---|---|---|
| ED138 39, 5.0 d | 2.627 (3.143) | 11.935 (10.076) | -1.396 (-1.204) | |
| ED138 66, 5.0 d | 5.324 (5.186) | 8.216 (8.631) | 0.688 (0.579) | |
| ED138 66, 3.0 d | 1.882 (2.402) | 24.823 (20.517) | 2.216 (4.055) | reverse 2.239 (7.634); the bin at -2.855 d drops out |
| WD81 19, 5.0 d | 4.544 (3.916) | 4.454 (5.171) | -0.075 (0.037) | forward 2.437 (2.424) |
| WD81 59, 5.0 d | 13.420 (12.328) | 2.169 (2.489) | 0.864 (0.890) | |
| WD81 73, 5.0 d | 3.851 (4.195) | 3.652 (3.358) | -0.011 (-0.485) | forward 2.894 (3.801) |
| WD81 19, 3.0 d | 4.958 (4.922) | 4.053 (4.506) | 0.623 (0.508) | forward 2.807 (2.777) |
| WD81 73, 3.0 d | 3.561 (3.967) | 5.179 (4.487) | 0.116 (-0.093) | forward 3.930 (4.736) |

The Huber scores of the same runs are in robust.tsv; under the rule they read 15.37, 12.43 and 18.16 for ED138 and
9.41, 7.11, 5.93, 9.99 and 7.28 for 2010 WD81, with every reverse inside (-2, 2).

## Verdicts

| Prediction | Result | Verdict |
|---|---|---|
| GV-1: ED138 66 reverse at 3.0 d inside (-3, 3), gap bin below 1.5 or out | 2.216; the bin at -2.855 d leaves the track (118 to 106 bins) | holds |
| GV-2: sector 73 top-5 sum below 2.5 (5.0 d) and 3.0 (3.0 d); sector 19 within 20 percent | 2.894 and 3.930; sector 19 +0.5 and +1.1 percent | fails for sector 73 |
| GV-3: IVW null scatter at least 20 percent lower in 4 of 8 runs | 1 of 8 (ED138 66 at 3.0 d, -22 percent); four runs rise | fails |
| GV-4: ED138 39 and 66 forward above 3 with reverse inside (-3, 3); 2010 WD81 19 and 73 lose at most 1.0 | 11.94 and 8.22 forward, reverses -1.40 and 0.69; 2010 WD81 -0.72 and +0.29 | holds |
| GV-5: the rule's tests fail on the parent and pass on the change | 2 failed, 12 passed on the parent's `gls_photometry.py`; 38 passed on af09dc072 | holds |

## Reading

The rule removes the defect it targets. The single pre-gap bin that carried 5.50 of the ED138 sector 66 reverse S/N
had fewer than four background samples on one side and leaves the track, and the reverse falls inside the null band,
while both ED138 detections survive and 2010 WD81 keeps its forward scores within 0.72.

Two predictions fail, and their failures locate the larger defect elsewhere. GV-3 tested the reader conjecture that
small-sample variances understate the formal error: under the rule the IVW offset scatter still sits at 1.9 to 13.4
times the formal error and falls by 20 percent in one run of eight, so small-sample variances explain little of it.
The Huber estimate of [gls-robust-results.md](gls-robust-results.md) brings the same scatter to 1.3 to 2.6, which
places the understatement in heavy-tailed bins, not in starved backgrounds. GV-2 shows sector 73's post-gap bins
lose a quarter of their concentration (3.80 to 2.89) and keep the rest: their pixels pass the four-sample rule and
the bins keep variances of 0.08 to 0.18 of the track median. Hypothesis: the whole patch is quiet in those bins, so a
floor relative to the patch's own median pixel cannot reach them; the check is the patch median pixel variance of the
post-gap bins against the same quantity in the track's other bins.

The rule stays: it removes the measured gap defect without losing signal, and the remaining understatement belongs to
the estimator. Two changes shipped together, the four-sample rule and the 0.1 floor, and only the rule is shown at
work (the gap bin leaves the track, 118 to 106 bins); the floor's separate effect is unmeasured, and a rerun with the
floor at 1e-6 and the rule kept would separate them.

Evidence class: measured on retained inputs, scored against a committed prediction.
