# W8 -> N-: two-sided real limits at the retained basepoint, with arc controls (MATH-309, ledger A5-741)

This record writes out the argument that, at the retained N- basepoint, the real kernel limits of W8 form the whole
closed kernel-graph fiber, in both directions, and that this fiber is C_20 u C_30 in characteristic 0. A5-741 is A5-418
restricted to W8 -> N-. What this record adds is the following:

- the weight-slice germs and their tie to the slice frame;
- a retained transversality check;
- the argument written out;
- three W8 arcs reaching the three parts of the fiber, with three rejecting controls.

The arcs are new. The two controls of the earlier outside replay (Iso residuals 33 r and 33 r^3) are not in the tree,
and the owner chose not to retain them (2026-12-02).

## Setting

The weight slice of A5-421 at the N- basepoint z_0 is z_0 + sum_k s_k n_k, s in C^9. The 15 x 15 skew matrix C(s) is
the C block of the retained slice-map script [map-wm-qi.sing](../w8-induced-slice-map/map-wm-qi.sing). The producer
checks two facts about it on the compute workstation:

- **Binding.** Its 105 assignments are distinct pairs above the diagonal, each with its skew mirror, and each equals
  the entry of C(z_0 + sum_k s_k n_k) = sum_j z_j C_j built from
  `weight_slice_fiber_relations.build_slice("N-")`.
- **Transversality.** The tangent space at z_0 of the G_2(C) x C^* orbit (g_2 and the scaling, the group of A5-415:
  rank 6), together with the nine normal vectors, spans C^15. The slice is transverse to the N- orbit, and the boost
  is not needed.

On the slice:

- the W8 closure germ is J_W8 = (s4, s7, s5^2 + 4 s1 s9 + 4 s2 s8 + 4 s3 s6), a prime of dimension 6. The ideal is
  line 226 of map-wm-qi.sing, and the `germ_before` and `component` lines of
  [relations-wm-qi.log](../w8-induced-slice-map/relations-wm-qi.log) read dimension 6 with one component;
  map-wm-qi.log reads 7 because that script adds the unit variable v.
- The Iso closure germ is J_W8 + (s8) (A5-731, A5-733), so on the W8 germ s8 measures the distance from Iso.
- Nullity = 28 - 2 rank C (A5-356): rank C(z_0) = 6 is nullity 16, rank 10 is nullity 8 and rank 8 is nullity 12.

The nullity-8 orbits in the W8 closure near z_0 are W8 and Iso alone. The closure-membership patterns of the twelve
orbit representatives (A5-366, [a5-strata-regularity result.json](../../../../a5-strata-regularity/result.json),
`representatives`) place the Iso representative in the W8 closure. They place the X+ and X- representatives in the
E8-bar closure and their own, and in no other. A point of the W8 germ with rank 10 and s8 != 0 is therefore a W8
point.

**Real and complex coordinates.** Write z = u + i v with u and v real. The doubly pure real locus is all of C^15
(A5-411), so every complex coordinate vector z is a real A_5 element with physical coordinates (Re z, Im z). An arc
s(r) with coefficients in Q(i) and real parameter r is a real arc of A_5 elements, (Re z(r), Im z(r)). A factor i in
the chart is not an obstruction to a physical real arc. Nothing here needs a rational arc over Q in the complex chart.

## Kernels: the 5-plane and the bordered 4-plane

At a nullity-8 point, ker C_z has dimension 5 and contains z, since C_z z = 0. The bordered kernel, the plane that
the limit statements are about (A5-411, A5-417), is the Hermitian complement of z in it: the 4-plane
ker C_z meet z^perp. Let Gamma be the closure, in the slice germ times Gr(5, C^15), of the graph
{(z, ker C_z) : z in W near z_0}, where W is the W8 orbit, and let Gamma_0 be its fiber over z_0. Every plane P of
Gamma_0 contains z_0, and the map P -> P meet z_0^perp is continuous on the planes that contain z_0. Along an
approach z -> z_0 with ker C_z -> P, the bordered kernels therefore tend to P meet z_0^perp. This is the transport of
A5-411 and A5-417, and the limit sets below are stated for P and read for the bordered kernel through it.

