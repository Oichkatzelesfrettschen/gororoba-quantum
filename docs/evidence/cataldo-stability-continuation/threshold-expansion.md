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
| 2, R positive | every row | every row, 0.01438 at C = 7/2 down to 0.01076 at 105/32 | pass |
| 2, fit R0 + R1 k + R2 k^2 | R0 > 0, residual < 0.5% of R0 | R0 = 0.010331, R1 = 0.01234, R2 = 0.01768; residual 0.025% | pass |
| 2, change over the last three rows | below 3% | 4.3% | miss |
| 2, falsifier (last two rows) | drift below 10% | 2.4% | not triggered |
| 3, quadratic plus real-side term at 16/5 | within 1e-6 of 0.02037067, miss cut threefold | miss -5.7e-7 (linear line: +5.0e-6), cut 8.7-fold | pass |

Erratum to the prediction text, whose committed bytes stay as written:
- dmu/dC = (C - 4) / (64 mu) = -0.0046 at C*. The value -0.0023 there is off by a factor of two, and no test uses
  it.
- Its sentences calling dQ/ds^2 "measured" and running one implicit-function step through s^2 = 0 are superseded by
  step 4 (the half-sheet continuation) and hypothesis H1 below.

Evidence class: the test arithmetic and the outer-tail fit are session computations on values read from the
record. They are not retained records.

Test 1 shows that the real growing mode at 16/5 has a negative finite-part norm. The two complex-side values quoted
in the prediction (-4.0732, -4.0815) are box norms. They equal outer flux / Im(s^2) on [0, l_out], and with the
outer-flux term removed they are near zero (1.2e-4, 1.6e-4), because the whole-line regularized norm of a decaying
complex mode vanishes. Continuity of the norm through C* therefore holds only for the box norm in the wave zone
(step 5 below). It is supported by values on both sides; nothing computed it at C*.

On test 2, the threshold of the missed criterion was set without estimating the order-k correction. The relative
change of k over the last three rows is Delta k = 0.0331 (absolute), so R1 / R0 = 1.19 accounts for 3.9 percent and the k^2 term for most
of the rest. The coefficient was fitted after the miss, so this is a consistency fit, not a prediction.

Test 3 in detail:
- Over the seven rows with C <= 3.35, a quadratic in C - C* gives Re(s^2) = -7.96e-9 - 0.264526 (C - C*)
  - 0.000882 (C - C*)^2. A cubic changes the value at 16/5 by 5.1e-7.
- With K = R0 / sin(pi mu) = 0.010454, the leading real-side term K sigma^mu is 7.49e-7 at sigma = 0.02037.
- Misses at 16/5:

  | Fit | Analytic part only | Plus the leading term |
  |---|---|---|
  | quadratic | -1.3e-6 | -5.7e-7 |
  | cubic | -8.2e-7 | -6.9e-8 |

- Post-hoc variants, not tests, each applied to the fits above:
  - Removing the leading shift K cos(pi mu) |sigma|^mu from Re(s^2) before fitting changes these misses by at most
    2e-7.
  - The order-kappa factor that R1 / R0 implies, if it comes from g(kappa) alone, is 1 + 7.7 sqrt(sigma) = 2.10 on
    the real side. With it alone, the misses become +2.5e-7 (quadratic) and +7.6e-7 (cubic).
  - With both variants combined, the misses become +6.6e-8 (quadratic) and +7.3e-7 (cubic).
- So test 3 establishes that the Re(s^2) curve of the tracked pair, carried across C*, reaches the real growing
  root at 16/5 to within 1e-6, or 5e-5 relative. It does not resolve the size of the nonanalytic term, because the
  term (0.75e-6 to 1.6e-6) is as large as the spread between the fits.

Size of the leading Re(s^2) shift K cos(pi mu) |sigma|^mu along track 3:

| C | 105/32 | 263/80 | 527/160 | 33/10 | 3.35 | 7/2 |
|---|---|---|---|---|---|---|
| shift | 9.3e-11 | 8.6e-10 | 2.7e-9 | 5.9e-9 | 1.0e-7 | 1.6e-6 |

