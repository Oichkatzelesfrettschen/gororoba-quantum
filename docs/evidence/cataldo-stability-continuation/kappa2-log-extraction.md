# Numerical extraction of the kappa^2 ln kappa coefficient of ln(B/A)

Status: predictions committed in `fe6d41a4a` before the run; results below. Every prediction passes on the second run. The method control (control 0 below) ran first; it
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
- P5 tests the absence of an a^2 ln term and of an a b3^2 cross term, both excluded by dimension at this order.## Results (run after commit fe6d41a4a)

### First run: calibration failed, cause found

The first run, from `fe6d41a4a`, returned gamma = 20.4 at C* and -105 at mu = 1.7 for the b4 calibration (P1). The
fit residual was 5e-8 against 2e-17 for the b3 cases, and the six fit variants spread from 1.2 to 20. By the verdict
rule above, that run gives no verdict. An exploratory scan of R - 1 against q showed a constant offset as q -> 0
(-2.1e-7 at C*, +9.2e-7 at mu = 1.7). The cause is in the script: with b3 = 0 every odd coefficient of the zero-energy
series is zero, and its loop stopped at the first zero term, truncating phi_+ at c_4. Commit `2d974d16a` ends the series
on four consecutive small terms. The b3 series has no zero coefficient, so the b3 cases of the first run match the
second to every printed digit.

### Second run, from `b0ee37437`

Record [kappa2-log-extraction.json](kappa2-log-extraction.json) (sha256 `c4162c1339a8e38ffd4b69fcf739455ecc69fd61fc23f8db0ea493668d957afb`); script sha256
`3ab40483134e8d0dd589ab6adb266dabb91363792ca9736d860fff8c5dea7b2e`; 137 s, 22 MB. Control 0 passed again. The review
round found two termination gates shorter than their recurrences (the asymptotic series and the Taylor step); the
fixed script of `36b555ae2` (sha256 `339fbe717b73c86155917f40c28d9c8558fabc56a68c397d5d2c88a8fb1b942f`) reproduces the record byte for byte. The primary
fit is `full9_from_1e-4`; "spread" is the largest difference over the six fit variants, relative to gamma.

| Case | mu | gamma measured | spread | c_q | residual |
|---|---|---|---|---|---|
| b4 = 1 | C* | -0.04073054 | 5.7e-6 | -1.1e-13 | 4.4e-18 |
| b3 = +1 | C* | 0.005305151 | 2.2e-5 | -5.5e-13 | 2.2e-17 |
| b3 = -1 | C* | 0.005305136 | 2.9e-5 | 6.2e-13 | 2.5e-17 |
| a = 4/3, b3 = +1 | C* | -0.04192871 | 9.9e-6 | -9.3e-13 | 3.7e-17 |
| a = 4/3, b3 = -1 | C* | 0.05253899 | 4.7e-6 | 1.1e-12 | 4.2e-17 |
| b4 = 1 | 1.7 | -0.1556178 | 4.3e-6 | -1.8e-12 | 6.4e-17 |
| b3 = +1 | 1.7 | 0.04420973 | 7.8e-5 | -9.1e-12 | 3.2e-16 |
| b3 = -1 | 1.7 | 0.04420943 | 9.7e-5 | 1.3e-11 | 4.4e-16 |
| a = 4/3, b3 = +1 | 1.7 | -0.1043345 | 1.1e-4 | -1.1e-11 | 3.8e-16 |
| a = 4/3, b3 = -1 | 1.7 | 0.1927537 | 6.2e-5 | 1.5e-11 | 5.4e-16 |

| # | Prediction (C*, mu = 1.7) | Measured (C*, mu = 1.7) | Verdict |
|---|---|---|---|
| P1 | -0.0407305, -0.155618 | -0.0407305, -0.155618 (relative miss 4e-8, 2e-7) | pass |
| P2 | c_q = 0 | at most 1.3e-11 | pass |
| P3 | red team 0.00530514, 0.0442096; near zone 0.0230178, 0.0999137 | 0.00530514, 0.0442096 (mean of b3 = +-1) | red team survives, near zone refuted |
| P4 | -0.0472339, -0.148544 | -0.04723385, -0.1485441 | pass |
| P5 | 0 | -4.7e-10, -4.9e-9 | pass |

Reading:

- **The red-team coefficient holds in all three terms**, at two values of mu; the primary fit agrees to 1e-6
  relative, and the largest spread over the six fit variants is 1.1e-4 relative:
  gamma = -b4 / (2 mu (mu^2 - 1)) - 2 a b3 / (mu (4 mu^2 - 1)) + 3 b3^2 / (2 mu (mu^2 - 1)(4 mu^2 - 1)). At C*, with
  a = 4/3, b3 = -13.0518 and b4 = 24.715, gamma = -1.007 + 0.616 + 0.904 = +0.514.
- **The near-zone resonance count is refuted** in its b3^2 term. Its overall factor of -2 was set by hand in
  outer-tail-coulomb.md. hypothesis: both defects come from the far-zone side of the matching, which the count leaves
  out, and the second-order b3 piece lives there.
