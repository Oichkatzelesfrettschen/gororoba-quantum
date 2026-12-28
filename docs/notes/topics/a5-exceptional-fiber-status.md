# A_5 exceptional fibers: goal, status by layer and open theorems

This page states what the A_5 fiber program is for, where each layer stood on 2026-11-23 by the claim ledger
([the findings ledger](../../evidence/a5-exceptional-fibers/README.md), then 585 rows; 710 on 2026-12-01), where each incidence stands
claim by claim on 2026-11-30, which theorems remain between the
record and the registry claim, and what the next computations and formal proofs are. The measurements and methods
live in [a5-exceptional-fiber-findings.md](a5-exceptional-fiber-findings.md) and in the evidence directories; this
page counts and orders them. It replaces the status of 2026-11-11 (313 rows), whose open items the rows named below
have since decided.

## The goal

A_5 here is the 32-dimensional Cayley-Dickson algebra (the pathions), not the alternating group. Its zero divisors
form strata by nullity, the dimension of the kernel of left multiplication. The open registry claim
`dimension32-global-topology` asks how those strata are glued: as a point of an orbit closure Y approaches a smaller
orbit Z, which kernels arise as limits. There are 33 incidences Y -> Z between the orbits: 14 from nullity 8 to
nullity 12 plus E8-bar -> VB, 8 from nullity 12 to nullity 16, and 10 from nullity 8 to nullity 16 (the fiber track:
X+, X-, Iso, W8 and E8-bar into N+ and N-). The program answers in four layers:

1. **Directions of approach, degree by degree.** The exceptional fiber of the blowup of Y along the
   kernel-coordinate ideal I at a point of Z has coordinate ring F(I), the fiber cone, with Hilbert function
   h_d = dim_k(I^d / m I^d).
2. **Directions of approach, all degrees at once.** F(I) = k[y] / K2 says the quadric relations K2 generate the
   whole relation ideal L.
3. **Characteristic 0.** The same statements over Q(i), not only over F_32009 and F_32029.
4. **The attaching datum.** The limiting kernel planes as a set of real points: every limit realized by a real arc
   and every other plane excluded, at every point of each boundary orbit, and compatibly along chains Y -> Z -> Z'.

The atlas classifies annihilator geometry and does not identify the multiplication. For every real t != 0 the scalar
mutation B_t has the real zero-product pairs and the left and right kernels of A_5 (A5-684), while B_s and B_t are
isomorphic exactly when s^2 = t^2 (A5-687): B_1 and B_2 have equal real kernel graphs and are not isomorphic, and the
trace 2 + 30 t^2 of a pure unit's Gram operator reads 32 and 122 (A5-688). Identifying the product needs data the
kernel graph discards, such as the calibrated Gram form within a stated twist family (A5-729).

## Status by layer (2026-11-23)

Ledger totals: 218 proved, 119 certified, 117 survives, 62 refuted, 37 superseded, 11 open, 10 stalled, 7 rejected, 4 boundary.
Reproduce with `"$PYTHON" docs/evidence/a5-exceptional-fibers/ledger.py --summary`.

| Layer | State | Deciding rows | Open |
|---|---|---|---|
| 1, per-degree h_d | complete at both primes for the six fiber classes | A5-001, A5-005 to A5-009, A5-335 (E8-bar degree 6, the last cell of the earlier count) | none |
| 2, F(I) = k[y] / K2 in every degree | complete at both primes: VB (A5-005, A5-015, A5-016), same-sign X (A5-304), Iso (A5-067), W8 (A5-066), E8-bar -> N+- on the header slices (A5-559) and by direct Rees saturation on the weight slice at all eight sign, prime and root cells (A5-572, A5-573, A5-587) | as listed | a receipt only: X+ -> N+ at 32009 has no retained K2 file (A5-304) |
| 3, characteristic 0 | all 33 incidences have a fiber cone over Q(i) on a retained slice: the 22 incidences of nullity 8 to 12 and 12 to 16 (A5-402, A5-405, A5-408), opposite-sign X (A5-270), same-sign X (A5-305), Iso, W8 and E8-bar into N+- on the weight slice (A5-446, A5-448, A5-457 with A5-474 and A5-475), and E8-bar -> VB (A5-597) | as listed; the header and weight slices are joined over Q(i) by the induced map for E8-bar (A5-598), same-sign X (A5-644), W8 (A5-724) and Iso (A5-727) | the boost direction of the V and VB orbits |
| 4, real limit sets | proved on the retained slice germ at 28 of 33 incidences: 14 of nullity 8 to 12 (A5-411), 8 of nullity 12 to 16 (A5-412), the four X incidences into N+- (A5-417), W8 -> N- (A5-741, 2026-12-02), W8 -> N+ (A5-742, 2026-12-03, the chi_8 transport of A5-741); G_2(C) x C^* equivariance moves the basepoint on B9, V^a+-, N+ and N- (A5-415) | as listed | E8-bar -> VB; Iso and E8-bar into N+- (A5-418, survives); the boost direction on V and VB (A5-419, survives); A5-250 stays open for these |
| Kernel bundles and gluing | nullity-8 ordinary classes computed (A5-396, survives); composed limits lie in linear sections (A5-420) | as listed | nullity-4 classification (A5-389, open); the flat-family clause of A5-420; the global attaching maps |
| Machine-checked | the algebra (signs, nullity doubling, two-term nullity, the G_2 derivation span), the eight W8 arc-matrix ranks (gororoba-math `rocq/quantum/A5W8ArcMatrixRanks.v`) and the six-block Schur-Pfaffian identity over every commutative ring (formal target 2) | A5-453, A5-500, A5-448, A5-593 in general | no fiber-cone, Rees or Hilbert-function statement is formalized |

## Completion by claim (2026-11-30)

