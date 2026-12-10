# Riccati enclosure of the decaying outer data

Status: predictions, committed before the full run of [outer_tail_riccati.py](outer_tail_riccati.py), with the
exploratory probes taken before them listed; results below them. This record continues item 2 after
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

## Results (run from `40cb9fe14`)

Run on the compute workstation with four workers: 4647 s wall, 132 MB peak per process, exit 0. The script at
`40cb9fe14` (sha256 `1010a5cb442c74b876c359b48319cd994d24ba999b99edeba6631e4372e6e6b8`) differs from the predictions
commit `b33ffc8d3` only by two stderr lines per item (`git diff b33ffc8d3 40cb9fe14`, eight added lines), which leave
the JSON record unchanged. Record: [outer-tail-riccati.json](outer-tail-riccati.json) (sha256
`c9488a0abe1910e857ab89d0b029aef263e32aea3268c0b02208e221b80d5e8b`).

A first launch from `b33ffc8d3` ran 86 minutes without writing output and was stopped. The per-item log of the second
launch traced that time to the tracked rows. At C = 10 (s = 0.0685 + 1.289 i) the step is held near 6 by the
oscillation of L, so the integration from the anchor at 1e5 took 16,321 steps and 2860 s, against a step cap of 20,000.
Probes run beside the first launch, after the predictions commit and outside the record: one left-edge box at Im s near
0 (relative bound 4.5e-6, 17 s), one near Im s = 0.088 (1.4e-6, 36 s), one LG segment (V = 3.9e-3, 0.4 s), and the
tracked row C = 105/32 (relative bound 2.8e-9, 116 s, 736 steps).

| # | Prediction | Measured | Verdict |
|---|---|---|---|
| Q1 | every box completes within two halvings; maximum relative bound at most 1e-4 at both radii | 138 of 138 boxes complete, none fails; 8 were halved once and none twice (146 final boxes); maximum 8.79e-5 at rho_l(2000) and 9.43e-6 at rho_l(400), both at Im s in [5.5e-3, 6.5e-3] | pass |
| Q2 | LG maximum at most 2e-2 at rho_l(400) and at most 4e-3 at rho_l(2000) | V at most 1.14e-2 (eps 1.14e-2) at 400 and 2.10e-3 (eps 2.10e-3) at 2000, over 304 items (19 segments, 8 C boxes, 2 radii) | pass |
| Q3 | all 14 tracked runs at most 1e-6 | largest 4.8e-7 (C = 67/20, exact equation); C = 10 reaches 2.1e-11 and C = 105/32 2.8e-9 | pass |

What Q1 tests. The halving target REL_TARGET equals Q1's threshold of 1e-4, so a box that completes within two halvings
meets the threshold by construction. The content that could fail is that every box completes, that none needs a
second halving, and that no bound exceeds the 1e-3 falsifier of obstruction 5. Before halving, 8 of the 138 boxes
exceeded 1e-4, the largest at 1.73e-4 (Im s near 2e-3). The smallest was 1.25e-6.

Exploratory (no prediction): the tracked-row comparison at rho = 5 gives |Lambda - Lambda_W| / |Lambda_W| between 0.072
(C = 10) and 0.375 (C = 4), each enclosed to within 1e-6 of its center. The Whittaker comparison equation keeps only
the V_inf / rho^2 part of V_r, so at rho = 5 it misses the b3 / rho^3 term and its successors. These data quantify that
difference at the tracked roots. They play no part in the enclosure, which uses the exact V_r throughout.

### Reading

- Item 2 of the successor row: on the whole boundary of the count rectangle and for C in [16/5, 10], the decaying data
  u' / u at rho_l(2000) and rho_l(400) are enclosed. The left edge below Im s = 0.1076 has relative error at most
  8.8e-5 by the Riccati integration. The left edge above it has LG eps at most 1.2e-2. The top and right edges keep the
  run 5 bounds of outer-tail-olver.json (eps below 7e-4). The left-edge obstruction is removed. A uniform remainder
  bound at the near-threshold rows (eps(kappa) as kappa -> 0) is a different statement: the tracked rows are point
  enclosures, and item 5 carries that question.
- Obstruction 5 of [whittaker-tail-comparison.md](whittaker-tail-comparison.md) named the 1e-3 falsifier, and the
  enclosure stays below it by a factor of 11. Its route, a monotone-modulus certificate on the Whittaker function, is
  superseded by the direct enclosure, so its predictions R1 to R3 are not run. That record is pinned by digest and
  keeps its bytes; this record carries the supersession.
