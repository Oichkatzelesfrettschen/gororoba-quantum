# Robin start of the solver against the decaying Liouville-Green solution

Status: derivation and controls retained by [robin_start_term.py](robin_start_term.py); predictions committed before the
enclosure run. This record continues item 2 of the successor row, whose
[outer-potential-exact.md](outer-potential-exact.md) left "the enclosure of the solver's Robin start against the
approximant" open. Every bound holds for the Robin start of the exact equation, whose coefficients are exact rational
functions; the numerically generated tables of the solver stay outside the enclosure ([Scope](#scope-of-the-enclosure)).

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
   - The solver reads its tables at the node l_out, so with exact tables the formula holds at the radius rho_l that
     solves l(1 + rho_l) = l_out. The script brackets rho_l by 1e-9 relative and checks the bracket with balls. The
     tables of the running solver are numerical ([Scope](#scope-of-the-enclosure)), so the formula is the Robin start of
     the exact equation.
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
   - The guard of mismatch() in [robin_start_term.py](robin_start_term.py) proves Re(f^(1/2)) > 0, Re D > 0 and
     Re(D + f^(1/2)) > 0 in ball arithmetic on every s box and C box, and returns an infinite T for a box that fails a
     test. The denominator therefore stays off zero, and the solver's choice of the root of smaller real part is the
     principal D, because Re D > 0 on the whole domain. Every T bound of the records is finite, so the guard held on the
     whole boundary and the whole C range at every l_out.

The normalized mismatch is R = |Lambda_s - Lambda_true| / (q |f^(1/2)|) <= |T| / |f^(1/2)| + eps / (1 - eps). The scale
q |f^(1/2)| is the local decay rate of the decaying solution, and 2 q |f^(1/2)| is the Liouville-Green separation scale:
the difference, in l, between the Liouville-Green logarithmic derivatives of the growing and the decaying solution. The
frozen roots of the solver are 2 q |D| apart, since the square root of the discriminant of its characteristic equation
is 2 q D, and D differs from f^(1/2) by E / (D + f^(1/2)), a term inside T. Every share of a separation below is in
units of the Liouville-Green scale; in units of the solver's separation it is multiplied by |f^(1/2)| / |D|, a ratio
the records do not enclose.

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

Run 5 records (python-flint, 128-bit balls; the commit chain is under Disclosures):
[robin-start-term.json](robin-start-term.json) (l_out 2000 and 10000, box tolerance 0.05) and
[robin-start-term-400.json](robin-start-term-400.json) (l_out 400, box tolerance 0.3). Every bound is uniform over the
boundary of the count rectangle (upper half; the lower half is the conjugate) and over C in [16/5, 10]. Each value is
a rigorous upper bound for the exact equation ([Scope](#scope-of-the-enclosure)), with the Olver V of the run 5
[outer-tail-olver.json](outer-tail-olver.json) as input. Each printed bound is rounded up at its printed precision, and
rho_l is printed to three decimals. An infinite value is written as the string "inf". The columns T / f^(1/2) and R
are in units of the local decay rate q |f^(1/2)| (Derivation), and the Liouville-Green separation 2 q |f^(1/2)| is 2 in
those units, so R <= 0.09289 at l_out 10000 is 4.7 percent of that separation.

| l_out | rho_l | edge | T / f^(1/2) upper | eps | eps / (1 - eps) | R upper |
|---|---|---|---|---|---|---|
| 10000 | 9995.897 | left | 0.03931 | 0.05086 | 0.05359 | 0.09289 |
| 10000 | 9995.897 | top | 5.067e-9 | 1.504e-5 | 1.504e-5 | 1.505e-5 |
| 10000 | 9995.897 | right | 9.590e-9 | 2.259e-5 | 2.259e-5 | 2.260e-5 |
| 2000 | 1996.434 | left | 0.2457 | 0.8471 | 5.538 | 5.783 |
| 2000 | 1996.434 | top | 1.271e-7 | 7.615e-5 | 7.616e-5 | 7.629e-5 |
| 2000 | 1996.434 | right | 2.404e-7 | 1.144e-4 | 1.144e-4 | 1.147e-4 |
| 400 | 396.973 | left | 3.780 | 3.496e+4 | inf | inf |
| 400 | 396.973 | top | 3.570e-6 | 4.054e-4 | 4.055e-4 | 4.091e-4 |
| 400 | 396.973 | right | 7.132e-6 | 6.088e-4 | 6.092e-4 | 6.163e-4 |

- Every refinement finished inside the round limit (R6 holds): refinement_complete is true on all nine edges, with at
  most 29 rounds of 40.
- The left-edge maximum of T / f^(1/2) lies at C in [9.97, 10] (2000), [16/5, 3.26] (10000) and [9.94, 10] (400), the
  box edge nearest the sample, and at Im s in [2.336e-3, 2.350e-3] (2000), [1.068e-4, 1.162e-4] (10000) and
  [1.098e-2, 1.104e-2] (400), the turning region where |kappa| rho_l is of order one. The windows round outward.
- The largest absolute value of T (already divided by q) is 2.60e-4 (2000, left), 1.95e-5 (10000, left) and 8.39e-3
  (400, left). The mismatch in l is therefore at most q (|T| + |f^(1/2)| eps / (1 - eps)) with those |T|.

### Scope of the enclosure

- **Exact equation.** The enclosure takes P and B from [outer-potential-exact.json](outer-potential-exact.json) as exact
  rational functions of (rho, C) and evaluates them in ball arithmetic. Each bound limits the mismatch between the Robin
  start of that exact equation and the decaying solution.
- **Solver tables, not enclosed.** _Shooting builds al, be and ga at the nodes (_table, at_nodes) from a numerically
  integrated y(l) (solve_ivp, rtol 1e-13) and double-precision coefficient functions, and reads the last node as the
  start. The error of those tables against q^2 A, q^2 B and q (P - Q), and the position error of y(l_out), enter the
  Lambda_s of the running solver and stay outside every bound here. Control 1 tests the agreement at l_out = 200, for
  two closures, to 1e-8 relative only.
- **Consequence.** Each margin or no-margin statement below holds for the exact equation. It transfers to the solver's
  _starts once the table error is enclosed, which is open (next check 4 below).

### Predictions against results

Scored on the run 5 records. One verdict differs from the earlier scoring: R1 at l_out 400 changes from fail to pass.

| # | Result |
|---|---|
| R1 | Pass at all three l_out: 0.03931 at 10000 (in [0.0375, 0.046]), 0.2457 at 2000 (in [0.234, 0.27]) and 3.780 at 400 (in [3.49, 4.2]). The left-edge point maxima 0.03749, 0.2342 and 3.504 agree with the samples 0.0375, 0.2342 and 3.494 to 0.3 percent. The Im s of the maxima (windows above) lie within a factor 3 of the sample values 6.7e-5, 2.37e-3 and 1.115e-2, and every maximum lies on the left edge. At 400 the earlier run gave 4.489 (a fail above 4.2). The Re D > 0 guard of 85d211517 causes the change to 3.780, and the split fix of 94dd36d01 does not: on the maximizer box of run 2 (C in [9.7875, 9.89375], Im s in [0.0111689, 0.0113010]) the real part of D straddles 0, so the guard returns an infinite T and forces subdivision (988004 finished boxes in the run 2 record, 1912671 in the run 5 record), and the run 5 code with the guard removed and the split fix kept reproduces 4.4889467 (the straddle and the reproduction are session probes, unretained). The earlier 4.489 therefore came from a box where Re D > 0 was not certified. The run 5 enclosure is 1.079 times its point maximum, against 1.287 before, both under the factor 1.3 of tolerance 0.3. |
| R2 | Pass: top and right at most 5.067e-9 and 9.590e-9 (10000), 1.271e-7 and 2.404e-7 (2000), 3.570e-6 and 7.132e-6 (400). |
| R3 | Pass: 0.05359 (10000), 5.538 (2000), infinite at 400 (eps 3.496e+4). |
| R4 | Pass: 0.09289 (10000), 5.783 (2000), infinite (400). |
| R5 | Pass: top and right at most 2.260e-5 (10000), 1.147e-4 (2000) and 6.163e-4 (400). |
| R6 | Pass. |

### What the result means for the item-1 Rouche margin

Every statement below holds for the Robin start of the exact equation ([Scope](#scope-of-the-enclosure)).

- **The Robin start is not the limiting term where the Olver bound is small.** At l_out = 10000 the mismatch is at most
  9.3 percent of the local decay rate q |f^(1/2)| on every edge, 4.7 percent of the Liouville-Green separation 2 q
  |f^(1/2)|. The frozen-coefficient part T / f^(1/2) contributes at most 0.0394 to R and the Olver remainder at most
  0.0536, both in the units of the decay rate.
- **At l_out = 2000 the left edge has no margin from this enclosure.** R is at most 5.783, of which the Olver remainder
  is at most 5.538. The frozen-coefficient part alone (0.2457) would stay under the Liouville-Green separation, which is 2
  in the units of R. In the double-precision control of the exploratory sample the true |eta| was at most 0.13 at the
  sampled points of 2000, so the enclosure overstates the mismatch there by the looseness of eps / (1 - eps).
- **At l_out = 400 the left edge has no enclosure** (eps > 1). The top and right edges have R at most 6.2e-4 at every
  l_out.
- **Interpretation (hypothesis, not tested here).** R / 2 is the share of the growing-outward solution that the start
  admixes at l_out, to leading order in units of the Liouville-Green separation. The Rouche comparison needs the further
  factor by which inward propagation from l_out to the match point damps that component. The factor is not enclosed
  here. On the left edge it is of order exp(-2 |kappa| (l_out - l_match)), which is of order one at kappa near 4e-4 and
  l_out = 2000, so the enclosure of the start alone does not settle item 1 on the left edge at that l_out.
- **Cheapest next checks.** (1) Replace the Olver factor eps / (1 - eps) by a bound on h' / (1 + h) from the Volterra
  equation itself, which the sample suggests is about 40 times smaller at l_out = 2000. (2) Start the solver from
  Lambda = q (-P/2 - f^(1/2) - f_rho / (4 f)), which removes T at the cost of one line in _starts; the remaining
  mismatch is the Olver term. (3) Carry the inward damping factor in the same ball arithmetic. (4) Enclose the table
  error of the solver: the float al, be, ga and y(l_out) of _Shooting against q^2 A, q^2 B, q (P - Q) and rho_l in balls
  at each l_out.

### Disclosures

- **Order of work.** Derivation, script and controls came first, then the predictions commit, then the runs. The
  double-precision sample behind the predictions is exploratory (400, 200 and 100 points per edge at three values of C, 24 Riccati points).
- **Run 1** (l_out 2000, 10000, 400 at tolerance 0.05) finished the first two bounds in about 9 minutes and wrote their
  record; the 400 bound exceeded the time limit of 560 s on the saturated host and was stopped without output.
  - The record of run 1 carries no tol_box field; its tolerance is the default 0.05.
- **Run 2** (l_out 400, tolerance 0.3) took 2 minutes 22 seconds. The command-line options --l-outs and --tol-box were
  added after the predictions commit and change no arithmetic. Runs 1 and 2 ran on the compute workstation with two
  worker processes.
- **Serialization.** The two JSON files came from a script version that wrote an infinite value as the token Infinity.
  The retained script writes the string "inf", and the two files then carried that string in place of the token, with
  no other change. The run 5 files come from the current script and carry the string.
- **Inputs of runs 1 and 2 (superseded by run 5).** Runs 1 and 2 took the Olver V from outer-tail-olver.json at
  95d893644, the run 3 record, and P and B from outer-potential-exact.json at that commit (unchanged since); a longer
  run of the parent was writing a newer copy elsewhere, which they did not use. The run 4 Olver record (5719c204d) fed
  no Robin run, so both Robin JSON files kept run 3 inputs until run 5.
- **Run 5.** Runs 3 to 5 number the branch's tail-bound records: outer-tail-olver.json at 95d893644 (run 3), at
  5719c204d (run 4) and at 25cc759ba (run 5). Run 5 regenerated both Robin JSON files after three commits.
  - 94dd36d01: split_s of [outer_tail_olver.py](outer_tail_olver.py) cuts an s box across its longer side and keeps the
    full real bracket [DELTA_LO, DELTA_HI] around Re s = 7/10000 in both halves; the complex-midpoint split it replaced
    halved the bracket together with Im s and dropped points of the exact left edge. The same commit computes R_upper
    as ope.up(arb(T_rel_upper) + arb(eta_upper)) in place of a float sum.
  - 85d211517: mismatch() requires Re D > 0 in ball arithmetic besides Re(f^(1/2)) > 0 and Re(D + f^(1/2)) > 0. On the
    run 2 maximizer box at l_out 400 the test fails and forces subdivision (Results, R1).
  - 25cc759ba: the records. robin-start-term.json (l_out 2000 and 10000, tol_box 0.05) and robin-start-term-400.json
    (l_out 400, tol_box 0.3, as in run 2) are regenerated, with the outer-tail-olver.json of the same commit, itself
    regenerated with the same split, as the Olver input.
  - Effect: every bound at l_out 2000 and 10000 moves by at most 4e-9 relative. At 400 the left-edge T_rel_upper falls
    from 4.489 to 3.780 through the guard of 85d211517, not through the split fix (Results, R1), and its maximizer window
    moves from C in [9.78, 9.90] and Im s in [1.116e-2, 1.131e-2] to
    the windows of Results; the top and right bounds at 400 keep their values, apart from the upward-rounded R sums
    (1e-12 relative). The JSON files record neither host nor process count of run 5.
- **Corrections that concern the Predictions section** (left as committed).
  - The Inputs paragraph prints the V bounds of the run 3 record rounded to nearest; five values lie below the retained
    value (10.46, 4.05e-4, 7.6e-5, 1.5e-5 and 1.14e-4). Rounded up to four digits, the run 3 and run 5 records both
    read: left 10.47, 0.6136 and 0.04961; top 4.053e-4, 7.615e-5 and 1.504e-5; right 6.087e-4, 1.144e-4 and 2.259e-5, at
    l_out 400, 2000 and 10000. The predicted values (R3's eps = 0.0509, 0.847 and 3.5e4 among them) are forecasts and
    follow no rounding rule.
  - The Reading rule's "local root separation in units of q f^(1/2)" denotes the Liouville-Green separation
    2 q |f^(1/2)|; the frozen roots of the solver are 2 q |D| apart (Derivation).
  - The Reading rule's margin statement for the Rouche comparison holds for the Robin start of the exact equation; the
    table error of the solver is not enclosed ([Scope](#scope-of-the-enclosure)).
  - R1 at l_out 400 scored a fail in run 2 (4.489 above 4.2) and scores a pass on the run 5 record (3.780).
  - The exploratory sample stands outside the rounding rule: its maxima are point values that lower-bound the supremum,
    and the 4.1 beside the Olver bound is a sampled value of eps / (1 - eps), not a retained bound.