[`incidences.tsv`](../../evidence/a5-exceptional-fibers/incidences.tsv) is the one home of per-incidence completion:
one row for each of the 33 incidences, five claims per row, each claim with its state and the ledger rows that carry
it, and a scope note. `"$PYTHON" docs/evidence/a5-exceptional-fibers/ledger.py --incidences` prints the counts and
`--check` rejects a done cell that cites a row whose status is not proved or certified. A cell's state is assigned by
reading what its rows cover, so a proved row about a computed lift does not make the identification done.

| Claim | What it asserts | Done | Partial | Open | n/a |
|---|---|---|---|---|---|
| cone | the fiber cone over Q(i) on a retained slice at the retained basepoint | 33 | 0 | 0 | 0 |
| identification | the computed presentation is the geometric fiber; where two slices were computed, the computed lift is the map the change of slice induces | 0 | 8 | 0 | 25 |
| real_arcs | the two-sided real limit statement at the retained basepoint: every fiber plane is a limit of real kernels along a real arc, every other plane is excluded | 28 | 0 | 5 | 0 |
| boundary | the fiber and the real limit set at every point of the boundary orbit | 23 | 9 | 1 | 0 |
| formal | a proof-assistant certificate of the fiber statement | 0 | 0 | 33 | 0 |

Scope of the counts, after the reviews of 2026-11-30:

- "33 of 33" counts characteristic-0 fiber cones on retained slices among the incidences of nullity 8, 12 and 16. It
  does not count the nullity-4 kernel bundles (A5-389), whole-boundary coverage, or attaching maps.
- An equivalence of ideals does not identify the geometric map: two presentations can define isomorphic fibers while
  the computed matrix is not the map the change of slice induces. The eight two-slice cells (same-sign X, Iso, W8 and
  E8-bar into N+ and N-) are partial for that reason. Iso -> N- carries exact lift, spanning and independence identities
  (A5-731, A5-733) and the induced-map theorem with its acceptance test on them (A5-743, with its germ hypothesis proved as A5-744
  and its universal Pfaffian lemma and local-product deduction owed as checked proofs); the N+ cells reach N- through the inner grading character chi_8 (A5-732, A5-734), not the doubling
  involution of A5-013.
- "28 of 33" counts the two-sided real statement on the retained slice germ at the retained basepoint; W8 -> N-
  joined on 2026-12-02 (A5-741) and W8 -> N+ on 2026-12-03 (A5-742, by the grading character chi_8). The five open
  cells are E8-bar -> VB (A5-250) and Iso and E8-bar into N+ and N- (A5-418, survives). A complex fiber does not by
  itself say which real kernel planes are limits of real arcs: x^2 + y^2 = 0 and x^2 - y^2 = 0 have equal Hilbert
  functions over C, while their real points are the origin and two lines.
- Boundary coverage is done at the 23 incidences where A5-415 applies and the real statement holds at the basepoint:
  A5-415 carries the limits along every approach and the fiber to every point of the boundary orbit, which its G_2(C) x
  C^* orbit fills, and the complex coordinates parametrize the real doubly pure space (A5-411). It is partial at Iso and
  E8-bar into N+ and N-, whose real statement is open; at the four VB incidences of W8, Iso, X+ and X-, which rest
  on boost stability (A5-602, proved), fiber-cone constancy (A5-603, survives) and three sampled boost values (A5-419,
  survives); and at E8-bar -> VB, which rests on twelve sampled boost values (A5-600). E8-bar -> V is open.
- Compatibility of the choices along a chain 8 -> 12 -> 16 is a separate claim (A5-420, flat-family clause open), and
  pairwise real-limit results do not imply it.

The argument reported on 2026-11-30 for W8 -> N- (curve selection on the kernel graph, exclusion by the transverse
chart) is now written out, reviewed and proved as A5-741
([w8-nm-real-limits](../../evidence/a5-exceptional-fibers/working/runs/w8-nm-real-limits/README.md)). It has three
new W8 arcs reaching C_20, C_20 n C_30 and C_30; the two controls of the outside replay are not retained, at the
owner's choice. The transfer to N+ by a real sign automorphism is retained for W8 as A5-742
([w8-np-chi8-transport](../../evidence/a5-exceptional-fibers/working/runs/w8-np-chi8-transport/README.md)): the
grading character chi_8, checked on every C(z), on the global W8 and Iso closure ideals and on the retained charts and
germs. The same argument for Iso -> N- is retained as A5-750
([iso-nm-real-limits](../../evidence/a5-exceptional-fibers/working/runs/iso-nm-real-limits/README.md), status
`survives` until its review round): two Iso arcs, one on C_20 n C_30 and one on C_30 alone, with the rank-10 locus of the
A5-744 germ identified with the Iso orbit. Still not located by a search of the ledger, the slice-map run READMEs and
`docs/`, so no cell rests on them: an ordinary geometric
comparison for the W8 and Iso slice maps; and, for same-sign X, two minors absent from the raw weight-slice ideal that
lie in its radical.

## What separates the record from the registry claim

| Theorem | Content | Missing |
|---|---|---|
| T1 | characteristic-0 fiber cones for all 33 incidences, independent of the transverse slice | for E8-bar, A5-598 computes the induced slice map over Q(i) and checks it at three primes; for W8, A5-724 computes the same map over Q(i) and checks it at three primes (the N+ header by the sign transport of witnesses.jsonl); for Iso, A5-727 does the same for both cells against three header files in two generator conventions (X is decided on the header slice, A5-270 and A5-305); for Iso -> N-, A5-731 exports the lift and the spanning of the selected generator classes as exact identities with unit evidence and checks them independently over Q(i); A5-733 proves the 17 selected classes independent; open: the same certificate for the other maps, and a machine-checked local-product step |
| T2 | the fibers along each whole boundary orbit | for the four incidences of W8, Iso, X+ and X- into VB the ten-Pfaffian ideal is stable under the boost derivation modulo the closure ideal over Q(i) (A5-602), from which A5-603 argues that the fiber cone is constant along the boost in every degree (the argument is not machine-checked and rests on identifying each retained generating set with the ten-Pfaffian ideal); for E8-bar the ideal is not stable, so E8-bar -> VB rests on twelve sampled values (A5-600) and E8-bar -> V is undecided (A5-414, A5-605); along the boost the Schur coordinates of A5-600 stay defined except where 9 w^4 + 1 = 0 (A5-738); with the boost live at z0 the pair is not boost-stable (A5-739), coupled arcs, the selection and the relations modulo m^8 agree with V(K2), and N2 is open (A5-740) |
| T3 | the two-sided real limit theorem at all 33 incidences (A5-250) | E8-bar -> VB; A5-418 for Iso, W8 and E8-bar into N+-; the boost direction |
| T4 | compatibility of composed limits 8 -> 12 -> 16 | the flat-family clause of A5-420 |
| T5 | classification of the kernel bundles | nullity 4 (A5-389; the degree-2 part of the Gauss images is measured at two primes, A5-460 and A5-601); the ordinary class in nullity 8 (A5-396) |
| T6 | the global attaching maps | not started; consumes T1 to T5 |
| T7 | formal certificates in gororoba-math | every fiber-cone statement |