Consistency on values seen before this file (not tests):
- The Re(s^2) line crosses zero 1.4e-7 above C* (3.27702314 against 3.27702299).
- Pairwise log slopes approach mu(C*) = 2.4512 from above, extrapolating to 2.4449 (linear in k) and 2.4641
  (linear in k^2).
- Re(s) at 105/32 over Re(s) at each rejected 82/25 point: 1.994 and 1.999. The predicted ratio is
  (k1 / k2)^(2 mu - 1) = 1.983, or 1.995 with the fitted factor R(k1) / R(k2).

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
- Each fit has three terms (1, 1/l, 1/l^2).
- The fitted V_inf sits 1.8e-3 above `tail_exact` on both laws, because the fit window is finite. The difference
  between the stiff law at C* and the isotropic law is -0.24190, against the closed form (C* - 4)^2 / 64 - 1/4 =
  -0.24183.
- k sqrt(alpha_inf) l_out runs from 281 at C = 7/2 to 38.6 at 105/32. Every compared row therefore sits far from
  the local branch point of the finite-l_out outer condition at s^2 = -2.38e-6.

## Conditional asymptotic argument

1. **Outer zero-energy solutions.** Write u'' = (kappa^2 (1 + a1 / l) + V_inf / l^2 + b3 / l^3 + ...) u, with
   kappa^2 = alpha_inf s^2 and a1 = 0.667. In the region l << 1/|kappa| the zero-energy solutions are
   phi_- ~ l^(-nu) and phi_+ ~ l^(nu + 1), each corrected by powers of 1/l. Logarithms enter only where 2 mu is an
   integer; here 2 mu = 4.902.
2. **Decaying solution.** For the pure tail it is sqrt(l) K_mu(kappa l), which equals A phi_- + B phi_+ with
   B / A = c_mu kappa^(2 mu) and c_mu = Gamma(-mu) / (Gamma(mu) 2^(2 mu)). The a1 and b3 terms enter at
   l ~ 1/|kappa|. A scaling estimate makes them a factor g(kappa) = 1 + alpha_1 kappa + ..., with alpha_1 real.
   This is an assumption, not a bounded remainder.
   - The a1 term is Coulomb-like, and its Whittaker connection coefficient carries 1/Gamma(1/2 - mu - lambda) with
     lambda proportional to kappa.
   - That Gamma function has a pole 0.049 from 1/2 - mu(C*). A large alpha_1 and a small radius for the expansion
     in kappa are therefore plausible.
   - Projected on the complex side, alpha_1 gives R1 / R0 = alpha_1 sqrt(alpha_inf) cot(pi mu).
   - The fitted 1.19 would need alpha_1 sqrt(alpha_inf) = 7.7, which has not been derived.
3. **Matching.** The inner even solution continues to Q(s^2, C) phi_+ + P(s^2, C) phi_- in the same region. Q and P
   are analytic in (s^2, C), since the inner problem on a compact interval depends analytically on both. The
   Wronskian gives W proportional to A [Q - P c_mu kappa^(2 mu) g(kappa)], and W(s^2 = 0; C) = Q(0, C).
