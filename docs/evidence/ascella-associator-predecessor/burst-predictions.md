# Predictions: dark counts that switch on and off

This file is committed before the per-iteration counts of the eight held-out jobs are read. Their totals over a whole job
were read for D1 to D5 of [dark-count-predictions.md](dark-count-predictions.md); their order in time was not.

## What was read first (exploratory)

A review of [job-difference.md](job-difference.md) asked whether the dark-count reading explains the pattern by predecessor: between
jobs 00 and 01 the clicks on unrouted modes rise after cold and wrapped predecessors and not after hot ones, while a
job-wide dark rate would raise all three alike. Read by iteration, the clicks of job 00 on modes 8 to 10 come in stretches: they
are high in iterations 7 to 11, 17 and 22 to 27 and near zero in 12 to 16 and 28 to 31. The eight cold predecessors are one
circuit, and give 2, 2, 22, 1, 8, 36, 38 and 1 clicks. Modes 4 to 7 stay level. All four wrapped pairs fell into quiet
stretches. In job 01 the clicks are present in every iteration.

Hypothesis: the detectors of modes 8 to 10 share a dark source that switches on for some 10 to 20 seconds at a time.

## Statistic

For each job and iteration i let c_i be the samples with a click on mode 8, 9 or 10, n_i the samples, and e_i = n_i sum c / sum n. The
dispersion is sum (c_i - e_i)^2 / e_i over the number of iterations less one. The persistence is the lag-1
autocorrelation of (c_i - e_i) / sqrt(e_i). Iterations are taken in the order of the job.

## Predictions

- **B1.** The dispersion is at least 2 in each of the four jobs of October 2026 (signed coherence 02 and 03, CZ tomography 00 and 01),
  when the reported dark rates of these modes were high.
- **B2.** It is below 1.5 in each of the four jobs of November (signed coherence 08 and 09, CZ tomography reference 00 and 01), after
  those rates had fallen by factors of 9 to 37.
- **B3.** The persistence is at least 0.2 in each of the four October jobs.

Falsifier of each: one job on the other side. A failure of B1 or B3 leaves the stretches a feature of job 00. A dispersion can also
come from settings that change the coincidence rate, which persistence does not share unless neighboring settings are alike.

## Outcome

The predictions were committed at 2026-12-24 17:40:33 UTC (d1f35686b) and the counts read by iteration after that.

- B1 holds: the dispersion is 257 and 550 in signed coherence 02 and 03, and 8.1 and 10.3 in CZ tomography 00 and 01.
- B2 fails: it is 0.76 and 1.12 in signed coherence 08 and 09, and 6.7 and 6.9 in the two CZ reference jobs.
- B3 fails: the persistence is between -0.31 and -0.20 in the October jobs, against 0.50 in predecessor job 00.

The clicks are intermittent beyond job 00. Stretches of 10 to 20 seconds are a feature of job 00 alone.

The eight counts quoted above for the cold predecessors, 2, 2, 22, 1, 8, 36, 38 and 1, add the clicks of the three modes. The statistic and
[job-difference.json](job-difference.json) count samples with at least one such click: 35 and 37 for the sixth and seventh.
