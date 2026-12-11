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
[outer-tail-olver.json](outer-tail-olver.json): V <= 4.06e-4 and 6.1e-4 at rho_out = 396, and 7.7e-5 and 1.2e-4 at
1996. Its left-edge maximum sits at Im s near 0.01, which Q1 covers. (Erratum: the predictions commit gave the first value
as 3.9e-4; the record holds 4.05227e-4. The eps bound below 7e-4 on the top and right edges stands.)

Reading rule: if Q1 to Q3 hold, the decaying data at the two outer radii are enclosed on the whole count-rectangle
boundary for C in [16/5, 10]. The Riccati part has relative error at most 1e-4, the LG part has eps at most 2e-2, and
the top and right edges have eps at most 7e-4. That removes the left-edge obstruction of item 2. The enclosure
supplies the start data of a direct enclosure of the matching determinant (item 1), which then needs no Robin start.
Q3 tests the method where Re s is near 1e-8 and no damping acts. The tracked-row comparison of the exact and Whittaker
data at rho = 5 (delta in the record) is exploratory, and no prediction is attached to it.

## Results (run from `40cb9fe14`)

Run on the compute workstation with four workers: 4647 s wall, 132 MB peak per process, exit 0. The script at
`40cb9fe14` (sha256 `1010a5cb442c74b876c359b48319cd994d24ba999b99edeba6631e4372e6e6b8`) differs from the predictions
commit `b33ffc8d3` only by one stderr line per left-edge or tracked item (`git diff b33ffc8d3 40cb9fe14`: eight added
lines, two timer assignments and two print sites), which leave the returned values and the JSON record unchanged. Record: `outer-tail-riccati.json` as committed in `1bf2fc6f5` (sha256
`c9488a0abe1910e857ab89d0b029aef263e32aea3268c0b02208e221b80d5e8b`); the file now holds the final rerun below.

A first launch from `b33ffc8d3` ran 86 minutes without writing output and was stopped. The per-item log of the second
launch traced that time to the tracked rows. At C = 10 (s = 0.0685 + 1.289 i) the step is held near 6 by the
oscillation of L, so the integration from the anchor at 1e5 took 16,321 steps and 2860 s, against a step cap of 20,000.
Probes run beside the first launch, after the predictions commit and outside the record: one left-edge box at Im s near
0 (relative bound 4.5e-6, 17 s), one near Im s = 0.088 (1.4e-6, 36 s), one LG segment (V = 3.9e-3, 0.4 s), and the
tracked row C = 105/32 (relative bound 2.8e-9, 116 s, 736 steps).

| # | Prediction | Measured | Verdict |
|---|---|---|---|
| Q1 | every box completes within two halvings; maximum relative bound at most 1e-4 at both radii | 138 of 138 boxes complete, none fails; 8 were halved once and none twice (146 final boxes); maximum 8.79e-5 at rho_l(2000) and 9.44e-6 at rho_l(400), both at Im s in [5.47e-3, 6.53e-3] | pass |
| Q2 | LG maximum at most 2e-2 at rho_l(400) and at most 4e-3 at rho_l(2000) | V at most 1.14e-2 (eps 1.15e-2) at 400 and 2.10e-3 (eps 2.10e-3) at 2000, over 304 items (19 segments, 8 C boxes, 2 radii) | pass |
| Q3 | all 14 tracked runs at most 1e-6 | largest 4.81e-7 (4.8008771e-7, C = 67/20, exact equation); C = 10 reaches 2.06e-11 and C = 105/32 2.81e-9 | pass |

What Q1 tests. The halving target REL_TARGET equals Q1's threshold of 1e-4. The script of this run accepted a box at
its second halving whatever its bound and wrote a record with failed boxes under exit 0, so Q1's threshold is read from
the record, not guaranteed by the code. The script now lists such boxes under `over_target` and exits nonzero when
either list is nonempty. The content that could fail is that every box completes, that none needs a second halving,
and that no bound exceeds the 1e-3 falsifier of obstruction 5. Before halving, 8 of the 138 boxes
exceeded 1e-4, the largest at 1.73e-4 (Im s near 2e-3), a value from the run log that the record of this run does
not hold; the script now records each halved parent with its bound. The smallest was 1.25e-6.

