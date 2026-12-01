# W8 -> N-: two-sided real limits at the retained basepoint, with arc controls (MATH-309, ledger A5-741)

This record writes out the argument that, at the retained N- basepoint, the real kernel limits of W8 form the whole
closed kernel-graph fiber, in both directions. It also replays five exact arc controls on the weight slice. A5-741 is
A5-418 restricted to W8 -> N-, at the same status (`survives`). What this record adds is the following:

- the weight-slice germs and their tie to the slice frame;
- a retained transversality check;
- the two-direction argument written out;
- the controls.

The controls are new arcs built from the W8 germ. The two controls of the earlier outside replay (Iso residuals 33 r
and 33 r^3) are not in the tree, so this record does not claim to reproduce them.

## Setting

The weight slice of A5-421 at the N- basepoint z_0 is z_0 + sum_k s_k n_k, s in C^9. The 15 x 15 skew matrix C(s) is
the C block of the retained slice-map script [map-wm-qi.sing](../w8-induced-slice-map/map-wm-qi.sing). The producer
checks two facts about it on the compute workstation:

- **Binding.** Each of its 105 assignments equals the entry of C(z_0 + sum_k s_k n_k) = sum_j z_j C_j built from
  `weight_slice_fiber_relations.build_slice("N-")`.
- **Transversality.** The tangent space at z_0 of the G_2(C) x C^* orbit (g_2 and the scaling, the group of A5-415:
  rank 6), together with the nine normal vectors, spans C^15. The slice is transverse to the N- orbit, and the boost is
  not needed. Pool row MATH-56 recorded the same rank
  outside this repository.

On the slice:

- the W8 closure germ is J_W8 = (s4, s7, s5^2 + 4 s1 s9 + 4 s2 s8 + 4 s3 s6), a prime of dimension 6 (the
  `germ_before` and `component` lines of [map-wm-qi.log](../w8-induced-slice-map/map-wm-qi.log));
- the Iso closure germ is J_W8 + (s8) (A5-731, A5-733), so on the W8 germ s8 measures the distance from Iso;
- nullity = 28 - 2 rank C (A5-356): rank C(z_0) = 6 is nullity 16, rank 10 is nullity 8 and rank 8 is nullity 12.

The nullity-8 orbits in the W8 closure near z_0 are W8 and Iso alone. The closure-membership patterns of the twelve
orbit representatives (A5-366, [a5-strata-regularity result.json](../../../../a5-strata-regularity/result.json),
`representatives`) place the Iso representative in the W8 closure. They place the X+ and X- representatives in the
E8-bar closure and their own, and in no other. A point of the W8 germ with
rank 10 and s8 != 0 is therefore a W8 point.

**Real and complex coordinates.** Write z = u + i v with u and v real. The doubly pure real locus is all of C^15
(A5-411), so every complex coordinate vector z is a real A_5 element with physical coordinates (Re z, Im z). An arc
s(r) with coefficients in Q(i) and real parameter r is a real arc of A_5 elements, (Re z(r), Im z(r)). A factor i in
the chart is not an obstruction to a physical real arc. Nothing here needs a rational arc over Q in the complex chart.

## The two directions

Let W be the W8 orbit and Gamma the closure, in the slice germ times the Grassmannian, of the graph
{(z, ker C_z) : z in W near z_0}. Its fiber Gamma_0 over z_0, transported to Gr(4, K_0) by P -> P meet z_0^perp as in
A5-417, is the candidate set of limiting kernel planes.

1. **Exclusion.** A limit of ker C_z along W8 points of the slice tending to z_0 lies in Gamma_0, by the definition of
   the closure. An approach that leaves the slice reduces to a slice approach, by the argument of A5-415. G_2(C) x C^*
   acts on the kernel bundle, and the strata are invariant. At a transverse slice the inverse function theorem
   writes z = g(z) s(z) with g(z) -> 1, so ker C_z = g(z) ker C_(s(z)). The transversality check above supplies the
   premise for the weight slice. A plane outside Gamma_0 is never a limit.
