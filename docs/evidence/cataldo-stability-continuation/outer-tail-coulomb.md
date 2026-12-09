# Outer tail of the Cataldo stiffness law in the areal variable

Exploratory, session computation on the compute workstation at gororoba-quantum main `856366202`. Status: the energy
term of the outer equation is exact (symbolic), and the rest of the potential is identified at 90 digits. The remainder bound of hypothesis H3 (successor step
`even-branch-count-and-identity`) starts from it, and no bound is claimed here.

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
| alpha_r | 1/3 + (4/9) / rho, next terms below 1e-38 | 1/3 + (4/9) / rho, next terms below 1e-38 |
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
    radius of convergence. The metric factors are singular at rho = -1 and rho = -4/3, which bounds it by 4/3.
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
  (2 kappa)^(2 mu) (DLMF 13.14.33).
  - The Gamma function 0.049 from a pole, Gamma(1/2 - mu - lambda) at 1/2 - mu = -1.9512, sits in the denominator.
    It gives B / A a simple zero at lambda = 0.048844, kappa = -0.073266, and makes alpha_1 large through tan(pi mu).
    Step 2 of threshold-expansion.md read it as a pole that makes the radius small. The radius is small only for ln g.
  - The series of g(kappa) itself converges out to the numerator pole at lambda = 1/2 + mu, |kappa| = 4.4267.
  - The series of ln g, which the first-order formula expands, converges only for |kappa| < 0.07327.
  - The tracked rows reach |kappa| = sqrt(|s^2| / 3) = 0.140 at C = 7/2 (Re(s^2) = -0.0590 in continuation.json), beyond
    that radius. There the exact ratio applies and the ln g series does not.
- **The H3 remainder reduces to the effect of delta V**, a potential independent of kappa and of order rho^-3, on that ratio.
  - By the first-order formula of threshold-expansion.md, the b3 term contributes J proportional to F(-1) = 0 at
    order kappa.
  - The b4 term meets the pole of Gamma(s/2) at F(-2), which gives a term of order kappa^2 ln kappa at first order
    about the pure Bessel tail. Two other contributions enter at the same order: b3 at first order against the
    Coulomb-distorted solution, and b3 at second order.
  - The red-team review of this note derived the kappa^2 ln kappa coefficient of ln(B/A) as
    -b4 / (2 mu (mu^2 - 1)) - 2 a b3 / (mu (4 mu^2 - 1)) + 3 b3^2 / (2 mu (mu^2 - 1)(4 mu^2 - 1)).
    At C* its three terms are -1.007, +0.616 and +0.904, which sum to +0.514. That derivation is unverified here and is
    the first item of the next check.
  - Higher orders of delta V are not bounded.

## Next check

Bound epsilon(kappa) in B / A = [Whittaker ratio] (1 + epsilon(kappa)) over the tracked kappa range by two pieces:

- the first-order integral of delta V against the Whittaker decaying solution, by quadrature on 5 < rho < 100 with the
  series above beyond;
- a Volterra bound on the rest, from a majorant |delta V| <= M / rho^3 on rho >= rho_0.

Write the predictions for epsilon at the tracked rows before the run, including the kappa^2 ln kappa coefficient
above. An enclosure in Arb (python-flint) closes item
H3 as a bound; a double-precision quadrature closes it as a measured value.

Evidence class: the energy term is a symbolic identity, and the coefficients of V_r are 90-digit finite evaluations
fitted at nine radii. The consequences are derived on paper. A full symbolic series of V_r in sympy did not finish within
15 minutes, so its coefficients stand identified, not derived symbolically.
