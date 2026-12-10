# Whittaker comparison for the outer tail near the turning point

Status: design record with an exploratory run. The predictions below were committed (ad3722289) before the
exploratory run of [whittaker_tail_explore.py](whittaker_tail_explore.py); results and the prediction for the rigorous
version follow them in the same record. No enclosure (ball-arithmetic) computation has run. This record continues item 2 after
[outer-potential-exact.md](outer-potential-exact.md), whose Liouville-Green (LG) bound on the left edge of the count
rectangle is 0.614 at l_out = 2000 and 10.462 at l_out = 400, and whose "Next discriminating step" it executes.

## Setting

The outer equation is u'' = (kappa^2 (1 + a / rho) + V_inf / rho^2 + delta V) u with kappa = s / sqrt(3), a = 4/3,
V_inf = (C^2 - 8 C + 384) / 64 and abs(delta V) <= M / rho^3, M = 14.3586, on rho >= 5 for C in [16/5, 10]. Its
delta V = 0 part is Whittaker's equation in z = 2 kappa rho with k = -a kappa / 2 and m^2 = V_inf + 1/4
(DLMF 13.14.1: W'' + (-1/4 + k / z + (1/4 - m^2) / z^2) W = 0). The decaying solution is u = W (1 + h), W = W_{k,m}(z).

## Exploratory samples taken before the predictions

- A timing probe of mpmath whitw at s = 7e-4 + 0.01 i, C = 16/5, rho = 396, 1996 and 50000 (3 evaluations; 0.7 to 7 ms each).
  It returned |W| = 1.24, 0.461 and 1.7e-9, and |W_{-k,m}(-z)| = 1.48, 2.24 and 6.0e8.
- The self-test of the script (controls only; seconds): Wronskians of DLMF 13.14.26 and 13.14.30 to 1e-30, the
  Whittaker equation residual 1e-31, kernel invariance under the choice of the second solution 4e-31, the reduction
  identity of the next section to 5e-16, and an exactly solvable perturbation described below.

## Volterra equation and the reduction of the kernel

Write q0 = kappa^2 (1 + a / rho) + V_inf / rho^2, so W'' = q0 W (derivatives in rho). Let Y be any solution independent
of W, with Wr = W Y' - W' Y constant. The decaying solution of u'' = (q0 + delta V) u that satisfies u / W -> 1 solves

    u(rho) = W(rho) + int_rho^inf G(rho, tau) delta V(tau) u(tau) d tau,  G = [W(rho) Y(tau) - Y(rho) W(tau)] / Wr.

(G(rho, rho) = 0 and d_rho G = -1 on the diagonal, so u'' - q0 u = delta V u.) With u = W (1 + h):

    h(rho) = int_rho^inf K(rho, tau) delta V(tau) (1 + h(tau)) d tau,  K = G W(tau) / W(rho).

Since (Y / W)' = Wr / W^2, K collapses to K(rho, tau) = W(tau)^2 int_rho^tau W(sigma)^-2 d sigma and
d_rho K = -(W(tau) / W(rho))^2. The kernel names neither Y nor Wr, so the choice of Y and the Wronskian value enter
only through a majorant of |K|, not through K. The script checks the identity to 5e-16 against the G form.

### Consequences

1. **Product majorant.** |K(rho, tau)| <= |W(tau) Y(tau)| / |Wr| (1 + |Y(rho) W(tau)| / |W(rho) Y(tau)|). The brief's
   first-order quantity is the first term. It depends on Y: W_{-k,m}(-z) and W are both of size |z|^(1/2 - m) below the
   turning point, so |W Y| there scales as |z|^(1 - 2m), not as rho / (2 m), and the majorant is loose. M_{k,m}(z)
   is the recessive-dominant partner, |W M| ~ rho / (2 m).
2. **Monotone-modulus majorant.** If W has no zero on [rho_out, inf) and |W| does not increase there, then
   |K(rho, tau)| <= tau - rho and |d_rho K| <= 1. Picard iteration on the Volterra equation (kernel majorant
   tau - rho_out, nondecreasing in tau) gives, for every rho >= rho_out:

       |h| <= exp(M / (2 rho_out)) - 1,   |h'| <= (M / (2 rho^2)) exp(M / (2 rho_out)),

   from int_{rho_out}^inf M tau^-3 (tau - rho_out) d tau = M / (2 rho_out). The bound names no s and no C: the left
   edge enters through the certificate that |W| does not increase. The numbers are 0.0183 at rho_out = 396, 0.0036 at
   1996 and 7.2e-4 at 9995. The bound loses the factor 2 m ~ 5 against the true kernel near the turning point, and
   a factor of order |kappa| rho beyond it.
3. **Why the Bessel control differs.** The LG control had delta V = -1 / (4 rho^2) and an exact error of 0.086 at
   kappa = 4e-4 + 3e-3 i, rho = 390. The Whittaker comparison absorbs that term into m, so the remainder decays as
   rho^-3 and int delta V tau d tau converges.
4. **Scope.** The identity and the bounds hold on the real ray rho in [rho_out, inf) for complex kappa because they
   use only the ordinary differential equation along that ray; no analytic continuation is involved.
   Real-variable statements are limited to the cited expansions (the obstruction section).

## Predictions for the exploratory run

