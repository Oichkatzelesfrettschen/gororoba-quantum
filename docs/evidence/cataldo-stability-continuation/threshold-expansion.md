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

## Results (computed after commit 39c9d0663, from continuation.json at 0624b30ab)

| Test | Prediction | Measured | Verdict |
|---|---|---|---|
| 1, N_fin of the real root at 16/5 | negative, in [-4.25, -3.95] | -4.10636 (y0 = 1e-5), -4.10641 (y0 = 1e-6) | pass |
| 2, R positive | every row | every row, 0.01436 at C = 7/2 down to 0.01076 at 105/32 | pass |
| 2, fit R0 + R1 k + R2 k^2 | R0 > 0, residual < 0.5% of R0 | R0 = 0.010331, R1 = 0.01234, R2 = 0.01768; residual 0.025% | pass |
| 2, change over the last three rows | below 3% | 4.3% | miss |
| 2, falsifier (last two rows) | drift below 10% | 2.4% | not triggered |
| 3, quadratic plus real-side term at 16/5 | within 1e-6 of 0.02037067, miss cut threefold | miss -5.7e-7 (linear line: +5.0e-6), cut 8.7-fold | pass |

The missed criterion of test 2 sets a threshold without estimating the size of the order-k correction. The fit gives
R1 / R0 = 1.19, so R changes by about 1.19 times the change in k, which is 0.045 over the last three rows, or 5
percent. That is the relative order-k correction the model predicts when the outer tail carries 1/l terms; a pure
order-k^2 correction would have stayed near 1 percent there. The tail measurement below confirms both 1/l terms.

Test 3 in detail: over the seven rows with C <= 3.35 a quadratic in C - C* gives Re(s^2) = -7.96e-9 - 0.264526 (C - C*)
- 0.000882 (C - C*)^2, and a cubic changes the value at 16/5 by 5.1e-7. With K = R0 / sin(pi mu) = 0.010454, the
real-side term K sigma^mu adds 7.49e-7 at sigma = 0.02037. Quadratic plus term: miss -5.7e-7; cubic plus term: miss
-6.9e-8; the cubic without the term misses by -8.2e-7. The amplitude fixed by Im(s^2) on the complex side, carried
through the branch point with the phase e^(i pi mu) set by the outgoing condition, closes the gap on the real side.

Consistency on values seen before this file (not tests):
- The Re(s^2) line crosses zero 1.0e-7 above C* (3.2770231 against 3.2770230).
- Pairwise log slopes approach mu(C*) = 2.4512 from above, extrapolating to 2.4449 (linear in k) and 2.4641
  (linear in k^2). An order-k correction makes the linear-in-k value the leading estimate.
- Re(s) at 105/32 over Re(s) at the rejected 82/25 point: 1.995 measured. The prediction is
  (k1 / k2)^(2 mu - 1) = 1.983, or 1.995 with the fitted order-k factor R(k1) / R(k2). The 82/25 value carries
  two digits (4.7e-9).

## Outer tail measured

The background coefficients from `cataldo_wormhole_stability._Shooting.at_nodes` were fitted on 300 < l < 3900
at l_out = 4000, on the compute workstation, at commit 39c9d0663. No mode was integrated. The fits are in powers
of 1/l.

| Closure | alpha | l^2 V | l gamma |
|---|---|---|---|
| stiff, C = 3.277023 | 0.33333330 + 0.22240 / l | 5.75988 + 21.63 / l | -5.1815 - 10.16 / l |
| stiff, C = 105/32 | 0.33333330 + 0.22240 / l | 5.75979 + 21.63 / l | -5.1805 - 10.15 / l |
| isotropic | 0.33333330 + 0.22240 / l | 6.00179 + 22.68 / l | -6.0009 - 11.78 / l |

- alpha_inf = 1/3 on every closure.
- alpha carries a 1/l term (relative 0.667 / l), and the potential carries a 1/l^3 term.
- The fitted V_inf sits 1.8e-3 above `tail_exact` on both laws, because the fit window is finite. The difference
  between the stiff law at C* and the isotropic law is -0.24190, against the closed form (C* - 4)^2 / 64 - 1/4 =
  -0.24183.
- k sqrt(alpha_inf) l_out runs from 281 at C = 7/2 to 38.6 at 105/32. Every compared row therefore sits far from
  the local branch point of the finite-l_out outer condition at s^2 = -2.38e-6.

## Derivation