Exploratory (no prediction): the tracked-row comparison at rho = 5 gives |Lambda - Lambda_W| / |Lambda_W| between 0.072
(C = 10) and 0.375 (C = 4), each enclosed to within 1e-6 of its center. The Whittaker comparison equation keeps only
the V_inf / rho^2 part of V_r, so at rho = 5 it misses the b3 / rho^3 term and its successors. These data quantify that
difference at the tracked roots. They play no part in the enclosure, which uses the exact V_r throughout.

### Reading

- The numbers of this run are historical: the final rerun below supersedes them. Item 2 of the successor row: on
  the whole boundary of the count rectangle and for C in [16/5, 10], the decaying data u' / u at rho_l(2000) and
  rho_l(400) are enclosed. The left edge below Im s = 0.1076 has relative error at most 8.8e-5 by the Riccati
  integration. That bound covers the distance from L to its Taylor polynomial in (s, C) at each parameter point,
  relative to the polynomial's modulus. The spread of the polynomial over a whole box is larger (`L_box_rad` is
  2.32e-4 in the first box at rho_l(400)), so the determinant of the count evaluates the polynomial or a smaller box. The left edge above it has LG eps at most 1.2e-2. The top and right edges keep the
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
- Claim ceiling: a computer-assisted enclosure in double-precision Taylor models with the rounding bound derived in
  the docstring of `defect_coefficients` (normal-range factors gamma_k plus an absolute underflow allowance), ball arithmetic for the coefficients of Q, and the LG anchor bound
  of outer_tail_olver.py. Its evidence class is a finite check over the listed boxes, not a proof checked in a kernel.

## Predictions for the corrected rerun (committed while it runs, before its record is read)

The first review of this record (codex and agy at high effort; findings and dispositions in
[record.md](../../archive/reviews/cataldo-outer-tail-riccati/record.md)) found rounding gaps in the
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

## Results of the corrected rerun (run from `e43281d52`)

Run on the compute workstation with four workers: 2431 s wall, 132 MB peak per process, exit 0, 9416 s summed over the
164 item lines of the log. Record: sha256
`d2d39001e5996a08a7e6aa18c0b6497a5de24f03e78d7f22c77c9dd0499d9fb8`, committed as
[outer-tail-riccati.json](outer-tail-riccati.json) at the commit that adds this section and replaced by the final rerun
below; `git show` of that commit recovers its bytes.

| # | Measured | Verdict |
|---|---|---|
| Q1' | 138 of 138 boxes complete, none fails, none over target; 6 halved once (144 final boxes), against 8 in the first run; maximum 9.9202e-5 at rho_l(2000) (+12.9 percent) and 8.8324e-6 at rho_l(400) (-6.4 percent); the halved parents reach at most 1.62e-4 | fail: the halving set and both maxima moved |
| Q2' | LG maxima 1.14e-2 at 400 and 2.10e-3 at 2000, bit-identical to the first run | pass |
| Q3' | largest tracked bound 4.81e-7 (C = 67/20); every tracked bound within 2e-5 relative of its first-run value | pass |

The deviation. Over the 142 boxes the two runs share, the corrected bound is 0.887 to 0.981 times the first-run bound
(median 0.952), at both radii. Every box takes exactly two more steps (108 against 106 for the first box, one more
per end interval): the snap now precedes the bound computation, so the step into each end interval ends at its
upper edge and a second step covers the interval. The corrected bounds are lower, so none of the first run's
accepted boxes rests on a bound the corrections raise. The two parents the first run halved at Im s in
[1.34e-3, 1.61e-3] and [4.59e-3, 5.48e-3] now sit at 9.9202e-5 and 9.9060e-5, below REL_TARGET by 0.8 percent, and stay
whole; their unhalved bounds set the new maximum at rho_l(2000). The 1 percent tolerance of Q1' was set for rounding
corrections and missed the change of step sequence that the snap makes. The reading rule applies as written: the first
run's numbers do not stand, and this run's do, subject to the second review below.

The second review (codex at high, same record) found two further gaps, both closed in the final script:

- Underflow. The defect bound summed products of powers of h and coefficient bounds in double precision, and a
  coefficient or weight below the normal range rounds to zero, which the relative factors gamma_k do not cover. The
  final script evaluates the bound by nested Horner (no power of h formed alone) and adds an absolute allowance of a
  subnormal unit per operation, scaled by the largest growth of the later multiplications.
