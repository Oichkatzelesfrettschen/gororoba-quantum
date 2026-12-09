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

## Results (run after commit 83ca111eb)

Run on the compute workstation from the committed script (sha256 `ae91fa7c892bc0c0274280b0a84b9e748ede923a214612dd3639aee3c0892a9e`), 11 s, 221 MB; record
[tangential-sweep.json](tangential-sweep.json) (sha256 `96b1fa9a110b456f86a2ae55c39b2a0345bf2955a9ad54eb5e6802eae61c204c`). Every row reads "growing mode found, converged in
resolution and map scale".

| Profile | beta_t at the throat | top growing s^2 | s^2 - 9/16 |
|---|---|---|---|
| `const:0` | 0 | 1.274346 | 7.12e-1 |
| `const:100` | 100 | 0.575057 | 1.26e-2 |
| `const:1000` | 1000 | 0.563763 | 1.26e-3 |
| `decay:100/r` | 100 | 0.575151 | 1.27e-2 |
| `decay:1000/r` | 1000 | 0.563764 | 1.26e-3 |
| `decay:100/r^4` | 100 | 0.575455 | 1.30e-2 |
| `decay:1000/r^4` | 1000 | 0.563767 | 1.27e-3 |
| `decay:1000/r^8` | 1000 | 0.563771 | 1.27e-3 |
| `rise:100(1-1/r)` | 0 | 0.768379 | 2.06e-1 |
| `rise:1000(1-1/r)` | 0 | 0.630215 | 6.77e-2 |
| `rise:1000(1-1/r)^4` | 0 | 1.049402 | 4.87e-1 |
| `bump:1000@r1.25` | 367.8794411714423 | 0.565879 | 3.38e-3 |
| `bump:1000@r2` | 18.31563888873418 | 0.616325 | 5.38e-2 |
| `bump:1000@r5` | 0.00011253517471925911 | 1.260376 | 6.98e-1 |
| `mixed:1000/r^4-10` | 990 | 0.563780 | 1.28e-3 |
| `mixed:1000-1010/r^4` | -10 | 0.605064 | 4.26e-2 |
| `mixed:-10/r^4+1000(1-1/r^4)` | -10 | 0.605064 | 4.26e-2 |
| `wave:500(1+cos(4(r-1)))` | 1000 | 0.563763 | 1.26e-3 |
| `wave:500(1+cos(r-1))` | 1000 | 0.563763 | 1.26e-3 |
| `step:1000+tanh` | 0.3353501304664781 | 0.981341 | 4.19e-1 |
| `step:1000-tanh` | 999.6646498695335 | 0.563764 | 1.26e-3 |

The profiles `mixed:1000-1010/r^4` and `mixed:-10/r^4+1000(1-1/r^4)` are the same function written twice, so the sweep
holds 20 distinct profiles.

| # | Prediction | Measured | Verdict |
|---|---|---|---|
| T1 | every converged s^2 at or above 0.5605 | minimum 0.5637634 (`wave:500(1+cos(r-1))`, 0.56376339, against `const:1000` at 0.56376339 + 1.4e-9); 9/16 + 81/(64 * 1000) = 0.5637656 | pass |
| T2 | a converged growing mode in every row | 21 of 21 | pass |
| T3 | beta_t(1) = 1000 decay profiles within 0.01 of the constant 1000 | 0.5637644, 0.5637672, 0.5637711 against 0.5637634: within 8e-6 | pass |
| T4 | beta_t(1) = 0 profiles within 0.05 of the constant 0 (1.274346) | rise 0.768, 0.630, 1.049; bump at r = 2, 0.616; bump at r = 5, 1.260 | refuted (4 of 5 rows differ by 0.22 to 0.66; see the correction below) |

Correction to the T4 selection (review round): the pre-run T4 row lists the bumps at r = 2 and 5 among the
beta_t(1) = 0 profiles, but the record gives them throat values 18.3156 and 1.1e-4. On the three rising profiles, whose
throat value is exactly 0, the differences from the constant-0 row are 0.506, 0.644 and 0.225, all above 0.1, so T4
stays refuted on the rule's own selection.

Reading:

- **The conjecture survives this sample.** No profile goes below 9/16; the lowest rows are those with a large beta_t at
  the throat, and they sit on the constant-beta_t curve 9/16 + 81/(64 beta_t(1)).
- **Throat dominance holds for a large throat value.** With beta_t(1) = 1000, the profile beyond the throat moves s^2 by
  at most 8e-6, across decay as 1/r, 1/r^4 and 1/r^8, oscillating profiles and a step down at r = 2. The negative far
  field `mixed:1000/r^4-10` has beta_t(1) = 990 and lies 1.7e-5 above the constant-1000 row, against
  81/64 (1/990 - 1/1000) = 1.3e-5 from the throat formula. The bump at r = 1.25 has beta_t(1) = 1000 e^-1 = 367.9 and gives 0.565879,
  against 9/16 + 81/(64 * 367.9) = 0.565940.
- **It fails for a small throat value.** With beta_t(1) = 0, a response of 100 to 1000 beyond the throat lowers s^2 from
  1.274 to as little as 0.630, still above 9/16; the bump at r = 2 (beta_t(1) = 18.3) gives 0.616. The bump at r = 5 changes little, so the region within a few throat
  radii carries the effect.
- **Mechanism, hypothesis:** a large beta_t(1) builds a throat layer whose width shrinks as beta_t(1) grows, and inside it
  the mode sees e^(2 phi) at the throat, 9/16, plus a positive 81/(64 beta_t(1)). A proof of the bound needs that layer
  analysis for a general profile, together with a lower bound outside the layer. The sample neither proves nor refutes
  the conjecture beyond the 20 profiles.
- Evidence class: double-precision finite-difference spectra of one discretization family at two grids and two map
  scales, measured on the compute workstation.
