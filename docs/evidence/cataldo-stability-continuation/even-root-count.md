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
