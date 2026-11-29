# Predictions of the zero-product jet record

Each block was written before the run it names; times are UTC. The run labels name the exploratory script that
preceded `zero_product_jets.py`; the record reproduces every predicted run.

```text
Predictions written about 2026-11-28T23:06:30Z, by the script that then started runs R2-R4, before the run.
R1 (A4 and A5 class table, survey of 2 samples per x0 with coefficients in -3..3) ran before any prediction: exploratory.
P-R2 (limit): at p = (e1+e18, e4-e23) of A5, y_s = e4-e23 + s w with w generic in ann_R(e1+e18) and s = 1/1000
  gives rank dmu = 30 and two obstruction forms of rank 4, so p lies in the closure of the obstructed points.
P-R3 (third order): every sampled 1-jet in ker dmu at p lifts to a 3-jet of the scheme {ab = 0}.
P-R4 (x0 determines the type): with generic coefficients (nonzero, |c| <= 50) every nullity-12 two-term x0 of A5 gives
  one (rank dmu, obstruction ranks) value across 4 samples; no mechanism is predicted for which x0 are smooth.

Outcomes of R2-R4 (run 2026-11-28 23:07-23:13Z): P-R2 held; P-R3 refuted (all 8 sampled jets at p fail to lift to order 3,
while the solver lifts every sampled jet at three points where dmu is onto); P-R4 held (224 nullity-12 two-terms: 168
VB, 56 V, 14 V^a_+, 14 V^a_- by the closure equations of a5-strata-regularity; the obstructed type is exactly VB).
Predictions written about 2026-11-28T23:15:35Z, by the script that then started run R5, before the run, at the orbit representatives REPS of strata_regularity.py
(none is a two-term element), each with one generic annihilator partner (nonzero coefficients, |c| <= 50):
P-R5a: VB representative (n, 0, 0): rank dmu = 30, two obstruction forms of rank 4.
P-R5b: V (3e'_1, 4, 5e'_1), V^a_+ and V^a_- representatives: rank dmu = 32.
P-R5c: B9 representative (n + 2k, 0, 3n + 5k): rank dmu = 32 (the obstruction is a crossing phenomenon of V and B9).
P-R5d: N_+ and N_- representatives (nullity 16): no prediction (exploratory).
P-R5e: W8, E8-bar, Iso, X_+, X_- representatives (nullity 8): rank dmu = 32.

R5 first run: the E8-bar, X_+ and X_- points were transcribed wrongly (nullity 0; A = e'_2 + e'_3 was dropped) and are
rerun with the REPS of strata_regularity.py; the other nine held as predicted (VB 30 with forms [4, 4]; V, V^a_+-, B9,
W8, Iso 32; N_+- 32, exploratory).
R5 rerun outcome: P-R5e held for E8-bar, X_+ and X_- (rank 32); VB is the only obstructed representative.
```

Predictions written about 2026-11-29T00:25:50Z, before the `mirror` section of the record ran:

```text
P-M1: for every nullity-12 two-term y0 of A_5 and a generic x0 in its left annihilator ker R_(y0), the type is
  (rank dmu, obstruction ranks) = (30, [4, 4]) exactly when y0 lies in VB, and rank 32 otherwise. Mechanism:
  conjugation sends a zero pair (x, y) to (conj y, conj x), and a pure imaginary two-term is fixed up to sign.
P-M2: the generic left partners x0 of VB two-terms have left nullity 4 (they are the nullity-4 points of A5-701's
  partners read from the other side).
```

Outcome of the `mirror` run (2026-11-29T00:28Z): P-M1 held (168 VB two-terms obstructed, 84 others onto); P-M2
held (left nullity 4 for the partners of VB, and of V; 12 for V^a_+-).

Predictions written 2026-11-29T01:21Z, before the review-fix run (review findings of agy and codex):

```text
P-F1: dmu has rank 16 at every one of the 336 ordered two-term zero pairs of A_4, not only at the class representative.
P-F2: every ordered two-term zero pair of A_5 has the rank dmu of its class representative (32, 32, 32, 32 and 28).
P-F3: the generic member of the two-dimensional obstruction pencil at a VB pair (coefficients 1 and 2 on the basis
  forms) has rank 4, the rank of each basis form.
P-F4: at every evaluated point the cokernel of dmu has the dimension of ker L_x0 n ker R_y0.
P-F5: at p the 1-jet (x1, 0) with x1 generic in ker R_(y0) extends to order 3; with the cross terms x1 y2 and x2 y1
  dropped from c3, every sampled generic 1-jet at p extends (so the record's obstruction rests on those terms).
```