2. **Realization.** The graph is complex constructible. Near z_0, W is the set of points of the W8 germ with rank 10 and
   s8 != 0 (the paragraph above), and z -> ker C_z is algebraic on the rank-10 locus. Its Euclidean closure equals its Zariski
   closure (Mumford, Red Book, section I.10, Corollary 1 of Theorem 1, as cited in A5-411). Read through
   (Re z, Im z), the graph is real semialgebraic. For every point (z_0, P) of its closure, curve selection (Basu and
   Roy, Theorem 1, as cited in A5-411) gives a continuous semialgebraic path inside the graph that ends at (z_0, P).
   Its z-part is a real arc of A_5 elements that stays in W for every positive parameter, with ker L along it tending
   to P. This covers every point of Gamma_0, the meeting points of its components included, with no density argument.

So the set of limits of ker L_a along real arcs in W8 at z_0 equals Gamma_0. This is the deduction of A5-411 and
A5-417, carried to W8 on a slice whose transversality is checked here.

## What identifies Gamma_0 with C_20 u C_30

On the weight slice, the fiber cone of the kernel-coordinate ideal I is Q(i)[y]/K (A5-475: L = K). V_+(K) is the
union C_20 u C_30 of two fivefolds of degrees 20 and 30 (A5-447). Pool row MATH-56 named one step that no ledger row
proves: the fiber of the closed kernel graph over z_0 equals Proj F(I) in characteristic 0. A5-416 records that step
at the primes 32009 and 32029 only. It follows from three standard facts, written out here for review.

1. **Kernel and Schur form.** In the frame F of the slice script, T = F^T C F has a block B on the six complement
   coordinates, invertible near z_0. The bordered kernel of C_z is the image of ker W(z) under the regular injective
   map y -> (-B^-1 X y, y), where W = det(B) D + X^T adj(B) X is the 9 x 9 Schur form. At z_0, X = 0 and that map is
   the inclusion of the kernel coordinates. Limits of ker C_z and of ker W therefore correspond.
2. **Pluecker coordinates.** At a point of nullity 8, W has rank 4. For a skew form omega of rank 4,
   omega ^ omega = 2 sum_{a<b<c<d} Pf(omega_abcd) e_a ^ e_b ^ e_c ^ e_d is a nonzero decomposable 4-vector that spans
   the image of omega, whose annihilator is ker omega (characteristic other than 2). The 126 principal 4-Pfaffians of
   W are therefore the Pluecker coordinates of ker W, up to the linear duality of Lambda^4 and Lambda^5 of C^9. The
   closed kernel graph is the closure of the graph of z -> [PF_1(z) : ... : PF_126(z)] on the rank-10 locus.
3. **Blowup.** The W8 germ is integral (J_W8 is prime), and the rank-10 locus is the complement of V(I) in it. The
   closure of the graph of z -> [a_1(z) : ... : a_n(z)], for generators a_k of I, is the blowup of the germ along I
   (Eisenbud and Harris 2000, Proposition IV-22, with Theorem IV-23 for the equality with Proj of the Rees algebra;
   [a5-methods-and-sources](../../../../../notes/topics/a5-methods-and-sources.md)). Its fiber over z_0 is Proj of the
   Rees algebra modulo the maximal ideal, which is Proj F(I). The fiber does not depend on the generating set. The 24
   selected Pfaffians and the 126 give the same fiber, embedded by a linear map.

So, as sets, Gamma_0 = Proj F(I) = V_+(K) = C_20 u C_30, in characteristic 0. The producer checks one consequence on
each arc: the limit of the 24 selected Pfaffians lies on V(K), and two mutants do not (Controls below). A5-741 keeps
status `survives` until the hosted review reads this deduction. The step has not been reviewed; the row moves to
`proved` only after a reviewer accepts steps 1 to 3.

## Controls

[w8_nm_real_limits.py](w8_nm_real_limits.py) evaluates each arc exactly over Q(i)[r] in Singular 4.4.1. For each arc it
reports:

- the generators of J_W8 and of the Iso germ on the arc;
- the rank of C at r = 0 and at r = 3/7;
- all 3,003 principal 10 x 10 minors (each the square of a ten-Pfaffian), with the histogram of their first nonzero
  orders;
- the 455 principal 12 x 12 minors.

[predictions.md](predictions.md) was committed before the first recorded run.

