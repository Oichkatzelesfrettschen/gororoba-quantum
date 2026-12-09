# Robin start of the solver against the decaying Liouville-Green solution

Status: derivation and controls retained by [robin_start_term.py](robin_start_term.py); predictions committed before the
enclosure run. This record continues item 2 of the successor row, whose
[outer-potential-exact.md](outer-potential-exact.md) left "the enclosure of the solver's Robin start against the
approximant" open.

## Derivation

The solver ([_Shooting._starts](../../../scripts/cataldo_wormhole_stability.py)) sets X = 1 and X' = Lambda_s at l_out,
where ' is d/dl and Lambda_s is the root of smaller real part of t^2 + ga t - (al s^2 - be) = 0, with (al, be, ga) the
coefficients of X'' + ga X' = (al s^2 - be) X at the last node. The true decaying solution has the logarithmic
derivative Lambda_true. The mismatch Lambda_s - Lambda_true follows in six steps.

1. **Variables.** Let rho = r - 1 be the areal radius above the throat, q = dr / dl = sqrt(rho (rho + 4/3)) / (rho + 1)
   (from l(r) in [outer_tail_olver.py](outer_tail_olver.py)), and Q = q_r / q = (1/rho + 1/(rho + 4/3)) / 2 - 1/(rho + 1).
   The even equation of [outer-potential-exact.md](outer-potential-exact.md) is X_rr + P X_r = (s^2 A - B) X.
   - X_l = q X_r and X_ll = q^2 X_rr + q q_r X_r give X_ll + q (P - Q) X_l = q^2 (s^2 A - B) X.
   - Hence al = q^2 A, be = q^2 B and ga = q (P - Q). Control 1 below tests these three identities against the solver's
     own tables.
2. **The solver's start.** Put Lambda = q tau. Then tau^2 + (P - Q) tau - (s^2 A - B) = 0, and the root of smaller real
   part is tau_s = -(P - Q)/2 - D with D = sqrt((P - Q)^2 / 4 + s^2 A - B), principal branch (Re D >= 0).
   - The solver evaluates the node values at the node l_out, so the formula is exact at the radius rho_l that solves
     l(1 + rho_l) = l_out. The script brackets rho_l by 1e-9 relative and checks the bracket with balls.
3. **Liouville transformation.** X = exp(-(1/2) int P dr) u gives u'' = (s^2 A + V_r) u, so X_r / X = -P/2 + u_r / u and
   Lambda_true / q = -P/2 + u_r / u.
4. **The decaying solution.** [outer_tail_olver.py](outer_tail_olver.py) splits f = kappa^2 (1 + a / rho) + mu^2 / rho^2
   with kappa^2 = s^2 / 3, a = 4/3 and mu^2 = V_inf + 1/4, and writes u = f^(-1/4) exp(-xi) (1 + h) with xi' = f^(1/2).
   - Assumption (Olver bound, proved there on the boundary of the count rectangle): |h| <= eps and |f^(-1/2) h'| <= eps
     for rho >= rho_out, with eps = exp(V) - 1. Since rho_l >= rho_out, the bound applies at rho_l.
   - Then u_r / u = -f^(1/2) - f_rho / (4 f) + f^(1/2) eta, with eta = f^(-1/2) h' / (1 + h) and |eta| <= eps / (1 - eps)
     when eps < 1. At eps >= 1 the script reports an infinite bound.
5. **Cancellation of P.** Subtracting steps 2 and 3:
   (Lambda_s - Lambda_true) / q = T - f^(1/2) eta, with T = Q/2 + f_rho / (4 f) - (D - f^(1/2)).
6. **The frozen-coefficient term.** Let E = (P - Q)^2 / 4 - B - mu^2 / rho^2. Because s^2 A = f - mu^2 / rho^2, D^2 = f + E.
   - E is real and independent of s, and depends on C through P, B and mu^2.
   - D - f^(1/2) = E / (D + f^(1/2)), valid for any square roots.
   - The script proves Re(f^(1/2)) > 0 and Re(D + f^(1/2)) > 0 in ball arithmetic, so the denominator stays off zero. The
     solver's choice of the root of smaller real part is the principal D, because Re D > 0.

The normalized mismatch is R = |Lambda_s - Lambda_true| / (q |f^(1/2)|) <= |T| / |f^(1/2)| + eps / (1 - eps). The scale
q f^(1/2) is the local decay rate of the decaying solution, and 2 q f^(1/2) is the local separation of the two roots.

Mechanism of each term:

