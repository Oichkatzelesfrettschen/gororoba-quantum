# Zero-energy Wronskian and an enclosure of the neutral stiffness C*

Status: predictions, committed before the run of [threshold_wronskian.py](threshold_wronskian.py) that tests them;
results below them. This
record serves item 5 of the successor row (the implicit-function neighborhood at C*) and item 1 (an error-bounded
count) as their first validated piece: an enclosure of the even problem from the throat to infinity, at s = 0.

## Mechanism

[outer-potential-exact.md](outer-potential-exact.md) found that the even equation in the areal variable rho = r - 1 is
u'' = Q u, with Q = s^2 (3 rho + 4) / (9 rho) + V_r(rho; C) rational in rho and quadratic in C. Its denominator is
D = 576 rho^2 (rho + 1)^2 (3 rho + 4)^2. That form holds on the whole half-line rho > 0, not only in the outer region:

- **Throat.** rho = 0 is a regular singular point, and rho^2 Q -> 2880 / 9216 = 5/16 there for every C and s. The
  indicial equation lambda (lambda - 1) = 5/16 gives lambda = -1/4 and 5/4. The even mode, analytic in y^2 = rho with
  X(0) != 0, is the lambda = -1/4 branch; the odd one, X ~ y^3, is the 5/4 branch. The exponents differ by 3/2, so
  no logarithm enters.
- **Infinity at s = 0.** Q = V_r, and rho^2 V_r is analytic in t = 1 / rho for |t| < 3/4, with value
  V_inf = (C^2 - 8 C + 384) / 64. The point at infinity is then regular singular, and the decaying solution is the
  convergent series rho^(1/2 - mu) sum c_n rho^-n, mu = sqrt(V_inf + 1/4). Its recursion denominator n (n + 2 mu) has
  no zero.
- **Wronskian.** W(C) = u_e u_d' - u_e' u_d is constant in rho, since the equation has no first-derivative term. It is
  real for real C and vanishes exactly when the zero-energy even solution that is regular at the throat decays at
  infinity: the neutral stiffness C*, where the real growing root s^2 passes through zero.

The script encloses W in ball arithmetic at 192 bits from three series:

1. the throat series at rho_a = 1/2;
2. a Taylor bridge at rho = 5/4, whose basis has Wronskian exactly 1, to rho_b = 2;
3. the infinity series at rho_b.

Each series gets a rigorous tail bound from a Cauchy majorant: |p_k| <= M R^-k, with M the maximum of |P| on
|z| = R in centered-form ball arithmetic. Once the recursion's denominator exceeds M, the scaled coefficients stop
growing (derivation in the script docstring). The Taylor coefficients of the rational functions come from exact
rational inverse series of the C-free denominators; dividing in ball arithmetic instead widens the radii
geometrically in the order and loses the enclosure.

## Controls (in the script)

- **Junctions.** W at rho_a = 1/2 must overlap W at 3/5 (this tests the throat series against the bridge), and W at
  rho_b = 2 must overlap W at 9/4 (this tests the bridge against the infinity series).
- **Known-bad.** Adding 1e-6 to the throat coefficient a_1, or to the infinity coefficient c_1, must break the
  corresponding junction.
- **Independent integration (development, not retained).** An mpmath `odefun` integration at 30 digits, started from
  the throat series at rho = 1/2, matched the throat series at 3/5 and the bridge at 2 to 25 digits.

## Exploratory values seen before this commit

All at C = 16/5, during development and in the self-test: W = -0.026598189386835898270 with radius 1.2e-31, equal at
all four junction pairs, and each known-bad series moves W by about 1e-7 at its junction. No other C was evaluated.

## Predictions

| # | Quantity | Prediction | Counts against |
|---|---|---|---|
| Z1 | sign of W at C = 327/100 and 657/200, then bisection to width 1e-12 | the signs differ; the final bracket lies within 1e-5 of the solver's C* = 3.2770230 (continuation.json, threshold-hypotheses.md) | equal signs at the endpoints, an undecided sign, or a bracket farther than 1e-4 from 3.2770230 |
| Z2 | certified winding of W on the circle abs(C - C_b) = 1/20 in the complex C plane, C_b the bracket rounded to 1e-8 | exactly one zero: the zero is simple, so dW/dC != 0 at C* | any other count, or arcs that fail to separate from zero after 12 refinements |
| Z3 | junction controls at C = 16/5, the solver's C*, and 10 | all pass, with W radius below 1e-25 | a failed junction |