## The two directions

1. **Exclusion.** A limit of ker C_z along W8 points of the slice tending to z_0 lies in Gamma_0, by the definition of
   the closure. An approach that leaves the slice reduces to a slice approach, by the argument of A5-415. G_2(C) x C^*
   acts on the kernel bundle, and the strata are invariant. At a transverse slice the inverse function theorem
   writes z = g(z) s(z) with g(z) -> 1, so ker C_z = g(z) ker C_(s(z)). The transversality check above supplies the
   premise for the weight slice. A plane outside Gamma_0 is never a limit.
2. **Realization.** The graph is complex constructible: near z_0, W is the set of points of the W8 germ with rank 10
   and s8 != 0 (the paragraph above), and z -> ker C_z is algebraic on the rank-10 locus. Its Euclidean closure equals
   its Zariski closure (Mumford, Red Book, section I.10, Corollary 1 of Theorem 1, as cited in A5-411). Read through
   (Re z, Im z), the graph is real semialgebraic. For every point (z_0, P) of its closure, curve selection (Basu and
   Roy, Theorem 1, as cited in A5-411) gives a continuous semialgebraic path inside the graph that ends at (z_0, P).
   Its z-part is a real arc of A_5 elements that stays in W for every positive parameter, and along it ker C_z tends
   to P and the bordered kernel ker L_a tends to P meet z_0^perp. This covers every point of Gamma_0, the meeting
   points of its components included, with no density argument.

So the set of limits of the bordered kernel ker L_a along real arcs in W8 at z_0 is {P meet z_0^perp : P in Gamma_0}.
This is the deduction of A5-411 and A5-417, carried to W8 on a slice whose transversality is checked here.

## What identifies Gamma_0 with C_20 u C_30

On the weight slice, the fiber cone of the kernel-coordinate ideal I is Q(i)[y]/K (A5-475: L = K). V_+(K) is the
union C_20 u C_30 of two fivefolds of degrees 20 and 30 (A5-447). Pool row MATH-56 named one step that no ledger row
proves: the fiber of the closed kernel graph over z_0 equals Proj F(I) in characteristic 0. A5-416 records that step
at the primes 32009 and 32029 only. It follows from four standard facts.

1. **Kernel and Schur form.** The frame F of the slice script is a basis of C^15: six complement vectors followed by
   a basis of ker C(z_0) (`build_slice` requires both). T = F^T C F is skew with blocks B (the six complement
   coordinates), X and D. At z_0 the kernel columns give X(z_0) = 0 and D(z_0) = 0, and rank C(z_0) = 6 (recorded as
   `rank_at_0`) makes B(z_0) invertible, so B is invertible near z_0. With
   W = det(B) D + X^T adj(B) X, the regular injective map y -> (-B^-1 X y, y) carries ker W(z) onto ker T_z, and F
   carries ker T_z onto ker C_z, the 5-plane. Limits of ker C_z and of ker W therefore correspond. At z_0, X = 0 and
   the map is the inclusion of the kernel coordinates.
2. **Pluecker coordinates.** At a point of nullity 8, W has rank 4. For a skew form omega of rank 4 on V = C^9,
   omega ^ omega = 2 sum_{a<b<c<d} Pf(omega_abcd) e_a ^ e_b ^ e_c ^ e_d is a nonzero decomposable 4-vector spanning the
   image of omega (characteristic other than 2). Fix the coordinate volume form e_1 ^ ... ^ e_9. Through it,
   Lambda^4 V* is isomorphic to Lambda^5 V, and the annihilator ker omega of the image has the complementary signed
   4-Pfaffians as its Pluecker coordinates. The 126 principal 4-Pfaffians of W are therefore the Pluecker coordinates
   of ker W up to that fixed linear isomorphism. The closed kernel graph is the closure of the graph of
   z -> [PF_1(z) : ... : PF_126(z)] on the rank-10 locus.
3. **Density.** J_W8 is prime and s8 is not in J_W8, so W8 near z_0 is dense and open in the rank-10 part of the W8
   germ, and z -> ker W(z) is regular on that whole part. The graph over W8 and the graph over the rank-10 locus have
   the same closure.