Outcome of the review-fix run (2026-11-29T01:24Z): P-F1 held (336 of 336 pairs rank 16); P-F2 refuted: class
(12, 12) of A_5 takes rank dmu 24, 26, 28 and 32 across its 2688 pairs, the other four classes rank 32 throughout;
P-F3 held (pencil member rank 4 at the three points near p); P-F4 held at all 5376 pairs; P-F5 held (the known-good
jet at p extends, and the solver without cross terms extends every sampled jet: the self-test control).

Predictions written 2026-11-29T01:25Z, before the orbit-pair tally of class (12, 12):

```text
P-G1: on class (12, 12) rank dmu is a function of the orbit pair (orbit of x0, orbit of y0) among VB, V, V^a_+, V^a_-.
P-G2: rank 32 occurs only on pairs with an x0 or y0 outside VB; ranks 24 and 26 occur only on VB x VB pairs.
```

Outcome of the orbit-pair tally (2026-11-29T01:29Z): P-G1 refuted: VB x VB pairs take rank 24 (336 pairs), 26 (672)
and 28 (672); V x VB and VB x V pairs take 28, V^a_+ x V^a_- and V^a_- x V^a_+ take 32. P-G2 held.

Predictions written 2026-11-29T01:31Z, before the null-direction tally of the VB x VB pairs:

```text
P-H1: for a VB x VB zero pair, write w_x, w_y for the null directions (the nonzero one of u', v' in split
  coordinates). rank dmu is determined by (w_y proportional to w_x, eta(w_x, w_y) = 0, eta(w_x, conj w_y) = 0).
```

Outcome of the null-direction tally (2026-11-29T01:34Z): P-H1 refuted. The 336 VB x VB pairs with proportional null
directions all have rank 24; the 1344 others have eta(w_x, w_y) = eta(w_x, conj w_y) = 0 and split 672 rank 26,
672 rank 28, which the three invariants do not separate.

Prediction written 2026-11-29T01:35Z, before the cross-product tally:

```text
P-H2: among the non-proportional VB x VB pairs, rank dmu = 26 exactly when the split cross product w_x x w_y
  vanishes (the special isotropic planes of the B9 closure equation u' x v' = 0), and 28 otherwise.
```

Outcome of the cross-product tally (2026-11-29T01:37Z): P-H2 refuted: w_x x w_y = 0 at every VB x VB pair, so it
does not separate rank 26 from 28. Three invariants of the null directions failed to separate the two ranks; the
next candidate is the boost ratio alpha : beta of the VB normal form (alpha n, beta n) of each factor (ledger A5-712).

Predictions written 2026-11-29T01:53Z, before the derivation-jet control:

```text
P-J1: D = D_(e_1, e_2), a derivation of the octonions acting on the four octonion blocks of A_5, satisfies Leibniz on
  all 1024 basis pairs; at p the jet (D x0, D y0) has x1 y1 != 0 and extends to order 3 (it is tangent to the curve
  exp(tD) applied to (x0, y0), which stays in the zero-product scheme).
```

Outcome (2026-11-29T01:54Z): P-J1 partly refuted: D_(e_1, e_2) satisfies Leibniz and its jet extends, but
D x0 D y0 = 0 at p, so it is again a homogeneous control. Prediction written 2026-11-29T01:55Z: P-J2: among the 21
derivations D_(e_a, e_b), 1 <= a < b <= 7, at least one gives D x0 D y0 != 0 at p, and every one of the 21 jets
extends to order 3.
Outcome (2026-11-29T01:56Z): P-J2 held: 16 of the 21 derivations give D x0 D y0 != 0 at p, and all 21 jets extend.

Hosted Codex review (2026-11-29T02:33Z) found that the VB, W8, V^a_+ and V^a_- representatives are themselves two-term
elements (VB is -e_3 + e_17), so the R5 sentence "none is a two-term element" was wrong for those four. Prediction
written 2026-11-29T02:35Z, before the run that adds two VB points with four nonzero coordinates:

