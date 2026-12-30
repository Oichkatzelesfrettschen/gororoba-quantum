# Prediction: one output correction measured from counts, against the calibration of the day

Written after the settings, the ideal amplitudes and the `t_out` lists of the runs below were read, and before any of
their counts is scored for this question. The runs themselves were read earlier for other questions.

Question: does a relative output efficiency of modes, measured once from counts, correct a later job on qpu:belenos better
than a division by the `t_out` that the platform reports that day? The lead comes from modes 0 and 12 in October
([sign average record](../../sign-average-variance/README.md), part E).

## Data

- Fit: the nine retained `belenos_mode_swap_interleaved` jobs of 2026-10-31. Each setting puts one photon in the window
  of modes 16 to 19.
- Test: `gauge_quench-job-00` and `gauge_direct-job-01` of 2026-12-14, one photon over modes 16 to 20.
- All were sent with an empty mitigation list, so the service divided nothing.

## Method

- Counts are single clicks inside modes 16 to 19 of an event with exactly one click there; the ideal share of a mode is its
  ideal probability within those four modes.
- Fit one weight for each of the four modes (their mean logarithm is 0) by maximum likelihood on the pooled October
  settings: the count of mode m is proportional to weight times ideal share.
- Test settings are those with at least two of the four modes at an ideal share of 0.05 or more. The five `route` settings
  light one mode and stay out.
- Three corrections of each test setting: none; division by the `t_out` of its submission; division by the October weights.
- Score: root mean square over settings and the four modes of the corrected share less the ideal share. Settings that repeat
  one circuit across the two jobs are averaged first, so each distinct circuit counts once.
- Error of a difference of two scores: jackknife over the distinct circuits.
- Control: the same fit on one December job, applied to the other. It shows what a fresh measurement from counts can reach.

## Prediction and falsifier

- P1. The October weights leave a smaller score than `t_out`. Falsifier: their score is larger.
- P2. The October weights leave a smaller score than no correction. Falsifier: their score is larger.
- Undecided for either: the difference is below two jackknife errors.
- What it decides: whether a later Belenos case should carry its own two or three calibration settings, or trust `t_out`.

## Limits known now

Four modes on one part of the chip; two jobs ten minutes apart; the October fit rests on other meshes than the test, so
mesh error enters both.
