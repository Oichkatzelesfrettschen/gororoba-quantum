# Even root count in Re(s) > 0 at sampled stiffness

Status: predictions, committed before the run that tests them.

## Question

The plan step even-branch-count-and-identity asks whether the tracked pair (C > C*) or real growing mode (C < C*) is the
only unstable even mode of the stiffness law on C in [3.2, 10]. The retained counts are local: rectangles about the
last accepted steps (continuation.json, `end_counts`). This record counts every even mode in one rectangle of the s
plane per sampled C.

## Method

[even_root_count.py](even_root_count.py) evaluates the matching function W(s^2) of `scripts/cataldo_wormhole_stability.py`
(`_Shooting`, robin outer start, unchanged) at s^2 = s s, and takes the winding number of W on the boundary of the
rectangle Re(s) in [7e-4, 2], Im(s) in [-3, 3].

- **Analyticity.** W is a polynomial-in-s^2 Runge-Kutta map except for the outer root sqrt(gamma^2 + 4(alpha s^2 -
  beta)), whose principal branch is cut on s^2 < (beta - gamma^2/4)/alpha < 0. On Re(s) > 0, s^2 is never a negative
  real, so W(s s) is analytic on the closed rectangle and its winding number counts its zeros there. A conjugate pair
  s^2, conj(s^2) gives two zeros s and conj(s) with Re(s) > 0; a real growing s^2 > 0 gives one.
- **Phase only.** The script repeats the solver's Runge-Kutta step and divides both solutions by a positive real every
  64 steps. That leaves arg W unchanged and keeps l_out = 2000 free of overflow.
- **Sampling.** 400 points per edge, bisected wherever the phase step exceeds 0.3 rad, up to 400000 points.
- **Discretizations.** A: l_out = 400, throat start y0 = 1e-5. B: l_out = 2000, y0 = 1e-6. Both use step 0.02 and match
  at l = 10.
- **Counter control (method, run before this commit).** At C = 10 on A, the base winding is 2. Multiplying W by
  (s - (1 + 0.5 i)) adds 1, and multiplying by (s - (-0.5 + 0.5 i)) adds 0. The C = 10 count of 2 on B was seen in
  the timing run (52,000 points, 106 s, minimum normalized modulus 0.48).
- **Sample.** C = 10, 361/40, 321/40, 281/40, 6, 5, 9/2, 4, 15/4, 7/2, 17/5, 33/10 (tracked rows of continuation.json),
  13/4 and 16/5 (below C* = 3.2770230).

## Predictions

Re(s) of the tracked pair, from continuation.json: 0.0685 (C = 10), 0.0545, 0.0376, 0.0218, 0.0098 (C = 6), 0.0031 (C = 5),
0.0013 (9/2), 3.9e-4 (4), 1.5e-4 (15/4), 2.9e-5 (7/2), 8.2e-6 (17/5), 2.7e-7 (33/10). The left edge 7e-4 therefore keeps
the pair inside for C >= 9/2 and outside for C <= 4. Below C*, the real growing mode has s = 0.143 at C = 16/5
(s^2 = 0.0204) and about 0.085 at 13/4 (s^2 ~ 0.2645 (C* - C)).

| # | Quantity | Prediction | Counts against |
|---|---|---|---|
| E1 | winding on A and on B at each C | equal | a difference at any C, which reads as a discretization failure for that C |
| E2 | count for C = 10, 361/40, 321/40, 281/40, 6, 5, 9/2 | 2 | 3 or more: another unstable even mode with Re(s) >= 7e-4 and abs(Im s) <= 3; 0 or 1: method failure |
| E3 | count for C = 4, 15/4, 7/2, 17/5, 33/10 | 0 | 1 or more: an unstable even mode besides the tracked pair |
| E4 | count for C = 13/4, 16/5 | 1 | 2 or more: a second unstable even mode below C* |
| E5 | refinement | no row reaches 400000 points; the smallest normalized modulus on each contour stays above 1e-6 | a capped row or a near-zero on the contour, which voids that row |

Claim ceiling: one discretization family, double precision, sampled C, the rectangle above. Growth rates below 7e-4,
modes with abs(Im s) > 3 or Re(s) > 2, and C between the samples stay outside the count; the phase sampling is a
numerical check, not an enclosure.

## First run (from `83cd86143`): void, phase aliasing in the counter

| C | 10 | 361/40 | 321/40 | 281/40 | 6 | 5 | 9/2 | 4 | 15/4 | 7/2 | 17/5 | 33/10 | 13/4 | 16/5 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A (l_out 400) | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 2 | 1 | 1 |
| B (l_out 2000) | 2 | 4 | 4 | 4 | 4 | 4 | 4 | 2 | 2 | 4 | 4 | 4 | 3 | 3 |

E1 failed at 11 of 14 C, and both discretizations exceeded the tracked count at C = 4 and 15/4. An exploratory
localization, which bisects the rectangle and counts each part, found exactly the tracked roots at C = 361/40 (a pair
at s = 0.0548 +- 1.2125 i in both A and B) and 16/5 (one zero at s = 0.142 on B), and nothing at C = 4 or 17/5.

Mechanism: along the contour, arg W turns at about sqrt(1/3) l_out radians per unit of s (6900 rad up the right edge at
l_out = 2000). The first 400 points per edge stepped about 17 rad, `angle()` wraps each step into (-pi, pi], and a
segment whose true step wraps to under 0.3 rad was never bisected, so whole turns appeared and vanished. The
injected-zero control could not see it, since the factor (s - z0) turns slowly. The localization's own top-level
rectangle has the same defect, so its empty results at C = 4 and 17/5 are leads, not counts.

