# E8-bar -> VB with the boost live: transversality and coupled-arc pilots

Written before `live_boost_arcs.py` runs. Owner order of 2026-12-01 (recorded in
[boost-chart-plan.md](../e8-vb-boost-family-p32029/boost-chart-plan.md)): test whether the boost direction is redundant
at w = 1 with a transversality check, then a few coupled arcs pairing w - 1 with the transverse approach at different
orders, keeping the source-stratum conditions, before any ninth-coordinate run.

## Setting

- V(K2) is the fiber of E8-bar -> VB on the retained eight-column slice at z0 (A5-597, Q(i)). The pair is not
  boost-stable (A5-602, A5-607), so the product argument of A5-603 does not identify that fiber with the ambient one.
- The E8-bar closure Y is boost-invariant (A5-602: the boost derivation maps every generator of its ideal into it). So
  for an arc p(x) of the retained germ and b(x) = 1 + a x^k, z(x) = g_b(x) p(x) is an arc of Y through z0, and the
  limit of the 21 Schur entries of C(z(x)) on the retained pivot (pivot Pfaffian nonzero at z0, A5-738) is a point of
  the ambient fiber at z0. The arcs p(x) are the generic and the special families of arcs_vb_qi.py at numeric
  parameter points.
- The boosted slices {g_b (z0 + slice)} form a nine-dimensional family that agrees to first order with the slice
  spanned by the eight columns and D z0.

## Predictions

- R1 (transversality, exact over Q): at z0 the 14 G_2 derivations and the scaling span 6 dimensions; with the boost,
  7 (A5-414); with the eight slice columns, 14; adding D z0 gives 15. So the boost direction is not redundant
  modulo the slice and G_2 x C^*, and the nine-dimensional slice is complementary to the G_2 x C^* orbit. Falsifier:
  any other rank.
- L0 (fixed arcs, a = 0, control of the pipeline): the closure vanishes through the truncation order; the generic
  family has nu = 2 with K2 and P2 vanishing and P1 not, the special family nu = 4 with P1 vanishing and P2 not
  (as in arcs-vb-qi.log); the twelve fixed limits span 10 dimensions of the 21 Schur coordinates. Falsifier: another
  order or membership (then the pipeline differs from A5-597 and nothing below is read).
- L1 (coupled arcs, order count): the closure vanishes on every coupled arc; the coupled and fixed entries differ at
  order at least k + 1 (the Schur entries vanish on the boost orbit of z0 and p(x) has order 1), so for k >= nu the
  limit is the fixed one.
- L2 (the question): for k < nu (generic k = 1; special k = 1, 2, 3) every coupled limit lies in V(K2) and in the span
  of the fixed limits (hypothesis H_same, low confidence: z0 is not distinguished along the boost, P(w) has no real
  root, and the fiber invariants of A5-600 are constant in w; against it, A5-607 shows the boost derivative of the
  Schur entries leaves the ideal on the E8-bar closure). Falsifier, decisive: one coupled limit with a generator of
  K2 nonzero on it, or a rank increase over the fixed span; then the ambient fiber at z0 is strictly larger than
  V(K2).
- Controls: the arc with T7 doubled (mutated) leaves Y (closure nonzero); the move with s doubled
  (c^2 - s^2 != 1, not a boost) leaves Y.

## Amendment (before any coupled run, after the Advisor; the transversality and three smoke arcs had run)

R1 held (ranks 6, 7, 14, 15, 15). Its ranks follow from A5-414 and A5-419, so it is a control, not the redundancy test.
The smoke arcs reproduce nu = 2 and nu = 4 with the closure zero, and the non-boost move leaves the closure.

- Slowed arcs: p(x) is replaced by p(x^m), m = 1, 2, 3, so the fixed limit has order m nu and the coupling term of
  order at least k + m can set the limit alone (the boost-dominant regime), which the generic family with m = 1 cannot
  reach.
- D1 (the redundancy test with content): if the boost derivative of the Schur entries lay in J on the germ at z0,
  every coupled arc would have difference_order >= k + m nu. Prediction (moderate, from A5-607 at multiplier level 1):
  some coupled arc has difference_order < k + m nu, so the pair is not locally boost-stable at z0. Falsifier: every
  arc at or above the threshold, which is consistent with a product.