Order: T1 feeds T2 and T3; T5 runs beside them; T1, T3 and T5 feed T4, then T6. T7 can certify each node when it
closes and removes the dependence on one computer-algebra system.

## Results of 2026-11-22

| Result | Row | Evidence |
|---|---|---|
| The eight E8-bar weight-slice cells by direct Rees saturation, the modulo colon, the conjugation map Phi and the closed forms of det B and the unit polynomials | A5-587 to A5-592 | [e8-rees-fibers-v3-open-cells](../../evidence/a5-exceptional-fibers/working/runs/e8-rees-fibers-v3-open-cells/README.md) |
| An invertible 21 x 21 map carries the weight-slice quadric ideal of E8-bar onto the header-slice ideal, at N- and N+ modulo 32009; found through the maximal tori of the two symmetry algebras, verified by mutual reduction with two controls | A5-583, certified | [e8-slice-equivalence-p32009](../../evidence/a5-exceptional-fibers/working/runs/e8-slice-equivalence-p32009/README.md) |
| Each of the 126 Pfaffian generators equals Pf(B)^3 times a 10-Pfaffian of T over Q(i), which derives the unit polynomials of A5-592; modulo 32009 the fourth factor of generators 10 and 16 comes from the 10-Pfaffian | A5-593, A5-594 | [e8-pfaffian-schur-identity](../../evidence/a5-exceptional-fibers/working/runs/e8-pfaffian-schur-identity/README.md) |
| E8-bar -> VB over Q(i): the 21 quadrics, K2 = P1 n P2, both arc families with rank 4 and a neighbor family of rank 2 as control, so L = K2 in characteristic 0 at the retained basepoint | A5-597 | [a5-char0-transfer](../../evidence/a5-char0-transfer/README.md) |
| The modular weight-slice cells of E8-bar -> N+ and Iso -> N- regenerate with the digests of the runs | A5-577, certified | [a5-kernel-attachments](../../evidence/a5-kernel-attachments/README.md) |
| The degree-2 receipt of the E8-bar -> N+ header at the second root 21255 of 32009: 148 relations, 0 failures, dimension 5, multiplicity 11 | A5-571, certified | [e8np-d2-receipt-p32009-r21255](../../evidence/a5-exceptional-fibers/working/runs/e8np-d2-receipt-p32009-r21255/README.md) |
| Reduced Hilbert numerators (1, 12, 10), (1, 18, 27, 4) and (1, 16, -12, 10, -5, 1); the E8-bar numerator as the sum of its two primes, their intersection and the nilradical module | A5-595 | [coefficient-structure](../../evidence/a5-exceptional-fibers/coefficient-structure/README.md) |
| The block splits of the last jump are the characters of a conic ring and of its Segre product with a nodal conic, with no twist; the characters leave the first conic nodal or smooth; a hypothesis for the final layer | A5-596, survives | the same |
The reviews that selected these computations, with each finding checked against the ledger, are in
[a5-fiber-status](../../archive/reviews/a5-fiber-status/reconciliation.md).

## Results of 2026-11-23

| Result | Row | Evidence |
|---|---|---|
| The map that the change of slice induces on the 21 generators of E8-bar -> N+-, over Q(i): each header Pfaffian is a constant combination of the weight-slice generators modulo J + m I, and the transported weight-slice ideal reduces to the retained header ideal at 32009 (both roots), 32029 and 32057, six cells of six, with three rejecting controls; that it is the induced map rests on a deduction in prose | A5-598, certified | [e8-induced-slice-map](../../evidence/a5-exceptional-fibers/working/runs/e8-induced-slice-map/README.md) |
| The map that the change of slice induces on the 15 generators of same-sign X (X- -> N-, X+ -> N+), over Q(i), by the construction of A5-598: the transported weight-slice ideal reduces to the retained header ideal at 32009, 32029 and 32057, six cells of six, and the reduction at the other root of -1 fails on all six; under it the module maps of the two slices are one map, with scalar 1 / 2 (X-) and -1 / 2 (X+) between the retained normalizations (A5-645) | A5-644, certified | [x-induced-slice-map](../../evidence/a5-exceptional-fibers/working/runs/x-induced-slice-map/README.md) |
| Macaulay2 1.25.11 reproduces the invariants, minimal primes, three primary components and nilradical data of the E8-bar quadric ideals on both slices and the primality of the Iso ideal, modulo 32009 | A5-599, certified | [quadric-ideals-macaulay2-p32009](../../evidence/a5-exceptional-fibers/working/runs/quadric-ideals-macaulay2-p32009/README.md) |
| E8-bar -> VB at twelve values of the boost parameter modulo 32029: the same invariants and one normal form of the quadric ideal | A5-600, certified | [e8-vb-boost-family-p32029](../../evidence/a5-exceptional-fibers/working/runs/e8-vb-boost-family-p32029/README.md) |
| The ten-Pfaffian ideal is stable under the boost derivation modulo the closure ideals of W8, Iso, X+ and X- and not modulo that of E8-bar; on W8 and Iso the linear symmetries of the pair are G_2, the scaling and the boost | A5-602 proved, A5-603 survives, A5-604 certified, A5-605 stalled | [pfaffian-boost-derivation-stability](../../evidence/a5-exceptional-fibers/working/runs/pfaffian-boost-derivation-stability/README.md) |
| The degree-2 ranks 3,887 and 4,022 of the two open nullity-4 Gauss images at a second prime, from the kernel of the bordered matrix; the differential has rank 15 | A5-601, survives | [a5-kernel-bundles-residuals](../../evidence/a5-kernel-bundles-residuals/README.md) |