```text
P-K1: (n, 0, 3n) and (2k, 0, 5k) in split coordinates (n = e'_1 + e'_3, k = e'_4 + e'_6, both null) lie in VB by the
  closure equations, have left nullity 12 and four nonzero coordinates, and at two generic partners give rank 30
  with obstruction pencil rank 4, the VB type.
```
Outcome (2026-11-29T02:37Z): P-K1 held: both points carry the VB label, nullity 12, four nonzero coordinates, and give rank 30 with pencil rank 4 at both partners.

Pool row MATH-291 (ledger A5-712) asks what separates rank 26 from rank 28 among the 1344 non-proportional VB x VB
two-term pairs. Three exploratory tallies ran at 2026-11-29T06:07Z to 06:08Z, before any prediction, and count as
exploratory:

- (1) The signs s, t, their product, i xor j, k xor l, the xor of all four indices and the high-bit pattern each mix
  the two ranks. The common left annihilator dim(ker L_x n ker L_y) separates them: 6 at rank 26 and 4 at rank 28.
  ker L_y = ker R_y at all 168 VB two-terms, so that dimension equals dim(ker L_x n ker R_y), which is 32 - rank dmu
  by result 7. It restates the rank and adds no invariant.
- (2) For x = e_i + s e_j and y = e_k + t e_l with i, k < 16, rank 26 holds exactly when bit 3 of i xor k is set,
  16 pairs in each of the 84 cells (m, d) with m = (i xor j) & 15 and d = i xor k.
- (3) In split coordinates a VB point is (alpha w, 0, beta w) with w null. Every VB two-term has alpha : beta = 0 or
  infinity (84 each), that is, it lies on one sheet. Rank 28 holds exactly when x and y lie on the same sheet
  (672 pairs), and rank 26 when they lie on opposite sheets (672).

Prediction written 2026-11-29T06:09Z, before the retained run. The fences of 06:09Z and 06:14Z read P-M1 and P-M2,
the labels of the mirror predictions above; the README and the ledger cite them as P-S1 and P-S2, and the fences
keep the text as written:

```text
P-M1: (a) on the 1344 pairs, the sheet of each factor equals bit 3 of its low index, and rank dmu = 28 exactly when
  the sheets agree. (b) For a VB two-term x, let x~ be the VB two-term on the other sheet with the same null
  direction. Take x' = x + c x~ for c in {2, 3, -1, -2}, so alpha : beta is c or 1/c. Then x' lies in VB, and for
  every VB two-term y with x y = x~ y = 0 and a null direction not proportional to that of x, (x', y) is a zero pair
  with rank dmu = 26. (c) A known-bad candidate, the sign product s t, mixes the ranks under the same separation
  test.
```

Outcome of the first retained run (2026-11-29T06:11Z): P-M1 (a) and (c) held, and P-M1 (b) was refuted. On the 1344
pairs, the sheet of each factor is bit 3 of its low index. Rank is 28 on the 672 same-sheet pairs and 26 on the 672
opposite-sheet pairs, while the sign product mixes the ranks. At the 10752 boosted pairs, c = 2, 3 and -2 give rank
28 at every pair, and c = -1 gives 26 at 1344 pairs and 28 at 1344. An agreement of sheets is therefore not the
general invariant.

An exploratory breakdown followed at 06:12Z: rank against c in {1, -1, 2}, against the Gaussian unit b with
split(x~) = b split(x) on the twin sheet, and against the sheet of y. The split coordinate of x' on the twin sheet is
c b times that of x. Rank is 26 exactly when c b = +-1 (c = +-1 and b real) for either sheet of y, and 28 when c b is
+-i, +-2 or +-2i.

Prediction written 2026-11-29T06:14Z, before the second retained run:

```text
P-M2: for x' = x + c x~ (c in {1, -1, 2, -2, 3, -3}) and x'' = 2 x + c x~ (c in {1, -1}, ratio c b / 2), with the
  partners y of P-M1 (b), rank dmu = 26 exactly when the twin-sheet ratio of the boosted point is +-1, and 28 at every
  other ratio (+-2, +-3, +-1/2, +-i, +-2i, +-3i, +-i/2).
```

Outcome (2026-11-29T06:14Z): P-M2 held. At the 21504 boosted pairs, rank is 26 at the 2688 pairs of ratio +-1 and 28
at every pair of the fourteen other ratios, the new ratios +-3, -3i and +-1/2 among them.