Fix (commit below): W is multiplied by the phase of E(s) = exp(int r(s, l) dl), with r the decaying local root from the
match to l_out. E is analytic and nonzero on the rectangle when the cut endpoint (beta - gamma^2/4)/alpha stays below
delta^2 at every node there; the script records that endpoint and the row is void otherwise. Two aliasing controls join
each row: the count must not change with a fourfold initial sampling, and the four quadrants (split at Re(s) =
sqrt(delta S_re) and Im(s) = 0) must sum to it. The predictions E1 to E5 above stand unchanged for the rerun.

## Second run (from `115dfa8b8`): stopped

The first quadrant control split the rectangle along Im(s) = 0, where the real growing roots of C = 13/4 and 16/5 sit.
W is real on that line and changes sign at the root, so the phase step there is pi at every spacing, and the bisection
had no round cap. The run was stopped before any record was written. The fix (commit below) puts the split lines at
Re(s) = 0.5 and Im(s) = 0.3, at least 0.3 from every predicted zero, caps the bisection at 40 rounds, and voids a row
in which any of its six windings reaches a cap. A timing run of the fixed script at C = 16/5 on A (42 s, 244 MB)
counted 1, with every control consistent, before the third run.

## Third run (from `f720175a1`): results

Run on the compute workstation from the committed script (sha256
`3ae06192de10b3c992975d506d1f0891b5311da191e8df384905280701c8f55e`), 291 s wall, 252 MB peak; record
[even-root-count.json](even-root-count.json) (sha256 `069177886e45b3a5feeef59d3c8abbeae969a2e24ba3fc409b75d4e023884070`). Every row passes both aliasing controls (fourfold
sampling and quadrant sum), no winding reaches a cap, and the cut endpoint stays at or below -2.37e-6 on every row, so
E is analytic and nonzero on the rectangle. E/|E| is not holomorphic, but it carries the boundary argument of E, whose
winding is zero, and the positive divisor |E| leaves the argument unchanged, so W E/|E| winds as W does.

| C | count A | count B | quadrants (A) | smallest normalized modulus | points (larger of A and B) |
|---|---|---|---|---|---|
| 10 | 2 | 2 | [1,0,0,1] | 0.484 | 1606 |
| 361/40 | 2 | 2 | [1,0,0,1] | 0.466 | 1606 |
| 321/40 | 2 | 2 | [1,0,0,1] | 0.448 | 1606 |
| 281/40 | 2 | 2 | [1,0,0,1] | 0.432 | 1608 |
| 6 | 2 | 2 | [1,0,0,1] | 0.416 | 1616 |
| 5 | 2 | 2 | [1,0,0,1] | 0.402 | 1626 |
| 9/2 | 2 | 2 | [1,0,0,1] | 0.284 | 1632 |
| 4 | 0 | 0 | [0,0,0,0] | 0.159 | 1630 |
| 15/4 | 0 | 0 | [0,0,0,0] | 0.318 | 1630 |
| 7/2 | 0 | 0 | [0,0,0,0] | 0.383 | 1632 |
| 17/5 | 0 | 0 | [0,0,0,0] | 0.381 | 1634 |
| 33/10 | 0 | 0 | [0,0,0,0] | 0.380 | 1630 |
| 13/4 | 1 | 1 | [1,0,0,0] | 0.380 | 1600 |
| 16/5 | 1 | 1 | [1,0,0,0] | 0.379 | 1600 |

| # | Prediction | Measured | Verdict |
|---|---|---|---|
| E1 | A equals B at each C | 14 of 14 | pass |
| E2 | 2 for C >= 9/2 | 2 at all seven | pass |
| E3 | 0 for C = 4 to 33/10 | 0 at all five | pass |
| E4 | 1 for C = 13/4, 16/5 | 1 at both | pass |
| E5 | no capped row; normalized modulus above 1e-6 | no cap; smallest 0.159 (C = 4) | pass |

Reading:
- At every sampled C, the even modes with Re(s) >= 7e-4 and abs(Im s) <= 3, Re(s) <= 2 are exactly the tracked ones:
  the pair for C >= 9/2, the real growing mode for C = 13/4 and 16/5, and none for C = 4 down to 33/10, where the
  tracked pair has Re(s) below the left edge.
- The quadrant split places one zero of each pair below Im(s) = 0.3 and one above, as a conjugate pair in s^2 requires.
- Claim ceiling, as predicted: one discretization family at two outer radii, double precision, sampled C, the rectangle
  above; the phase sampling is a numerical check, not an enclosure. Growth rates below 7e-4 (the pair for C <= 4) are
  outside the count. The finite-part form argument in [finite-part-form-index.md](finite-part-form-index.md) bounds the
  non-real pairs at every C independently of this count.

## Fourth run (review round): byte-stable record

The local review found wall-clock times (`build_s`, `count_s`) in every row of the third run's record, so a rerun could
not reproduce its bytes, and a key named `phase_factor_analytic` for a property of E, not of E/|E|. The script at
`2eb0b5db2` (sha256 `9e70db1bf9b9d1bf65c46c001af9454f1d04fe9b2e8a3b7c9c4dbad7e416084c`) prints the times to
stderr and records the key as `outer_factor_analytic`. Two runs of it write identical bytes (sha256
`9d93431c8690b3004fbff59691755808eb529c90febd55678942814b091bc956`), and every other field of every row equals the third
run's. The record above is this run's.
