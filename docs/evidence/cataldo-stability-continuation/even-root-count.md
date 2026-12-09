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
