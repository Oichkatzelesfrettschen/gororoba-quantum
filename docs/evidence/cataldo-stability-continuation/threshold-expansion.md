# Threshold expansion of the Cataldo stiffness pair: predictions

Written and committed before the checks below were computed. Every input is a value already retained in
`continuation.json` (gororoba-quantum main, 0624b30ab); no new integration enters a test.

## Model

At large proper distance l the even reduced equation, after the Liouville substitution
X = u exp(-int gamma / 2), reads u'' = (alpha s^2 + V(l)) u with alpha -> alpha_inf (1/3 at omega = 3) and
l^2 V -> V_inf(C) = 23/4 + (C - 4)^2 / 64 (`tail_exact`). With nu (nu + 1) = V_inf and mu = nu + 1/2,
mu(C) = sqrt(6 + (C - 4)^2 / 64), so mu(C*) = 2.451156 at the neutral root C* = 3.2770230 and dmu/dC = -0.0023.

Claim to derive: the matching function near (s^2, C) = (0, C*) has the form
W = Q(s^2, C) - P(s^2, C) kappa^(2 mu) g(kappa), kappa = sqrt(alpha_inf) s with Re(kappa) > 0, where Q and P come
from the inner problem and g(kappa) = g0 (1 + O(kappa)) collects the outer zero-energy amplitude ratio. A 1/l
correction to alpha or a 1/l^3 correction to V makes the leading correction to g of relative order kappa; without
them it is of order kappa^2. Since mu > 1 and dQ/ds^2 is nonzero at (0, C*) (measured: Re(s^2) has the finite
slope -0.2645 per unit C), one root branch passes through s^2 = 0: real and positive for C < C*, a conjugate
pair with Im(s^2) = R0 k^(2 mu) (1 + O(k)) for C > C*, k^2 = -Re(s^2).

Sign: the Lagrange identity of the record, Im(s^2) N_fin = outer flux, with the outgoing flux negative for the
root with Im(s) > 0, gives Im(s^2) > 0 (so Re(s) > 0, growth) exactly when the finite-part norm N_fin of the
threshold mode is negative.

## Tests (fresh: these quantities were not computed before this file was committed)

1. Finite-part norm across the threshold. The real growing root at C = 16/5 has N_fin < 0 (`regularized_norm`,
   closure stiff:16/5), continuous with the complex-side values (-4.0732 at 33/10, -4.0815 at 105/32), within
   [-4.25, -3.95] at both throat starts. Against: N_fin >= 0, or a value outside that band.
2. Wigner ratio. R = Im(s^2) / k^(2 mu(C)) on the track-3 rows with C <= 7/2 is positive at every row and its
   relative change over the last three rows is below 3 percent; a fit R = R0 + R1 k + R2 k^2 over those rows gives
   R0 > 0 with a residual below 0.5 percent of R0. Against: a sign change, or R drifting by more than 10 percent
   between the last two rows.
3. Continuation to the real root. A quadratic fit of Re(s^2) in C over the track-3 rows with C <= 3.35, carried
   to C = 16/5, plus the real-side term (R0 / sin(pi mu)) sigma^mu, lands within max(1e-6, |quadratic - cubic|)
   of the retained real root 0.02037067 and reduces the linear-line miss (5.0e-6) by at least a factor of three.
   Against: a miss above 2e-6, or no reduction.

Consistency checks on values already seen (not tests): the zero crossing of the Re(s^2) line against C*; the
pairwise log slopes against mu(C*); the ratio of Re(s) at 105/32 and 82/25 against (k1/k2)^(2 mu - 1).
