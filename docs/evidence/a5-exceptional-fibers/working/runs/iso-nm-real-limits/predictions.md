# Predictions for iso_nm_real_limits.py (ledger row A5-748)

Written and committed before the producer exists and before any computation of this record. Each prediction carries a
label and a falsifier. Labels: **R** is a value retained in a landed record, **D** is derived by hand or by a cited
theorem from retained values, **H** is a hypothesis outside the theorem. A deviation is recorded as the finding; this
file keeps its text.

## Statement

Let z_0 = build_slice("N-").z0 on the weight slice of A5-421, W the rank-10 locus of V(J_Iso) near z_0 and Gamma_0 the
fiber over z_0 of the closure of {(z, ker C_z) : z in W} in the slice times Gr(5, C^15). Every limit of the bordered
kernel ker L_a along a real arc that lies in Iso for r > 0 and ends at z_0 is P meet z_0^perp with P in Gamma_0, and
every such P arises (A5-411 reading: the complex coordinates z = u + i v are real A_5 points). In characteristic 0,
Gamma_0 = Proj F(I) = V_+(K_Iso), one irreducible fourfold of degree 23 in P^16. The statement is made at the retained
N- basepoint only; it concerns neither N+ nor the global atlas.

## Premises, reconciled with the landed records

- **H1 (slice), R.** Lines 1-149 and the 105 C lines of map-im-qi.sing equal those of map-wm-qi.sing byte for byte.
  Checked by diff on the tree before this file was written. Falsifier: any differing byte.
- **H2 (transversality), D.** slice_binding() on the Iso C lines gives {105 entries, 0 differ, tangent rank 6, joint
  rank 15}; the binding is rerun here, not cited from A5-741.
- **H3 (germ), R.** The Iso closure germ on the weight slice is J0 = (s4, s7, s8, s5^2 + 4 s3 s6 + 4 s1 s9) as an
  ideal and not a radical, prime of dimension 5: A5-744, which supersedes the derivation of the design. The record
  cites A5-744 and replays the equality of line 226 of map-im-qi.sing with J0 in Singular (prediction L1).
- **H4 (stratum), D.** A5-366 lists the nullity-8 orbits as W8, E8-bar, Iso, X+ and X-. Nullity = 28 - 2 rank C
  (A5-356), so rank 10 is nullity 8. A rank-10 point of V(J_Iso) lies in the closure of Iso. Its orbit is one of the
  five. An orbit in the closure of Iso other than Iso has dimension below 11, which excludes W8 (12) and E8-bar (11); the
  closure-membership patterns of the strata record place X+ (10) and X- (10) outside the Iso closure; so the point is
  an Iso point.
- **H5 to H7.** Physical reading z = u + i v (A5-411); bordered kernel transport P -> P meet z_0^perp (A5-411, A5-417);
  nullity formula (A5-356).
- **H8 (identification), R.** Gamma_0 = Proj F(I) = V_+(K_Iso): A5-475 (L = K), A5-446 (K prime, degree 23, 68 quadrics
  on 17 generators), A5-474 (the 17 selected Pfaffians generate I locally), and A5-731 and A5-733 for the Iso lift.
- **H9 (external).** Mumford, Red Book I.10; Basu and Roy curve selection; Eisenbud and Harris IV-22 and IV-23; Fulton
  B.6.3 and B.5.1, as A5-741 cites them.

Conflicts with the design file, found while reconciling:

1. The design assigns A5-744 and later A5-746. Rows A5-744 (the germ equality), A5-745, A5-746 and A5-747 are on main;
   the next free id is A5-748.
2. The design derives H3 and runs a germ_check as a new theorem. A5-744 proves it; this record replays only the ideal
   equality of line 226 (L1).
3. The design reads the three quadrics as Q1 + Q2 - 2 Q3 = -16 i s7 and Q1 - Q3 = 4 i s8 mod s7. A5-744 records
   8 i s8 = g2 - g3 - 8 s2 s7 for the generators of line 226. The generators are the same; the factor 4 in the design
   is a slip, and no prediction depends on it.
4. The incidences.tsv real_arcs cell of Iso -> N- reads "an argument reported on 2026-11-30 ... awaits write-up", with
   A5-744 already listed in the identification rows; only the real_arcs cell and its scope text change.

## Arcs (coordinates s1..s9)

- **iso-line** = r (1, 2, 3, 0, 5, 7, 0, 0, -109/4), the arc `iso` of A5-741. Quadric: 25 + 84 - 109 = 0 in r^2.
- **iso-c** = (r, 3/2 r - 11 r^2, r^2, 0, 3 r^2, -5 r - 9/4 r^2, 0, 0, 5 r^2), arc c of A5-741 with the s8 term removed
  and the s6 coefficient re-solved. Quadric: 9 r^4 + 20 r^3 + 4 r^2 (-5 r - 9/4 r^2) = 0.

## Predictions

- **L1 (D, from A5-744).** Line 226 of map-im-qi.sing and J0 reduce to zero in each direction over Q(i). Falsifier: a
  nonzero normal form. Control: the W8 germ of map-wm-qi.sing line 226 does not contain s8.