1. Outer zero-energy solutions. With u'' = (kappa^2 (1 + a1 / l) + V_inf / l^2 + b3 / l^3 + ...) u,
   kappa^2 = alpha_inf s^2 and a1 = 0.667, the region l << 1/|kappa| has the zero-energy solutions
   phi_- ~ l^(-nu) and phi_+ ~ l^(nu + 1), each corrected by powers of 1/l. Logarithms enter only where two
   exponents differ by an integer, that is where 2 mu is an integer; 2 mu = 4.902.
2. Decaying solution. For the pure tail it is sqrt(l) K_mu(kappa l). At kappa l << 1 that equals
   A phi_- + B phi_+ with B / A = c_mu kappa^(2 mu) and c_mu = Gamma(-mu) / (Gamma(mu) 2^(2 mu)) (real, nonzero).
   First-order perturbation by kappa^2 a1 / l + b3 / l^3 gets its new contributions from l ~ 1/|kappa| and
   multiplies B / A by 1 + O(kappa). The near-field parts are kappa-independent corrections of phi_- and phi_+.
3. Matching. The inner even solution continues to Q(s^2, C) phi_+ + P(s^2, C) phi_- in the same region. Q and P
   are analytic, because the inner problem on a compact interval depends analytically on s^2 and C. The Wronskian
   gives W proportional to A [Q - P c_mu kappa^(2 mu) (1 + O(kappa))]. Its zeros are the zeros of the bracket, and
   W(s^2 = 0; C) = 0 is Q(0, C) = 0.
4. Continuation. The bracket is C^1 in (s^2, C) on the closed sheet Re(kappa) >= 0, because 2 mu > 2. Its
   s^2-derivative at (0, C*) equals dQ/ds^2, which is nonzero exactly when Re(s^2) has a finite slope in C there
   (measured -0.2645; this is a hypothesis of the theorem, not a derived fact). The implicit function theorem then
   gives one root curve s^2(C) near (0, C*), with s^2 = sigma(C) + K sigma^mu (1 + O(sigma^(1/2))) and
   sigma(C) = -0.2645 (C - C*) + O((C - C*)^2). For C < C*, sigma > 0, kappa is real and the root is the real
   growing mode. For C > C*, sigma < 0 and the root sits at kappa approaching i k sqrt(alpha_inf) from
   Re(kappa) > 0, where kappa^(2 mu) takes the phase e^(i pi mu). So Im(s^2) = K sin(pi mu) |sigma|^mu with
   sin(pi mu) = 0.988, and Re(s^2) moves by K cos(pi mu) |sigma|^mu, at most 1e-9 on the tracked rows.
5. Sign. K > 0 places the pair on the decaying sheet with Re(s) = Im(s^2) / (2 Im s) > 0, so the pair grows.
   K < 0 would leave no root there. The Lagrange identity Im(s^2) N_fin = outer flux fixes the sign. For the root
   with Im(s) > 0 the outgoing flux P Im(X' conj X) is negative. Hence Im(s^2) > 0 exactly when N_fin < 0, and
   N_fin is continuous through C*: -4.0732 at 33/10, -4.0815 at 105/32, -4.1064 on the real side at 16/5 (test 1).
   The threshold mode has a negative finite-part norm in the indefinite regularized form, so the branch is a
   growing mode on both sides of C* rather than a decaying resonance, which is what a positive norm would give.

## Status

- **Derived, conditionally.** Steps 1 to 5 prove that one root branch passes through s^2 = 0 at C* and turns from
  the real growing mode into a growing conjugate pair. The proof assumes three things:
  - the outer tail form, measured above;
  - a nonzero dQ/ds^2, measured through the finite slope of Re(s^2);
  - the order-kappa remainder of step 2, a first-order perturbation estimate that is not a bound.
- **Supported, not proved.** That the pair tracked from C = 10 is this branch inside the uniqueness neighborhood.
  Nothing in the record bounds the size of that neighborhood. The evidence is the three tests together with the
  phase-matched closure of test 3, and these share one decisive source, `continuation.json`.
- **Open.**
  - The coefficient R1 / R0 = 1.19 is not derived from a1 and b3.
  - The amplitude R0 has not been predicted from the threshold mode's tail amplitude and norm; that needs a
    zero-energy integration.
  - Uniqueness of the unstable even mode on [3.2, 10], odd modes in a gauge regular at the throat, and a
    variational bound all stay open.
