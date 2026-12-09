# Tangential-response sweep at omega = 3, p_x = 0

Status: predictions, committed before the run that tests them.

## Claim under test

Finding 5 of the radial-stability section of
[the reconciliation note](../../notes/topics/casimir-wormhole-zpe-reconciliation.md) conjectures (hypothesis, red-team
round of 2026-12-03) that no tangential response Dp_t = beta_t(r) Drho removes the omega = 3 growing mode while p_x = 0,
and that the top growing s^2 stays at or above 9/16. Constant beta_t gives 9/16 + 81/(64 beta_t) + O(beta_t^-2) on the
retained rows (0.575057 at beta_t = 100, 0.56376 at 1000). Its falsifier is a beta_t(r) whose top growing s^2 falls
below 9/16 on both grids.

## Method

[tangential_sweep.py](tangential_sweep.py) imports `scripts/cataldo_wormhole_stability.py` unchanged (sha256
`60722349f94198a25146eb4d3216ec7480649d4d11f323bfb1498f58135d037b`) and replaces its constant `beta:` value by a profile
beta_t(r), r = 1 + y^2, in the solver's own background substitution. Each profile runs the solver's even search row:
finite differences at n = 600 and 1200, map scales 2 and 4, an eigenvalue counted as converged at 2e-3 relative.

Control (method, run before this commit): constant beta_t = 100 through the profile path equals the solver's
`beta:100` row in every field (growing s^2 = 0.575057354273736); one row takes about 3 s on the compute workstation.

Profiles (21): constants 0, 100, 1000; decaying B/r^n (B = 100, 1000; n = 1, 4, 8); rising B(1 - 1/r)^n, zero at the
throat; Gaussian bumps of height 1000 at r = 1.25, 2, 5; mixed-sign profiles (1000/r^4 - 10, 1000 - 1010/r^4, and
-10/r^4 + 1000(1 - 1/r^4)); two oscillating profiles 500(1 + cos(k (r - 1))); two tanh steps between 0 and 1000 at
r = 2. `--list` prints each expression.

## Predictions

| # | Quantity | Prediction | Counts against |
|---|---|---|---|
| T1 | top converged growing s^2 of every profile | at or above 9/16 - 2e-3 = 0.5605 | any converged row below 0.5605 (refutes the conjecture on this class) |
| T2 | every profile | a converged growing mode exists (the mode is not removed) | a row with verdict "none found" |
| T3 | throat dominance, hypothesis: decay profiles with beta_t(1) = 1000 (1000/r, 1000/r^4, 1000/r^8) | within 0.01 of the constant-1000 value | a difference above 0.02 |
| T4 | profiles with beta_t(1) = 0 (rising, bumps at r = 2 and 5) | s^2 within 0.05 of the constant-0 row | a difference above 0.1 |

Verdict rules: a row whose verdict is "unresolved" or "ill-posed" counts for no prediction and is reported as such. T1
decides the conjecture on this class of profiles only; it is a finite sample, not a proof over all beta_t(r).
