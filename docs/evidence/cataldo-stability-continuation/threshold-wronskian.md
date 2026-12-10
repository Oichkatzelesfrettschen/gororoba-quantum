# Zero-energy Wronskian and an enclosure of the neutral stiffness C*

Status: predictions, committed before the run of [threshold_wronskian.py](threshold_wronskian.py) that tests them;
results below them. This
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

## Results (run from `c1d22aff2`)

Run on the compute workstation, single process: 55 s wall, 73 MB peak, exit 0. Script sha256
`ced0078a9a576106fbf79f3a0a6f31589d2f90a9f1347b9b382aa41f7c421249`. Record
[threshold-wronskian.json](threshold-wronskian.json), sha256
`6d0cc6d4abdfa0a5cff744445490902248befba5703a71ffc9dba445a955e42a`; a second run wrote identical bytes.

| # | Prediction | Measured | Verdict |
|---|---|---|---|
| Z1 | signs differ at 327/100 and 657/200; bracket within 1e-5 of 3.2770230 | W < 0 below and W > 0 above; after 34 bisections C* in [3.2770223995432, 3.2770223995441] (width 8.7e-13), which is 6.0e-7 below the solver's value | pass |
| Z2 | exactly one zero in abs(C - C_b) < 1/20 | winding 1 (turns 1 +- 1.7e-28) over 116 certified arcs | pass |
| Z3 | junction controls pass at 16/5, 3.2770230 and 10, radius below 1e-25 | W = -0.0265982 (radius 1.2e-31), +2.0724e-7 (7.0e-32), +2.19230 (5.0e-30); every junction overlaps | pass |

### Reading

- C* = 3.27702239954 (to within 1e-12) is the unique zero of the zero-energy Wronskian within 1/20, and it is simple, so
  dW/dC != 0 there. Calling this zero the C* of the root branch, where the real growing root s^2 passes through zero,
  assumes that the decaying solution normalized as rho^(1/2 - mu) at fixed rho tends to its s = 0 limit as
  kappa -> 0 along the real axis, which holds for mu > 1 (here mu = 2.45). The 6.0e-7 agreement with the shooting
  solver supports that identification but does not prove it. This is a computer-assisted enclosure: ball arithmetic with Cauchy-majorant tails, finite in its
  operations and replayable. It is not a proof checked in a kernel.
- The shooting solver's C* = 3.2770230 sits 6.0e-7 above the exact value. That is the size of the solver's
  discretization error at the threshold (fourth-order Runge-Kutta, step 0.02, throat start y0 = 1e-5 or 1e-6). The
  W at the solver's value is +2.07e-7, on the stable side.
- Item 5: the base point and the transversality in C at s = 0 are enclosed. The neighborhood in s stays open. Near
  s = 0 the outer solution depends on kappa through an irregular singular point, and the threshold expansion carries a
  kappa^(2 mu) term with 2 mu = 4.90, so an implicit-function statement needs a bound uniform in kappa on the outer
  data. Neither this record nor the Riccati enclosure, whose anchor at fixed rho_1 loses its damping as Re kappa -> 0,
  supplies that bound.
- Item 1: the throat series and the bridge carry over to complex s unchanged. At rho = 0 the s^2 term enters rho^2 Q
  only at order rho, and the exponents stay -1/4 and 5/4. They supply u_e with rigorous bounds, and the Riccati
  enclosure supplies u_d' / u_d. The matching function u_e L_d - u_e' then has a pole only where u_d vanishes at the
  match radius. An energy identity on [rho_m, infinity) excludes such a zero for Re s > 0 wherever V_r >= 0 there. With
  that, a certified winding on the contour, built the way Z2 is built here, counts the even modes.

## Predictions for the corrected replay (committed before it)

Two review readers (codex gpt-6.2-sol high and agy Neon high) found that the tails were formed in binary64, where
q^(N+1) underflows to zero at the admitted N_MAX, that the centered-form radius summed in round-to-nearest, and that
the record serialized double midpoints beside ball radii. The corrected script forms every tail, radius and scaled
maximum in ball arithmetic from exact q, r and R; records outward endpoints; runs the arcs and endpoints through
parallel.py; and adds a real exclusion around the disk.

| # | Quantity | Prediction | Counts against |
|---|---|---|---|
| Z1' to Z3' | the replay of Z1 to Z3 under the corrected script | the same bracket endpoints, 5629881613719/1717986918400 and 11259763227441/3435973836800, winding 1, every junction passing | any change of the bracket, the count, or a junction |
| Z4 | real C balls on [16/5, 13/4], where W must be negative, and on [33/10, 10], where W must be positive, bisected to depth at most 16 | every ball decides with the stated sign, with fewer than 2000 balls in all | a ball with the opposite sign, or a ball undecided at depth 16 |

Reading rule: Z2' and Z4 together leave exactly one real zero of W(0; C) on [16/5, 10], since the disk of Z2 covers
[13/4, 33/10].