Pool row MATH-263 (ledger A5-705) asks where a generic 1-jet is obstructed at the class (12, 12) two-term pairs
with rank dmu below 32. Extension of a fixed 1-jet to order k is a rank condition on its coefficients, so
obstruction is a Zariski-open condition on the vector space ker dmu. One obstructed jet therefore shows that generic
jets are obstructed, and it needs no random draw. A timing run at 06:17Z (one pair, p) gave 0.7 s and reproduced
result 4. Prediction written 2026-11-29T06:17Z, before the retained run:

```text
P-N1: (a) at each of the 2352 ordered class (12, 12) two-term pairs with rank dmu < 32 (VB x VB of rank 24, 26 and
  28; V x VB and VB x V of rank 28), every second-order obstruction form vanishes on ker dmu, so every 1-jet extends
  to order 2. The fixed jet J = sum_k (k + 1) b_k over the rational basis b_k of ker dmu does not extend to order 3,
  so the obstruction of a generic 1-jet sits exactly at order 3. (b) At p, some of the basis jets b_k extend to
  order 3, so the obstructed jets do not fill ker dmu. On the line b_1 + s b_2 for integer s in [-10, 10], at most 3
  values of s extend, as for a cubic hypersurface that does not contain the line.
```

Outcome (2026-11-29T06:21Z): P-N1 (a) is refuted except on one orbit pair, and P-N1 (b) is refuted on its line test.

- At the 672 VB x VB pairs of rank 28, p among them, every form vanishes and J extends to order 2 but not to order 3.
  The generic obstruction sits at order 3 there.
- At the 672 VB x VB pairs of rank 26 the forms have ranks 4 and 12. At the 336 of rank 24 and the 672 V x VB and
  VB x V pairs of rank 28 they have rank 8. J fails already at order 2, so a generic jet there has jump exactly 2.
- The order-3 pairs are the same-sheet VB x VB pairs of A5-715.
- At p, all 36 basis jets and every point of b_1 + s b_2, s in [-10, 10], extend to order 3. The line lies in the
  locus of extending jets, so it cannot separate a hypersurface from a smaller locus.

When every form vanishes, write (x2, y2) = (x2p, y2p) + (a, b), where (x2p, y2p) is a fixed solution of
dmu(x2, y2) = -x1 y1 and (a, b) lies in ker dmu. Let pi be the projection onto coker dmu (dimension 4 at these
pairs). The order-3 condition reads pi(x1 y2p + x2p y1) + A_j(a, b) = 0, with A_j(a, b) = pi(x1 b + a y1) linear in
both j and (a, b). Prediction written 2026-11-29T06:22Z, before the run:

```text
P-N2: at each of the 672 VB x VB pairs of rank 28, A_j vanishes for every basis jet j, hence for every jet. The
  order-3 obstruction is then the cubic map v(j) = pi(x1 y2p + x2p y1) from ker dmu to Q^4, independent of the choice
  of (x2p, y2p). v vanishes on every basis jet, and its four coordinate cubics are linearly independent. The jets
  that extend to order 3 then form the common zero set of four independent cubics, not one cubic hypersurface.
```

Outcome (2026-11-29T06:26Z): P-N2 held at all 672 same-sheet VB x VB pairs of rank 28. A_j vanishes, v vanishes on
every basis jet, and the values of v at the 16 fixed jets have rank 4. At 588 pairs all 16 jets are obstructed, and
at 84 pairs 14 of 16 are (a count of repeated rows; see the correction of 06:50Z). At p, v(j) = 0 exactly where lifts_to_order3 extends j.

Correction (2026-11-29T06:36Z) to the reading of P-M2. The strata-regularity table defines the open VB orbit by
(alpha n, beta n) with alpha^2 != beta^2, and alpha^2 = beta^2 is N_+ or N_-. The boosted points of ratio +-1 have
left nullity 16 (all 336 of them), so they lie in N_+ or N_-, and their rank 26 belongs to that stratum. Every
boosted point of nullity 12 gives rank 28. zero_product_jets.orbit_label tests the closure equations of VB, which
N_+ and N_- also satisfy, and this hid the change of stratum. vb_sheet_rank.py now tallies the nullity with the
ratio.