- **No order-kappa term from b3** (P2), as the first-order formula's F(-1) = 0 predicts.
- **Evidence class:** finite numerical evaluation at 40 digits, fitted; the agreement with a closed form at two mu and
  in five cases each is the line of evidence. A proof of the coefficient remains a paper derivation (the red-team
  review's), now checked numerically.

### Corrections to the pre-run text (after the review round)

The Control 0, Predictions and verdict-rule sections above stand as committed in `fe6d41a4a`. Three statements in them are
corrected here:
- "The residuals at mu = 1.7 come from the next mixing order, q^(4 mu)": the next mixing orders are q^(2 mu + 3) for
  a != 0 and q^(2 mu + 4); adding them drops the control residuals to 1e-19 and 1e-22 (red-team review).
- "They sit eight orders below the smallest predicted gamma": the largest control coefficient, 6.8e-10 at mu = 1.7 and
  a = 4/3, sits seven orders below.
- "P5 tests the absence of an a^2 ln term": every pure-a term cancels in R by construction, so P5 tests only the
  absence of an a b3^2 cross term; the exact Whittaker ratio, analytic in k, excludes the a^2 ln k term.

### Parallel dispatch (hosted review)

The hosted review asked for the 400 independent amplitude integrations to run through `parallel.ordered_map`, as the
repository requires. The script at `1bf23b121` (sha256 `9c66fe914b727e4e09d71fc49a56212dc693dfaa4ade24376684015e55f4d64a`)
does so and reproduces the retained JSON byte for byte, in 11.6 s against 137 s serially.

## Post-hoc consistency with the Wigner rows: expectation

Written before the computation, from a hand estimate on rows already seen in
[outer-tail-coulomb.md](outer-tail-coulomb.md), so this is a consistency check and not a test. The commit meant to
record it first failed (an untracked file in a path-limited commit), and the expectation landed with its result in
`e91f7e2b6`; only the session record dates it before the computation.

The shape check there leaves a miss of the exact Whittaker ratio that grows as about -0.7 k^2. Multiplying G(i q) by
(1 + gamma (i q)^2 ln(i q)) with gamma = +0.514 (C*, used at every row; b3 and b4 are fitted only at C*) should close 40
to 60 percent of the shape miss at each row with k >= 0.078. Against: under 25 percent or over 100 percent at any such
row. The rest of the miss is then the even analytic k^2 part, which belongs to the joint root condition (next section).

## Post-hoc consistency: result

Session computation (mpmath, 40 digits) on the compute workstation from continuation.json at main, by the script of
the earlier shape check with G(i q) multiplied by (1 + gamma (i q)^2 ln(i q)), gamma = 0.514; base row 105/32.

| C | k | shape miss, exact Whittaker | shape miss, with gamma | fraction closed |
|---|---|---|---|---|
| 263/80 | 0.0527 | -0.126 % | -0.021 % | 0.83 |
| 33/10 | 0.0780 | -0.420 % | -0.110 % | 0.74 |
| 133/40 | 0.1127 | -0.923 % | -0.199 % | 0.78 |
| 67/20 | 0.1390 | -1.404 % | -0.258 % | 0.82 |
| 27/8 | 0.1610 | -1.848 % | -0.273 % | 0.85 |
| 17/5 | 0.1804 | -2.276 % | -0.264 % | 0.88 |
| 69/20 | 0.2140 | -3.098 % | -0.200 % | 0.94 |
| 7/2 | 0.2430 | -3.875 % | -0.077 % | 0.98 |

- The expectation of 40 to 60 percent is missed on the high side: the term closes 74 to 98 percent at every row with
  k >= 0.078. The stated counter-criterion (under 25 or over 100 percent) is not met.
- Every row of the shape check now lies within 0.28 percent, against the 3 percent criterion that the exact Whittaker
  ratio alone missed above C = 137/40.
- The leftover is not a constant multiple of k^2 (its coefficient runs from -0.22 to -0.01), so it is not the even
  analytic term alone; gamma at C* used for every row and the O(k^3 ln k) terms are both in it.
- Evidence class: post-hoc, on rows already seen, with no fitted parameter; gamma comes from the extraction above.

## Reach of this record for H3

- **The even analytic factor is a reading convention.** Reading A with the zero-energy phi_+ at rho0 multiplies
  Im(B/A) by 1 + c2 q^2 + ..., and c2 = -rho0 (rho0 + 2 a) / (2 mu) reproduces all four control rows (-5.09963,
  -7.81944, -7.35294, -11.2745) and the failed first control at rho0 = 20 (8.159e-7 at q = 1e-4, so c2 = -81.59 =
  -400 / (2 mu)). The even terms of ln(B/A) are therefore fixed only once a convention for the zero-energy basis is
  fixed, and a bound on epsilon(kappa) in one convention does not by itself bound the Wigner residual, which also carries
  the even analytic parts of the inner solution.
- **Convention-free content measured here:** the order-k correction from delta V is zero (P2), and the k^2 ln k
  coefficient is gamma, confirmed in all three terms (P1, P3, P4) for the three-term model tail at q <= 1e-2.
- **Not done here, and still open:** the check named in outer-tail-coulomb.md, epsilon(kappa) at the tracked rows up to
  |kappa| = 0.745 with the full delta V on 5 < rho < 100, in a fixed convention. H3 beyond first order in kappa stays
  open in the plan step.