The review of these records is in [a5-induced-slice-map](../../archive/reviews/a5-induced-slice-map/reconciliation.md).

## Results of 2026-11-26: a Lorentzian slice of A_5

[a5-null-slice-boost-algebra](../../evidence/a5-null-slice-boost-algebra/README.md) restricts the strata invariants
to the real slice y = sum x_a e_a + t e_26, a in {1, 3, 4, 5, 6, 7}, where Q = r^2 - t^2 is a Lorentzian form. Every
row below is an exact check of `scripts/a5_null_slice_boost_algebra.py --check`; statuses are those of the ledger.

| Row | Statement | Status |
|---|---|---|
| A5-612 | L_y^T L_y = (r^2 + t^2) I + 2 t K(x) with the Clifford defect K_a = -(A_a J + J A_a)/2, K(x)^3 = r^2 K(x), spectrum 4, 24, 4 and det L_y = (r^2 - t^2)^4 (r^2 + t^2)^12; the zero divisors of the slice are the cone r^2 = t^2 at nullity 4 | proved |
| A5-613 | the six defects satisfy the so(6,1) relations (90 relations, Lie dimension 21); R^32 is four Minkowski vector modules on T = span(e_2, e_8, e_18, e_24) plus the common kernel H = span(e_0, e_10, e_16, e_26), with T = e_2 H | proved |
| A5-614 | on the cone, ker L_y = (t - K(x)) T, from y (t - K(x)) e_m = +-(r^2 - t^2) e_m'; the four vectors frame a trivial kernel bundle over the punctured cone | proved |
| A5-615 | the covariance algebra has dimension 8, inside the rotations; no boost acts covariantly on L_y | proved |
| A5-616 | over the 51 clean slices of dimensions 16, 32 and 64 the cone and the fourfold kernel exist at every level; only the seven slices of A_5 carry both a Clifford space and the so(n,1) relations | proved |
| A5-617 | the relations hold exactly when the defects have disjoint stars | refuted at dimension 16 (A5-768); disjoint stars imply the relations |
| A5-618 | two families: so(2^(n-2) - 2, 1) at time index 7 * 2^(n-3), computed for n = 4 to 7, and so(7,1) on the octonion-space slice, computed for n = 6 and 7; proved for every n ([family proof](../../evidence/a5-null-slice-family-proof/README.md)) | proved |
| A5-619 | the covariance algebras are su(3) on A_5 and the G_2 derivations on the octonion-space slice of A_n for every n >= 6 (A5-642) ([covariance blocks](../../evidence/a5-null-slice-covariance/README.md)) | proved |
| A5-620 | a bracket-preserving map from the corner boost data of arXiv 2611.34924 (equations 3.41 to 3.43, 3.61 to 3.64) to (P_T, K_a) | superseded by A5-628 |
| A5-621 | the Lorentzian cone with a fourfold kernel distinguishes A_5 in the tower | refuted |

The second record, [a5-null-slice-associator-envelope](../../evidence/a5-null-slice-associator-envelope/README.md)
(`scripts/a5_null_slice_associator_envelope.py --check`), adds:

