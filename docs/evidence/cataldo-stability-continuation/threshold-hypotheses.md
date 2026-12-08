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