4. **Continuation, on each half-sheet.** On the decaying sheet Re(kappa) >= 0, the function kappa^(2 mu) takes the
   phase e^(+i pi mu) on the upper lip of s^2 < 0 and e^(-i pi mu) on the lower lip, so one implicit-function
   argument cannot cover the point (0, C*).
   - Let F+ be the bracket with (s^2)^mu continued from Im(s^2) > 0 across the negative axis. F+ is C^1 on an open
     neighborhood of (0, C*), because mu > 1.
   - Under H1 (dQ/ds^2 (0, C*) != 0), the implicit function theorem for F+ gives one root curve
     s^2 = sigma(C) + K e^(i pi mu) |sigma|^mu (1 + O(|sigma|^(1/2))) for C > C*, with
     sigma(C) = -(dQ/dC / dQ/ds^2)(C - C*) + O((C - C*)^2).
   - That root is a root of W exactly when it lies in Im(s^2) >= 0. The mirror function F- gives the conjugate.
   - For C < C* both reduce to one real root s^2 = sigma + K sigma^mu > 0, the real growing mode.
   - Under H2 (dQ/dC (0, C*) != 0), sigma changes sign at C*.
   - If K sin(pi mu) > 0, the branch is the real growing mode below C* and a conjugate pair on the decaying sheet
     above it. If K sin(pi mu) < 0, the roots of F+ and F- fall on the wrong lips and the decaying sheet near
     (0, C*) holds no root for C > C*.
