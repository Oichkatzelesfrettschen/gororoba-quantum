# Threshold hypotheses H1, H2 and H4 at the neutral root: predictions

Written and committed before the producer `scripts/cataldo_threshold_hypotheses.py` runs at the neutral root.
[threshold-expansion.md](threshold-expansion.md) reduces the claim that one root branch passes through s^2 = 0 at
C* to four hypotheses; these checks evaluate three of them. Inputs are the digest-pinned shooting solver
(`scripts/cataldo_wormhole_stability.py`, imported, unchanged) and the neutral roots of
[continuation.json](continuation.json): C* = 3.277022995060863 at l_out = 2000 and 3.277022994961108 at l_out = 4000,
both with the throat start y0 = 1e-6 and the match point l = 10.

## Quantity

The matching function W = X_o X_i' - X_o' X_i of the solver carries the inward start X_i = 1 at l_out. For real
s^2 > 0 that start is exp(kappa l_out) times a solution normalized near the match, which is not analytic at s^2 = 0
(kappa = sqrt(alpha_inf s^2)). An exploratory timing run at l_out = 4000 showed it: raw W is -3.8e-8 at s^2 = 0 and
2.6e6 at s^2 = 1e-4. The producer therefore differentiates the log-derivative mismatch

    D(s^2, C) = X_o (X_i' / X_i) - X_o'   at the match,

which has the zeros of W and is free of the inward normalization. X_o starts from the throat series (X = 1), so it is
analytic in (s^2, C). X_i' / X_i is the log derivative of the decaying solution, whose expansion near s^2 = 0 is
analytic plus the kappa^(2 mu) term of the threshold expansion (mu = 2.4512). Every stencil point is real and lies
on s^2 >= 0, right of the cut endpoint (-2.4e-6 at l_out = 2000), so the decaying root is unambiguous.

## Checks and predictions

1. **H1, dD/ds^2 at (0, C*).** Forward differences on s^2 = 0, h, 2h, 4h with h = 1e-4 and 2e-4, combined by Richardson
   extrapolation against the O(h) term; the kappa^(2 mu) term enters at relative order h^1.45. Predicted: nonzero,
   with the spread over h and over l_out = 2000 and 4000 below 1e-3 of its value. Against: a value whose spread
   reaches 10 percent of it, or a sign change between l_out.
2. **H2, dD/dC at (0, C*).** Central differences of D(0; C* +- delta) with delta = 1e-4 and 2e-4, Richardson-combined.
   Predicted: nonzero, with spread below 1e-3 of its value. Against: as for check 1.
3. **Joint test of H1 and H2.** The implicit-function slope sigma'(C*) = -(dD/dC) / (dD/ds^2) is the slope in C of the
   analytic part of the root branch, and so the slope through s^2 = 0 of both the real growing root below C* and
   Re(s^2) of the pair above it. Retained estimates: the slope of Re(s^2) over the last two tracked rows,
   -0.26454 (continuation.json, `real_mode_link`), and the secant from C* to the real root at C = 16/5,
   -0.26448. Predicted: sigma'(C*) within 0.003 of -0.2645 at both l_out. Against: a value outside
   [-0.2705, -0.2585], or a positive one.
4. **Control at a regular point.** At the real growing root of C = 16/5 (l_out = 2000), the same stencil gives
   -(dD/dC) / (dD/ds^2), which must equal the direct slope (s_r(16/5 + delta) - s_r(16/5 - delta)) / (2 delta) of
   roots solved by the solver's Newton iteration. Predicted: agreement within 1e-3 relative. Against: a mismatch
   above 1e-2, which would mean the stencil or the quantity D is wrong and voids checks 1 to 3.
5. **H4, the finite-part norm of the threshold mode.** `regularized_norm` of the continuation script at C*, seeded at
   s^2 = 0, at l_out = 2000 and 4000 and throat starts 1e-6 and 1e-5. It refines the root by Newton iteration, so the
   record reports the s^2 it lands on, and only its `finite_part` is read (the corrected field divides by Im(s^2),
   which is zero or near it here). Retained neighbors: -4.10641 at the real root of C = 16/5, -4.08152 at C = 105/32
   and -4.07321 at C = 33/10 (y0 = 1e-6). Linear interpolation from either side gives -4.0828 and -4.0834.
   Predicted: N_fin in [-4.090, -4.076] at every variant, varying by less than 1e-3 across them. Against: N_fin >= 0
   (H4 fails and the branch would leave the decaying sheet), or a value outside [-4.10, -4.065].

## Claim ceiling

Double-precision finite checks of one discretization. They do not bound the remainder of the outer tail (H3), the
size of the neighborhood in which the implicit-function argument holds, or uniqueness of the unstable even mode on
[3.2, 10]; the identity of the tracked pair with this branch stays supported, not proved.

## Written case

Host: the compute workstation (32 threads, 54 GiB). Timed unit (exploratory, l_out = 4000): one solver build 9.8 s,
one six-point matching call 4.9 s, 171 MB resident. About 30 builds, mapped through `parallel.ordered_map` with BLAS
threads capped at one: under ten minutes, below 3 GB. Deterministic: zero random draws, zero network calls.

## Results (computed after commit 2c10236fe, at the producer's committed head)

Producer run on the compute workstation: 437.7 s wall, 289 MB peak resident on the host interpreter. The retained
[threshold-hypotheses.json](threshold-hypotheses.json) was written in the runner image through
`ci/runner_image_records.py write` (504 s), after the review round added the X_i guard, and is bound in
`ci/runner_image_records.json`; every value equals the host run. `--check` reproduces it byte for byte on the
CPython 3.14.7 CI interpreter (gate `core-cataldo-threshold-hypotheses-replay`).

Run provenance: the first run used the producer at 6e22adb24 on the host interpreter; the retained record was
written at eb388c2ac, which adds the X_i guard and changes no computed value. `git diff 2c10236fe` leaves the
prediction text above unchanged.

Deviations from the prediction text:
- Check 2 names delta = 1e-4 and 2e-4. The producer also evaluates delta = 4e-4, so that two Richardson values exist
  and their difference gives a spread.
- Check 4 says "the same stencil". The control differentiates in s^2 by central differences about the real root,
  since the root sits away from the cut, while the threshold partials use forward differences from s^2 = 0. A unit
  test checks both stencils on a quadratic.

| Check | Prediction | Measured | Verdict |
|---|---|---|---|
| 1, H1: dD/ds^2 at (0, C*) | nonzero, spread below 1e-3 relative | 21495.81 (l_out 2000), 21495.70 (4000); spread over h 5.8e-6 and 4.9e-7, across l_out 4.9e-6 | pass |
| 2, H2: dD/dC at (0, C*) | nonzero, spread below 1e-3 relative | 5686.228 (2000), 5686.212 (4000); spread over delta 1.1e-6 and 2.6e-6, across l_out 2.9e-6 | pass |
| 3, sigma'(C*) = -(dD/dC) / (dD/ds^2) | within 0.003 of -0.2645 | -0.264527 (l_out 2000) and -0.264528 (4000), refinement spreads 1.8e-6 and 8.0e-7; minus the retained -0.264540: +1.2e-5 | pass |
| 4, control at the real root of C = 16/5 | implicit equals direct slope within 1e-3 | -0.2644309 against -0.2644302, relative 2.8e-6 | pass |
| 5, H4: N_fin of the threshold mode | in [-4.090, -4.076], variation below 1e-3 | -4.082931 (y0 1e-6, both l_out); throat-start control y0 1e-5: -4.082880; variation 5.0e-5 | pass |

Further measured values:
- D(0, C*) is -1.9e-6 (l_out 2000) and -8.7e-7 (4000), below 1e-6 of the stencil step's change in D, so the
  record's C* is a zero of D on this discretization; the imaginary part of D is zero on every stencil point.
- |X_i| / (|X_i| + |X_i'|) at the match is at least 0.937 on every evaluation, so D = W / X_i is well conditioned
  and its zeros on the stencil are the zeros of W.
- The spreads are refinement sensitivities over two Richardson levels and two outer radii, not error bounds; the
  coefficient of the h^(mu - 1) threshold term is not bounded by them.
- The threshold-mode norm lands at s^2 = -9.9e-11 (l_out 2000) and -4.4e-11 (4000) for y0 = 1e-6, the rows that
  carry H4. The y0 = 1e-5 rows land at +1.13e-6, the start bias that moves the root linearly in y0, and serve as
  throat-start controls: the box finite part of that nearby real mode differs by 5.0e-5. Its outer flux is zero (a real
  root), and its throat coefficient A is 16/9 to 4e-10.
- The implicit-function slope lies between the two retained estimates, -0.26454 (Re(s^2) over the last two
  tracked rows) and -0.26448 (the secant to the real root at 16/5), and differs from the first by 4.5e-5 to 4.7e-5 relative.

## Reading

- H1 and H2 hold on this discretization with margins of five to six orders over the numerical spread, so the
  implicit-function step of the threshold expansion applies at (0, C*), and sigma changes sign there.
- The slope sigma'(C*) from the two partials at the neutral root is the slope of Re(s^2) measured on the pair
  tracked from C = 10, to 4.7e-5 relative or better. This supports, without proving, that the tracked pair's real
  part continues the analytic part of the root branch through the real growing mode at C*. This is a new line of evidence for branch identity: the
  partials are evaluated at (0, C*) and use none of the tracked complex rows.
- H4 holds: the finite-part norm of the threshold mode is negative and continuous with its neighbors on both sides
  (-4.0815 at 105/32 and -4.1064 at 16/5). By step 5 of the expansion, K sin(pi mu) > 0, so the branch is the real
  growing mode below C* and a growing conjugate pair on the decaying sheet above it.
- Status of the four hypotheses: H1, H2 and H4 are checked numerically at (0, C*). H3 holds at first order in kappa
  (closed form against the record); its uniform remainder bound stays open. Branch identity is supported by two
  lines of evidence, the tracked rows and the partials at (0, C*). They use different evaluations but share the
  solver and its discretization, so they are correlated. Branch identity stays unproved, because the size of the
  neighborhood in which the implicit-function argument holds is not bounded.
- Open: the H3 remainder, uniqueness of the unstable even mode on [3.2, 10], odd perturbations with X'(0) != 0
  (they need another gauge), and a variational bound.

## Numeric identity

The record was written in the runner image on the compute workstation, an AMD Ryzen 9 7945HX (Zen 4, AVX-512),
whose OpenBLAS selects the SkylakeX core and whose numpy dispatches X86_V4. The byte replay holds on that identity.
On the Haswell path of the build host and the Zen 3 runners, the bytes differ. A run on the workstation with
`OPENBLAS_CORETYPE=Haswell` and numpy capped below X86_V4, a diagnostic and not a gate environment, moved 140 fields:
- dD/ds^2, dD/dC and the slopes moved by at most 2e-6 relative;
- the finite-part norms moved by at most 1e-8;
- the control mismatch moved from 2.8e-6 to 4.8e-7;
- every verdict held.

The refinement spreads move by up to a factor of 24 between the two paths, so they measure roundoff in D amplified by
the 1/h of the stencil, not truncation.

Post hoc consistency: the secant from C* to the real root at 16/5, -0.264475, equals within 4e-6 the mean of the two
endpoint slopes, -0.264479 (-0.264527 at C* and -0.264431 at 16/5). The trapezoid rule gives that agreement for a
slope that varies smoothly between the endpoints.

Evidence class: double-precision finite checks of one discretization (fourth-order Runge-Kutta at step 0.02,
match at l = 10), measured on the compute workstation. They are not proofs and do not bound discretization error
beyond the variation over outer radius and throat start reported above.