| Arc | Coordinates s(r) | J_W8 on arc | Iso residual | rank at 0, at 3/7 | ten-Pfaffian order | nonzero 12 x 12 minors |
|---|---|---|---|---|---|---|
| a | r (1, 2, 3, 0, 5, 7, 0, 11, -197/4) | 0 | s8 = 11 r | 6, 10 | 2 (976 minors of order 4, 776 of order 6, 1,251 zero) | 0 of 455 |
| b | r (1, 2, 0, 0, 0, 3, 0, 0, 0) + r^3 (0, ..., 5, -10) | 0 | s8 = 5 r^3 | 6, 10 | 4 (288 minors of order 8; 1,675 zero) | 0 of 455 |
| b-tangent | r (1, 2, 0, 0, 0, 3, 0, 0, 0) | 0 | 0 | 6, 8 | (nullity 12, not a W8 arc) | 0 of 455 |
| b-flip | arc b with s9 reversed | 80 r^4 | (leaves the germ) | 6, 12 | (not a W8 arc) | 144 of 455 |
| iso | r (1, 2, 3, 0, 5, 7, 0, 0, -109/4) | 0 | all four Iso generators 0 | 6, 10 | 2 | 0 of 455 |

**Limit points.** The leading coefficients of the 24 selected Pfaffians of W along each arc give the limit point y in
P^23, tested on the 144 relations of K:

| Arc | order (selected, all 126) | nonzero coordinates of y | relations of K nonzero at y | component |
|---|---|---|---|---|
| a | 2, 2 | 19 | 0 | C_20 only (27 generators of the degree-30 prime nonzero) |
| b | 4, 4 | 7 | 0 | C_20 n C_30 |
| b-flip | 4, 4 | 8 | 8 | (off V_+(K)) |
| a, with y_1 + 1 | 2, 2 | 19 | 19 | (off V_+(K)) |

The component column evaluates the reduced bases of the two minimal primes of K, from minAssGTZ over Q(i) (degree 20
with 9 linear forms, degree 30 with 4; about 32 s each), at the limit. The limits of both W8 arcs lie on V_+(K), and
both mutants leave it. The line a reaches the degree-20 component. The order-4 arc b reaches the meeting locus of the
two components. That is the case the realization step covers without a density argument.

Arcs a and b lie in the W8 germ. No principal 12 x 12 minor is nonzero, so the rank is at most 10 for every r. A
principal 10 x 10 minor of finite order is nonzero, so the rank is exactly 10 for all small r != 0. Since s8 is 11 r
and 5 r^3, both arcs leave the Iso germ before the endpoint, and they are W8 arcs for all small r != 0.

- **Arc a** is a line, with ten-Pfaffian order 2.
- **Arc b** has its tangent in span(s1, s2, s6), where the first-order kernel block of C has rank at most 2. That
  block is C(s) - C(z_0) restricted to ker C(z_0), a 9 x 9 matrix. An exploratory computation, not retained (minimal
  primes of the 4-Pfaffians of that block plus J_W8), finds span(s1, s2, s6) to be the whole of this rank locus on
  the W8 germ. The tangent line alone sits at nullity 12 (`b-tangent`), and the cubic term lifts arc b into W8 with
  ten-Pfaffian order 4.
- **Rejecting controls.** The flipped arc leaves J_W8 and reaches rank 12. The Iso line keeps every Iso generator at
  zero. Both fail in the predicted way.

The controls illustrate the two directions; they do not prove them. The proof is the deduction above.

## Scope

- One basepoint, the retained N- basepoint; A5-415 carries the statement along the N- orbit. The N+ cell waits on a
  check that the sign map chi_8 of A5-734 carries the W8 closure and its admissible arcs to themselves. A5-734 covers
  the basepoint only.
- Two arcs exhibit two points of Gamma_0. The deduction, not the arcs, covers the rest of the fiber.
- The exploratory runs that chose the arcs used scratch scripts on the compute workstation and are not retained.
  [predictions.md](predictions.md) records their values.

## Reproduce

From the repository root, with Singular 4.4 on PATH and python-flint, sympy and the repository's `parallel` module:

    "$PYTHON" -B -W error docs/evidence/a5-exceptional-fibers/working/runs/w8-nm-real-limits/w8_nm_real_limits.py --check
    "$PYTHON" -B -W error docs/evidence/a5-exceptional-fibers/working/runs/w8-nm-real-limits/w8_nm_real_limits.py --self-test

The recorded run takes about 41 s wall on the compute workstation (32 threads). `--check` recomputes every arc and the
slice binding, and exits 1 when the record differs or a prediction fails. `--self-test` runs without Singular. It
checks that each verdict rejects its mutant and that a C line moved by + s9 no longer matches the frame.