| Row | Statement | Status |
|---|---|---|
| A5-622 | 2 K_a is the symmetrized left associator of e_a and e_26, and L_y^T L_y = N(y) I + [y, y, .]: the Gram identity of A5-612 is the norm plus the left associator, an elementary identity | proved |
| A5-623 | over F_32009 and F_32003 the slice meets three null strata: nullity 4 on r^2 = t^2, 12 on r^2 + t^2 = 0 (y^2 = 0 there, and Q != 0, outside the real containment of nullity 12 in V(Q) n V(G)) and 16 on r^2 = 0 with t = 0; the bound 12 holds over every field of characteristic 0 or above 32 | certified |
| A5-624 | the seven slice tables generate M_16(R) (dimension 256, commutant M_2(R)); R^32 is two copies of one irreducible 16-dimensional module | proved |
| A5-625 | U_8 = L_(e_2) D_8 completes A_a, J eta to eight anticommuting units whose monomials span the envelope: the image of Cl(0,8) | proved |
| A5-626 | both families hold from dimension 256 to 4096, by direct relation checks at 256 and 512 and by disjoint stars above; A5-637 adds direct checks of the first family at 1024, 2048 and 4096; the proof of A5-636 covers every n | proved |
| A5-627 | the 225 two-term pairs of A_5 split 15, 84, 126 at nullity 0, 4, 12; every nullity-4 pair has strut above 8 | proved |
| A5-628 | the paper's corner boost is one unitary one-parameter group; no non-abelian Lorentz algebra appears | boundary |
| A5-629 | complex two-term operands of anticommuting tables have Gram 2 (I - i L_a L_b): kernels are eigenspaces of Hermitian involutions, nullity half the dimension; on the slice the Euclidean-cone kernel is ker K_1 n ker(i L_1 J - I) | proved |
| A5-630 | the kernel map with selector phase i and orientation phases +-i s_k reads N = 16 and N = 12 on the complex strata in an exact statevector; plain +-i reads -14 and -2 ([record](../../evidence/a5-complex-kernel-map/README.md)) | proved |
| A5-631 | the complex map reads the nullity over C on all 465 pairs of A_5, and it is the real map with two S gates and the same cz count | proved |
| A5-632 | a Heron device reads 16 and 12 with the complex map | open |
| A5-633 | the left tables of A_n have scalar commutant for n = 3 to 10 and generate M_(2^n)(Q) ([census](../../evidence/a5-left-table-census/README.md)) | proved |
| A5-634 | (D - 2)(D - 4)(D + 6)/2 ordered basis triples have nonzero associator, D = 4 to 1024 | superseded by A5-649 |
| A5-635 | nullity 12 on the Euclidean cone over Q(sqrt(-d)), d = 1, 2, 3, 5, 6, 7, 11, and at 10 Q_p points | certified |
| A5-636 | the families of A5-618 reduce to one commutation-set lemma, proved for every n by the cd_sign recursion (Lemmas T, U and the peel R) | proved |
| A5-637 | the first family's relations hold by direct check at n = 10, 11 and 12, every level to 4096 ([record](../../evidence/a5-null-slice-family-relations/README.md)) | proved |
| A5-642 | the octonion-space covariance algebra is G_2 with no boost for every n >= 6: derivations extend (inside), four anchor cosets with n-independent signs intersect in G_2 (outside) ([covariance blocks](../../evidence/a5-null-slice-covariance/README.md)) | proved |
| A5-648 | cd_sign is the transposed Albuquerque-Majid cochain at every n, so A_n is a quasialgebra over the dual quasi-Hopf algebra (k Z_2^n, dF) and its signed basis set a quasigroup ([connections](../../design/a5-null-slice-connections-program.md)) | proved |
| A5-649 | (D - 2)(D - 4)(D + 6)/2 ordered basis triples have nonzero associator for every D >= 4: Theorem 1 of [cd_associator_defect_census.md](cd_associator_defect_census.md), with a second derivation through the doubling recursion of the associativity cocycle ([census](../../evidence/a5-left-table-census/README.md)) | proved |
| A5-661 | over F_p, p odd, the nonzero nilpotents of A_n are the nonzero pure imaginary vectors of norm 0 and a nontrivial idempotent has Re = 1/2 and N = 0, for every n; the counts p^(2^n - 2) and p^(2^n - 2) + p^(2^(n-1) - 1) hold at seven pairs up to A_4 over F_3 ([counts](../../evidence/a5-nilpotent-idempotent-counts/README.md)) | proved |
| A5-662 | over F_p for odd prime p and n >= 2, p^(2^n - 2) square-zero elements including 0 and p^(2^n - 2) + p^(2^(n-1) - 1) idempotents excluding 0 and 1. Lean proves the formulas for `CayleyDickson.Tower` ([point count and Lean citation](../../evidence/a5-nilpotent-idempotent-counts/README.md), status changed 2026-12-11) | proved |
| A5-763 | the A5-662 counts hold at every vector of nonzero doubling parameters for n >= 2 (Pfister discriminant a square), and idempotents plus square-zero lines number the isotropic lines (q^h - 1)(q^(h-1) + 1)/(q - 1), h = 2^(n-1) ([counts](../../evidence/a5-nilpotent-idempotent-counts/README.md)) | proved |
| A5-764 | two-term left multiplications e_i +- e_j keep their rational kernel over every field of characteristic other than 2, independent of the sign, with Gram spectrum {0, 2, 4}; rank D/2 over F_2 ([counts](../../evidence/a5-nilpotent-idempotent-counts/README.md)) | proved |
| A5-765 | the quadratic identity and the A5-661 counts need e_0 = 1, e_i^2 = -1 and anticommuting distinct units, not associativity; no nilpotent of index above 2 ([counts](../../evidence/a5-nilpotent-idempotent-counts/README.md)) | proved |
| A5-663 | dim Der(J_3(O)) = 52 under the cd_core octonions; the stabilizers of J_3(R) and J_3(C_e2) are the entrywise G_2 and su(3) of A5-619 ([stabilizers](../../evidence/a5-albert-derivation-stabilizers/README.md)) | proved |

What the slice changes for the program:

- **The prediction that failed.** The script first required the so(n,1) relations in dimension 32 alone; the scan
  refuted it with 15 slices of dimension 64 (time index 49 to 63). The family predictions for levels 4 and 7 and for
  the octonion-space slices at levels 6 and 7 were written before their first run and held, up to so(30,1) in
  dimension 128.
- **A closed-form kernel frame.** A5-614 gives the nullity-4 kernel on the cone as an explicit linear frame in the
  coordinates. It is related to the open nullity-4
  classification A5-389, whose Gauss map is certified only at fixture level; the frame does not meet the statement of
  that row.
- **The paper.** arXiv 2611.34924 contains no Cayley-Dickson, Clifford or zero-divisor structure, and its boost is
  one abelian generator (A5-628); the slice is an exact algebraic testbed beside it.
- **Prior art.** The two-term case x = e_a, t = +-1 is known: Skiouris, Aphanics at the pathion level (2026),
  Proposition 2.2 and Proposition 3.1, states the nullity-4 stratum and the spectrum 0, 2, 4 at multiplicities 4, 24,
  4 with e_1 + e_26 as canonical representative. The determinant agrees with arXiv 2608.08232 Theorem 5.3; the
  kernel is related to arXiv math/0511691 Proposition 11.1, whose hypotheses the record checks. The extension to the
  whole seven-dimensional slice, the so(n,1) relations of the defects, the envelope and the families have no source
  in the documents read.
- **Hardware.** e_1 + e_26 is the cone point x = e_1, t = 1. The full kernel map on ibm_fez left it unresolved (23 of
  32 signs); the coset-block map read N_hat = 4.25 on ibm_fez and 4.28 on ibm_marrakesh, 4.02 and 4.05 after readout
  correction, with 32 of 32 signs ([findings](../../../results/live/PATHION_KERNEL_MAP_FINDINGS.md)).
- **Machine-checked.** The two-term kernels, e_a + e_26 included, are formal in gororoba-math
  (`rocq/quantum/CdTowerTwoTermNullity.v`, `lean/GororobaMath/CayleyDickson/TwoTermNullity.lean`); the
  multi-direction statements A5-612 to A5-618 and A5-622 to A5-626 are not formalized.