- T carries the error of freezing the coefficients at l_out: Q/2 and f_rho / (4 f) are the first-order slope terms of the
  Liouville-Green phase, and E / (D + f^(1/2)) is the 1 / rho^2 content of the equation that the constant-coefficient
  characteristic equation drops. T / f^(1/2) is of order E / f, small where |kappa| rho is large, of order one where
  |kappa| rho is of order one.
- eta is the Olver remainder. It dominates wherever eps is not small.

## Controls (self-test of the script)

Evidence class: numerical, double precision against the retained code. Both controls pass in the retained run.

1. **Solver tables.** _Shooting at l_out = 200 for stiff:3.2 and stiff:10: al, be, ga and the Robin root of
   _starts agree with q^2 A, q^2 B, q (P - Q) and q tau_s to 1e-8 relative (observed 1e-11 to 1e-12 in the exploratory
   run, limited by the solver's rtol 1e-13 position).
2. **True solution.** The decaying solution at rho_l from the inward Riccati integration y' = s^2 A + V_r - y^2 (the
   decaying solution attracts inward integration) at four points (l_out 2000 and 10000, left and top edges). At each:
   - the identity (Lambda_s - Lambda_true) / q = T - f^(1/2) eta holds to 1e-6 relative to |f^(1/2)|, which tests the
     algebra of steps 3 to 6 against a solution computed without the Liouville-Green form;
   - |eta| stays under eps / (1 - eps) with eps from the Olver bound at that point;
   - the bound with V / 20 fails at one point at least (discrimination);
   - the same identity with the Q/2 term dropped leaves a gap above 1e-5 (the identity discriminates).

## Exploratory input to the predictions

A double-precision sample of T / f^(1/2) (session script, not retained) at rho_l, with 400 log-spaced points of the left
edge, 200 of the top edge and 100 of the right edge, at C = 16/5, C* and 10, and the Riccati control of 24 further
points at l_out = 2000 and 10000 (so |eta| of the true solution):

| l_out | rho_l | left edge max of T / f^(1/2) | top edge max | right edge max |
|---|---|---|---|---|
| 400 | 396.97 | 3.494 (C = 10, Im s = 0.01115) | 3.1e-6 | 5.9e-6 |
| 2000 | 1996.43 | 0.2342 (C = 10, Im s = 0.00237) | 1.2e-7 | 2.3e-7 |
| 10000 | 9995.90 | 0.0375 (C = 16/5, Im s = 6.7e-5) | 4.9e-9 | 9.3e-9 |

- The true |eta| at the sampled points lies between 4e-10 and 0.13, far under the Olver bound (4.1 at the worst sampled
  point of l_out = 2000), so the bound eps / (1 - eps) dominates the enclosure wherever eps is not small.
- The sample lower-bounds a supremum, so an enclosure under it would signal a coding error.

## Predictions

Inputs: the retained V bounds of [outer-tail-olver.json](outer-tail-olver.json) per edge (left 10.46, 0.6136, 0.04961;
top 4.05e-4, 7.6e-5, 1.5e-5; right 6.09e-4, 1.14e-4, 2.26e-5 at l_out 400, 2000, 10000). Control: the
double-precision sample above. The enclosure runs over every s on the boundary and every C in [16/5, 10].

| # | Quantity | Prediction | Counts against |
|---|---|---|---|
| R1 | T_rel_upper (rigorous sup of T / f^(1/2)), left edge | l_out 10000: in [0.0375, 0.046]; 2000: in [0.234, 0.27]; 400: in [3.49, 4.2]; each at Im s of the sample maxima within a factor 3 | a value under the sample maximum (coding error), a value above the interval, or a maximum on another edge |
| R2 | T_rel_upper, top and right edges | at most 2e-8 (10000), 5e-7 (2000), 1.5e-5 (400) | a larger value |
| R3 | eta_upper = eps / (1 - eps), left edge | 10000: 0.0536 (eps = 0.0509); 2000: 5.5 (eps = 0.847); 400: infinite (eps = 3.5e4 > 1) | any other finite value at 400 |
| R4 | R_upper = T_rel_upper + eta_upper, left edge | 10000: in [0.090, 0.10]; 2000: in [5.7, 5.9]; 400: infinite | 10000 above 0.12, or a finite value at 400 |
| R5 | R_upper, top and right edges | at most 2.4e-5 (10000), 1.2e-4 (2000), 6.2e-4 (400) | a larger value |
| R6 | refinement | complete (no unfinished box) at every edge and l_out | an unfinished box |

Reading rule: R1 and R2 decide how large the frozen-coefficient term is as a share of the local decay rate. R3 to R5
decide the enclosure of the full mismatch. The enclosure stands whatever the predictions; a missed prediction means the
sample misjudged where a bound is largest. A margin statement for the Rouche comparison follows only where R_upper is
well below 2, the local root separation in units of q f^(1/2).