4. **Blowup and its fiber.** The closure of the graph of z -> [a_1(z) : ... : a_n(z)], for generators a_k of I on an
   integral affine germ, is the blowup along I, equal to Proj of the Rees algebra (Eisenbud and Harris 2000,
   Proposition IV-22 and Theorem IV-23). Its fiber over z_0 is Proj F(I). The source is Fulton 1998, B.6.3 with
   B.5.1, as A5-416 uses it, by base change of the relative Proj; both citations are in
   [a5-methods-and-sources](../../../../../notes/topics/a5-methods-and-sources.md). The 24 selected Pfaffians generate
   I in the local ring at z_0. Each of the 126 reduces to zero modulo J + T' + m (Pfaffians) + (G), then Nakayama
   applies (A5-474, [a5-kernel-attachments README](../../../../a5-kernel-attachments/README.md)). The blowup commutes with
   localization at z_0, so the 126 and the 24 give the same fiber, related by the constant linear map that the
   Nakayama reduction gives at z_0. A5-416 records that map at two primes.

So, as sets, Gamma_0 = Proj F(I) = V_+(K) = C_20 u C_30, in characteristic 0. The two-direction argument, the four
steps above and the controls below were reviewed by codex and agy Neon on 2026-12-02
([review record](../../../../../archive/reviews/a5-w8-nm-real-limits/README.md)). Both reviewers judged the mathematics
sound once these sentences were added, and A5-741 reads `proved`. Every row it rests on is proved (A5-356, A5-366,
A5-411, A5-415, A5-417, A5-447, A5-474, A5-475). A5-421 reads `survives`: it still owes a rerun comparison and a map
to the modular header generators, and this identification uses neither, only K through A5-447 and A5-475.

## Controls

[w8_nm_real_limits.py](w8_nm_real_limits.py) evaluates each arc exactly over Q(i)[r] in Singular 4.4.1. For each arc it
reports:

- the generators of J_W8 and of the Iso germ on the arc;
- the rank of C at r = 0 and at r = 3/7;
- all 3,003 principal 10 x 10 minors (each the square of a ten-Pfaffian), with the histogram of their first nonzero
  orders;
- the 455 principal 12 x 12 minors.