- The tracked comparison used the error bound at the serialized center without the spread of the polynomial over the
  C interval of the box, or the distance from the arb center to its serialized doubles. The final script measures
  `L_box_rad` from the serialized center and adds it on both sides of the comparison. The tracked s is the principal
  square root, in doubles, of the recorded root s^2, so each tracked bound encloses L at that binary64 s.

## Predictions for the final rerun (committed before it starts)

Script at the commit that adds this section. Inputs, box lists, tolerances and workers as in the rerun above.

| # | Prediction | Counts against |
|---|---|---|
| Q1'' | 138 boxes complete, none fails, none over target; the same 6 parents halved once; maxima within 1e-6 relative of 9.920e-5 at rho_l(2000) and 8.832e-6 at rho_l(400) | a failure, an over-target box, a changed halving set, or a maximum moved by more than 1e-6 relative |
| Q2'' | LG values bit-identical to the rerun above | any change |
| Q3'' | each tracked bound within 1e-6 relative of the rerun above; each delta_upper within 1e-9 of its rerun value | a larger movement |
| Q4'' | exit 0 | a nonzero exit |

Reading rule: the Horner evaluation and the underflow allowance change the defect bound by a relative 1e-11 or less in
the normal range, and `L_box_rad` of a tracked point box is near 1e-15, so a movement beyond these thresholds means a
step decision flipped at a tolerance edge or the underflow allowance is active, and the step logs locate it.

## Results of the final rerun (run from `c913bdbeb`)

Run on an aarch64 cloud host (python 3.14.4, numpy 2.5.4, python-flint 0.9.0) with four workers at nice 19 beside
another job: 6681 s wall (1:51:21), 135 MB peak, exit 0, 25,865 s summed over the item lines of the log. The host
differs from the rerun above, which ran on the x86 compute workstation; the predictions did not name the host. Record:
[outer-tail-riccati.json](outer-tail-riccati.json), sha256
`c891f4f4521b4377174ad4cfceced40c0ed054ebe95ffdc39df0002648354737`. The script's later commit `89fff5971` passes
every record through `finite_or_none`, which writes a nonfinite value as null; the retained record passed through it
and the script's `json.dumps` arguments reproduces its bytes.

| # | Measured | Verdict |
|---|---|---|
| Q1'' | 138 of 138 boxes complete, none fails, none over target; the same 6 parents halved once (144 final boxes); maxima 9.9202e-5 at rho_l(2000) and 8.8324e-6 at rho_l(400), within 4e-12 relative of the rerun's record values; every box within 7.4e-9 relative of its rerun value, with the same step counts | pass against the record values; the prediction printed them to four digits (9.920e-5, 8.832e-6), and against those printed numbers the 1e-6 tolerance fails by 1.4e-5 and 3.9e-5 relative |
| Q2'' | LG items and summary bit-identical | pass |
| Q3'' | every delta_upper within 3.5e-14 of the rerun; tracked bounds move by up to 2.83e-5 relative (C = 10, comparison), 2.17e-5 (C = 10, exact) and 3.35e-6 (C = 6, exact), the other eleven by at most 7.6e-7, all with the same step counts; largest tracked bound 4.81e-7 | fail: three tracked bounds moved by more than 1e-6 |
| Q4'' | exit 0 | pass |

The deviation. A diagnostic run of the rerun's script `e43281d52` on the aarch64 host (no prediction) separates the
host from the code change. On tracked rows C = 10 exact, C = 10 comparison and C = 6 exact it gives
2.055347340333653e-11, 2.313110848685592e-11 and 3.651919816775883e-10, within 4.7e-11 relative of the final run
and 2.17e-5, 2.83e-5 and 3.35e-6 relative from the same script on the x86 workstation. The movement therefore comes
from the change of host, which here means both the instruction set and the library build: the workstation's numpy
version is unrecorded, against numpy 2.5.4 on the aarch64 host. A trace at self-test scale (the known-bad control,
whose error bound reads 5.3599228e-14 on the x86 build host with numpy 2.5.5 and 5.3601171e-14 on the aarch64 host)
locates the first difference: the Taylor coefficients t agree bit for bit, since conv2 builds them by elementwise
operations, while numpy.convolve, which the defect bound uses through `_kron_square`, returns different bits for the
same complex input on the two hosts, already for a 10-element convolution. The defect bound then differs by about
1e-9 relative at the first step, and the integration carries the difference to the 1e-5 level in the error bound by a
mechanism the trace does not separate. The 14 tracked centers L_center are bit-identical on the two hosts, so the
two hosts' enclosures overlap on every row. Each value remains a valid upper bound under the stated rounding model
on its host, since that model bounds every summation order. The tolerance of Q3'' was set without that host effect.