Reading rule: if Z1 to Z3 hold, then C* is enclosed to 1e-12 as the unique zero of the zero-energy Wronskian within
1/20 of it, and the zero is simple. That fixes the base point and the transversality in C that the implicit-function
argument of item 5 needs at s = 0. What it does not give is the s-dependence near s = 0. There kappa = s / sqrt(3)
enters through the Coulomb term 4 s^2 / (9 rho) = (4/3) kappa^2 / rho and the irregular point at infinity, and the threshold expansion
(threshold-expansion.md) predicts a term kappa^(2 mu) that is not analytic. A bound uniform in kappa stays open. The
same throat series and bridge serve item 1 at complex s, where the Riccati enclosure of `outer-tail-riccati.md`
(gororoba-quantum PR 1224) supplies the outer data.

## Results (run from `c1d22aff2`)

Run on the compute workstation, single process: 55 s wall, 73 MB peak, exit 0. Script sha256
`ced0078a9a576106fbf79f3a0a6f31589d2f90a9f1347b9b382aa41f7c421249`. Record
[threshold-wronskian.json](threshold-wronskian.json), sha256
`6d0cc6d4abdfa0a5cff744445490902248befba5703a71ffc9dba445a955e42a`; a second run wrote identical bytes.

| # | Prediction | Measured | Verdict |
|---|---|---|---|
| Z1 | signs differ at 327/100 and 657/200; bracket within 1e-5 of 3.2770230 | W < 0 below and W > 0 above; after 34 bisections C* in [3.2770223995432, 3.2770223995441] (width 8.8e-13), which is 6.0e-7 below the solver's value | pass |
| Z2 | exactly one zero in abs(C - C_b) < 1/20 | winding 1 (turns 1 +- 1.8e-28) over 116 certified arcs | pass |
| Z3 | junction controls pass at 16/5, 3.2770230 and 10, radius below 1e-25 | W = -0.0265982 (radius 1.3e-31), +2.0724e-7 (7.1e-32), +2.19230 (5.0e-30); every junction overlaps | pass |

### Reading

The review of this record found defects in the run's rounding (below); the corrected replay settles them, and its
reading follows its results.

## Predictions for the corrected replay (committed before it)

Two review readers (codex gpt-6.2-sol high and agy Neon high) found that the tails were formed in binary64, where
q^(N+1) underflows to zero at the admitted N_MAX, that the centered-form radius summed in round-to-nearest, and that
the record serialized double midpoints beside ball radii. The corrected script forms every tail, radius and scaled
maximum in ball arithmetic from exact q, r and R; records outward endpoints; runs the arcs and endpoints through
parallel.py; and adds a real exclusion around the disk.

| # | Quantity | Prediction | Counts against |
|---|---|---|---|
| Z1' to Z3' | the replay of Z1 to Z3 under the corrected script | the same bracket endpoints, 5629881613719/1717986918400 and 11259763227441/3435973836800, winding 1, every junction passing | any change of the bracket, the count, or a junction |
| Z4 | real C balls on [16/5, 13/4], where W must be negative, and on [33/10, 10], where W must be positive, bisected to depth at most 16 | every ball decides with the stated sign, with fewer than 2000 balls in all | a ball with the opposite sign, or a ball undecided at depth 16 |

Reading rule: Z2' and Z4 together leave exactly one real zero of W(0; C) on [16/5, 10], since the disk of Z2 covers
[13/4, 33/10].

## Results of the corrected replay (run from `8d3d8d107`)

Run on an aarch64 cloud host (4 cores, python 3.14.4, python-flint 0.9.0, sympy 1.14.0), `$PYTHON threshold_wronskian.py
--out FILE` with four workers: 147 s wall, 81 MB peak in the parent, exit 0 (the same computation from `f33226d3f`
took 76 s, before the bracket fields were rounded outward). Script sha256
`00e1e9d4bd7dc707b354b137da1a2582876a520c917698def72b97b03d935d61`. Record
[threshold-wronskian.json](threshold-wronskian.json), sha256
`6f39142f52aa124dc4eccfda91718b9167abdd42409325f3647636f1e0cb3860`; a second run wrote identical bytes. The record
of the first run is superseded and stays in the history at `698a8c869`.