- Method change against the plan of obstruction 5: the s-box widths on the left edge are capped at
  min(1.1e-3, 0.2 |s|) by the transient factor exp(2 kappa (rho - rho_1)), and each box spans the whole C range with a
  degree-8 model in C.
- Claim ceiling: a computer-assisted enclosure in double-precision Taylor models with a stated rounding bound (Higham
  gamma_m, not opened on the page for this record), ball arithmetic for the coefficients of Q, and the LG anchor bound
  of outer_tail_olver.py. Its evidence class is a finite check over the listed boxes, not a proof checked in a kernel.

## Predictions for the corrected rerun (committed while it runs, before its record is read)

The review of this record (codex and agy, round recorded with the pull request) found rounding gaps in the
enclosure: a step whose bounds were computed at a trial length shorter than the step taken, an end interval that a
step could start inside, g and the Cauchy radius rounded to nearest, and the Q-coefficient midpoints converted without
their conversion error. The corrected script (`e43281d52`) snaps every step before its bounds, recomputes them at the
step taken, rounds g and the radius up and charges the conversion. Its rerun started on the compute workstation at
22:19 UTC with four workers. Seen before this commit: two left-edge progress lines (worst 1.33e-5 at depth 0 and
4.37e-5 at depth 1) and one smoke-test box (Im s in [7.8e-3, 8.5e-3], worst 1.88e-5, no halving).

| # | Prediction | Counts against |
|---|---|---|
| Q1' | Q1's thresholds hold; the same 8 boxes are halved once and none twice; the maxima stay within 1 percent of 8.79e-5 at rho_l(2000) and 9.43e-6 at rho_l(400) | a failed box, a changed halving set, a second halving, or a maximum moved by more than 1 percent |
| Q2' | Q2's thresholds hold, with the LG values unchanged to 3 digits | a threshold missed or an LG value changed |
| Q3' | Q3's threshold holds, each tracked bound within 1 percent of its first-run value | a bound above 1e-6 or moved by more than 1 percent |

Reading rule: the corrections act at the level of double rounding, so a movement beyond 1 percent would mean that the
first run had a step start inside an end interval or a bound computed at the wrong step length, and its numbers would
not stand.

## Exploratory lead: a bound on the outer data uniform in kappa

Item 2's near-threshold part, and the far side of item 5, need outer data bounded uniformly as kappa -> 0 on the
closed sector up to the imaginary axis, which this Riccati anchor at fixed rho_1 cannot give. In the areal variable the
energy term is exactly Coulomb, so without delta V the decaying solution is the Whittaker function W_(k,mu)(2 kappa rho)
with k = -2 kappa / 3, and with delta V it solves a Volterra equation whose kernel K comes from W and M_(k,mu)
([whittaker_kernel_explore.py](whittaker_kernel_explore.py)). If abs(K(rho, t)) <= c min(t, 1 / abs(kappa)) for
t >= rho on the sector, then the exact majorant abs(delta V) <= 14.3586 / rho^3 on rho >= 5
([outer-potential-exact.md](outer-potential-exact.md)) makes the Neumann series contract by c 14.3586 / rho_b,
uniformly down to kappa = 0, and the zero-energy limit becomes a theorem at that rho_b.

Sample (exploratory, mpmath at 40 digits, lab-a1, 9.4 s on four workers;
[whittaker-kernel-explore.json](whittaker-kernel-explore.json), sha256
`ed8187cfdf4adfd6a4d16c8a5ff53d824ee4175010227afc57c727d6f309e53f`): over abs(kappa) from 1e-4 to 0.75, arg kappa in
{0, pi/8, pi/4, 3 pi/8, pi/2}, C in {16/5, 3.2770224, 10}, rho in {5, 20} and 48 points of t per row, the largest
ratio is 1.244, at arg kappa = pi/2. It is 0.50 on the real axis, independent of abs(kappa) and C to three digits, and
rises toward the imaginary axis (0.52, 0.63, 1.24). A contraction of one half then holds from rho_b = 36.

Conjecture: c <= 5/4 on the closed sector for every abs(kappa) and every mu in [2.45, 2.57]. Falsifier: a sampled
ratio above 5/4, most likely on the imaginary axis between grid points or at larger t abs(kappa). The cheapest test is a
finer t grid on the imaginary axis; a proof would come from the uniform asymptotics of W_(k,mu) and M_(k,mu) in
small k, or from a ball-arithmetic enclosure of the kernel over the sector.
