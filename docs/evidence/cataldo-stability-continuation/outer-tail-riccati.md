# Riccati enclosure of the decaying outer data

Status: predictions, committed before the full run of [outer_tail_riccati.py](outer_tail_riccati.py). The
exploratory probes taken before them are listed. This record continues item 2 after
[whittaker-tail-comparison.md](whittaker-tail-comparison.md) and executes its obstruction 5 ("interval Riccati
enclosure of L"), on the exact equation in place of the Whittaker comparison equation.

## Mechanism

In the areal variable rho = r - 1 the even equation reads u'' = Q u, with Q = (s^2 / 3)(1 + (4/3) / rho) + V_r(rho; C)
and V_r the exact rational potential of [outer-potential-exact.md](outer-potential-exact.md). For Re(s) > 0 the
decaying solution is unique up to a factor, and L = u' / u solves L' = Q - L^2. The script encloses L at a radius below
the anchor rho_1 = 9995 in four parts:

1. **Anchor.** The Liouville-Green bound of [outer_tail_olver.py](outer_tail_olver.py), evaluated for the box,
   gives L(rho_1) = -f^(1/2) - f' / (4 f) + f^(1/2) eta with |eta| <= eps / (1 - eps).
2. **Approximant.** On each step, a polynomial L~ in (x, ds, dC) = (rho - rho_j, s - s_c, C - C_c), built in double
   precision from the Taylor recursion of the Riccati equation.
3. **Defect.** D = dL~/dx + L~^2 - Q, with coefficients bounded in ball arithmetic or by a stated floating-point
   rounding bound, and the x-tail of Q bounded by a Cauchy estimate.
4. **Error.** For each fixed (s, C), e = L - L~ obeys d|e|/dt <= (2 Re L~ + |e|) |e| + |D| inward. The bound propagates
   a modulus, so the rotation of L~ costs no wrapping.

The decaying solution inherits real coefficients, so L(conj s) = conj L(s), and the upper half of the count rectangle
boundary covers the whole boundary.

What this route replaces: the committed predictions R1 to R3 of
[whittaker-tail-comparison.md](whittaker-tail-comparison.md) concern a Volterra bound relative to the Whittaker
function W. The Riccati route encloses u' / u of the exact equation directly, so it needs neither W nor the
monotone-modulus certificate. R1 to R3 are therefore not run, and their committed text stays as it is.

## Exploratory probes taken before these predictions

All ran on the compute workstation with mpmath 1.3.0 and python-flint 0.9.0, at the worst box that obstruction 5 names:
the left-edge LG segment Im s in [0.0903, 0.1076] that contains Im s = 0.1, with C near 10, and rho_end = 396.

- **Controls.** The self-test encloses the Whittaker comparison equation at s = 7e-4 + 0.0185 i, C = 10, rho = 396.
  It returns a bound of 1.16e-8 (relative 1.3e-6) around a value that mpmath `whitw` matches to 3.9e-11.
  An anchor shifted by 1 percent with a claimed error of zero misses the reference by 3.3e-5, against a claimed bound
  of 1.6e-15.
- **The full segment fails.** The comparison bound exceeds its cap at rho = 8334, after the defect bound grew from
  5e-15 to 1.4e-5. Mechanism: the anchor error mixes in the inward-decaying solution, and its factor exp(2 kappa(s)
  (rho - rho_1)) has s-derivatives growing like (2 (rho_1 - rho) / sqrt(3))^k. A degree-8 model in ds over half-width
  0.0086 cannot carry that factor once (rho_1 - rho) rs is of order one. The measured degree-8 coefficient of the
  start polynomial grew from 62 to 2e13 over 1600 units of rho.
- **Sub-boxes pass.** With 1/16 and 1/64 of the segment's Im width, the relative bounds at rho = 396 are 5.2e-7 and
  2.6e-7. Those runs took 240 and 182 steps and 16 and 12 s.
- **Width in C.** Two C boxes and one C box over [16/5, 10] give the same 5.2e-7 with K_C = 4 at Im s = 0.1. At
  Im s near 8e-3, one C box with K_C = 4 left a defect floor of 7e-10 near rho = 400. There L depends on mu(C) at
  order one below the turning point. K_C = 8 removes the floor: one left-edge box at Im s in [7.8e-3, 8.5e-3] gives
  relative bounds of 2.0e-5 at rho_l(2000) and 4.6e-6 at rho_l(400), in 17 s and 132 MB.
- **One tracked row.** C = 10 was run as a smoke test of the tracked-row path; the rows of Q3 near the threshold were
  not run.

## Predictions

Inputs: the script at the commit that adds this file; the solver's radii rho_l(2000) = 1996.434 and rho_l(400) =
396.973 (the brackets of robin_start_term.rho_of_l); one C box C in [16/5, 10]; N_X = 30, K_S = 8, K_C = 8.

| # | Quantity | Prediction | Counts against |
|---|---|---|---|
| Q1 | Left edge Im s in [0, 0.1076] (138 rectangles, at most two halvings each): relative error bound of L at rho_l(2000) and rho_l(400), maximum over the boxes | every box completes; maximum at most 1e-4 at both radii | a box that fails after two halvings, or a maximum above 1e-3 (the falsifier of obstruction 5) |
| Q2 | Left edge Im s in [0.1076, 3], LG bound V over rho >= rho_l per s segment and C box (outer_tail_olver.variation, refined) | maximum V at most 2e-2 at rho_l(400) and at most 4e-3 at rho_l(2000) | a maximum above 5e-2 at 400 or 1e-2 at 2000 |
| Q3 | Point enclosures at rho = 5 for the tracked rows C = 10, 6, 4, 7/2, 67/20, 33/10, 105/32 (s from continuation.json, anchor rho_1 = 1e5), for the exact and the comparison equation | relative error bound at most 1e-6 in all 14 runs | a run above 1e-4, or one that fails |

The bounds for the top and right edges come from the run 5 record of
[outer-tail-olver.json](outer-tail-olver.json): V <= 3.9e-4 and 6.1e-4 at rho_out = 396, and 7.7e-5 and 1.2e-4 at
1996. Its left-edge maximum sits at Im s near 0.01, which Q1 covers.

Reading rule: if Q1 to Q3 hold, the decaying data at the two outer radii are enclosed on the whole count-rectangle
boundary for C in [16/5, 10]. The Riccati part has relative error at most 1e-4, the LG part has eps at most 2e-2, and
the top and right edges have eps at most 7e-4. That removes the left-edge obstruction of item 2. The enclosure
supplies the start data of a direct enclosure of the matching determinant (item 1), which then needs no Robin start.
Q3 tests the method where Re s is near 1e-8 and no damping acts. The tracked-row comparison of the exact and Whittaker
data at rho = 5 (delta in the record) is exploratory, and no prediction is attached to it.