Inputs: C in {16/5, 3277023/1000000, 10}; s = 7e-4 + i y with y in {1e-4, 1.85e-3, 5e-3, 1.004e-2, 3e-2} (1.85e-3 and
1.004e-2 are the LG argmax of outer-potential-exact.md at l_out = 2000 and 400); rho_out = 396 and 1996; 6
Gauss-Legendre nodes per panel in ln(tau) on [rho_out, 2e5] (panels split at 1996); 30-digit mpmath. The LG value is
outer_tail_olver.variation at the same point (a point box, rigorous for that point). The control is the self-test
above: kernel orientation (the reversed kernel fails), Wronskian branch (the other branch fails), and an exact
perturbation delta V = 0.05 / rho^2, for which exact h = W_{k,m'} / W_{k,m} - 1 with m'^2 = m^2 + 0.05 agrees with the
first-order sum to 1.1 percent at rho = 396.

Derivation of the intervals: near the turning point |K| ~ tau / (2 m), so V_K ~ D / (2 m rho_out) with D ~ 14.35 and
m ~ 2.56 (0.0071 at 396, 0.0014 at 1996); past the turning point rho_t ~ m / abs(kappa), |K| ~ 1 / (2 abs(kappa)), so
V_K ~ D / (4 abs(kappa) rho_out^2).

| # | Quantity (sup-kernel integral V_K, C = 10 unless noted) | Prediction | Counts against |
|---|---|---|---|
| E1 | V_K at rho_out = 396, y = 1e-4 and 1.85e-3 | [0.0055, 0.009] | outside |
| E2 | V_K at 396, y = 5e-3 / 1.004e-2 / 3e-2 | [0.004, 0.008] / [0.0025, 0.0055] / [4e-4, 2.5e-3] | outside |
| E3 | V_K at rho_out = 1996, y = 1e-4 and 1.85e-3 | [0.0010, 0.0016] | outside |
| E4 | V_K at 1996, y = 5e-3 / 1.004e-2 / 3e-2 | [1.5e-4, 5e-4] / [8e-5, 3e-4] / [2e-5, 1e-4] | outside |
| E5 | LG V over V_K at the two LG argmax points | at least 100 at both | below 30 at either |
| E6 | Product majorant, Y = W_{-k,m}(-z), over the M majorant at y = 1e-4, rho_out = 396 | at least 10 | below 3 |
| E7 | max over nodes of |W(later)| / |W(earlier)| and of Re(W'/W) | at most 1 and below 0 in all 15 cases | any case above |
| E8 | trivial-kernel quadrature over M / (2 rho_out) | in [0.85, 1.0] at every case | outside |
| E9 | true h(rho_out) (inward integration of the full equation) | below V_K, above 0.2 V_K for y <= 5e-3; first-order h within 25 percent of it | above V_K, or outside the 25 percent |
| E10 | true abs(h') | below the first-order bound int abs(delta V) abs(W(tau) / W(rho_out))^2 d tau, itself at most M / (2 rho_out^2) | above |

Reading rule: E1 to E5 decide whether the Whittaker comparison beats LG at first order (the stop exit applies if
E5 fails); E7 decides whether the monotone-modulus majorant applies; E9 gives the looseness of V_K against the true
error. A node-doubling check (12 nodes per panel) at one case bounds the quadrature error.

## Results of the exploratory run

Runs on the compute workstation (mpmath 1.3.0, python-flint 0.9.0 for the LG value), records
[whittaker-tail-explore.json](whittaker-tail-explore.json) (6 nodes per panel, the predicted configuration; 20 cases of
four C values and five Im s; 1370 evaluations of W, Y, M or U) and
[whittaker-tail-explore-nodes12.json](whittaker-tail-explore-nodes12.json) (12 nodes per panel; 2390 evaluations).
Both are exploratory. The Whittaker-side numbers below (V_K, the first-order sums, the reference values and every ratio
of them) are estimates, and none is an enclosure; the LG values are point-box bounds (the lg_V key of the first record),
printed rounded up at their precision, with the epsilon column exp(lg_V) - 1 of that key rounded up; the last column
divides the record values. Every integral is a node-quadrature estimate with the tail beyond rho = 2e5 cut and the
supremum over a node grid, so its error has no fixed sign (V_K moved down by 9 to 17 percent and up by 54 percent
between 6 and 12 nodes in different cases). The reference value of abs(h), which the pre-run rows and the JSON keys
h_true, h_prime_true and log_derivative_relative_error_true call "true", is a second estimate: a finite-start inward
integration of the full equation, with no enclosure of its start, step or tail error. The brief's budget was a few
hundred evaluations; the runs, the controls and the probes below used about 4000, at 5 ms each.

### Whittaker against LG (C = 10; the other three C values differ by at most 9.5 percent in V_K)

| Im s | rho_t = m / abs(kappa) | rho_out | LG V | LG exp(V) - 1 | V_K (12 nodes) | reference abs(h) | LG V / V_K |
|---|---|---|---|---|---|---|---|
| 1e-4 | 6275 | 396 | 0.128 | 0.137 | 5.47e-3 | 5.45e-3 | 23 |
| 1e-4 | 6275 | 1996 | 0.112 | 0.118 | 8.21e-4 | 8.19e-4 | 136 |
| 1.85e-3 | 2243 | 396 | 0.937 | 1.56 | 5.69e-3 | 5.40e-3 | 165 |
| 1.85e-3 | 2243 | 1996 | 0.590 | 0.804 | 7.03e-4 | 6.34e-4 | 839 |
| 5e-3 | 879 | 396 | 3.97 | 51.9 | 5.89e-3 | 4.98e-3 | 674 |
| 5e-3 | 879 | 1996 | 0.0676 | 0.0699 | 3.56e-4 | 3.03e-4 | 190 |
| 1.004e-2 | 441 | 396 | 10.1 | 2.26e+4 | 4.87e-3 | 3.64e-3 | 2059 |
| 1.004e-2 | 441 | 1996 | 0.0244 | 0.0247 | 1.83e-4 | 1.54e-4 | 133 |
| 3e-2 | 148 | 396 | 0.0530 | 0.0545 | 2.06e-3 | 1.32e-3 | 26 |
| 3e-2 | 148 | 1996 | 7.42e-3 | 7.45e-3 | 6.97e-5 | 5.19e-5 | 106 |

- **Worst case over the grid.** LG V is 10.1 at rho_out = 396 and 0.590 at 1996 (the enclosure maxima of
  outer-potential-exact.md, 10.462 and 0.614, sit at the same Im s). V_K is 5.9e-3 and 8.3e-4 (maximum over the 20
  rows and both node counts), and the largest reference abs(h) is 5.45e-3 and 8.19e-4. The ratios of LG V to V_K are 1700
  and 710.
- **The brief's product majorant (C = 10, 12 nodes).** int abs(delta V) abs(W M) / abs(Wr) is 6.6e-3, 6.9e-3, 7.2e-3,
  6.2e-3 and 1.7e-3 at rho_out = 396 for Im s = 1e-4, 1.85e-3, 5e-3, 1.004e-2 and 3e-2, and 1.0e-3, 9.0e-4, 3.2e-4,
  1.6e-4 and 5.5e-5 at 1996. With Y = W_{-k,m}(-z) it is 3.5e+2, 2.0, 3.2e-2, 5.6e-3 and 1.4e-3 at 396 and 1.5e-2,
  1.0e-3, 3.2e-4, 1.6e-4 and 5.2e-5 at 1996. The M majorant lies 20 to 28 percent above V_K where the turning point
  sits at or beyond rho_out and 16 percent below it at Im s = 3e-2 (it omits the second kernel term). The Y majorant
  is 5.4e+4 and 290 times the M majorant at 396 for Im s = 1e-4 and 1.85e-3, and agrees with it within 5 percent from
  Im s = 5e-3 at 1996.
  The divisor for Y = W_{-k,m}(-z) is abs(Wr) = 2 abs(kappa) abs(exp(k pi i)) (DLMF 13.14.30 in z with dz / d rho = 2 kappa;
  wr_y in the script), so below the turning point abs(W Y) / abs(Wr) scales as abs(z)^(1 - 2m) / (2 abs(kappa)), and the
  quoted Y majorants include the division.
- **Looseness of the monotone-modulus bound.** The bound exp(M / (2 rho_out)) - 1, conditional on the certificate, is
  3.1 to 3.6 times V_K at rho_out = 396 for Im s <= 5e-3 and 4.4 to 5.9 times at 1996 for Im s <= 1.85e-3 (both node
  counts, four C values), and 9.2 to 11.2 times at 1996 for Im s = 5e-3. At Im s = 3e-2 (abs(kappa) rho_out = 6.9 and
  35) the ratios are 8.9 to 10.4 at 396 and 52 to 88 at 1996. The pre-run estimate was the factor 2 m ~ 5 near the
  turning point and a factor of order abs(kappa) rho beyond it. Each ratio sets a bound against one estimate, so it
  carries the quadrature uncertainty of V_K.
- **The first-order integral against the reference value.** The reference abs(h(rho_out)) is an estimate, not an
  enclosure: an inward integration of the full equation (DOP853, rtol 1e-12) from rho_s = 88598.5 (the script's 1996 +
  max(4e4, 35 / Re kappa)) that imposes u = W and u' = W' there, that is h = 0 and h' = 0. The start error is set by
  the amounts h(rho_s) and h'(rho_s) by which the start data differ from the decaying solution (inference), and
  abs(h(rho_s)) is at most exp(M / (2 rho_s)) - 1 = 8.11e-5 (rounded up) only if abs(W) does not increase on [rho_s,
  inf). That monotone-modulus condition is the open certificate of this record: E7 samples Re(W' / W) at the
  quadrature nodes up to 2e5 and nowhere beyond, so the figure is conditional and exploratory. The step and tail
  errors are unenclosed, and 8.11e-5 is 1.5 to 6.1 percent of the reference at 396 and 9.9 to 156 percent at 1996 (Im
  s = 1e-4 to 3e-2, C = 10), so at Im s >= 1e-2 and rho_out = 1996 it is 52 percent or more of the reference. The
  first-order sum matches the reference to 0.34 percent at every rho_out = 396 case with Im s <= 1.004e-2 (12 nodes;
  0.241 percent at Im s = 1.004e-2, C = 10). V_K
  exceeds the reference by 0.3, 5, 18, 34 and 56 percent at 396 and by 0.2, 11, 17, 18 and 34 percent at 1996 for Im s
  = 1e-4, 1.85e-3, 5e-3, 1.004e-2 and 3e-2 (C = 10, 12 nodes); abs(z) = 2 abs(kappa) rho_out is 0.32, 0.90, 2.3, 4.6
  and 13.7 at 396.
- **Where the sup-kernel bound is near tight.** The excess of V_K over the reference rises with Im s at each rho_out
  (arg kappa = 0.14, 1.21, 1.43, 1.50 and 1.55 rad), and abs(z) = 2 abs(kappa) rho_out does not order the cases across
  rho_out: abs(z) is 1.6 at rho_out = 1996, Im s = 1e-4 (excess 0.2 percent) and 0.90 at 396, Im s = 1.85e-3 (5
  percent), and 4.6 at both 396, Im s = 1.004e-2 (34 percent) and 1996, Im s = 1.85e-3 (11 percent). A turning point
  at or beyond rho_out does not suffice either: at Im s = 1.004e-2 and rho_out = 396 the turning point rho_t = 441
  lies beyond rho_out and V_K exceeds the reference by 34 percent. The limiting forms are consistent with this
  ordering (derivation, not enclosed). As abs(z) -> 0, W ~ c z^(1/2 - m) with c a ratio of Gamma functions, the phases
  of W(tau)^2 and of int W^-2 cancel, and K = (tau / (2 m)) (1 - (rho / tau)^(2 m)) is real and positive for every
  kappa. For abs(z) well above 2 m (DLMF 13.14.21, qualitative: W ~ e^(-z/2) z^k), K ~ (1 - exp(-2 kappa (tau - rho)))
  / (2 kappa), which is real and positive only for real kappa and acquires a phase as arg kappa grows toward pi / 2,
  so abs(K) then exceeds the signed integrand. Near abs(z) = 2 m ~ 5 the kernel passes between the two forms;
  where arg kappa is large the real-positive argument fails in that region.
- **Log derivative.** The reference relative deviation of u' / u from W' / W is 3.7e-4 to 4.4e-3 at rho_out = 396 and
  2.7e-6 to 5.2e-4 at 1996. Differentiating the Volterra equation with d_rho K = -(W(tau) / W(rho))^2 gives
  abs(h'(rho)) <= I1(rho) (1 + sup abs(h)), where I1 = int abs(delta V) abs(W(tau) / W(rho))^2 d tau is the first-order
  integral and the supremum runs over [rho, inf); the step uses no monotonicity (derivation). The monotone-modulus
  condition enters the analytic bound alone: under it I1 <= M / (2 rho^2) and sup abs(h) <= exp(M / (2 rho_out)) - 1, so
  abs(h') <= (M / (2 rho^2)) exp(M / (2 rho_out)), with exp(M / (2 rho_out)) = 1.0182949 at 396 and 1.0036034 at 1996.
  I1, V_K (a quadrature estimate of the sup-kernel integral, which stands in for sup abs(h)) and the reference abs(h')
  are estimates that use no such condition. At 12 nodes the reference abs(h') over I1 is at most 0.9991 at all 40 case
  points. At 6 nodes it exceeds 1 at four case points, all at Im s = 1e-4 and rho_out = 1996 (1.0268 for C = 16/5 and
  3277023/1000000, 1.0288 for C = 8, 1.0316 for C = 10). The reference abs(h') is the same number in the two records, so the whole move of the ratio at C = 10 from 1.0316 to
  0.9991 or below is the 3.3 percent rise of I1 between 6 and 12 nodes. The derivative bound carries the supremum of
  abs(h) over the tail, which the point estimate abs(h(rho_out)) = 8.2e-4 does not bound; the factor 1 + sup abs(h) is
  estimated at 1.00083 with that point estimate or with V_K (8.27e-4 at 6 nodes) and is at most 1.0036034 under the
  monotone-modulus condition. Both lie below the 3.16 percent, which stays unapportioned between the quadrature of I1 and
  the error of the reference. I1 stays below M / (2 rho_out^2) (at most 0.77 of it).
- **Quadrature.** V_K at 6 against 12 nodes differs by 0 to 1.5 percent at rho_out = 396 (5 percent at Im s = 3e-2) and
  by 1 to 17 percent at 1996 (54 percent at Im s = 3e-2, where the value is 4.5e-5 to 7.0e-5). The signed first-order h
  oscillates with period pi / Im kappa and is unresolved at 12 nodes for Im s >= 1e-2 at rho_out = 1996 (ratio to the
  reference value 0.82 and 1.30). Neither affects the order of magnitude. Node doubling measures the sensitivity of an
  estimate to the node count and bounds no error; each 12-node value is an estimate as well.
- **Controls.** The script's self-test passes: the Wronskians of DLMF 13.14.26 and 13.14.30 to 1e-30 (the other branch
  of W_{-k,m} differs by 5e-3, so the control separates them), the Whittaker equation, the log-derivative formula, the
  invariance of K under Y and the reduction identity (5e-16). The exactly solvable perturbation delta V = 0.05 / rho^2
  (exact abs(h) = 0.0247 at rho = 396, Im s = 1.85e-3, C = 10) is reproduced by the first-order sum to 1.1 percent,
  and the sum with the kernel reversed misses by 199 percent.

### Predictions scored

| # | Result | Score |
|---|---|---|
| E1 | V_K = 5.469e-3 (Im s = 1e-4) and 5.673e-3 (1.85e-3) against [0.0055, 0.009] | 1 of 2: the first lies 0.6 percent below the interval |
| E2 | 5.85e-3, 4.80e-3, 1.96e-3 | pass 3 of 3 |
| E3 | 8.27e-4 and 6.77e-4 against [0.0010, 0.0016] | fail 2 of 2, below the interval |
| E4 | 3.90e-4, 2.21e-4, 4.52e-5 | pass 3 of 3 |
| E5 | LG V / V_K = 839 to 871 and 2059 to 2089 at the two LG argmax points (12 and 6 nodes) | pass |
| E6 | Y = W_{-k,m}(-z) majorant over the M majorant at Im s = 1e-4, rho_out = 396: 5.4e+4 (the Y majorant is 354 at C = 10, above the LG value 0.13) | pass |
| E7 | max |W(later)| / |W(earlier)| over node pairs 0.987 (6 nodes) and 0.9965 (12); max Re(W' / W) = -4.04e-4 | pass in all 20 rows (the 15 predicted and the C = 8 rows) |
| E8 | trivial-kernel quadrature over M / (2 rho_out) in [0.891, 0.994] | pass |
| E9 | reference abs(h) below V_K: yes except Im s = 3e-2 at 1996 with 6 nodes (quadrature; passes at 12); within 25 percent of the first-order sum: yes at 396 (5 percent at most) and at 1996 for Im s <= 5e-3 (9 percent); no at 1996 for Im s >= 1e-2 | mixed |
| E10 | reference abs(h') below the first-order integral I1 | miss at 6 nodes, the predicted configuration: the ratio exceeds 1 at 3 of the 30 predicted case points (1.0268, 1.0268 and 1.0316 at Im s = 1e-4, rho_out = 1996, C = 16/5, 3277023/1000000 and 10) and at 1 of the 10 C = 8 points (1.0288); pass at 12 nodes (ratio at most 0.9991 at all 40 case points); the reference abs(h') is the same in both records, so the move from 1.0316 to below 1 is the 3.3 percent rise of I1 between node counts, and the factor 1 + sup abs(h) that I1 omits is estimated at 1.00083 there and is at most 1.0036034 under the monotone-modulus condition (Results, "Log derivative") |

- **E3 and E1 misses.** They overestimate V_K by 20 to 40 percent. The estimate D / (2 m rho_out) assumes K = tau / (2 m);
  the sup-kernel is abs(K(rho_out, tau)) = (tau / (2 m)) (1 - (rho_out / tau)^(2 m)) in the power-law range, where K is
  real, and saturates near 1 / (2 abs(kappa)) as a modulus above the turning region, where K acquires a phase. The misses lie
  on the safe side. The stop exit does not apply: E5 holds, with ratios of 839 and
  above against the threshold of 100 at the two argmax points, and 23 at the weakest case (Im s = 1e-4, rho_out = 396,
  where LG itself is 0.13).
- **Script defect found in the first run.** The first full run, made after the predictions commit, mislabeled the
  h_true column (the t_eval order of the inward integration ran from the larger rho_out, the label from the smaller),
  which produced h values of order 1. The V_K and first-order columns do not use that path and were unchanged. The fix
  changed no prediction, and every number above comes from the rerun.

## Prediction for the rigorous version

Two statements, both over every left-edge segment with Im s <= 0.1 and every C in [16/5, 10], at the integer rho_out of
l_out. The top and right edges keep the LG bounds (6.1e-4 at 396). For Im s in [0.1, 3] on the left edge the LG value
at C = 10 is 1.2e-2 at 396 and 2.2e-3 at 1996 for Im s = 0.1 (exploratory point values; 3.9e-3 and 7.3e-4 at 0.3, falling
as 1 / abs(kappa)), below R1 and above R2, so LG keeps that part of the edge and the split in Im s moves up as the
certificate of R1 or R2 allows.

| # | Quantity | Prediction | Counts against |
|---|---|---|---|
| R1 | Monotone-modulus bound exp(M / (2 rho_out)) - 1, M = 14.3586, on a certificate of non-increasing abs(W) | 0.01829 at l_out = 400 (interval [0.0180, 0.0185]); 0.003603 at 2000 ([0.00355, 0.00365]); 7.19e-4 at 10000 | any value outside the intervals when the certificate passes; a certificate that fails on a box (then the bound grows by (1 + delta)^2 with delta the measured rise of abs(W), and R1 is not stated for that box) |
| R2 | Enclosed sup-kernel bound exp(Omega) - 1, Omega = int abs(delta V) sup_rho abs(K) | [5.9e-3, 1.0e-2] at 400, maximum at Im s in [2e-3, 8e-3] and C in [9.9, 10]; [8.2e-4, 1.6e-3] at 2000, maximum at Im s <= 2e-3 and C near 10 | below 0.99 of the largest exploratory true abs(h) (5.45e-3 and 8.19e-4), which any valid enclosure exceeds; above R1; a maximum at Im s >= 2e-2 |
| R3 | enclosed bound on the relative deviation of u' / u from W' / W, abs(h') / (abs(W' / W) (1 - abs(h))), at the maximizing s, with abs(h') from the first-order integral (R2 type) or from M / (2 rho^2) (R1 type) | R2 type [6e-3, 1.0e-2] at 400 and [5.5e-4, 1.0e-3] at 2000; R1 type [1.1e-2, 1.4e-2] at 400 and [1.5e-3, 1.9e-3] at 2000 | values outside the intervals |

R3 was revised before any rigorous run. Its first form ("at most 6e-3 at 400 and 1e-3 at 2000") was set from the true
deviations (4.4e-3 and 5.2e-4), which a bound cannot undercut: at Im s = 1.004e-2, C = 10, rho_out = 396 the first-order
integral gives 7.0e-3 and the M / (2 rho^2) majorant 1.24e-2 (with abs(W' / W) = 3.8e-3 from the exploration), and at 1996
the two give 6.3e-4 and 1.7e-3.

Against the item-2 stop report, the left-edge margin falls from 0.85 (l_out = 2000) to 3.6e-3 under R1 and about 1e-3
under R2, below the 0.1 that the prediction of outer-potential-exact.md fixed, and the l_out = 400 bound falls from 10.46
to 0.018 under R1. The rectangle bound is then the left-edge Whittaker value under R1, and under R2 the larger of that value and the
LG value at the split (1.2e-2 at 396 for Im s = 0.1).

Cheapest decisive test: point evaluations of Re(W' / W) in Arb over rho in [rho_out, 2e5] at the worst boxes. They can
refute R1 (any value at or above 0 ends it) and, passing, support it without proving it; the proof is the interval
Riccati enclosure of obstruction 5 below. The exploratory margin is smallest at large rho, where Re L approaches
-Re kappa = -4.0e-4 against abs(L) up to 5.8e-2 at the split Im s = 0.1 (Re L / abs(L) = -7e-3 there, -0.023 at
Im s = 0.03, session samples unretained). Evaluating at 1e3 rho values for s = 7e-4 + 0.1 i, 7e-4 + 0.03 i and
7e-4 + 1e-4 i at C = 3.2, 8 and 10 costs seconds.

The error of each comparison is relative to a different approximant (W on the Whittaker part of the edge, f^(-1/4) exp(-xi) on
the others). What carries across segments is the enclosure of u' / u at rho_out, which the Rouche comparison consumes;
each segment's bound converts to it through its own approximant.

## Disclosures

- **Evaluation count.** The brief allowed a few hundred evaluations. The two records took 1370 and 2390, the controls
  and probes about 300 more, each 1 to 10 ms.
- **C = 8 added after the predictions commit.** It probes the degenerate order m = 5/2 (2m integer). The rows at the
  other three C are unchanged to every printed digit by the rerun from the committed head, and the first-order sum agrees
  with the reference estimate at C = 8 as elsewhere.
- **Unretained session probes.** (a) A python-flint probe of acb.hypgeom_u with ball inputs at s = 7e-4 + 1.85e-3 i
  (C = 10, 128 bits; widths 1e-6 to 4 in rho; z, a and b in turn; C-boxes of width 1e-4 to 1e-2; C = 8, 7.9, 7.999 and
  8.001 points), whose numbers stand in the obstruction list. (b) Point values of the LG bound and of Re L / abs(L) at
  Im s = 0.03, 0.1, 0.3, 1 and 3, C = 10, 20 log-spaced rho in [396, 2e5]: LG V at 396 is 5.3e-2, 1.2e-2, 3.9e-3,
  1.2e-3 and 3.9e-4, at 1996 7.5e-3, 2.2e-3, 7.3e-4, 2.2e-4 and 7.3e-5; Re L / abs(L) lies in [-3.8e-2, -2.3e-2],
  [-7.3e-3, -7.0e-3], -2.3e-3, -7.0e-4 and -2.3e-4. They set the split at Im s = 0.1 and motivate the Riccati route.
- **Equations quoted from memory.** DLMF 13.14.1 and 13.3.22 were not opened; the script verifies them numerically (the
  Whittaker equation to 1e-31 and the log-derivative formula to 1e-30). DLMF 13.14.20, 13.14.21, 13.14.26 to 13.14.30,
  13.7, 13.20 and 13.21 were read from the DLMF pages through a summarizer, which transcribed the garbled rendering;
  13.14.26 and 13.14.30 were confirmed numerically.
- **Post-run changes to pre-run text.** Commit 2eb5b13ec replaced the last sentence of Consequences 2 (the factor 2 m
  ~ 5 against the true kernel) with a factor of 3 to 4 against V_K ("exploratory ratio 3.0 to 4.3 at Im s <= 5e-3")
  and added to the Inputs line of the exploratory predictions the pointer "C = 8 was added after this commit"; the
  committed wording of both is restored, and the C = 8 bullet above carries the note. The two retained records do not
  reproduce the range 3.0 to 4.3 (Results, "Looseness of the monotone-modulus bound"). Commit 5719c204d changed 10.46
  to 10.462 in the Status paragraph (the cited bound rounded up), which stays; commit 51d40f50c rewrote the Status
  paragraph to name the predictions commit (ad3722289) and the sections that follow.
- **Corrections recorded here and not made in the pre-run text.**
  (a) Consequences 1 gives the small-argument size of abs(W Y) as abs(z)^(1 - 2m) without the Wronskian divisor. The
    product majorant divides by abs(Wr) = 2 abs(kappa) abs(exp(k pi i)), so abs(W Y) / abs(Wr) scales as abs(z)^(1 -
    2m) / (2 abs(kappa)); the script and the quoted Y majorants include the divisor.
  (b) The derivation of the intervals before the predictions table writes moduli (abs(K) ~ tau / (2 m) near the
    turning point, 1 / (2 abs(kappa)) past it). K is real and positive for every kappa only in the power-law range and
    acquires a phase with arg kappa beyond it (Results, "Where the sup-kernel bound is near tight").
  (c) The row E10 and the R1 type of R3 use the first-order integral and M / (2 rho^2) without the factor 1 + sup
    abs(h) of the derivative bound (M / (2 rho^2)) exp(M / (2 rho_out)) in Consequences 2. The factor exp(M / (2
    rho_out)) is 1.0182949 at 396 and 1.0036034 at 1996, so it takes the R1-type values 1.24e-2 and 1.7e-3 of the R3
    note to about 1.26e-2 and 1.71e-3; the inputs carry two digits, and their upper roundings 1.245e-2 and 1.75e-3
    give 1.27e-2 and 1.76e-3. All four values stay inside [1.1e-2, 1.4e-2] and [1.5e-3, 1.9e-3]. The R2 type gains at
    most exp(Omega), which is 1.01006 at 396 and 1.0016013 at 1996 for the upper ends 1.0e-2 and 1.6e-3 of the R2
    intervals; 7.0e-3 and 6.3e-4 stay inside [6e-3, 1.0e-2] and [5.5e-4, 1.0e-3]. The Results rescore E10.
  (d) The rows E9 and E10, the Reading rule (a node-doubling check "bounds the quadrature error"), the rows R2 and R3
    and the JSON keys h_true, h_prime_true, log_derivative_relative_error_true and truth_start call the finite-start
    reference integration "true". It is an estimate with no enclosure of its start, step or tail error, and node
    doubling measures the sensitivity to the node count, not an error. The R2 falsifier "below 0.99 of the largest
    exploratory true abs(h), which any valid enclosure exceeds" holds to the accuracy of that estimate.
- **LG cells of the comparison table.** The key lg_eps of the record is math.expm1(lg_V) in double precision, rounded to
  nearest, and an earlier printing of the table gave the LG cells to nearest. Seven cells lay below the record values: LG
  V 0.111, 0.936 and 10.0, and exp(V) - 1 0.136, 1.55, 0.803 and 0.0544. The table now prints each LG V from lg_V and
  each exp(V) - 1 from the same record value (60-digit Decimal arithmetic agrees with lg_eps to 10 digits), both rounded
  up at the printed precision: 0.112, 0.937, 10.1, 0.137, 1.56, 0.804 and 0.0545 replace the seven. The ratio column
  divides the record values.
- **Cited bounds printed rounded up.** outer-potential-exact.md prints the left-edge bounds 10.462 at l_out = 400 and
  0.6136 at 2000 (V_upper of the run 5 record, rounded up: 10.46182485853 and 0.613579136285), and states abs(delta V) <=
  M / rho^3 with M = 14.3585005 rounded up to 14.3586. The Status paragraph and the Results print 10.462 and 0.614; the
  prediction for the rigorous version prints 10.46 and stays as committed. Its R1 values are exp(M / (2 rho_out)) - 1 =
  0.0182949, 0.00360332 and 7.18547e-4 at rho_out = 396, 1996 and 9995, which are 0.018295, 0.0036034 and 7.1855e-4
  rounded up. That section prints 0.01829 and 0.018 at l_out = 400, 0.003603 at 2000, 7.19e-4 at 10000 and the margin
  3.6e-3 under R1 (3.6033e-3), and Consequences 2 prints 0.0183, 0.0036 and 7.2e-4, of which 0.0036 lies below 0.00360332
  and reads 0.0036034 rounded up (the section is restored pre-run text and keeps its print); the last section of this
  record prints 0.0183, 0.00361 and 7.19e-4. Every use of M in this record, in the script (M_MAJORANT) and in the JSON
  values takes 14.3586; the derivation of the intervals before the predictions table writes D ~ 14.35 as an approximation.

## What the rigorous version needs

Analytic inputs, each with its source and its scope:

1. **Wronskians.** DLMF 13.14.30 (W{W_{k,m}(z), W_{-k,m}(e^{-pi i} z)} = e^{k pi i}) and 13.14.26
   (W{M_{k,m}, W_{k,m}} = -Gamma(1 + 2m) / Gamma(1/2 + m - k)). Both are identities of analytic functions, so complex k
   and z are covered; the script verified them numerically at one complex point. The reduction of K removes the need.
2. **Behavior of W at infinity.** DLMF 13.14.21, W_{k,m}(z) ~ e^{-z/2} z^k for |ph z| <= 3 pi / 2 - delta, and 13.14.20 for M
   (|ph z| <= pi / 2 - delta). Both are qualitative (no remainder).
3. **Remainder bounds for the tail.** DLMF 13.7(ii) (eq. 13.7.5 to 13.7.9, from Olver 1965) bounds the large-z expansion of
   U(a, b, z) in the sectors of its Figure 13.7.1. The page does not state a restriction to real a, b; the source
   (Olver 1965) was not opened, so the statement is unverified here. An alternative that needs no new source: apply
   outer_tail_olver.py to the comparison equation itself (delta V = 0, g = -1 / (4 rho^2)), which is rigorous on
   complex rays and gives W = f^(-1/4) exp(-xi) (1 + h_W) on rho >= rho_1 together with a bound on abs(h_W) and
   abs(f^(-1/2) h_W').
4. **Uniform expansions in DLMF 13.20 and 13.21 do not apply.** 13.20 covers large m (m ~ 2.5 here, k small, z complex),
   with O(.) remainders and real kappa, mu in the cited proofs (Olver 1980b treats i x, i kappa, i mu); 13.21 covers
   large positive real k (here abs(k) = (2/3) abs(kappa) <= 0.04 for Im s <= 0.1). DLMF attributes the error bounds to Olver 1980b, Dunster 1989 and
   Dunster 2003a, and to Olver 1997b (Ch. 7 s. 11.2, Ch. 10 Ex. 3.4, Ch. 11 Ex. 7.3, Ch. 12 Ex. 12.4.5 to 12.4.6); none
   of these was opened. Real-variable only: 13.20(i) to (iv) and 13.21(i) to (iii) as stated.
5. **Olver's error-control function.** The Volterra bound above uses successive approximation with a kernel majorant
   that depends on tau alone: with Omega(rho) = int_rho^inf k(tau) abs(delta V) d tau and abs(K(rho, tau)) <= k(tau),
   the n-th difference of iterates is at most Omega^n / n!, so abs(h) <= exp(Omega) - 1. The argument is the one of
   the real-variable theorem DLMF 2.7.20 to 2.7.25 that outer_tail_olver.py uses (Olver 1997b Ch. 6; not opened here). It runs on moduli, so complex kappa along a real
   rho-ray needs no change. The majorant k comes from the properties of W, not from an error-control function of W.
6. **Majorant of delta V.** M = 14.3586 on rho >= 5 (outer-potential-exact.md, enclosed).

Computational obstructions (python-flint 0.9.0, exploratory probes at s = 7e-4 + 1.85e-3 i, C = 10):

1. **No Whittaker primitive.** acb has hypgeom_u, hypgeom_1f1, hypgeom_0f1, hypgeom_2f1 and bessel_k; W = e^(-z/2) z^(m + 1/2) U(1/2 + m - k, 1 + 2m, z) and
   M through 1F1 are composed by hand, and W' through DLMF 13.3.22, d/dz U(a, b, z) = -a U(a + 1, b + 1, z).
2. **Ball inputs lose the result at small abs(z).** A point evaluation has relative radius 4e-29 at rho = 396
   (abs(z) = 0.90). A ball of width 1e-6 in z, in a or in b gives relative radius 1.0 (no information) at 396, 1.3e-2 (z),
   2.7e-3 (a) and 2.6e-3 (b) at rho = 1996 (abs(z) = 4.6), and 1.8e-5, 3.5e-6 and 4.8e-6 at rho = 5000 (abs(z) = 11.4).
   These radii are algorithmic inflation, since the true variation of U over such a ball is of the order of the width
   times abs(U' / U). A ball over a rho-piece, an s-box or a C-box therefore cannot go through U in the region that
   matters.
3. **Boxes in C.** At rho = 1996 (s = 7e-4 + 1.85e-3 i) a C-box of width 1e-4 returns relative radius 6.6e-2 at
   C in [9.9999, 10] and 9.0e-2 at [7.9999, 8.0001]; width 1e-2 returns 1.0 at [9.99, 10], [7.99, 8.01] and [7.0, 7.01].
   The degenerate value C = 8 (m = 5/2 exactly, 2m = 5 an integer, a - b + 1 = -2 - k next to a Gamma pole) is not worse:
   the point evaluation at C = 8, 7.999 and 8.001 has relative radius 6.5e-33 to 7.3e-33, and the exploration at C = 8
   gives first-order and reference errors that agree like those at the other C (1.002 at rho_out = 396). The eight C boxes of
   outer_tail_olver.py (width 0.85) are far too wide for ball-U, and 1e-4 widths need 7e+4 boxes over [16/5, 10].
4. **No sup, no modulus enclosure.** acb.integral needs a holomorphic integrand; nothing encloses sup abs(M / W) or
   sup-kernel integrals over an interval.
5. **Route that avoids obstructions 2 to 4 (hypothesis).** Enclose L = W' / W by the Riccati equation L' = q0 - L^2
   integrated inward from rho_1, where the LG bound for the comparison equation gives L = -f^(1/2) - f' / (4 f) +
   h_W' / (1 + h_W). The inward direction contracts a perturbation as exp(-2 Re kappa (rho_1 - rho)) < 1, since Re L < 0.
   Then abs(W(tau) / W(sigma))^2 = exp(2 int_sigma^tau Re L), so both the certificate (Re L < 0) and the kernel
   majorant (for the sup-kernel version) need parameter boxes through an ODE with ball coefficients, with U evaluated
   at points only. Falsifier: the enclosure width of L at rho_out exceeds 1e-3 abs(L) at the worst box (wrapping of the
   Riccati steps). Cheapest test: the same step on one box with acb Taylor arithmetic at order 12.
6. **Anchor at rho_1 near the left edge.** The LG margin Re kappa / abs(kappa) is 0.023 at Im s = 0.03 and 2e-4 at
   Im s = 3. The Whittaker part of the edge ends at Im s = 0.1, where LG (V <= 1.2e-2 at 396) and the Whittaker bound
   0.0183 meet in order of magnitude.

Not delivered here: the enclosure of the solver's Robin start X' / X (the decaying root of the constant-coefficient
equation at the last node) against W' / W. With the Whittaker comparison this term is computable in closed form at
rho_out (W and W' by point evaluation, error by R3), and it is the next item.

## Item 2 after this record

- **Delivered.** The Volterra statement for W (1 + h) with a Y-free kernel; a monotone-modulus bound that names no s and no C
  (0.0183 at l_out = 400, 0.00361 at 2000, 7.19e-4 at 10000, conditional on the certificate); exploratory first-order
  numbers (estimates, no enclosure), 700 to 2000 times below the LG enclosure at the left-edge maxima, within 0.34 percent of
  the reference estimate at rho_out = 396 for Im s <= 1.004e-2 (12 nodes); the prediction for the rigorous run; the obstruction
  list.
- **Open.** The certificate of non-increasing abs(W) (Re L < 0) as an enclosure over s in the left edge up to Im s = 0.1 and
  C in [16/5, 10]; the tail anchor; the enclosure of the Robin start; epsilon(kappa) at the tracked rows.
- **Next discriminating step.** Interval Riccati enclosure of L at the worst box (obstruction 5), against the exploratory
  Re L from point evaluations.
