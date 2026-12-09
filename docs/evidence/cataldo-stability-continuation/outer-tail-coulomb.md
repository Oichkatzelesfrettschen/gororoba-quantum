# Outer tail of the Cataldo stiffness law in the areal variable

Exploratory, session computation on the compute workstation at gororoba-quantum main `856366202`. Status: exact
structure of the outer equation, identified at 90 digits. The remainder bound of hypothesis H3 (successor step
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

In the l variable, alpha = (1/3)(1 + 1/(3 r))^2, and its own fit carries terms below 1e-39 past 1/r^2.

- **The energy term is exactly Coulomb in rho:** s^2 alpha_r = kappa^2 (1 + (4/3) / rho), with kappa^2 = s^2 / 3. This
  matches the identity alpha (dl/dr)^2 = (1/3)(r + 1/3)/(r - 1), which follows from the two closed forms above.
- **V_inf** = 5.75817 at C*, against (C* - 4)^2 / 64 + 23/4 = 5.758167 (`tail_exact`).
- **Every other term of the outer equation is independent of s^2:** delta V = V_r - V_inf / rho^2 = b3 / rho^3 + b4 / rho^4
  + ..., with b3 = -13.0518 and b4 = 24.715 at C*.
  - The ratio of successive coefficients is near -2. The series therefore converges only for rho above about 2.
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
- **The radius of the kappa expansion is set by the Gamma pole** 0.049 from 1/2 - mu, at |lambda| = 0.049, so |kappa| near
  0.074. The tracked rows reach k sqrt(alpha_inf) = 0.07 at C = 7/2. The exact Whittaker ratio replaces the series there.
- **The H3 remainder reduces to the effect of delta V**, a potential independent of kappa and of order rho^-3, on that ratio.
  - By the first-order formula of threshold-expansion.md, the b3 term contributes J proportional to F(-1) = 0 at
    order kappa.
  - The b4 term meets the pole of Gamma(s/2) at F(-2), so the first non-analytic correction beyond the Whittaker ratio is of
    order kappa^2 ln kappa. Its coefficient is b4 times the t^2 coefficient of the cross term of K_mu(t)^2.
  - That coefficient was not evaluated, and the second-order and higher terms of delta V are not bounded.

## Next check

Bound epsilon(kappa) in B / A = [Whittaker ratio] (1 + epsilon(kappa)) over the tracked kappa range by two pieces:

- the first-order integral of delta V against the Whittaker decaying solution, by quadrature on 5 < rho < 100 with the
  series above beyond;
- a Volterra bound on the rest, from a majorant |delta V| <= M / rho^3 on rho >= rho_0.

Write the predictions for epsilon at the tracked rows before the run. An enclosure in Arb (python-flint) closes item
H3 as a bound; a double-precision quadrature closes it as a measured value.

Evidence class: exact identities read from 90-digit finite evaluations (fits at nine radii), and the consequences
derived on paper. The symbolic series in sympy did not finish within 15 minutes, so the identities stand
identified, not derived symbolically.