Correction (2026-11-29T06:50Z) to the argument written before P-N1. Extension to order k is not in general a closed
condition on the jet, because the matrix of the order-3 system depends on the jet. The record rests on two narrower
facts. Extension to order 2 is the closed condition Q_lam(j) = 0, since dmu does not depend on j. Where A_j vanishes,
extension to order 3 is the closed condition v(j) = 0. In both cases one obstructed jet covers generic jets. The
first P-N2 run took its 16 combinations from 7 distinct coefficient rows, so "14 of 16" at 84 pairs counted
repeats. order3_obstruction.py now requires 16 distinct rows; all 16 are obstructed at all 672 pairs and the value
rank stays 4.

Correction (2026-11-29T17:45Z) after the review of results 8 and 9 (codex, grok and a grok red team on one brief).
The boosted section enumerated each twin pair in both orientations, so the 21504 and 18816 above count generated
tuples, and the same point carried the ratio r in one orientation and 1/r in the other. vb_sheet_rank.py now builds
each boosted point once with x on the u sheet. The old enumeration held 13440 distinct pairs up to scale, the v-sheet
orientation reaching the ratios +-1/3 and +-i/3 as well; BOOSTS now carries (3, 1) and (3, -1), which give those
ratios from the u orientation, so the record keeps all 13440: rank 28 at the 12096 pairs of the eighteen open-orbit
ratios and 26 at the 1344 of ratio +-1, and the outcome of P-S2 stands. The reviewers also found rank 26
at two zero pairs with both factors off their sheets in the open orbit, which refutes ledger A5-716 (section
`off_sheet`). The sentence of P-N2 that the extending jets are not one cubic hypersurface does not follow from
value rank 4; at p it follows from the greatest common divisor 1 of the four cubics, and the ideal they generate has
dimension 8 and multiplicity 81 in the 12 variables they use (result 9).

Pool row QPU-132 asks for a cross-check of the arc jumps against the gororoba-open binding `surreal_algebra_py`.
Prediction written 2026-11-29T05:56Z in the docstring of `valuation_jump_crosscheck.py`, before its first run:

```text
P-L1: the binding's product equals cd_core on every basis pair at n = 4 and 5; on every arc the binding's
  valuation_jump equals the jump from the product coefficients of zero_product_jets.mul; at a zero pair, constant and
  annihilator arcs are infinite, a basis tangent has jump 1 or infinite, a kernel or pair jet has jump at least 2, and a
  degree-3 truncated derivation flow at p has jump at least 4; a pair with nonzero product has jump 0.
```
Outcome (2026-11-29T05:57Z): P-L1 held: 256 and 1024 basis pairs equal, 823 arcs with 0 disagreements and 0 arcs
outside the predicted ranges; 16 of the 21 derivation flows have jump exactly 4 and 5 are infinite.

Pool row MATH-298 (ledger A5-719) asks which datum of the two boost ratios decides rank 26 against 28 at a VB x VB zero
pair with both factors off their sheets. Predictions written 2026-11-29 in the docstring of `vb_offsheet_ratio_rank.py`,
committed before its first run:

```text
P-R1: rank dmu is a function of the ordered ratio pair (r_P, r_Q).
P-R2: rank dmu is 26 exactly when the Gaussian product r_P r_Q is a real unit (+1 or -1), and 28 otherwise.
P-R3: the two rank-26 off-sheet witnesses that refuted A5-716 appear among the pairs with rank 26.
```
Outcome (2026-11-29): P-R1 and P-R3 held, and P-R2 was refuted: all 6048 pairs of product -1 have rank 28. Over 1512 boosted
points and 108864 pairs, rank 26 holds exactly at the 6048 pairs with r_P r_Q = 1, a rule stated after the run
(`finding_rank_26_iff_product_one`).

Prediction P-R4 was written after that run and after the agy red-team spot check at r_P = 1 + i, in commit a6667646e and before its run: at the off-axis points a x + c1 x~1 + c2 x~2, built from both twins of x with ratios (+-1 +- i) and (+-1 +- i) / 2, and over all pairs of the combined point set, rank dmu is 26 exactly when r_P r_Q = 1 and 28 otherwise.
Outcome (2026-11-29): P-R4 held. The 118272 pairs with an off-axis factor have 2688 of rank 26, all with product 1, and the rest have rank 28; the 108864 axis pairs reproduce the first run.