5. **Sign.** On the box [0, L], the Lagrange identity reads Im(s^2) N_fin(L) = flux(L).
   - For the root with Im(s) > 0, the outgoing flux P Im(X' conj X) is negative. Every outer_flux in the record is
     negative.
   - In the wave zone 1/k << L << 1/Re(kappa), the flux is nearly independent of L. N_fin(L) tends to the
     finite-part norm of the threshold mode as C -> C*+, because the tail beyond 1/k adds a fraction of order
     k^(2 nu) L.
   - Hence Im(s^2) > 0, K sin(pi mu) > 0 and growth hold exactly when that threshold norm is negative (H4). The
     records sit in this regime: Re(kappa) l_out is about 1e-5 at 105/32.
   - With a positive threshold norm, the root would leave the decaying sheet, which is the behavior of an ordinary
     decaying resonance.

## Status

- **Conditional asymptotic argument.** Steps 1 to 5 show that one root branch passes through s^2 = 0 at C*, turning
  from the real growing mode into a growing conjugate pair, under these hypotheses:
  - H1, dQ/ds^2 (0, C*) != 0. Measured at (0, C*) in [threshold-hypotheses.md](threshold-hypotheses.md):
    21495.8 in the normalization of the log-derivative mismatch D. Before that check, the slope -0.26453 belonged
    to the tracked branch, whose identity is the question, and the secant from the bisected neutral root to the
    real root at 16/5, -0.26448, supported a finite slope without being a derivative.
  - H2, dQ/dC (0, C*) != 0. Measured there: 5686.2, a simple zero in C; the sign change of W(0; C) in the direct
    bisection showed only an odd-order zero.
  - H3, the outer tail form, measured above. Its order-kappa coefficient is derived in closed form below and
    matches the record; the remainder beyond first order is unbounded.
  - H4, a negative finite-part norm of the threshold mode. Computed at C* in threshold-hypotheses.md: -4.0829,
    continuous with the box norms at 105/32 and 33/10 and the real-root norm at 16/5.
- **Supported, not proved.** That the pair tracked from C = 10 is this branch. The support:
  - the threshold exponent mu;
  - the positive and smoothly converging Wigner ratio;
  - the Re(s) ratio;
  - the Re(s^2) curve, which reaches the real root at 16/5 within 1e-6.

  These checks share one decisive source, `continuation.json`. Nothing bounds the size of the uniqueness
  neighborhood.
- **Next discriminating checks.**
  - These need evaluations of W or of the threshold mode (route b), not new tracking. The first two items are
    evaluated in [threshold-hypotheses.md](threshold-hypotheses.md): H1, H2 and H4 hold there.
    - dW/ds^2 and dW/dC at (0, C*), for H1 and H2;
    - the box finite-part norm of the zero-energy mode at C* over two outer radii, for H4.
  - The closed-form order-kappa coefficient is now computed, in the section on it below. It matches the measured
    drift (1.210 against 1.19) with no free parameter.
  - A uniform remainder bound for H3 over the tracked rows needs the outer potential at 5 < l < 100, beyond the
    three-term tail fit. That is an outer integration, so it belongs with route b.
- **Open.** Uniqueness of the unstable even mode on [3.2, 10], odd modes in a gauge regular at the throat, and a
  variational bound.

## Order-kappa coefficient in closed form (added after the review round)

Each piece was derived on paper and then checked numerically with mpmath at 30 digits on the compute workstation.
That was session arithmetic; neither W nor a mode was evaluated.

**First-order formula.** Vary the parameters about f0 = sqrt(l) K_mu(kappa l) and r0 = sqrt(l) I_mu(kappa l),
whose Wronskian is -1.
- The perturbed decaying solution is f0 + f0 int_l r0 dV f0 - r0 int_l f0 dV f0.
- The first correction rescales f0 as a whole, so it changes A and B in the same proportion and cancels from B / A.
- Only the second correction survives: d ln(B/A) = (2 sin(pi mu) / pi) J, where J is the finite part of the
  integral of f0^2 dV.

**The three tail terms.**
- **1/l term of alpha** (dV = kappa^2 a1 / l): J = a1 kappa F(1), where F(s) is the Mellin transform of K_mu^2.
  - This gives alpha_1C = (a1 / 2) pi tan(pi mu) = 6.776 at a1 = 0.6672.
  - Whittaker's connection formula, with lambda = -a1 kappa / 2, gives the same value exactly through the
    reflection formula of the digamma function. The connection identity itself checks at one point to 3e-31.
  - This agreement also confirms the sign of the first-order formula.
- **Constant 1/l^3 term of V.** J is proportional to F(-1) = 0, because 1/Gamma((s + 1)/2) vanishes there.
  - So this term contributes nothing at order kappa.
  - A translated tail V_inf / (l - d)^2 confirms it: its decaying solution is the pure tail's, shifted.
- **Logarithmic term from proper distance.** The background has dl/dr = r / sqrt((r + 1/3)(r - 1))
  = 1 + 1/(3 r) + ..., so l = r + (1/3) ln r + const. (Checked: r (dl/dr - 1) = 0.333334 at r = 1e6.)
  - The leading V_inf / r^2 therefore carries (2 V_inf / 3) ln(l) / l^3 in proper distance.
  - Its J is (2 V_inf / 3) kappa F'(-1), with F'(-1) = pi^2 / (4 V_inf cos(pi mu)) = 2.8035 (checked by
    numerical differentiation).
  - This gives alpha_1L = (pi / 3) tan(pi mu) = 6.771.
  - The F(-1) = 0 above removes the ln(kappa) part, so no kappa ln(kappa) term appears.

**Prediction for the record.** alpha_1 sqrt(alpha_inf) = (pi / 2) sqrt(alpha_inf) (a1 + 2/3) tan(pi mu) = 7.82.
Projected on the complex side, R1 / R0 = (pi / 2) sqrt(alpha_inf) (a1 + 2/3) = 1.210, with no free parameter.

**Against the record.** Fitted R1 / R0 = 1.19; local slopes of R extrapolated to k = 0 give about 1.2. The closed
form was derived after 1.19 was known, so it is a zero-parameter consistency check, not a prediction. It removes the
missed drift criterion of test 2 as a loose end: the drift is the order-k term of the 1/l term of alpha together with
the log of proper distance.

**The fitted tail.** The l^2 V fit (5.760 + 21.63 / l - 1532 / l^2) absorbs that log into powers of 1/l. Its 21.63
is therefore not an asymptotic constant, and the large 1/l^2 coefficient is how the fit shows it.

**Effect on test 3.** The real-side factor at 16/5 is 1 + 7.82 sqrt(sigma) = 2.12, close to the post-hoc 2.10.
That point (kappa = 0.082, alpha_1 kappa = 1.1) lies where the expansion in kappa does not converge quickly. The
size of the nonanalytic term there therefore stays unresolved, as stated above.

**H3 now.** The order-kappa coefficient is derived and matches the record. A uniform remainder bound beyond first
order is still missing; it needs the outer potential at 5 < l < 100 in an outer-only connection computation, which is
an integration and so belongs with route b.
