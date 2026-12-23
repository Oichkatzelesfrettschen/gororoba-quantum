# Predictions for the new statistics

Written 2026-12-23 before any read of the counts, matrices and billed seconds that the statistics below use. The
commit of this file is the timestamp. The circuit files, case files and job statuses were read first.

## Quantum Inspire probes

The preregistered prediction is the `expected` distribution of each circuit in the run's `cases.json`. The
statistic is the fraction of shots on the expected string. An ideal emulator gives 1; any other string on the
emulator counts against it. Hardware carries no preregistered error limit, so the Tuna-17 fractions are
descriptive.

## Ascella predecessor, first against repeat (not preregistered)

H0: both jobs sample one distribution in every setting. Prediction: H0 is not rejected. It counts against the
prediction when the summed Pearson homogeneity chi-square, on its summed degrees of freedom, has p below 0.01.
Dependence group: the settings of one job share that job and its calibration.

## Signed-coherence simulator replay (not preregistered)

Prediction: the replay requests the same unitary as the QPU job it replays, every complex element within 1e-9. One
element beyond 1e-9 counts against it.

## Exploratory, no prediction

The four `sim:belenos` timing slots and the two `b1` durations were read in
`docs/design/quandela-successor-acquisition-rehearsal.md` before this file, so every duration statistic is
exploratory. The IQM mock estimates against the billed seconds are descriptive: four points identify no law.