- **L2 (D).** H1 holds (byte identity) and slice_binding gives {105, 0, 6, 15}. Falsifier: any differing byte, or a
  joint rank below 15.
- **L3 (R).** The 17 Pfaffians that Iso selects (12, 15, 18, 27, 30, 33, 49, 51, 52, 54, 55, 84, 109, 123, 124, 125,
  126) are among the 24 of W8; the other seven are 28, 31, 35, 47, 102, 104 and 106. Checked on the two logs before
  this file was written.
- **L4 (R/D), iso-line.** J_Iso = 0; rank C 6 at r = 0 and 10 at r = 3/7; no nonzero principal 12 x 12 minor; the
  ten-Pfaffian order is 2 (the arc is arc iso of A5-741, whose rank and order values are retained). Falsifier: a
  different rank, a nonzero 12 x 12 minor, or another order.
- **L5 (D), iso-line limit in the 17 coordinates.**
  - order 2 on the 17 selected and on all 126 Pfaffians;
  - Pfaffians 12, 15, 18, 125 and 126 vanish at the order, so at most 12 of the 17 limit coordinates are nonzero;
  - 0 of the 68 relations of K_Iso are nonzero at the limit;
  - minAssGTZ(K_Iso) returns one prime of degree 23 with no linear form (A5-446) and the limit lies on it.
  - Falsifier: a nonzero relation, a second prime, or a nonzero coordinate among those five.
- **L6 (D), iso-c.** J_Iso = 0; ranks 6 and 10; 0 of 455 twelve-minors nonzero; ten-Pfaffian order 4 and generator
  order 4; 0 of 68 relations nonzero at the limit. The ten-minor histogram is not predicted. First decisive test:
  rank C at r = 3/7 equals 10. Falsifier: rank 8 (the arc would leave the orbit), or an order other than 4.
- **L7 (D), the 24 coordinates.** On both arcs the 24-coordinate limit (the 24 selected Pfaffians of the same Schur
  form W) restricted to the 17 shared coordinates equals the 17-coordinate limit, because the 17 are a subset of the 24
  by L3 and the same W is evaluated. Each of the other seven coordinates is a fixed linear combination of the 17 (the
  spanning constants of A5-731). Falsifier: a mismatch of the shared coordinates, or an eighth degree of freedom in the
  seven.
- **L8 (H).** Gamma_0 lies in C_30 and not in C_20 of K_W8 (the degree-30 and degree-20 primes of A5-447). On iso-c the
  24-coordinate limit satisfies every generator of the degree-30 prime. The count of nonzero degree-20 generators is not
  predicted. Mechanism: the Iso parametrization is the W8 parametrization at s8 = 0, and arc c of A5-741 reaches C_30
  alone. Falsifier: a nonzero degree-30 generator at the iso-c limit.
- **L9 (H).** The iso-line limit lies on C_20 n C_30: it satisfies every generator of both primes. Falsifier: a nonzero
  generator of either prime.
- **L10 (D).** Both arcs avoid X+ and X-: the generator 4 of the X- closure ideal in map-xm-qi.sing reduces on
  s4 = s7 = s8 = 0 to 8 s3 s5, which is 120 r^2 on iso-line and 24 r^4 on iso-c; a generator of the X+ closure ideal
  (source_equations of build_slice("N-"), "xp") is nonzero on each arc. Falsifier: either value zero.

## Rejecting controls

- **iso-flip** = iso-line with s9 = +109/4 r. D: the quadric is 218 r^2, so J_Iso is nonzero on the arc. H: the
  17-coordinate limit lies off V_+(K_Iso). Rank not predicted.
- **b-tangent** = r (1, 2, 0, 0, 0, 3, 0, 0, 0), the tangent line of arc b of A5-741. R: J_Iso = 0, rank 6 at r = 0 and 8
  at r = 3/7, no nonzero 12 x 12 minor. It is a point of the Iso closure outside the rank-10 locus.
- **w8-a** = the W8 arc a of A5-741 (s8 = 11 r). D: s8 is nonzero, so J_Iso is nonzero on the arc. R: its 24-coordinate
  limit is off C_30 (27 generators nonzero). H: its restriction to the 17 shared coordinates is off V_+(K_Iso).
- **moved limits.** Adding 1 to the first coordinate of the iso-line and iso-c limits (H) moves each off V_+(K_Iso)
  and off the degree-30 prime.
- **germ and slice controls (D).** A germ ideal J_W8 does not contain s8; a C line moved by + s9 or stripped of its
  skew mirror fails slice_binding.

## Not predicted

The ten-minor order histograms, the nonzero coordinate counts of iso-c, the rank of iso-flip, the number of degree-20
generators nonzero at the iso-c limit. A dimension count of Gamma_0 n C_20 (design L9 optional) is out of scope.

## Provenance of the values

Values labeled R come from result.json files and logs of A5-741, A5-744 and the Iso slice-map record, read on main.
No Singular, Python or computation of this record has run when this file is committed; the quadric identities for the
two arcs were checked by hand.