## Results of 2026-11-27: transitions between the nullities

The record [a5-nullity-transitions](../../evidence/a5-nullity-transitions/README.md)
(`scripts/a5_nullity_transitions.py --check`) checks an outside report's paths and adds the first-order structure at
a W8 point ([review](../../archive/reviews/a5-outside-transition-report/README.md),
[program](../../design/a5-nullity-transitions-program.md)).

| Row | Statement | Status |
|---|---|---|
| A5-650 | three real lines with nullity profiles 4 -> 8, 8 -> 12 and 12 -> 16, exceptional sets {0}, {1}, {-1, 1} | proved |
| A5-651 | the junctions lie in W8, VB, N- (s = 1) and N+ (s = -1) | proved |
| A5-652 | two nullity-4 lines into e_1 + e_10 have orthogonal limiting 4-planes that span the kernel | proved |
| A5-653 | the first-order compression has rank 4 at all four junctions | proved |
| A5-654 | at e_1 + e_10 the compression pencil has dimension 7, a quaternion commutant, Lie closure sp(2) and Pfaffian 16 (Q^2 - 4 Delta) on R^3 + R + R^3, the squared modulus of the tangent cone of G at m = 0 | proved |
| A5-655 | the rank-4 directions are the isotropic vectors of C^3; the limiting plane of each line is the range of (I + n.E)/2, with trace(P P') = 2 (1 + n.n') | proved |
| A5-656 | every W8 point has a quaternionic pencil | refuted |
| A5-657 | on the 30 doubly pure units the Pfaffian of the pencil is c \|lead Q\|^2 \|lead G\|^2 at VB (Q order 1, G order 2) and at N+- (Q order 1, G order 3; a quadratic times an irreducible sextic) | proved |
| A5-658 | the t^2 I Gram identity for the doubling unit and the alternating three-form, levels 8 to 64 | proved |
| A5-659 | the pencil type depends on the point of W8: quaternion commutant at six of eight points, scalar commutant and closure so(8) at two | proved |
| A5-660 | every nullity-4 arc into e_1 + e_10 limits on the 2-sphere; proved through effective order 3 (A5-680) | survives |
| A5-664 | tower at e_1 + e_10: sp(1), sp(2), sp(4) on H, H^2, H^4 in A_4, A_5, A_6, pencil dimensions 3, 7, 15 | proved |
| A5-665 | the lowest Gram coefficient vanishes to order 8 at every junction | proved |
| A5-666 | pencils at VB (so(12)) and N+- (so(16)) with scalar commutants | proved |
| A5-667 | on W8 the pencil has type R, C or H (closures so(8), su(4), sp(2)) as ker L_p n ker L_q has dimension 0, 2, 4; 2,448 census points and 53 others; dimensions 1 and 3 excluded by A5-671 | survives |
| A5-668 | twenty lines of zero first-order compression and two curved arcs limit on the 2-sphere | proved |
| A5-670 | tower at e_1 + e_10 continued: sp(8) and sp(16) in A_7 and A_8, pencil dimensions 31 and 63, by closure bounds that meet | proved |
| A5-676 | the full Pfaffians at VB (degree 6) and N+- (degree 8), with the coordinate on e_16, are irreducible | certified |
| A5-677 | 3,598 W8 points of the sedenion zero-divisor census (all dim A = 2, 4 pairs and a dim-0 sample), each of the type its dim A names | certified |
| A5-678 | in the normal form of Biss-Dugger-Isaksen Theorem 14.6 the kernel splits and J_k commutes with the pencil at seven alpha | survives |
| A5-679 | the VB real rank-4 locus is a 4-plane of rank exactly 4 | proved |
| A5-680 | at e_1 + e_10 the second- and third-order Schur terms lie in the pencil, so arcs of effective order at most 3 limit on the sphere | certified |
| A5-681 | on 284 unit-sum directions of the VB plane the second-order form vanishes exactly on the nullity-8 lines | certified |
| A5-682 | every W8 point with dim A > 0 has commutant C (dim A = 2) or H (dim A = 4): J_k in the commutant at every Case-1 alpha, exactly C off <1, k>, exactly H on it | proved |
| A5-683 | in the normal form dim A = 4 exactly on alpha in <1, k> and 2 elsewhere | proved |
| A5-671 | L_(e_8) anticommutes with every other imaginary unit of A_4 (known: Biss, Dugger and Isaksen, Lemmas 9.5, 9.6, 9.9), so sedenion zero divisors are doubly pure and ker L_p n ker L_q is complex, of dimension 0, 2 or 4 | proved |

## Results of 2026-11-28: structural shortcuts

