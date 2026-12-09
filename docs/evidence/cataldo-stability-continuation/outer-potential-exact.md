# Exact outer potential and a rigorous outer-tail bound

Status: predictions committed before the runs of the majorant and the tail bound; results below them. This record
continues item 2 of the successor row, after [outer-tail-remainder-bound.md](outer-tail-remainder-bound.md) stopped on
a fitted majorant.

## Derivation (exploratory session run, then retained by the script)

[outer_potential_exact.py](outer_potential_exact.py) rewrites the solver's even equation
c2 X'' + c1 X' + c0 X = s^2 (-d) X in the areal radius r = 1 + y^2:

- X_rr + P X_r = (s^2 A - B) X, with X_y = 2 y X_r and X_yy = 2 X_r + 4 y^2 X_rr;
- the Liouville form u'' = (s^2 A + V_r) u, with V_r = -B + P^2 / 4 + P_r / 2.

An exploratory run of the same substitution, which took 6 s on the compute workstation, found that P, A, B and V_r are
rational functions of r:

- A = (3 r + 1) / (9 (r - 1)), so s^2 A = kappa^2 (1 + (4/3) / rho) with kappa^2 = s^2 / 3 and rho = r - 1, as
  [outer-tail-coulomb.md](outer-tail-coulomb.md) states.
- The denominator of V_r is 576 rho^2 (rho + 1)^2 (3 rho + 4)^2, so the series of rho^2 V_r in 1 / rho converges for
  rho > 4/3.
- Each series coefficient is a quadratic polynomial in C, because c1 and c0 are affine in C:
  - V_inf = (C^2 - 8 C + 384) / 64;
  - b3 = -121/9 + 2 C / 9 - C^2 / 32;
  - b4 = 2014/81 - 43 C / 216 + 3 C^2 / 64;
  - b5 = -10103/243 + 5 C / 324 - C^2 / 16.
- At C* these give 5.758167, -13.05181, 24.71521 and -42.19674. Those values match the 90-digit fits of
  outer-tail-coulomb.md to every printed digit.

The script checks the following, each with a `require`:

- the symbolic-in-C form against the solver's own background substitution at the fifteen closures of
  throat_structure.py, at C = 0 and C = 1, and against the isotropic closure;
- V_inf against `tail_exact`, (C - 4)^2 / 64 + 23/4;
- the coefficients against the fitted table of outer-tail-coulomb.md;
- gamma at C*, recomputed from the exact b3 and b4 with the red-team formula, against +0.514.

Evidence class: symbolic identities. The full series that did not finish in 15 minutes in sympy is replaced by the
rational form, whose series takes under a second.

## Bound (stated before the runs)

### Majorant

Write t = 1 / rho, and take the potential remainder as D(t, C) = rho^3 delta V = rho^3 (V_r - V_inf / rho^2). It is a
rational function of t and C.

A branch and bound in ball arithmetic (python-flint, 128 bits) gives a rigorous upper bound of |D| over
t in [0, 1 / rho0] and C in [16/5, 10], together with the largest midpoint value as a lower estimate.

### Tail bound

[outer_tail_olver.py](outer_tail_olver.py) splits the outer equation as u'' = (f + g) u, with the Langer choice:

- f = kappa^2 (1 + (4/3) / rho) + mu^2 / rho^2, where mu^2 = V_inf + 1/4;
- g = delta V - 1 / (4 rho^2).

For Re(s) > 0, f lies in the open cone spanned by kappa^2 and the positive reals, so f^(1/2) has a positive real part
on the whole ray. The decaying solution is w = f^(-1/4) exp(-int f^(1/2)) (1 + h). Then h solves a Volterra equation
whose kernel (1/2)(1 - exp(2 (xi - tau))) has modulus at most 1. Picard iteration gives:

- |h|, |f^(-1/2) h'| <= exp(V) - 1 on rho >= rho_out;
- V = int from rho_out to infinity of |F'| d rho;
- F' = f^(-1/4) (f^(-1/4))'' - g f^(-1/2).

The real-variable theorem is DLMF 2.7.20 to 2.7.25, with exp(V / 2) - 1. On a complex ray that factor of 1/2 is lost,
and the script docstring carries the derivation.

The script encloses V by adaptive ball arithmetic in t. The enclosure covers:

- s boxes covering the boundary of the count rectangle of [even_root_count.py](even_root_count.py)
  (Re s in [7e-4, 2], |Im s| <= 3; the lower half is the conjugate);
- C boxes covering [16/5, 10];
- rho_out, the integer floor of rho at the solver's l_out, from l(r) = sqrt((r - 1)(r + 1/3)) + (1/3) arccosh((3 r - 1) / 2).

### Calibration (run before this commit)

The self-test compares the bound with the exact error of the Bessel case: a = 0 and delta V = 0, where
w = sqrt(rho) K_mu(kappa rho). It covers five kappa, real and complex, at rho = 390 and 1990.

- **Pass:** the bound holds at all ten points. Its ratio to the exact |h| is 2.0 away from the turning point, which is
  the factor the complex ray costs. It grows to 8 and 990 at the two near-turning points.
- **Discrimination:** the same bound with V / 20 fails at one point at least, so the control can fail.

### Exploratory input to the predictions

A double-precision quadrature of V sampled 1000 points of Re(s) > 0 at C*, 16/5 and 10 (session script, not retained):

- at rho_out = 1990 the largest value was 0.522, at s = 7e-4 + 0.0015 i;
- at rho_out = 390 it was 7.56, at s = 7e-4 + 0.0077 i.

There kappa^2 lies near the negative real axis, and the turning point of f, rho_t ~ mu / |kappa|, sits just beyond
rho_out. The predictions below are informed by these samples, and the enclosures test them over the full boundary.

## Predictions

| # | Quantity | Prediction | Counts against |
|---|---|---|---|
| P1 | upper bound of sup |D| at rho0 = 5, 50, 390 and 1990, C in [16/5, 10] | |b3(10)| = 14.3472 within 0.5 percent at each rho0; supremum at rho = infinity, C = 10 | an upper bound above 14.42, or a midpoint maximum at finite rho |
| P2 | V upper bound at l_out = 2000 | in [0.52, 0.62], on the left edge with Im s in [1e-3, 3e-3] | outside the interval, or the maximum on another edge |
| P3 | V upper bound at l_out = 400 | in [7.0, 8.5], on the left edge with Im s in [5e-3, 1.2e-2] | outside the interval, or the maximum on another edge |
| P4 | V upper bound at l_out = 10000 | in [0.02, 0.15], on the left edge | outside the interval |
| P5 | V upper bound on the top and right edges | at most 1e-3 at l_out = 400 and at most 2e-4 at l_out = 2000 and 10000 (the Langer part alone gives about 0.25 / (|kappa| rho_out)) | a larger value |

Reading rule: P1 decides whether the majorant M / rho^3 of the stop report holds with M = |b3(10)| on rho >= 5. P2 to
P5 decide the size of the rigorous error of the decaying data at the solver's outer radius. The bound stands as an
enclosure whatever the predictions; a missed prediction means the samples misjudged where the bound is largest.

## Results

(after the runs)