- Controls are now fail-closed: the fixed arcs reproduce A5-597, ten fixed points per family span 10 dimensions, two
  held-out fixed arcs per family do not raise the rank, the closure vanishes on every boosted arc and not on either
  control.

## Result (2026-12-01, compute workstation, 26 s, 106 MB; [live-boost-arcs.json](live-boost-arcs.json))

180 arcs in this first run (204 with the calibration below), each one Singular run over Q(i); every control passes
(fixed arcs reproduce A5-597, the fixed span has rank 10 and the held-out arcs stay in it, the closure vanishes on all
24 fixed and 144 coupled arcs and on none of the 12 mutation controls).

- R1 held: 6, 7, 14, 15, 15.
- L0 held: generic nu = 2, K2 and P2 zero, P1 not; special nu = 4, K2 and P1 zero, P2 not.
- L1 held: the closure vanishes on every coupled arc; the coupled entries first differ at order >= k + 1, and the
  limit is the fixed one whenever k >= m nu.
- D1 held, on the special family only (calibrated below): its coupled entries first differ at order k + 3m, below the threshold k + 4m
  that boost-stability of the pair at z0 would force; the generic family meets the threshold exactly for k = 1, 2, 3 (k + 2m) and shows no difference through the
  truncation order for k = 5 (so at least k + 2m there). So the
  pair is not locally boost-stable at z0, at any multiplier level (A5-607 showed level 1 in one chart).
- L2 held (H_same): no coupled limit has a generator of K2 nonzero on it, and none raises the rank over the fixed
  span. In the boost-dominant regime (special family, m = 2, 3 and k < m), the order drops (7 < 8, 10 and 11 < 12) and
  the new limits lie on P1 n P2, inside V(K2).

- The generic family met or passed the threshold on every arc, so its coupled limits are the fixed ones; only the
  special family produced new limits: with k < m the order drops and the limit is the boost term alone, and with
  k = m (difference order 4m = nu) the leading vector shifts by a boost term on P1 n P2 (all 18 such arcs give a
  limit projectively distinct from the fixed one; found by the Neon review and replayed from live-boost-arcs.log).

The arcs do not decide whether the ambient fiber at z0 equals V(K2); the ninth-coordinate run (step D) is next.

## Calibration of the D1 threshold (predictions before the run)

On the special family (points 0 to 2, m = 1, 2, k = 1, 2), two moves that preserve the pair replace the boost:

- C1: the scaling z -> b z: the Schur entries are homogeneous of degree 5, so the difference has order exactly
  k + 4m.
- C2: a G_2 unipotent exp(beta N), beta = x^k (N the first nilpotent derivation of
  verify_regularity_independent): it preserves the pair (A5-414), so the difference has order at least k + 4m.

Falsifier of the D1 reading: C2 below the threshold (then the threshold does not detect stability), or C1 off it.

Result: C1 and C2 held on all twelve arcs each: both first differ at exactly k + 4m (5, 6, 9, 10), with the closure
zero, where the boost differs at k + 3m (4, 5, 7, 8). So the threshold separates the pair-preserving moves from the
boost, and D1 stands: the E8-bar pair is not boost-stable in the local ring at z0.

## Ninth coordinate (step D), predictions before the run

`nine_coordinate.py`: chart (beta, t) -> g_(1+beta)(z0 + t), the retained J with beta free (the closure is
boost-invariant), generators (2b)^5 F_j, modulo 32029 with i = 9115, beta added to the maximal ideal of the selection
and of {q : q(G) in J + m I^2}. Setting beta = 0 maps this fiber cone onto the retained one, so its degree-2 relations
lie in K2.

- N0: the generators at beta = 0 are 32 times the retained ones (`beta0_matches_retained 1`).
- N1: the ten retained entries are selected again (the other eleven stay dependent modulo J + m I). Falsifier: an
  eleventh selected entry.
- N2 (H_same, from the arcs): 21 relations whose reduced standard basis equals the retained one at w = 1 (bf-w1.log),
  so L = K2 in degree 2 with the boost live. Falsifier: fewer relations or another basis; that would be the decisive
  difference, and the run records which of N1 and N2 fails.
- Control: the same chart with a G_2 one-parameter subgroup exp(beta N) in place of the boost reproduces N0 (with
  factor 1), N1 and N2; A5-414 makes it a pair automorphism.