| Row | Claim | Status |
|---|---|---|
| A5-254 | the Klein sign group of N- equals T'_K[2] for the rank-2 boost-free centralizer torus of the stabilizer, exact over Q ([Klein torus](../../evidence/a5-klein-torus/README.md)) | proved |
| A5-259 | the A_6 base-point stabilizer contains G_2 and the (Z/2)^5 characters: they act, but the stabilizer has a G_2 part of dimension 8 and characters of order 8 ([A_6 stabilizer](../../evidence/a5-a6-stabilizer/README.md)) | refuted |
| A5-672 | Der(A_n) = g_2 for n = 3..6 over Q; at A_6 the lift of N- has nullity 36, the real doubling 32 | proved |
| A5-673 | modulo 32009 the top-dimensional part of the E8-bar closure is irreducible over F_p-bar and generically reduced, from five zero-dimensional sections in 1.2 s (A5-605 stopped at 1 h) ([sections](../../evidence/a5-e8bar-sections/README.md)) | certified |
| A5-674 | engine v16 skips the structural zero rows of the generator operator: equal ranks, products stage 1.37 times shorter at W8 d = 4, N = 12 ([memory-bounded](../../evidence/a5-exceptional-fibers/memory-bounded/README.md#structural-zero-rows-engine-v16)) | certified |
| A5-675 | weight-slice unit-replacement fibers of Iso, X+ and X- into N+ and N- at both roots in seconds, agreeing with A5-416; W8 times out at 300 s ([cells](../../evidence/a5-weight-slice-unit-cells/README.md)) | certified |
| A5-713 | the four W8 cells at a 12 h limit reach the saturated basis (1,524 generators, about 5.4 h) with 5 generators led by u; the colon iteration by u does not stabilize in the remaining 6.6 h, so no fiber is reached ([12 h cells](../../evidence/a5-weight-slice-unit-cells/w8-12h/README.md)) | stalled |
| A5-722 | on the two closed sections S_1 and S_2 of the W8 weight slice, the retained w8-12h unit-cleared Pfaffians produce a Veronese surface v_2(P^2) in C_20 (extending e_7), a degree-5 surface scroll S(2, 3) and disjoint twisted cubic v_3(P^1) in C_30 (extending e_1 and e_24), and a smooth conic on the Veronese surface in V_+(L(S_1)) cap V_+(L(S_2)) = V_+(L(S_1)) cap (C_20 cap C_30) inside the actual special fiber across all four modular cells and over Q(i) ([sub-loci](../../evidence/a5-w8-special-fiber-subloci/README.md)) | certified |

## Results of 2026-11-29

| Result | Row | Evidence |
|---|---|---|
| The map that the change of slice induces on the 24 generators of W8 -> N- and W8 -> N+, over Q(i), by the construction of A5-598: the transported weight-slice ideal reduces to the header ideal at 32009, 32029 and 32057, six cells of six (three independent N- header files; the N+ header is their sign image, and G at N+ is a signed image of G at N-, so the N+ checks add no ideal-level test), the reduction at the other root of -1 fails on all six, and one flipped header sign fails at each prime | A5-724, certified | [w8-induced-slice-map](../../evidence/a5-exceptional-fibers/working/runs/w8-induced-slice-map/README.md) |
| The four W8 unit-replacement cells of A5-713 hold two distinct quadric ideals: the relation lines of W8 -> N- at root 10754 equal those of W8 -> N+ at root 21255, and those of N- at 21255 equal N+ at 10754, although each pair's scripts differ, so the cells are two computations at one prime, not four | A5-713 | [w8-12h](../../evidence/a5-weight-slice-unit-cells/w8-12h/README.md) |

## Results of 2026-11-30

| Result | Row | Evidence |
|---|---|---|
| The map that the change of slice induces on the 17 generators of Iso -> N- and Iso -> N+, over Q(i), by the construction of A5-598 (induced by its prose deduction, not machine-checked): the transported weight-slice ideal reduces to the header ideal at 32009, 32029 and 32057 on both cells, with the header files read in their own generator conventions (iso-np at 32009 and 32029, iso-nm at 32057, related by the sign vector c of the canonical headers, c_j = -1 for the one-based labels j = 6 to 15); the other root of -1 and the other convention fail on all six cells; G at N+ is a signed image of G at N-, so the N+ checks add no ideal-level test | A5-727, certified | [iso-induced-slice-map](../../evidence/a5-exceptional-fibers/working/runs/iso-induced-slice-map/README.md) |
| One sign law of the transport N- -> N+ on the four retained lifts of the induced slice maps (E8-bar, X, W8, Iso): G+ / G- = p_{1,3,7}(weight) p_{1,2,3}(header) entrywise, with p_S(q) = (-1)^\|q cap S\|, and one conjugation law with {4, 5, 8, 9}; the Iso-only set {4, 8, 9} of the red team does not transfer | A5-732, proved | [slice-map-sign-parity](../../evidence/a5-exceptional-fibers/working/runs/slice-map-sign-parity/README.md) |

## Results of 2026-12-01

| Result | Row | Evidence |
|---|---|---|
| The W8 -> N- cell of A5-713 with the `modulo` colon in place of `quotient`, alone on the compute workstation: the saturated basis recurs (1,524 generators, 5 led by u, 20,629 s), and the colon iteration does not finish in the remaining 6.3 h of the 12 h limit, as with `quotient`; a resume from the saved basis ends the first colon round in 7.6 h (1,522 generators, the colon strictly larger) and does not end the second inside its 12 h limit; the fiber image of the round-1 basis is exactly K (144 quadrics, dim 6, mult 50), that of the saturated basis 136 of K's 144 dimensions in degree 2 (post hoc), and equality with L rests on A5-475 and A5-066 | A5-728, stalled | [w8-modulo-colon](../../evidence/a5-weight-slice-unit-cells/w8-modulo-colon/README.md) |

## Next computations

| Layer | Computation | Decides | Estimate from retained timings |
|---|---|---|---|
| T1 | the certificate of A5-731 for E8-bar, W8 and X (for X the red team of pull request 1113 found every witness of the colon ideal vanishing at the origin, an embedded component, not reproduced here), then the G_2(C) x C^* local-product step, which no formal target lists | that each computed map is the induced map, not only an equivalence of the two ideals | Iso certificate 37.5 s export and 5.6 s check (A5-731), independence 0.7 s (A5-733); the local-product step symbolic and unmeasured |
| T2 | the relations of E8-bar -> VB over F_p(w), by interpolation in w from point runs or a standard basis with a degree bound, then the arc certificate of A5-597 along the family; the same for the incidences into V | fibers along the whole orbit | 11 s a point (A5-600); the direct standard basis over F_32029(w) reached a 4 h limit at 1.5 GiB; the derivation test of A5-602 takes 9 min over Q(i) and leaves E8-bar alone |
| T3 | the closure argument of A5-417 on the weight-slice fiber cones over Q(i) for Iso, W8 and E8-bar, which needs no header slice, then the product theorem for the boost direction | A5-418, A5-250 | symbolic; unmeasured |
| T5 | the degree-3 part of the Gauss images in Gr(2, 15) and the image of z -> K(z), then charts and transition functions over the moduli | A5-389 | degree 2 takes 4 min at 2.9 GiB for 7,000 points (A5-601); the degree-3 monomials on 105 coordinates number 198,485 |
| A5-596 | retain the final-layer quotient of an existing degree (an engine change) and test the multiplication of the conic model, which also decides nodal against smooth for the first conic | A5-278, A5-596 | minutes at d = 2, 3 once the engine writes the quotient |
| Independence | the relation computations themselves in a second system (the quadric ideals are recomputed in Macaulay2: E8-bar and Iso by A5-599, W8 by A5-608 over Q(i) and A5-609 modulo 32009) | the single-engine risk of the relation step | 1 min 45 s for five ideals modulo 32009 (A5-599) |

## Formal proof targets (gororoba-math)

Build order, smallest trusted base first. Each lands as a statement, a proof and a comparator configuration under
`lean/Challenge/` or as a source under `rocq/quantum/`, with the computer-algebra system reduced to a producer of
certificates that the kernel checks.

| Order | Target | System | Certifies |
|---|---|---|---|
| 1 | the conjugation map Phi as a ring automorphism of Z[i][s1..s9] with its three matrix identities, and det B in closed form | Rocq | A5-591, A5-592 |
| 2 | the Pfaffian identity Pf_4(det(B) D + X^T adj(B) X) = Pf(B)^3 Pf_10(T) for an alternating matrix (skew, with zero diagonal) with a 6 x 6 block B, over a commutative ring | Lean | A5-593 in general; proved, see below |
| 3 | the left-inverse rank certificate extended from Z[i] to its fraction field (the W8 arc ranks); for E8-bar and Iso no arc matrices enter: A5-457 and A5-475 rest on the rank of the Jacobian matrix of an initial-form map V at a rational point (a nonzero maximal minor with its inverse), the vanishing of each prime's generators on V, and the order inequalities of the weight vector | Rocq | the prose step of `A5W8ArcMatrixRanks.v` (A5-448); A5-457, A5-475 |
| 4 | a checker of sparse polynomial cofactor identities q(G) = sum a_k J_k + sum b_ij s_i P_j | Rocq | K inside L (A5-474) from exported cofactors |
| 5 | a checker that a linear substitution carries one finite set of quadrics into the span of another, with the inverse | Rocq | A5-583 from `bridge-CELL.json` |
| 6 | the splitting ker C_z = C z + ker A(z, conj z) | Lean | the mechanism of A5-411 and A5-412 |
| 7 | the lemma that K inside L inside rad K, a rank-one torsion-free nilradical module and a separating order function give L = K | Lean | A5-457 without a primary decomposition by machine |
| 8 | fiber cone, Rees special fiber, Hilbert series and multiplicity | Lean | the statement layer of every row above |

Target 2 is proved in gororoba-math: `Matrix.schur_pfaffian_six_universal` in
`lean/GororobaMath/LinearAlgebra/PfaffianBlockSpecialization.lean` (sha256
f013a58bd3d5054cadaa9145ce505c14c3f9f1be84325351fa673a166fd3f469), merge commit 4d20c2bce of gororoba-math pull
request 169, with the comparator configuration `lean/Challenge/SchurPfaffianSix.json`, whose three Pfaffian definitions
are definition holes; `ci/compare_pfaffian.sh` compares that definition with Rocq `pf` on integer cases, on demand.
The theorem holds over every commutative ring with no condition on 2 or on Pf(B). It does not certify the Iso -> N- induced map: the A5-593 instance (a Rocq certificate of the two
E8-bar Rees matrices with its instance bridge), the cofactor-certificate replay with its Pfaffian-adjugate numerator
Pf(B) D + X^T A X, and the G_2(C) x C^* local-product step stay separate checks. The iso-lift-column-certificate
README keeps its citation of `PfaffianBlock.lean` at gororoba-math commit 4aad864be as provenance.

## Weakest links

- **One computer-algebra system.** Ideal, radical, saturation and primary-decomposition claims rest on Singular
  4.4.1; Macaulay2 reproduces the invariants of five quadric ideals modulo 32009 (A5-599), and the relation
  computations that produce the ideals run in Singular alone. Replays on a second host test determinism, not the
  algorithm. The symmetry-algebra numbers 34 and 6 of
  A5-583 are computed in python-flint and agree with the Singular-based rows A5-347 and A5-424; the L = K argument
  of A5-457 depends on `primdecGTZ` returning every associated prime.
- **Slice dependence.** A row marked characteristic 0 for Iso, W8 or E8-bar into N+- is a statement on the weight
  slice. A5-598 joins the two E8-bar presentations over Q(i) by the induced map; its identification of the relation
  ideals is a deduction in prose. A5-644 (same-sign X) and A5-724 (W8) join those presentations the same way, with the
  same deduction, and A5-727 does so for Iso. Each map joins two named slices, and the independence from the transverse
  slice that T1 names rests on the same deduction.
- **Basepoint dependence.** On V and VB the group G_2(C) x C^* misses the boost direction, so a result at the
  retained basepoint is a result at that point of the orbit. A5-603 argues the dependence of the fiber cone away for W8, Iso, X+ and X- into VB, subject to its identification step; limiting kernel planes are not covered. A5-600 samples twelve
  values of the boost for E8-bar -> VB and decides no general value.
- **Ledger wording.** A5-005 to A5-009 read proved with primes `both`: they are modular statements, and the
  characteristic-0 forms are the rows of the table above.
- **Offline QPU provenance audit.** [a5-qpu-granular-data-audit.md](a5-qpu-granular-data-audit.md) and
  [scripts/a5_qpu_granular_audit.py](../../../scripts/a5_qpu_granular_audit.py) recount the pinned ledger and
  incidences and join all five 2026 provider trees (`ibm`, `iqm`, `kaggle`, `quandela`, `quantum_inspire`) by
  provider-scoped `(provider, job_id)`, exact POSIX path components, and SHA-256 artifact hashes.
