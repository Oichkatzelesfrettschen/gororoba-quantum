# Zero-energy Wronskian and an enclosure of the neutral stiffness C*

Status: predictions, committed before the run of [threshold_wronskian.py](threshold_wronskian.py) that tests them. This
record serves item 5 of the successor row (the implicit-function neighborhood at C*) and item 1 (an error-bounded
count) as their first validated piece: an enclosure of the even problem from the throat to infinity, at s = 0.

## Mechanism

[outer-potential-exact.md](outer-potential-exact.md) found that the even equation in the areal variable rho = r - 1 is
u'' = Q u, with Q = s^2 (3 rho + 4) / (9 rho) + V_r(rho; C) rational in rho and quadratic in C. Its denominator is
D = 576 rho^2 (rho + 1)^2 (3 rho + 4)^2. That form holds on the whole half-line rho > 0, not only in the outer region:

- **Throat.** rho = 0 is a regular singular point, and rho^2 Q -> 2880 / 9216 = 5/16 there for every C and s. The
  indicial equation lambda (lambda - 1) = 5/16 gives lambda = -1/4 and 5/4. The even mode, analytic in y^2 = rho with
  X(0) != 0, is the lambda = -1/4 branch; the odd one, X ~ y^3, is the 5/4 branch. The exponents differ by 3/2, so
  no logarithm enters.
- **Infinity at s = 0.** Q = V_r, and rho^2 V_r is analytic in t = 1 / rho for |t| < 3/4, with value
  V_inf = (C^2 - 8 C + 384) / 64. The point at infinity is then regular singular, and the decaying solution is the
  convergent series rho^(1/2 - mu) sum c_n rho^-n, mu = sqrt(V_inf + 1/4). Its recursion denominator n (n + 2 mu) has
  no zero.
- **Wronskian.** W(C) = u_e u_d' - u_e' u_d is constant in rho, since the equation has no first-derivative term. It is
  real for real C and vanishes exactly when the zero-energy even solution that is regular at the throat decays at
  infinity: the neutral stiffness C*, where the real growing root s^2 passes through zero.

The script encloses W in ball arithmetic at 192 bits from three series:

1. the throat series at rho_a = 1/2;
2. a Taylor bridge at rho = 5/4, whose basis has Wronskian exactly 1, to rho_b = 2;
3. the infinity series at rho_b.

Each series gets a rigorous tail bound from a Cauchy majorant: |p_k| <= M R^-k, with M the maximum of |P| on
|z| = R in centered-form ball arithmetic. Once the recursion's denominator exceeds M, the scaled coefficients stop
growing (derivation in the script docstring). The Taylor coefficients of the rational functions come from exact
rational inverse series of the C-free denominators. Dividing in ball arithmetic instead widened the radii about
4.5-fold per term and lost every digit by order 100; that was found and fixed during development.

## Controls (in the script)

- **Junctions.** W at rho_a = 1/2 must overlap W at 3/5 (this tests the throat series against the bridge), and W at
  rho_b = 2 must overlap W at 9/4 (this tests the bridge against the infinity series).
- **Known-bad.** Adding 1e-6 to the throat coefficient a_1, or to the infinity coefficient c_1, must break the
  corresponding junction.
- **Independent integration (development, not retained).** An mpmath `odefun` integration at 30 digits, started from
  the throat series at rho = 1/2, matched the throat series at 3/5 and the bridge at 2 to 25 digits.

## Exploratory values seen before this commit

All at C = 16/5, during development and in the self-test: W = -0.026598189386835898270 with radius 1.2e-31, equal at
all four junction pairs, and each known-bad series moves W by about 1e-7 at its junction. No other C was evaluated.

## Predictions

| # | Quantity | Prediction | Counts against |
|---|---|---|---|
| Z1 | sign of W at C = 327/100 and 657/200, then bisection to width 1e-12 | the signs differ; the final bracket lies within 1e-5 of the solver's C* = 3.2770230 (continuation.json, threshold-hypotheses.md) | equal signs at the endpoints, an undecided sign, or a bracket farther than 1e-4 from 3.2770230 |
| Z2 | certified winding of W on the circle abs(C - C_b) = 1/20 in the complex C plane, C_b the bracket rounded to 1e-8 | exactly one zero: the zero is simple, so dW/dC != 0 at C* | any other count, or arcs that fail to separate from zero after 12 refinements |
| Z3 | junction controls at C = 16/5, the solver's C*, and 10 | all pass, with W radius below 1e-25 | a failed junction |

Reading rule: if Z1 to Z3 hold, then C* is enclosed to 1e-12 as the unique zero of the zero-energy Wronskian within
1/20 of it, and the zero is simple. That fixes the base point and the transversality in C that the implicit-function
argument of item 5 needs at s = 0. What it does not give is the s-dependence near s = 0. There kappa = s / sqrt(3)
enters through the Coulomb term s^2 (4/3) / (9 rho) and the irregular point at infinity, and the threshold expansion
(threshold-expansion.md) predicts a term kappa^(2 mu) that is not analytic. A bound uniform in kappa stays open. The
same throat series and bridge serve item 1 at complex s, where the Riccati enclosure of
[outer-tail-riccati.md](outer-tail-riccati.md) supplies the outer data.
