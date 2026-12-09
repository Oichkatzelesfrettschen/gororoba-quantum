# Outer tail of the Cataldo stiffness law in the areal variable

Exploratory, session computation on the compute workstation at gororoba-quantum main `856366202`. Status: the energy
term of the outer equation is exact (symbolic), and the rest of the potential is identified at 90 digits. The remainder bound of hypothesis H3 (the check of the outer-tail remainder in the casimir-like-wormholes plan) starts from it, and no bound is claimed here.

## Change of variable

The shooting solver integrates X'' + gamma X' = (s^2 alpha - beta) X in proper distance l
(`scripts/cataldo_wormhole_stability.py`, `_Shooting`). In the areal radius r = 1 + y^2 (throat at r = 1) the same
equation reads X_rr + gamma_r X_r = (s^2 alpha_r - beta_r) X with

- alpha_r = alpha (dl/dr)^2, beta_r = beta (dl/dr)^2, gamma_r = gamma dl/dr - (d^2 l/dr^2) / (dl/dr);
- dl/dr = r / sqrt((r + 1/3)(r - 1)), the background measure of [threshold-expansion.md](threshold-expansion.md).

The Liouville form in r is u'' = (s^2 alpha_r + V_r) u, with V_r = -beta_r + gamma_r^2 / 4 + gamma_r' / 2.

## Result

Write rho = r - 1. Each coefficient was evaluated with mpmath at 90 digits from the solver's own symbolic reduction
(`generic_reduction`, `_background_substitution`) at nine radii, rho = 1e7 to 1e11. A fit in powers of 1/rho gives:

| Quantity | Fit, isotropic closure | Fit, stiff C = 3.277023 |
|---|---|---|
| alpha_r | 1/3 + (4/9) / rho (symbolic identity below) | 1/3 + (4/9) / rho (symbolic identity below) |
| rho^2 V_r | 6 - 13.4444 / rho + 24.864 / rho^2 - 41.58 / rho^3 | 5.75817 - 13.0518 / rho + 24.715 / rho^2 - 42.20 / rho^3 |

In the l variable, alpha = (1/3)(1 + 1/(3 r))^2 exactly. `sympy.simplify` of the difference from the solver's
reduction returns 0 for the isotropic closure and for stiff C = 3277023/1000000 and C = 10, in 5 s; the fits above
agree.

- **The energy term is exactly Coulomb in rho:** s^2 alpha_r = kappa^2 (1 + (4/3) / rho), with kappa^2 = s^2 / 3. It
  follows from the symbolic alpha and from dl/dr, since alpha (dl/dr)^2 = (1/3)(r + 1/3)/(r - 1).
- **V_inf** = 5.75817 at C*, against (C* - 4)^2 / 64 + 23/4 = 5.758167 (`tail_exact`).
- **Every other term of the outer equation is independent of s^2:** delta V = V_r - V_inf / rho^2 = b3 / rho^3 + b4 / rho^4
  + ..., with b3 = -13.0518 and b4 = 24.715 at C*.
  - The three ratios of successive fitted coefficients are -2.27, -1.89 and -1.71. Four terms do not fix the
    radius of convergence.
  - rho^2 V_r reads 3.88, 4.66, 5.51 and 5.63 at rho = 5, 10, 50 and 100.

## Consequences for H3

- **The decaying outer solution of s^2 alpha_r + V_inf / rho^2 is an exact Whittaker function** W_(lambda, mu)(2 kappa rho), with lambda =
  -(2/3) kappa. Its connection coefficient B / A is a closed-form ratio of Gamma functions in kappa, valid for every
  kappa on the decaying sheet, with no expansion. The order-kappa factor g(kappa) = 1 + alpha_1 kappa + ... of
  [threshold-expansion.md](threshold-expansion.md) is the first term of that ratio's expansion.
- **The two order-kappa pieces derived there combine into one Coulomb term.** These are the 1/l term of alpha and the log of
  proper distance: (1/3) pi tan(pi mu) + (pi/3) tan(pi mu) = (a/2) pi tan(pi mu) with a = 4/3. With a = 4/3 exactly, the
  ratio of the Wigner coefficients is R1 / R0 = (pi/2) sqrt(1/3)(4/3) = 1.2092. The earlier 1.210 used the fitted
  a1 = 0.6672, and the fit to the tracked rows gives 1.19.
