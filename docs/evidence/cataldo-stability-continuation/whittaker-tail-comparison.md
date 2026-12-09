# Whittaker comparison for the outer tail near the turning point

Status: design record with an exploratory run. The predictions below are committed before the exploratory run
of [whittaker_tail_explore.py](whittaker_tail_explore.py); results follow them in the same record. No enclosure
(ball-arithmetic) computation has run. This record continues item 2 after
[outer-potential-exact.md](outer-potential-exact.md), whose Liouville-Green (LG) bound on the left edge of the count
rectangle is 0.614 at l_out = 2000 and 10.46 at l_out = 400, and whose "Next discriminating step" it executes.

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