- Cost: unknown; each case runs under a 45 min limit and an 8 GB address-space limit on the compute workstation; a
  case that reaches a limit is reported, not extended.

A pass is recorded as agreement at w = 1 in degree 2 only.

Result of the global run (45 min limit each, 4.4 GB, [nine.json](nine.json)): N0 held for both cases; N1 held for
both: the ten retained entries are selected again, so with the boost live the other eleven Schur entries stay
dependent on them modulo J + m I. Both cases then reached the limit inside the standard basis of J + m I^2 (512
generators in nine variables), the step that also stopped the function-field run of A5-600; N2 is undecided.

Second method (predictions before it runs): the relation stage in the local ring (ordering ds) modulo
J + m I^2 + m^N with N = 6, exact when m^N lies in J + m I^2 + m^(N+1), which by Nakayama puts m^N inside
J + m I^2 in the local ring (`nakayama_mN_in_Q_plus_mN1`). Calibration: the eight-variable retained case ("fixed")
must give the 21 relations with the retained basis; local membership is weaker than the global membership of the
retained stage, so a calibration with more relations makes the comparison unreadable. Then N2 as above for the boost,
and the G_2 control reproduces it. If the Nakayama check fails at N = 6, one rerun at N = 8, then a report.

Result ([nine-local.json](nine-local.json) at N = 8, [local-n6/](local-n6/) at N = 6; 1.6 and 2.8 min, 0.8 GB):

- N = 6: the Nakayama check fails in all three cases and each gives 26 relations, the calibration included; the
  truncation is too coarse and the count is no reading.
- The eight-variable calibration fails the Nakayama check at N = 6 and N = 8 too, and it has no beta, so the boost
  axis does not explain it there; open, and the N = 10 run reads the fixed case first.
- N = 8: the Nakayama check still fails, and all three cases (fixed, boost, G_2) give 21 relations whose reduced
  standard basis equals the retained one at w = 1.
- Reading: a relation modulo m^8 is necessary for a true one, so the truncated set contains the true one, and the
  true one lies in K2 (beta = 0). The N = 8 run therefore shows that no quadric of K2 fails at m-adic order below 8
  with the boost live; it does not show that every quadric survives. N2 stays undecided.
- A direct check of whether J + I is m-primary at the origin (dim of J + I in the local ring, which decides whether
  any N can satisfy the Nakayama check) ran 15 min per case without output.

Stopped here for the owner (two methods, each with partial evidence).

Owner decision (2026-12-01): land the pilots and N1 as a draft with N2 open, after one substitution check; no
dimension job and no longer global run for now.

Axis check (`nine_coordinate.py --axis`, [axis-boost.log](axis-boost.log), 1 s): in the nine-coordinate boost input
with t1..t8 = 0 and beta live, J does not involve beta, and J and all 21 generators vanish identically. So the boosted
basepoint curve lies in V(J + I) through the origin, J + I is not m-primary in that chart, and no truncation order
can pass the Nakayama check there: the finite-length shortcut is ruled out, not every local method.

Next run when resumed (one-sided): the 21 quadrics of K2 at N = 10 in the retained generator coordinates; one exact
nonzero class of q(G) modulo J + m I^2 + m^10 refutes that relation in the local ring (a modular hit is a lead for
an exact replay); all classes zero is a bound only. N = 12 only if N = 10 narrows the question; then exact local
membership for the unresolved quadrics with the boost as a parameter. The global retry waits for a changed
formulation.

## Reading

Agreement of every coupled limit with V(K2) does not prove that the ambient fiber equals V(K2): the arcs are samples.
In that case the ninth-coordinate run (step D of the boost plan) runs once, and agreement there is recorded as
agreement at w = 1 only.

## Review (PR 1132: codex, Neon, then the Advisor)

Recorded in docs/archive/reviews/a5-e8-vb-live-boost/README.md. Two conjectures from the reviews stay open, each with
its cheapest test (not run): the special family's drop by m comes from a weighted-degree-3 term of the boost derivative
(weights v(w) = 2, v(rho) = v(sig) = v(kappa + 9) = 1) that the fixed Schur vector cancels on the special branch; and the
boost-dominant vector lies in the linear space V(P1 + P2), supported on entries 8, 12, 17, 18 (y2, y5, y8, y9). Test:
the symbolic initial form of d/dbeta of the 21 boosted Schur entries on the special family, reduced through both primes.