- **The Whittaker ratio is** B / A = (Gamma(-2 mu) / Gamma(2 mu)) (Gamma(1/2 + mu - lambda) / Gamma(1/2 - mu - lambda))
  (2 kappa)^(2 mu), from the connection of W_(lambda, mu) to M_(lambda, +-mu). The Results section checks it with
  mpmath and checks that it reduces to c_mu kappa^(2 mu) at lambda = 0.
  - The Gamma function 0.049 from a pole, Gamma(1/2 - mu - lambda) at 1/2 - mu = -1.9512, sits in the denominator.
    It gives B / A a simple zero at lambda = 0.048844, kappa = -0.073266, and makes alpha_1 large through tan(pi mu).
    Step 2 of threshold-expansion.md read it as a pole that makes the radius small. The radius is small only for ln g.
  - The series of g(kappa) itself converges out to the numerator pole at lambda = 1/2 + mu, |kappa| = 4.4267.
  - The series of ln g, which the first-order formula expands, converges only for |kappa| < 0.07327.
  - |kappa| = sqrt(|s^2| / 3) on the tracked branch is 0.140 at C = 7/2 (Re(s^2) = -0.0590 in continuation.json),
    0.253 at C = 4 and 0.745 at C = 10, so every row above about C = 3.37 lies beyond that radius. There the exact ratio
    applies and the ln g series does not.
- **The H3 remainder reduces to the effect of delta V**, a potential independent of kappa and of order rho^-3, on that ratio.
  - By the first-order formula of threshold-expansion.md, the b3 term contributes J proportional to F(-1) = 0 at
    order kappa.
  - The b4 term meets the pole of Gamma(s/2) at F(-2), which gives a term of order kappa^2 ln kappa at first order
    about the pure Bessel tail. Two other contributions enter at the same order: b3 at first order against the
    Coulomb-distorted solution, and b3 at second order.
  - The red-team review of this note derived the kappa^2 ln kappa coefficient of ln(B/A) as
    -b4 / (2 mu (mu^2 - 1)) - 2 a b3 / (mu (4 mu^2 - 1)) + 3 b3^2 / (2 mu (mu^2 - 1)(4 mu^2 - 1)).
    At C* its three terms are -1.007, +0.616 and +0.904, which sum to +0.514.
  - The b4 term checks on paper: the t^2 coefficient of the cross term of K_mu(t)^2 is -pi / (4 mu (1 - mu^2) sin(pi mu)),
    and the first-order formula turns it into -b4 / (2 mu (mu^2 - 1)) kappa^2 ln kappa. The two b3 terms are unverified
    and are the first item of the next check.
  - Higher orders of delta V are not bounded.

## Next check

Bound epsilon(kappa) in B / A = [Whittaker ratio] (1 + epsilon(kappa)) for |kappa| up to 0.745 (C = 10) by two pieces:

- the first-order integral of delta V against the Whittaker decaying solution, by quadrature on 5 < rho < 100 with the
  series above beyond;
- a Volterra bound on the rest, from a majorant |delta V| <= M / rho^3 on rho >= rho_0.

Write the predictions for epsilon at the tracked rows before the run, including the kappa^2 ln kappa coefficient
above. An enclosure in Arb (python-flint) closes item
H3 as a bound; a double-precision quadrature closes it as a measured value.

Evidence class: the energy term is a symbolic identity, and the coefficients of V_r are 90-digit finite evaluations
fitted at nine radii. The consequences are derived on paper. A full symbolic series of V_r in sympy did not finish within
15 minutes, so its coefficients stand identified, not derived symbolically.

## Post-hoc check against the Wigner ratio: predictions

Written and committed before the computation. The inputs have been seen, so this is a post-hoc check, not a test.

On the decaying sheet, the root condition with the exact ratio and nothing else gives
Im(s^2) proportional to k^(2 mu) Im[e^(i pi mu) G(i q)], with:
- q = k / sqrt(3) and k^2 = -Re(s^2);
- G(kappa) = [Gamma(1/2 + mu - lambda) / Gamma(1/2 - mu - lambda)] / [Gamma(1/2 + mu) / Gamma(1/2 - mu)];
- lambda = -(2/3) kappa.

So R(C) / R0 = Im[e^(i pi mu) G(i q)] / sin(pi mu), with mu = mu(C). The analytic O(k^2) parts of Q and P and the
effect of delta V are left out.

Inputs: the track-3 rows of continuation.json with C <= 7/2, R = Im(s^2) / k^(2 mu(C)) as in threshold-expansion.md
test 2, and R0 = 0.010331 from its fit.

Each quantity, its prediction and what counts against it:
1. **Connection formula.** mpmath `whitw` at a complex point equals the stated combination of `whitm` to 1e-25, and
   the ratio at lambda = 0 equals c_mu kappa^(2 mu). Against: a mismatch above 1e-20.
2. **Ratio at C = 7/2.** Predicted R / R0 = 1.39 within 5 percent; the measured value is 0.01438 / 0.010331 = 1.392.
   Against: a miss above 10 percent. That would mean the O(k^2) analytic terms or delta V are not small there, and
   "reduces to" above would narrow to first order.
