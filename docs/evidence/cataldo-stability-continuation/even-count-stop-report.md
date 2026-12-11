# Error-bounded count of the even modes: stop report and cost

Status: stop report for item 1 of the successor row (an error-bounded count of the even modes for C in [16/5, 10] in a
region of Re s > 0). The sampled count of [even-root-count.md](even-root-count.md) stands as a double-precision count
with alias controls, not an enclosure. The pieces below are settled; the enclosure itself is not built.

## What is settled

- No pole on the contour. V_r > 0 for rho > 0 and every C > -74/3 (numerator_positive_above in
  [threshold_wronskian.py](threshold_wronskian.py), exact coefficients). An energy identity on [rho_m, infinity) then
  excludes a zero of the decaying solution at any match radius for Re s > 0, so the matching function
  u_e L_d - u_e' is analytic on the contour and its winding counts zeros alone.
- Throat start. The 5 / (16 rho^2) coefficient gives exponents -1/4 and 5/4, and the throat series and the exact bridge
  of [threshold-wronskian.md](threshold-wronskian.md) carry over to complex s, since s^2 enters rho^2 Q only at order rho.
- Outer data at two radii. The Riccati enclosure (`outer-tail-riccati.md`, gororoba-quantum PR 1224) and the
  Liouville-Green bounds enclose u' / u at rho_l(400) and rho_l(2000) on the whole boundary of the count rectangle.
- Winding certificate. A disk enclosure of each arc's image that excludes zero gives the winding by straight-line
  homotopy, as Z2 of threshold-wronskian.md does at s = 0.

## Obstruction

1. The outer data must be carried from rho_l(400), near 397, inward to the match radius. On the left edge below
   Im s = 0.1076 the Riccati integration continues in the damped regime. Toward the upper left edge, Re Q turns
   negative near rho = 1 for Im s above about 1.4 (hypothesis of the agy reader, from V_r(1) >= 1.55), L = u' / u then
   acquires near-poles of width O(Re s), and the Riccati form is expected to fail; a linear (u, u') enclosure with the Liouville-Green phase factored out replaces it there. That integrator
   does not exist yet.
2. The count is not uniform in C on one contour. The tracked pair crosses the left edge Re s = 7e-4 between C = 4 and
   C = 9/2, and the real growing mode enters at C*, so the sampled counts (2, 0, 1) change across [16/5, 10]. A
   stiffness-uniform statement needs C sub-intervals that avoid the crossings, with crossing brackets or a deformed
   contour at each crossing.
3. Compute. The count needs hours of four-core compute (cost below).

## Cost

Two reader estimates (hypotheses, from the review of PR 1224), which differ by an order of magnitude:

| Source | Per fixed C | Uniform in C |
|---|---|---|
| codex | outer leg 0.5 to 7 core-hours for 800 upper-half arcs at 2 to 30 s each; with the throat leg, 1 to 14 core-hours | crossing brackets or deformed contours on top |
| agy | 10 to 35 min wall on four workers at K_C = 0 (about 2800 boxes at 1 to 3 s) | 2 to 6 h wall on four workers for 3 to 10 C slices at K_C = 4 to 8 |

New code: about 500 to 800 lines (throat Frobenius start with remainder bound, linear outer integrator, arc disks,
C-slice driver). Review tier T3.

## Next discriminating step

A timed arc pilot decides between the estimates: one turning-region arc, the high corner of the rectangle and the
low-margin arc at C = 4 (smallest sampled normalized modulus 0.159), each timed separately for the throat leg, the
outer leg from rho_l(400) and the disk test. Its prediction is written first: per-arc time within the codex range
of 2 to 30 s for the outer leg. A per-arc time above 30 s, or a cap rejection under narrowing on the upper left
edge, counts against both estimates.

## Predictions for the obstruction probe (committed before it runs)

Script `outer_tail_riccati.py` at gororoba-quantum `d4af2527e` (branch of PR 1224), function `integrate`, on an aarch64
cloud host, single process. Two cases:

| # | Case | Prediction | Counts against |
|---|---|---|---|
| P1 | The left-edge box whose Im s range holds 6e-3 (the argmax box of the record), the whole C range, from the anchor at rho = 9995 to the ends 396, 5 and 1 | completes; relative bound at rho = 1 at most 1e-4; at most 600 steps from 396 to 1 | a failure, a bound above 1e-4, or more than 600 steps |
| P2 | The point s = 7e-4 + 3 i at C = 10 (the upper left corner), from an anchor at rho = 400 to the ends 5 and 1 | fails before rho = 1, or needs a step below 1e-2 | completion to rho = 1 with every step at least 1e-2 |

Reading rule: P1 decides whether the damped left edge carries inward at the cost the readers estimate (codex: a few
dozen extra steps; agy: about 195). P2 tests obstruction 1: a completion with steps at least 1e-2 refutes it at the
corner.