| # | Prediction | Measured | Verdict |
|---|---|---|---|
| Z1' | the same bracket endpoints | C* in [5629881613719/1717986918400, 11259763227441/3435973836800], unchanged, after 34 bisections | pass |
| Z2' | winding 1 | 1 over 116 arcs; turns in [0.9999999999999999, 1.0000000000000002] (outward double endpoints of a far narrower ball); least arc margin abs(mid) / rad = 2.07 | pass |
| Z3' | every junction passes | W in [-0.026598189386835900, -0.026598189386835894] at 16/5, [2.0723782720117038e-7, 2.0723782720117043e-7] at 3.2770230, [2.1923039583622193, 2.1923039583622200] at 10; both alternate junctions give the same intervals | pass |
| Z4 | every real ball decides with the stated sign by depth 16 | 204 balls, depth at most 10: W < 0 on [16/5, 13/4] and W > 0 on [33/10, 10] | pass |

The script also checks every rho-coefficient of N exactly: each quadratic in C has a positive leading term and a
negative discriminant, and the linear one, 576 C + 14208, is positive above C = -74/3. So V_r > 0 for rho > 0 and
every C > -74/3, which contains the whole stiffness range.

### Reading after the replay

- C* lies in [5629881613719/1717986918400, 11259763227441/3435973836800], so C* = 3.27702239954364 +- 4.4e-13 (the
  decimal 3.277022399544 lies within 8.8e-13). It is the only real zero of the zero-energy Wronskian on [16/5, 10]
  (Z2' and Z4), and it is simple. This is a computer-assisted enclosure: ball arithmetic with Cauchy-majorant tails,
  finite in its operations and replayable. It is not a proof checked in a kernel.
- The shooting solver's C* = 3.2770230 sits 6.0e-7 above the enclosed value, and W there is +2.07e-7, on the stable
  side. The offset compares two methods: it bounds the solver's total error at the threshold (step, throat start and
  outer boundary together) without separating those sources.
- Continuity from the real side (derivation, reviewer-supplied and checked here). For real lambda = s^2 >= 0 the
  equation is u'' = (V_r + lambda A) u with A = (3 rho + 4) / (9 rho) > 0 and V_r > 0. Normalize the decaying
  solutions u_lambda and u_0 to 1 at a radius R > 0. Comparison gives 0 < u_lambda <= u_0 on [R, infinity), and the
  Lagrange identity gives L_lambda(R) - L_0(R) = -lambda int_R^inf A u_lambda u_0, so
  abs(L_lambda(R) - L_0(R)) <= lambda int_R^inf A u_0^2, finite because u_0 ~ rho^(1/2 - mu) and mu > 1. The inner
  data are entire in lambda, and int_R^inf A u_0^2 is bounded uniformly on compact C intervals, where mu >= sqrt(6).
  So W(lambda; C) tends to W(0; C) as lambda -> 0+, jointly in C and at a rate linear in lambda, and the
  zero enclosed here is the limit of any real growing branch that reaches s = 0. That identifies it as the C* of the
  real branch.
- Item 5: the base point, the transversality in C at s = 0, and continuity from the real side are settled. The
  far side remains open. Toward C = 105/32 the tracked roots sit within 2e-5 of the imaginary axis, so lambda is nearly
  negative real, the decaying solution turns outgoing, and the comparison bound above fails. A neighborhood that
  reaches 105/32 (abs(C - C*) about 0.0042, abs(lambda) about 1.1e-3) needs a bound on the outer data uniform in
  kappa on the closed sector up to the imaginary axis.
- Item 1: since V_r > 0 for rho > 0 and every C in range, an energy identity on [rho_m, infinity) excludes a zero of
  the decaying solution at any match radius rho_m > 0 for Re s > 0. The matching function u_e L_d - u_e' therefore
  has no pole on the contour, at any match radius. The throat series and the bridge carry over to complex s
  unchanged, since s^2 enters rho^2 Q only at order rho. With the Riccati enclosure for L_d, a certified winding on
  the contour, built the way Z2 is built here, counts the even modes.

### Edits after the predictions

Four edits touch the text committed with the predictions in `c1d22aff2`: the status line gained "results below
them" with the results commit; the mechanism sentence on ball division drops its development narrative; and in the
reading rule below the table, the Coulomb term reads 4 s^2 / (9 rho) where it misprinted s^2 (4/3) / (9 rho), and the
link to the unmerged Riccati record becomes a name. The prediction rows themselves are unchanged.