### Reading of the final record

- Item 2 of the successor row: on the whole boundary of the count rectangle and for C in [16/5, 10], the decaying data
  u' / u at rho_l(2000) and rho_l(400) are enclosed. The left edge below Im s = 0.1076 has relative error at most
  9.9202e-5 and 8.8324e-6 by the Riccati integration, as a residual of the Taylor polynomial in (s, C); the left edge
  above it has LG eps at most 1.15e-2 and 2.10e-3; the top and right edges keep the run 5 bounds of
  outer-tail-olver.json (eps below 7e-4). The tracked rows are point enclosures at the binary64 s, with relative error
  at most 4.81e-7.
- The near-threshold question (eps(kappa) as kappa -> 0) stays with item 5 and the kernel lead below.
- Claim ceiling: a computer-assisted enclosure in double-precision Taylor models with the rounding bound of the
  docstring of `defect_coefficients` (normal-range factors plus an underflow allowance), ball arithmetic for the
  coefficients of Q, and the LG anchor bound of outer_tail_olver.py; a finite check over the listed boxes, not a proof
  checked in a kernel.

## Exploratory lead: a bound on the outer data uniform in kappa

Item 2's near-threshold part, and the far side of item 5, need outer data bounded uniformly as kappa -> 0 on the
closed sector up to the imaginary axis, which this Riccati anchor at fixed rho_1 cannot give. In the areal variable the
energy term is exactly Coulomb, so without delta V the decaying solution is the Whittaker function W_(k,mu)(2 kappa rho)
with k = -2 kappa / 3, and with delta V it solves a Volterra equation whose kernel K comes from W and M_(k,mu)
([whittaker_kernel_explore.py](whittaker_kernel_explore.py)). If abs(K(rho, t)) <= c min(t, 1 / abs(kappa)) for
t >= rho on the sector, then the exact majorant abs(delta V) <= 14.3586 / rho^3 on rho >= 5
([outer-potential-exact.md](outer-potential-exact.md)) makes the Neumann series contract by c 14.3586 / rho_b,
uniformly down to kappa = 0, and the zero-energy limit becomes a theorem at that rho_b.

Sample (exploratory, mpmath at 40 digits, an aarch64 cloud host, 26 s on four workers;
[whittaker-kernel-explore.json](whittaker-kernel-explore.json), sha256
`ea2c1814fb0a5c8f62876765b5e6c07146790578e04e259ae3016619e307bcc2`, script sha256
`d00886db2bc17d222eb197c2680bd9c5d18728ea2512a945bc3d55e50f7d88da`): over abs(kappa) from 1e-4 to 0.75, arg kappa in
{0, pi/8, pi/4, 3 pi/8, pi/2}, C in {16/5, 3.2770224, 4, 10}, rho in {5, 20, 36} and 48 points of t per row, the
largest ratio is 1.2467, at C = 10, abs(kappa) = 1e-3 and arg kappa = pi/2. It is 0.50 on the real axis, independent
of abs(kappa) and C to three digits, and rises toward the imaginary axis. At C = 4, where mu reaches its least value
sqrt(6), the imaginary-axis rows give 1.234 to 1.236 for abs(kappa) up to 1e-2. A probe at C = 10 on the imaginary
axis with rho in {5, 36, 100, 400, 2000} gives values between 1.00 and 1.2467 with no trend in rho, so the maximum
moves with the t grid. A contraction of one half then holds from rho_b = 35.8 if the sampled maximum is the true one.

Conjecture: c <= 4/3 on the closed sector for every abs(kappa) and every mu in [sqrt(6), 2.562] (mu^2 = 6 + (C - 4)^2
/ 64), which gives a contraction of one half from rho_b = 38.3. The sample clears 4/3 by 7 percent and 5/4 by only 0.3
percent, so 5/4 is not proposed. Falsifier: a sampled ratio above 4/3, most likely on the imaginary axis between grid
points. The cheapest test is a finer t grid on the imaginary axis. A proof would come from the uniform asymptotics of
W_(k,mu) and M_(k,mu) in small k, or from a ball-arithmetic enclosure of the kernel over the sector. The log-derivative
u' / u needs the same bound for the rho-derivative of K, which the sample leaves out.
