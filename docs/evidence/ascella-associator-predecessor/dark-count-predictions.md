# Predictions: dark-count coincidences on Ascella, written before the held-out counts were read

## What was fitted first (exploratory)

The two predecessor jobs (`e13e5ed0`, `7ae2af4b`) ran the same 32 settings. Their submission records hold the detector
dark rates that the provider reported at plan time: on modes 8, 9 and 10 they are 2,571, 3,269 and 4,479 per second in
the first job and 6,203, 7,908 and 10,646 in the repeat. The counts of both jobs were read before the model below was
written, so the fit is no test of it.

Model: for sentinel mode j and job i the expected fraction of samples with a click in mode j is

    A_j + 2 tau d_ij / T_i,

with A_j a leakage common to both jobs, d_ij the reported dark rate, T_i the reported transmittance and tau one
coincidence window for all modes. The factor 2 / T is the ratio of single-photon detections, 2 T (1 - T), to
two-photon coincidences, T^2, to leading order in T. Fit by Poisson likelihood with every A_j >= 0:
tau = 2.40 ns, deviance 5.2 on 7 degrees of freedom; with tau = 0 the deviance is 186.6 on 8.

## Held-out test

The signed-coherence jobs 02, 03 (2026-10-25 and 26) and 08, 09 (2026-11-06 and 07) share all 64 settings. They send one
photon and keep events of at least one click. Between the two pairs the reported dark rates on modes 8, 9 and 10 fall from
2,717 to 5,102 per second to 107 to 348. For one photon the model reads

    A_j + tau d_ij / T_i.

Metadata (rates, transmittance, sample totals, settings) was read to choose the pair of pairs. The counts were not. Jobs
02 and 03 record no transmittance; the value is fixed here at 0.0522, the mean of the seven reads of 2026-10-21 to
2026-10-29 08:00 UTC that the retained submissions hold (5.18, 5.12, 5.27, 5.27, 5.13, 5.17, 5.37 %).

- **D1.** The fit of the four jobs on modes 4 to 11 gives tau between 1.6 and 3.2 ns. Falsifier: a value outside.
- **D2.** Setting tau = 0 raises the deviance by at least 100. Falsifier: a smaller rise.
- **D3.** On each of modes 8, 9 and 10 the pooled fraction of jobs 02 and 03 minus that of 08 and 09 lies within 30 % of
  the value that tau = 2.40 ns gives. Falsifier: one mode outside.
- The leakage A_j may itself change between October and November; the residual deviance of the four-job fit is reported
  and carries no prediction.

## Outcome of D1 to D3, and a custody note

The file above was written to disk at 2026-12-24 04:52:07.92 UTC and the script that read the counts at 04:52:08.29. The
commit between them failed on a lock of the worktree, and the run went on. The prediction is therefore dated by file
times alone, and no commit precedes the counts.

- D1 fails: the four-job fit leaves the predicted interval at its upper search bound of 20 ns.
- D2 holds: with tau = 0 the deviance rises by more than 100.
- D3 fails: the measured differences on modes 8, 9 and 10 are 28.1, 29.1 and 28.2 times the values of 2.40 ns, which is
  a window of 67 to 70 ns.

The dark-rate pattern carries over and the window does not. 1 / 13.33 MHz = 75.0 ns is the clock period, so a one-photon
event is consistent with a click anywhere in the period, against a narrow coincidence window for a two-photon event.
That reading was formed after the counts. An exploratory pass over the other one-photon jobs then found the ratio of the
sentinel fraction to d_j / (13.33 MHz x T) equal on modes 8 to 11 within a job and different between jobs (0.27 to 1.41 in
the jobs of at least 160,000 samples whose sentinel modes carry no signal), so one time-dependent factor multiplies the
reported rates.

## Second held-out test, two photons, committed before its counts are read

Jobs `ascella_cz_tomography` 00 and 01 (2026-10-31, dark rates 2,367, 2,653 and 3,716 on modes 8 to 10, T = 5.81 %) and
`ascella_cz_tomography_reference` 00 and 01 (2026-11-09, 242, 304 and 100, T = 5.62 %) send two photons through one
template, keep events of at least two clicks and use modes 0 to 5. Their settings are not identical, so the leakage A_j
may differ; the modes 8 to 10 carry no signal in either. The retained analysis of these jobs quotes a share for mode 6
alone, and no count of modes 7 to 11 was read here.

For each of modes 8, 9 and 10 let w_j be the difference of the pooled click fractions, October minus November, divided by
the difference of 2 d / T.

- **D4.** Every w_j lies between 0.6 and 3.6 ns, that is 2.40 ns times the range 0.27 to 1.5 of the common factor.
  Falsifier: one mode outside; the clock period, 75 ns, would be.
- **D5.** The three w_j agree within 25 % of their mean. Falsifier: one mode further off.

## Outcome of D4 and D5

The two statements were committed at 2026-12-24 04:53:44 UTC (commit 4a61dbdd1), before the script that reads these counts ran.
The values are 3.42, 3.69 and 3.62 ns on modes 8, 9 and 10.

- D4 fails as worded: modes 9 and 10 lie above the upper limit of 3.6 ns, by 0.09 and 0.02 ns. The statement names the pooled click
  fractions of events of at least two clicks. The limit itself came from a fit to samples of exactly two clicks; on that filter the
  values are 3.32, 3.58 and 3.58 ns, inside the limit. The margin is smaller than the effect of a choice the prediction did not state.
- D5 holds: the three values lie within 4.4 % of their mean.

[job-difference.json](job-difference.json) recomputes D1 to D5 from the retained counts. It counts a click on a mode once per
sample and keeps every sample, where the first fit kept those of exactly two clicks (a detector reports at most one click, so a weight by photon
number changes nothing), so its window for the predecessor jobs is 2.43 ns with a deviance of 4.8, and 188.7 without dark counts. Its search for D1 runs to 200 ns in place of 20 and stops at 66.0 ns.

A correction to the fixed transmittance: of the seven reads listed, 5.17 % is from 2026-10-29 09:40 UTC, after the stated end, and a third read of 5.27 %, of
2026-10-22 11:37 UTC, is missing. The mean by the stated rule is 5.23 % in place of 5.22 %; the prediction keeps its value.
