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
- Outer data at two radii. The Riccati enclosure ([outer-tail-riccati.md](outer-tail-riccati.md)) and the
  Liouville-Green bounds enclose u' / u at rho_l(400) and rho_l(2000) on the whole boundary of the count rectangle.
- Winding certificate. A disk enclosure of each arc's image that excludes zero gives the winding by straight-line
  homotopy, as Z2 of threshold-wronskian.md does at s = 0.

## Obstruction

1. The outer data must be carried from rho_l(400), near 397, inward to the match radius. The probe below carries
   them to rho = 1 with the existing Riccati integrator at both test cases, including the upper left corner, where a
   reader expected near-poles of L to stop it. The pole lemma above already excludes a zero of the decaying solution
   for Re s > 0, so L has no pole on rho > 0. Carrying whole parameter boxes is a separate matter: the spread of the
   polynomial over the argmax box grows to 0.051 at rho = 1, so the count evaluates the polynomial per arc or uses
   smaller boxes.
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

The probe below times the outer leg at two arcs. The rest of the pilot stays open, since the throat leg and the disk
test are not built. A timed arc pilot decides between the estimates: one turning-region arc, the high corner of the rectangle and the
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

## Results of the obstruction probe

First run at 02:41 UTC on 2026-12-11 from a scratch copy of the probe; the retained run of
[even_count_probe.py](even_count_probe.py) (commit `b9a194875`, sha256
`66e738eb5d1cc143bf170d81058fe3efc640a9b508bd22a99600a66e08e02bfa`) reproduces every value below and records the step
log summary in [even-count-probe.json](even-count-probe.json) (sha256 `ff2af9f613c3a7a28e9844fcba9ee697a9603e8ddf81229d0c6baaa22f595ffc`).
Both cases ran in parallel at nice 19 beside another job, with `outer_tail_riccati.py` sha256
`eb69771679fe16d107ee435be7c313874e95e3ef10f7fef3eb17e90d776f4b89`.

| # | Measured | Verdict |
|---|---|---|
| P1 | completes in 75 s; relative bound 9.5e-6 at 396, 7.4e-9 at 5 and 7.3e-9 at 1 (rounded up); 189 steps from 396 to 1 (119, 259 and 308 cumulative from the anchor); least step 0.034 near rho = 1.14 | pass; the step count matches the agy estimate (about 195) and refutes the codex estimate (a few dozen) |
| P2 | completes in 85 s; relative bound 8.0e-4 at 5 and 8.5e-4 at 1 (rounded up); 350 steps from 400; least step 0.034 near rho = 1.14 | fail: the prediction expected a failure or a step below 1e-2; obstruction 1 is refuted at this point |

Reading. The Riccati integrator reaches rho = 1 on the damped left edge and at the oscillatory upper left corner, so
the linear integrator of the first version of obstruction 1 is unnecessary at both points; the pole lemma gives the
reason. The relative bound at the corner (8.5e-4) is larger than on the damped edge, and a count needs it small
against the matching modulus (0.159 at the worst sampled arc). The cost refines from the logged clock: P1 spends 189 steps and
45.5 s inward of rho = 396, so 800 arcs cost about 10 core-hours per fixed C for the outer leg on this host. That
exceeds the 30 s per arc of the pilot's falsifier below. The host runs this integrator 2.75 times slower than the x86
compute workstation (25,865 s against 9,416 s of item time for the same Riccati record, with the host's runs at nice 19
beside other sessions' jobs, so the factor joins the host and that contention), which scales the leg to
about 17 s per arc and 3.7 core-hours per fixed C there, inside the codex range. The open work of item 1 is the throat leg with its remainder bound, the arc driver with C slices
around the crossings, and the disk test; obstructions 2 and 3 stand.