3. **Shape over the rows.** The predicted R(C) / R(105/32) follows the measured ratio at every row within 3 percent.
   Against: a miss above 6 percent at any row.

## Post-hoc check: results (computed after commit 5a0f2d417)

Session computation with mpmath at 40 digits on the compute workstation, reading continuation.json at main. The
script was not retained.

| Check | Prediction | Measured | Verdict |
|---|---|---|---|
| 1, connection formula | whitw equals the combination to 1e-25; c_mu kappa^(2 mu) at lambda = 0 | 1.5e-41 relative; ratio 1.0 to 20 digits | pass |
| 2, R / R0 at C = 7/2 | 1.39 within 5 percent | 1.3368 predicted against 1.3915 measured, -3.9 percent (first order alone: 1.2938, -7.0 percent) | pass |
| 3, R(C) / R(105/32) at every row | within 3 percent | within 3 percent through C = 137/40; -3.1 percent at 69/20 and -3.9 percent at 7/2 | miss (below the 6 percent falsifier) |

Selected rows of R / R0 (k^2 = -Re(s^2)):

| C | k | measured | exact Whittaker ratio | first order |
|---|---|---|---|---|
| 105/32 | 0.0334 | 1.0418 | 1.0412 | 1.0404 |
| 33/10 | 0.0780 | 1.1037 | 1.0985 | 1.0943 |
| 67/20 | 0.1390 | 1.1991 | 1.1816 | 1.1680 |
| 17/5 | 0.1804 | 1.2710 | 1.2414 | 1.2181 |
| 7/2 | 0.2430 | 1.3915 | 1.3368 | 1.2938 |

Reading:
- The exact ratio moves the prediction toward the record at every row. At 7/2 it closes 44 percent of the gap that
  the first-order factor leaves (1.2938 to 1.3368 against 1.3915).
- The remaining shape miss grows as k^2: -0.73 k^2 at 67/20 and -0.66 k^2 at 7/2. That is the order of the terms the
  check leaves out: the analytic O(k^2) parts of Q and P, and the kappa^2 ln kappa effect of delta V. The check does
  not separate the two.
- The statement above that the H3 remainder "reduces to" delta V therefore holds for the outer factor alone. In the
  Wigner ratio the residual is about -0.7 k^2 and its source is not resolved; the bound on epsilon(kappa) and an
  evaluation of the analytic O(k^2) terms are the next checks.

## Cross-check of the kappa^2 ln kappa coefficient (paper, after the review)

This is an independent derivation from the near-zone side. The zero-energy solutions of rho^-2 V_inf + b3 / rho^3 + b4 / rho^4
are the series rho^p (1 + c1 / rho + c2 / rho^2 + ...), with n (n - (2p - 1)) c_n = b3 c_(n-1) + b4 c_(n-2) for each
exponent p in {-nu, nu + 1}. Applying kappa^2 (1 + a / rho) to them is resonant at n = 2, which gives rho^p ln rho terms
with amplitude kappa^2 (c2 + a c1) / (2p - 1). Matching ln rho = ln(kappa rho) - ln kappa then gives a kappa^2 ln kappa term in
ln(B/A).

| Term | Red-team coefficient | Near-zone resonance | At C* |
|---|---|---|---|
| b4 | -b4 / (2 mu (mu^2 - 1)) | the same, after one overall factor of -2 | -1.007 |
| a b3 | -2 a b3 / (mu (4 mu^2 - 1)) | the same, with that factor | +0.616 |
| b3^2 | 3 b3^2 / (2 mu (mu^2 - 1)(4 mu^2 - 1)) | (1 + 2 mu^2) b3^2 / (2 mu (mu^2 - 1)(4 mu^2 - 1)) | +0.904 against +3.921 |

- **Normalization:** the near-zone count leaves out the far-zone side of the matching. Its overall factor of -2 is set
  by the b4 term, which the Mellin residue checks independently. So the agreement on the a b3 term holds only up to that
  normalization.
- **Disagreement:** the b3^2 terms differ, 3 against 1 + 2 mu^2. That moves the total coefficient from +0.514 to +3.531.
  The far zone may carry a second-order b3 piece that the near-zone count misses, and nothing here decides which
  coefficient is right.
- **Decisive check:** a numerical extraction of ln(B/A) for the potential with b4 = 0 at several small kappa, with its
  predictions committed first.
- **Decided** in [kappa2-log-extraction.md](kappa2-log-extraction.md): the red-team coefficient holds in all three terms,
  to six digits at mu(C*) and mu = 1.7, and the near-zone b3^2 term is refuted.