[predictions.md](predictions.md) states each value before the recorded run that retained it. Every value there was
first seen in an exploratory scratch run (for arc c, in the agy Neon review's own run), and the file says which.

| Arc | Coordinates s(r) | J_W8 on arc | Iso residual | rank at 0, at 3/7 | ten-Pfaffian order | nonzero 12 x 12 minors |
|---|---|---|---|---|---|---|
| a | r (1, 2, 3, 0, 5, 7, 0, 11, -197/4) | 0 | s8 = 11 r | 6, 10 | 2 (976 minors of order 4, 776 of order 6, 1,251 zero) | 0 of 455 |
| b | r (1, 2, 0, 0, 0, 3, 0, 0, 0) + r^3 (0, ..., 5, -10) | 0 | s8 = 5 r^3 | 6, 10 | 4 (288 minors of order 8; 1,675 zero) | 0 of 455 |
| c | (r, 3/2 r - 11 r^2, r^2, 0, 3 r^2, -5 r - 51/4 r^2 + 77 r^3, 0, 7 r^3, 5 r^2) | 0 | s8 = 7 r^3 | 6, 10 | 4 (928 minors of order 8; 1,251 zero) | 0 of 455 |
| b-tangent | r (1, 2, 0, 0, 0, 3, 0, 0, 0) | 0 | 0 | 6, 8 | (nullity 12, not a W8 arc) | 0 of 455 |
| b-flip | arc b with s9 reversed | 80 r^4 | (leaves the germ) | 6, 12 | (not a W8 arc) | 144 of 455 |
| iso | r (1, 2, 3, 0, 5, 7, 0, 0, -109/4) | 0 | all four Iso generators 0 | 6, 10 | 2 | 0 of 455 |

Arcs a, b and c lie in the W8 germ. No principal 12 x 12 minor is nonzero, so the rank is at most 10 for every r. A
principal 10 x 10 minor of finite order is nonzero, so the rank is exactly 10 for all small r != 0. Since s8 is
nonzero for r != 0, the three are W8 arcs off the endpoint.

**Limit points.** One Singular run takes, for each arc, the leading coefficients of the 24 selected Pfaffians of W,
the limit point y in P^23, and evaluates there the 144 relations of K and the reduced bases of the two minimal primes
of K (minAssGTZ over Q(i), computed once: degree 20 with 9 linear forms, degree 30 with 4).

| Arc | order (selected, all 126) | nonzero coordinates of y | relations of K nonzero at y | generators nonzero at y (degree-20 prime, degree-30 prime) | component |
|---|---|---|---|---|---|
| a | 2, 2 | 19 | 0 | 0, 27 | C_20 only |
| b | 4, 4 | 7 | 0 | 0, 0 | C_20 n C_30 |
| c | 4, 4 | 21 | 0 | 26, 0 | C_30 only |
| b-flip | 4, 4 | 8 | 8 | 5, 12 | off V_+(K) |
| a, with y_1 + 1 | 2, 2 | 19 | 19 | 1, 56 | off V_+(K) |

The three W8 arcs reach the three parts of Gamma_0: C_20 alone, the meeting locus C_20 n C_30 (an irreducible
fourfold of degree 10, [a5-w8-special-fiber-subloci](../../../../a5-w8-special-fiber-subloci/README.md)) and C_30
alone. Both mutants leave V_+(K). The tangents of b and c both lie in span(s1, s2, s6). That plane is the first-order
kernel block's rank-2 locus on the W8 germ, the block being C(s) - C(z_0) restricted to ker C(z_0), a 9 x 9 matrix.
The plane was found in an exploratory computation that is not retained. The controls illustrate the two directions;
they do not prove them.

## Conjectures tested in review

- **"Every W8 arc tangent to span(s1, s2, s6) reaches C_20 n C_30."** Refuted. Arc c has its tangent there and reaches
  C_30 alone. As codex notes, a reparametrized arc (r -> r^2) has zero tangent, so a corrected statement would also
  need a primitive arc.
- **"The order of the first nonzero ten-Pfaffian stratifies Gamma_0."** Refuted. r -> r^m multiplies the order by m and
  keeps the limit, and arcs b and c both have order 4 with limits on different parts. Both reviewers propose a
  normalized order (order divided by the smallest positive valuation of the slice coordinates) as the next hypothesis.
  agy refines it: the minimum normalized order over primitive arcs is 2 on a dense open part of C_20, 3 on a dense
  open part of C_20 n C_30 and 4 on C_30 \ C_20 (hypothesis). Its falsifier is a primitive order-3 arc reaching
  C_30 \ C_20.

## Scope

- One basepoint, the retained N- basepoint; A5-415 carries the statement along the N- orbit. The N+ cell waits on a
  check that the sign map chi_8 of A5-734 carries the W8 closure and its admissible arcs to themselves (done in A5-742). A5-734 covers
  the basepoint only.
- Three arcs exhibit three points of Gamma_0. The deduction, not the arcs, covers the rest of the fiber.
- The W8 Schur-form reductions rest on Singular's normal forms in map-wm-qi.sing. Unlike Iso -> N- (A5-731, A5-733),
  no independently checked cofactor certificate is exported for W8 (PROOF-169).
- The exploratory runs that chose the arcs used scratch scripts on the compute workstation and are not retained;
  [predictions.md](predictions.md) records their values.

## Reproduce

From the repository root, with Singular 4.4 on PATH and python-flint, sympy and the repository's `parallel` module:

    "$PYTHON" -B -W error docs/evidence/a5-exceptional-fibers/working/runs/w8-nm-real-limits/w8_nm_real_limits.py --check
    "$PYTHON" -B -W error docs/evidence/a5-exceptional-fibers/working/runs/w8-nm-real-limits/w8_nm_real_limits.py --self-test

The recorded run takes about 83 s wall on the compute workstation; codex measured 64 s for the earlier four-limit
version. `--check` recomputes every arc, the limit points and the slice binding, and exits 1 when the record differs
or a prediction fails. `--self-test` runs without Singular. It checks that each verdict rejects its mutant and that a C
line moved by + s9, or stripped of its skew mirror, no longer passes.
