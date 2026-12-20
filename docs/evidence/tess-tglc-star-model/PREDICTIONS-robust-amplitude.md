# Predictions: robust per-track amplitude for GLS track photometry

Status: written 2026-12-20 before any robust amplitude is computed. The exploratory tail measurement of
[detector-falsification.md](detector-falsification.md) motivates it and fixes no threshold below.

## Estimator

For one track with bin amplitudes a_t and formal variances v_t (the `amplitudes` and `variances` of the retained
`gls.npz`, bins with finite positive variance), the Huber M-estimate mu solves sum_t psi(z_t / s) / sqrt(v_t) = 0
with z_t = (a_t - mu) / sqrt(v_t), psi(x) = max(-c, min(c, x)) and c = 1.345, by iteratively reweighted least
squares started at the weighted median. The scale s is 1.4826 times the median absolute z about the weighted median,
held fixed during the iteration. Its standard error is the sandwich
s * sqrt(sum_t psi(z_t/s)^2 / v_t) / (sum_t psi'(z_t/s) / v_t), and its S/N is mu over that error. Every track
(forward, 84 offsets, reverse) takes the same estimator, and the calibrated score is (S/N - median of the 84
offset S/N) / (1.4826 MAD of the 84 offset S/N), as for the IVW score. c stays at 1.345 (95 percent efficiency at a
Gaussian) throughout; no value is tuned on these fields.

## Predictions

Spent fields (ED138 sectors 39 and 66, 2010 WD81 sectors 19, 59 and 73, the 5.0 day background window):

- RB-1: the robust offset scatter falls at least 30 percent below the IVW offset scatter in at least four of the five
  fields. Against it: a drop below 30 percent in two or more fields.
- RB-2: ED138 calibrated forward scores in sectors 39 and 66 stay above 3 and at or above 0.9 times their IVW values
  (10.08 and 8.63), with reverses inside (-3, 3).
- RB-3: the 2010 WD81 calibrated forward scores of sectors 19 and 73 rise above their IVW values (5.17 and 3.36) with
  reverses inside (-3, 3). Sector 59 is stated without a direction, since its null is biased (detector-falsification.md, "Offset null of sector 59").
- RB-4: at the 3.0 day window (`gls-tmax3.npz`), the ED138 sector 66 reverse score falls inside (-3, 3)
  (IVW: 4.06).

Held-out fields (decisive): ED138 sectors 12, 93 and 104, run once through `gls_forced_recovery.py ed138` at the
5.0 day window on the retained inputs, never inspected under GLS before this record:

- RB-5: the robust calibrated forward score exceeds 3 with its reverse inside (-3, 3) in at least two of the three
  sectors, and in at least two of the three it is at or above the IVW calibrated forward score of the same run.
  Against it: fewer than two in either clause, which refutes the robust estimator as an improvement.

The held-out run scores IVW and robust from the same `gls.npz`, so the comparison shares every input but the
estimator. A refuted prediction stays in the results with its numbers.
