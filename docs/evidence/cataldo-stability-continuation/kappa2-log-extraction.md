# Numerical extraction of the kappa^2 ln kappa coefficient of ln(B/A)

Status: predictions, committed before the run that tests them. The method control (control 0 below) ran first; it
tests the solver against the exact Whittaker ratio and carries no information about the coefficients under test.

## Question

[outer-tail-coulomb.md](outer-tail-coulomb.md) gives two paper derivations of the kappa^2 ln kappa coefficient gamma of
ln(B/A) on the outer tail u'' = [k^2 (1 + a/rho) + (mu^2 - 1/4)/rho^2 + b3/rho^3 + b4/rho^4] u. They agree on the b4
and a b3 terms (one of them only after a normalization fixed by the b4 term) and disagree on the b3^2 term:

- red-team review: gamma = -b4 / (2 mu (mu^2 - 1)) - 2 a b3 / (mu (4 mu^2 - 1)) + 3 b3^2 / (2 mu (mu^2 - 1)(4 mu^2 - 1));
- near-zone resonance count: the same with (1 + 2 mu^2) in place of 3 in the b3^2 term.

At C* the two totals are +0.514 and +3.531.

## Method

[kappa2_log_extraction.py](kappa2_log_extraction.py), mpmath at 40 digits on the compute workstation.

- **Outgoing solution.** At k = i q the solution f ~ exp(-i q rho) rho^sigma (sigma = -k a / 2) starts from its
  asymptotic series at rho = 60 / q and is integrated inward to rho0 = 5 by Taylor steps of the polynomial form
  rho^4 u'' = Q(rho) u.
- **Wronskian identity.** f = A phi_- + B phi_+, with phi_+- the exact zero-energy solutions rho^(1/2 +- mu)(1 + c1 / rho
  + ...) (a convergent series in 1 / rho). The Wronskian of f and its conjugate is 2 i q, and that of phi_- and phi_+ is
  2 mu, so Im(B/A) = -q / (2 mu |A|^2). The amplitude A is the dominant coefficient, read from W(f, phi_+) at rho0.
- **Why Im isolates the log term.** Reading A at a finite radius changes B/A by real factors analytic in k^2, which at
  k = i q change no q^2 ln q coefficient. With ln(B/A) = 2 mu ln k + const + e1 k + gamma k^2 ln k + e2 k^2 + ..., the
  ratio R(q) = |A_0|^2 / |A|^2 against the same equation with b3 = b4 = 0 satisfies
  R - 1 = cot(pi mu) e1 q - gamma q^2 ln q + O(q^2).
- **Fit.** Least squares of R - 1 on q, q^2 ln q, q^2, q^3 ln q, q^3, q^4 ln^2 q, q^4 ln q, q^4 and q^(2 mu + 2), at 40
  points with log10 q evenly spaced on [-4, -2] (primary fit, `full9_from_1e-4`). The variants drop q^(2 mu + 2)
  (`full8`), keep six terms (`short6`), or start at q = 10^-3.5. The spread over the six variants is the fit
  uncertainty.

## Control 0 (method, run before this commit)

With b3 = b4 = 0, the ratio of the Wronskian Im(B/A) to the exact Whittaker Im(B/A) is fitted at 14 points. The fit
should leave only an even analytic factor. Measured q and q^2 ln q coefficients:

| mu | a | c_q | c_(q^2 ln q) | residual |
|---|---|---|---|---|
| 2.4511563 (C*) | 0 | -2.5e-18 | -5.2e-15 | 4.4e-22 |
| 2.4511563 (C*) | 4/3 | 1.2e-16 | 2.6e-13 | 2.1e-20 |
| 1.7 | 0 | -1.3e-14 | -3.0e-11 | 2.1e-18 |
| 1.7 | 4/3 | -2.9e-13 | -6.8e-10 | 4.3e-17 |

The first version of the control demanded exact equality and failed at 8e-7: the finite-radius factor was missing from
it, not from the solver. A second version left c_(q^2 ln q) at 2e-11 until the basis took q^(2 mu + 2), the
order of that factor's mixing with the non-analytic part; the coefficient then fell to 5e-15. The residuals at
mu = 1.7 come from the next mixing order, q^(4 mu). They sit eight orders below the smallest predicted gamma.

## Predictions

Cases on both mu = mu(C*) = 2.4511563 and mu = 1.7, with b3 = +-1 and b4 = 1 as units. By dimension, gamma is a
homogeneous quadratic in (a, b3, b4^(1/2)), so the unit cases fix each coefficient.

| # | Case | Quantity | Prediction at C* | Prediction at mu = 1.7 | Counts against |
|---|---|---|---|---|---|
| P1 | b4 = 1, a = b3 = 0 (calibration) | gamma | -0.0407305 | -0.155618 | a miss above 2 percent, or the opposite sign, at either mu |
| P2 | b3 = +-1, a = 0 | c_q | 0 (F(-1) = 0) | 0 | abs(c_q) above 1e-4 |
| P3 | b3 = +-1, a = 0 | gamma, red team (K = 3) | 0.00530514 | 0.0442096 | see verdict rule |
| P3 | b3 = +-1, a = 0 | gamma, near zone (K = 1 + 2 mu^2) | 0.0230178 | 0.0999137 | see verdict rule |
| P4 | a = 4/3, b3 = +-1 | (gamma(+1) - gamma(-1)) / 2 | -0.0472339 | -0.148544 | a miss above 2 percent |
| P5 | a = 4/3, b3 = +-1 | (gamma(+1) + gamma(-1)) / 2 minus the P3 value | 0 | 0 | above 1 percent of the P3 value |

Verdict rules:

- P1 calibrates the run. A P1 miss stops the verdict on P2 to P5, and the run reports a method failure.
- P3: the formula within 2 percent of the measured gamma at both mu survives, and the other is refuted. If neither is
  within 5 percent at both mu, both are refuted, and the run reports K_eff = gamma 2 mu (mu^2 - 1)(4 mu^2 - 1).
- A verdict needs a fit spread under 1 percent of the measured gamma. A larger spread reports the case as unresolved.
- P5 tests the absence of an a^2 ln term and of an a b3^2 cross term, both excluded by dimension at this order.
