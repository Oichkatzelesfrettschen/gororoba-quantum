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

## Results

Runs on the compute workstation (python-flint, 128-bit balls, two worker processes), records
[robin-start-term.json](robin-start-term.json) (l_out 2000 and 10000, box tolerance 0.05) and
[robin-start-term-400.json](robin-start-term-400.json) (l_out 400, box tolerance 0.3). Every bound is uniform over the
boundary of the count rectangle (upper half; the lower half is the conjugate) and over C in [16/5, 10]. Each value is
a rigorous upper bound, with the Olver V of [outer-tail-olver.json](outer-tail-olver.json) as input. An infinite value is
written as the string "inf".

| l_out | rho_l | edge | T / f^(1/2) upper | eps | eps / (1 - eps) | R upper |
|---|---|---|---|---|---|---|
| 10000 | 9995.897 | left | 0.03931 | 0.05086 | 0.05358 | 0.09289 |
| 10000 | 9995.897 | top | 5.07e-9 | 1.504e-5 | 1.504e-5 | 1.504e-5 |
| 10000 | 9995.897 | right | 9.59e-9 | 2.259e-5 | 2.259e-5 | 2.260e-5 |
| 2000 | 1996.434 | left | 0.2457 | 0.8470 | 5.537 | 5.783 |
| 2000 | 1996.434 | top | 1.27e-7 | 7.615e-5 | 7.616e-5 | 7.628e-5 |
| 2000 | 1996.434 | right | 2.40e-7 | 1.144e-4 | 1.144e-4 | 1.146e-4 |
| 400 | 396.973 | left | 4.489 | 3.4955e+4 | inf | inf |
| 400 | 396.973 | top | 3.57e-6 | 4.053e-4 | 4.055e-4 | 4.090e-4 |
| 400 | 396.973 | right | 7.13e-6 | 6.088e-4 | 6.092e-4 | 6.163e-4 |

- Every refinement finished inside the round limit (R6 holds).
- The left-edge maximum of T / f^(1/2) lies at C near the box edge nearest the sample (C in [9.97, 10] at 2000, C in
  [3.2, 3.25] at 10000, C in [9.79, 9.89] at 400) and at Im s = 2.34e-3 (2000), 1.07e-4 to 1.16e-4 (10000), 1.12e-2
  (400), the turning region where |kappa| rho_l is of order one.
- The largest absolute value of T (already divided by q) is 2.6e-4 (2000, left), 1.9e-5 (10000, left) and 9.5e-3 (400, left).
  The mismatch in l is therefore at most q (|T| + |f^(1/2)| eps / (1 - eps)) with those |T|.

### Predictions against results

| # | Result |
|---|---|
| R1 | Pass at 10000 (0.0393 in [0.0375, 0.046]) and 2000 (0.2457 in [0.234, 0.27]). Fail at 400: 4.489 lies above 4.2. The point maximum 3.490 matches the sample 3.494, so the excess is the 0.3 box tolerance of that run (a loosened enclosure), set after a run at tolerance 0.05 exceeded its time limit. The Im s of the maxima lie within a factor 3 of the sample. |
| R2 | Pass: 5.1e-9 and 9.6e-9 (10000), 1.3e-7 and 2.4e-7 (2000), 3.6e-6 and 7.1e-6 (400). |
| R3 | Pass: 0.05358 (10000), 5.537 (2000), infinite at 400. |
| R4 | Pass: 0.0929 (10000), 5.783 (2000), infinite (400). |
| R5 | Pass: 2.26e-5, 1.15e-4 and 6.16e-4 at most on the top and right edges. |
| R6 | Pass. |

### What the result means for the item-1 Rouche margin

- **The Robin start is not the limiting term where the Olver bound is small.** At l_out = 10000 the mismatch is at most
  9.3 percent of the local decay rate q |f^(1/2)| on every edge, 4.6 percent of the local root separation. The
  frozen-coefficient part T contributes 0.039 of that and the Olver remainder 0.054.
- **At l_out = 2000 the left edge has no margin from this enclosure.** R is at most 5.78, of which the Olver
  remainder is 5.54. The frozen-coefficient part alone (0.246) would stay under the separation 2. In the double-precision
  control of the exploratory sample the true |eta| was at most 0.13 at the sampled points of 2000, so the enclosure
  overstates the mismatch there by the looseness of eps / (1 - eps).
- **At l_out = 400 the left edge has no enclosure** (eps > 1). The top and right edges have R at most 6.2e-4 at every
  l_out.
- **Interpretation (hypothesis, not tested here).** R / 2 is the share of the growing-outward solution that the start
  admixes at l_out, to leading order in the local root separation. The Rouche comparison needs the further factor by which
  inward propagation from l_out to the match point damps that component. The factor is not enclosed here. On the left edge
  it is of order exp(-2 |kappa| (l_out - l_match)), which is of order one at kappa near 4e-4 and l_out = 2000, so the
  enclosure of the start alone does not settle item 1 on the left edge at that l_out.
- **Cheapest next checks.** (1) Replace the Olver factor eps / (1 - eps) by a bound on h' / (1 + h) from the Volterra
  equation itself, which the sample suggests is about 40 times smaller at l_out = 2000. (2) Start the solver from
  Lambda = q (-P/2 - f^(1/2) - f_rho / (4 f)), which removes T at the cost of one line in _starts; the remaining
  mismatch is the Olver term. (3) Carry the inward damping factor in the same ball arithmetic.

### Disclosures

- **Order of work.** Derivation, script and controls came first, then the predictions commit, then the runs. The
  double-precision sample behind the predictions is exploratory (400, 200 and 100 points per edge at three values of C, 24 Riccati points).
- **Run 1** (l_out 2000, 10000, 400 at tolerance 0.05) finished the first two bounds in about 9 minutes and wrote their
  record; the 400 bound exceeded the time limit of 560 s on the saturated host and was stopped without output.
  - The record of run 1 carries no tol_box field; its tolerance is the default 0.05.
- **Run 2** (l_out 400, tolerance 0.3) took 2 minutes 22 seconds. The command-line options --l-outs and --tol-box were
  added after the predictions commit and change no arithmetic.
- **Serialization.** The two JSON files came from a script version that wrote an infinite value as the token Infinity.
  The retained script now writes the string "inf", and the two files carry that string in place of the token, with no
  other change.
- **Item-2 inputs.** The two input records are those of the branch base (outer-potential-exact.json and
  outer-tail-olver.json at 95d893644); a longer run of the parent was writing a newer copy elsewhere, which this record
  does not use.
