# Iso -> N-: two-sided real limits at the retained basepoint, with arc controls (ledger A5-750)

This record writes out, for the Iso orbit, the argument that [A5-741](../w8-nm-real-limits/README.md) gives for W8: at
the retained N- basepoint the real kernel limits of Iso form the whole closed kernel-graph fiber, in both directions,
and in characteristic 0 that fiber is V_+(K_Iso), one irreducible fourfold of degree 23 in P^16. It is A5-418
restricted to Iso -> N-. The record adds:

- the Iso slice script bound byte for byte to the W8 slice script;
- the transversality check of A5-741, rerun on the Iso C lines;
- the germ of A5-744 replayed against line 226 of the Iso slice script;
- two Iso arcs, one reaching the meeting locus C_20 n C_30 of the W8 primes and one reaching C_30 alone, with three
  rejecting controls.

The claims are made at one basepoint. Nothing here concerns N+, the other incidences, the global atlas or physics.

## What is exact computation and what is cited

| Step | Class | Source |
|---|---|---|
| Iso and W8 slice scripts: first 149 lines and 105 C lines equal | exact (byte comparison) | this producer |
| 17 Iso selected Pfaffians inside the 24 of W8 | exact (log comparison) | this producer |
| line 226 of map-im-qi.sing generates J0 = (s4, s7, s8, s5^2 + 4 s3 s6 + 4 s1 s9), both directions | exact (Singular reduce over Q(i)) | this producer; the theorem is A5-744 |
| 105 C assignments equal C(z_0 + sum s_k n_k); tangent rank 6, joint rank 15 | exact (sympy) | this producer |
| rank, minors and germ values on each arc | exact (Singular over Q(i)[r]) | this producer |
| limit coordinates on K_Iso and K_W8, and on the minimal primes | exact (Singular over Q(i)) | this producer |
| X+ and X- exclusion of the arcs | exact (sympy) | this producer |
| closure and orbit structure, nullity formula | cited theorem | A5-356, A5-366 |
| bordered kernel, real reading of the complex chart | cited theorem | A5-411, A5-417 |
| local product at the transverse slice | cited theorem | A5-415 |
| J0 is the prime ideal of the Iso closure on the slice | cited theorem | A5-744 |
| K_Iso prime of degree 23, equal to the fiber cone F(I), on 17 generators that span the 126 | cited theorem | A5-446, A5-474, A5-475, A5-731, A5-733 |
| Gamma_0 = Proj F(I): Schur kernel, Pfaffians as Pluecker coordinates, graph closure as blowup | argument from the external theorems below on the cited inputs, no machine check | steps 1 to 4 of the identification |
| closure equals Euclidean closure; curve selection; blowup and its fiber | cited external theorem | Mumford I.10; Basu and Roy; Eisenbud and Harris IV-22, IV-23; Fulton B.6.3, B.5.1 |
| Gamma_0 lies in C_30 and not in C_20 | hypothesis, tested at two arcs | L8 and L9 of [predictions.md](predictions.md) |

## Setting

The weight slice of A5-421 at the N- basepoint z_0 is z_0 + sum_k s_k n_k, s in C^9. A5-421 is cited as the home
of the slice alone: its status is survives for a rerun comparison that this deduction does not use, since K_Iso
enters through A5-446 and A5-475. The 15 x 15 skew matrix C(s) is
the C block of [map-im-qi.sing](../iso-induced-slice-map/map-im-qi.sing), and it equals that of
[map-wm-qi.sing](../w8-induced-slice-map/map-wm-qi.sing) on every one of its 105 lines, as do lines 1 to 149, which
build the frame, the Schur form W and the enumeration of the 126 principal 4-Pfaffians. The producer checks:

- **Binding.** The 105 assignments are distinct pairs above the diagonal with skew mirrors, and each equals the entry of
  C(z_0 + sum_k s_k n_k) built from `weight_slice_fiber_relations.build_slice("N-")`.
- **Transversality.** The tangent space at z_0 of the G_2(C) x C^* orbit (rank 6) and the nine normal vectors span C^15.

On the slice:

- The Iso closure germ is J0 = (s4, s7, s8, s5^2 + 4 s3 s6 + 4 s1 s9), a prime ideal of dimension 5 and multiplicity 2
  (A5-744). The producer replays that the four generators of line 226 and J0 reduce to zero in each direction, and
  that the W8 germ of map-wm-qi.sing lies in J0 but does not contain s8.
- J0 = J_W8 + (s8): on the W8 germ, s8 measures the distance from Iso.
- Nullity = 28 - 2 rank C (A5-356), so rank C(z_0) = 6 is nullity 16 and rank 10 is nullity 8.

**The rank-10 locus of V(J0) is the Iso orbit near z_0.** V(J0) is the Iso closure meet the slice. By A5-366 the
nullity-8 orbits are W8, E8-bar, Iso, X+ and X-. An orbit in the closure of Iso other than Iso has dimension below 11,
which excludes W8 (12) and E8-bar (11), and the closure-membership patterns of the strata record place X+ and X- (10)
outside the closure of Iso. A rank-10 point of V(J0) is therefore an Iso point, and the rank-10 locus is Zariski open
in V(J0), nonempty (arc iso-line has rank 10 at r = 3/7) and dense because V(J0) is irreducible.

**Real and complex coordinates.** Write z = u + i v. The doubly pure real locus is all of C^15 (A5-411), so a complex
coordinate vector z is a real A_5 element with physical coordinates (Re z, Im z). An arc s(r) with coefficients in
Q(i) and real parameter r is a real arc of A_5 elements. A factor i in the chart is not an obstruction. A reading of
"real arc" as an arc with s in R^9 would be a different claim: that real germ has real dimension 5 and reaches only a
real fourfold inside the fiber.

## Kernels: the 5-plane and the bordered 4-plane

At a nullity-8 point, ker C_z has dimension 5 and contains z. The bordered kernel is the 4-plane ker C_z meet z^perp
(A5-411, A5-417). Let Gamma be the closure, in the slice germ times Gr(5, C^15), of the graph {(z, ker C_z) : z in W}
over the rank-10 locus W of V(J0), and Gamma_0 its fiber over z_0. Every P in Gamma_0 contains z_0, and
P -> P meet z_0^perp is continuous on planes that contain z_0, so the limit statements for P read for the bordered
kernel through that map.

## The two directions

1. **Exclusion.** A limit of ker C_z along Iso points of the slice tending to z_0 lies in Gamma_0 by the definition of
   the closure. An approach that leaves the slice reduces to a slice approach by A5-415: G_2(C) x C^* acts on the
   kernel bundle, the strata are invariant, and at a transverse slice the inverse function theorem writes
   z = g(z) s(z) with g(z) -> 1, so ker C_z = g(z) ker C_(s(z)). The transversality check supplies the premise. A plane
   outside Gamma_0 is never a limit.
2. **Realization.** The graph is complex constructible: z -> ker C_z is algebraic on the rank-10 locus, which near z_0 is
   the Iso orbit. Its Euclidean closure equals its Zariski closure (Mumford, Red Book I.10, Corollary 1 of Theorem 1, as
   cited in A5-411). Read through (Re z, Im z) the graph is real semialgebraic. For every point (z_0, P) of its
   closure, curve selection (Basu and Roy, as cited in A5-411) gives a continuous semialgebraic path inside the graph
   ending at (z_0, P). Its z-part is a real arc of A_5 elements that lies in Iso for every positive parameter, and
   along it the bordered kernel tends to P meet z_0^perp. No density argument is needed, so the meeting points of
   components, if there were any, are covered.

So the set of limits of the bordered kernel along real arcs in Iso at z_0 is {P meet z_0^perp : P in Gamma_0}.

## What identifies Gamma_0 with V_+(K_Iso)

On the weight slice the fiber cone of the kernel-coordinate ideal I is Q(i)[y]/K_Iso (A5-475: L = K), with 68
quadrics on 17 generators; K_Iso is prime of dimension 5 and degree 23 (A5-446). Four standard steps carry Gamma_0 to
V_+(K_Iso), as in A5-741:

1. **Kernel and Schur form.** With the frame F of six complement vectors and a basis of ker C(z_0), T = F^T C F is skew
   with blocks B, X and D; X(z_0) = 0 and D(z_0) = 0, and rank C(z_0) = 6 makes B(z_0) invertible. With
   W = det(B) D + X^T adj(B) X, the map y -> (-B^-1 X y, y) carries ker W onto ker T and F carries ker T onto ker C_z.
2. **Pluecker coordinates.** At nullity 8, W has rank 4, and its 126 principal 4-Pfaffians are the Pluecker coordinates
   of ker W up to a fixed linear isomorphism (omega ^ omega and the volume form).
3. **Density.** J0 is prime (A5-744), so the Iso part of the slice is dense and open in V(J0), and the graph over it has
   the closure of the graph over the rank-10 locus.
4. **Blowup and its fiber.** The closure of the graph of z -> [a_1(z) : ... : a_n(z)] is the blowup along I, and its
   fiber over z_0 is Proj F(I) (Eisenbud and Harris IV-22, IV-23; Fulton B.6.3 with B.5.1). The 17 selected Pfaffians
   generate I in the local ring (A5-474; A5-731 gives the spanning of all 126 by the 17), so the 126 and the 17 give
   the same fiber, related by the constant linear map of A5-731.

So Gamma_0 = Proj F(I) = V_+(K_Iso) as sets, in characteristic 0.

## Controls

[iso_nm_real_limits.py](iso_nm_real_limits.py) evaluates each arc exactly over Q(i)[r] in Singular 4.4.1.
[predictions.md](predictions.md), committed before the producer existed, states each value. Every evaluated prediction held. The second clause of L7 (the seven W8-only coordinates as fixed
combinations of the 17) was not evaluated, and L8 and L9 are hypotheses held at the computed points. The iso-c limit
lying off the degree-20 prime was left open by the predictions; it is a retained observation that the verdict now gates.

| Arc | Coordinates s(r) | J0 on arc | rank at 0, at 3/7 | ten-Pfaffian order | nonzero 12 x 12 minors |
|---|---|---|---|---|---|
| iso-line | r (1, 2, 3, 0, 5, 7, 0, 0, -109/4) | 0 (all four) | 6, 10 | 2 (832 minors of order 4, 600 of order 6, 1,571 zero) | 0 of 455 |
| iso-c | (r, 3/2 r - 11 r^2, r^2, 0, 3 r^2, -5 r - 9/4 r^2, 0, 0, 5 r^2) | 0 (all four) | 6, 10 | 4 (928 of order 8, 160 of 10, 344 of 12; 1,571 zero) | 0 of 455 |
| iso-flip | iso-line with s9 = +109/4 r | quadric 218 r^2 | 6, 12 | 2 | 208 of 455 |
| b-tangent | r (1, 2, 0, 0, 0, 3, 0, 0, 0) | 0 (all four) | 6, 8 | (nullity 12, not an Iso arc) | 0 of 455 |
| w8-a | r (1, 2, 3, 0, 5, 7, 0, 11, -197/4) | s8 = 11 r | 6, 10 | 2 | 0 of 455 |

Arcs iso-line and iso-c satisfy J0. Every principal 12 x 12 minor vanishes identically in r, so the rank is at most 10
on the arc (C is skew), and a principal 10 x 10 minor is a nonzero polynomial in r of finite order at 0, so the rank
is exactly 10 for all small r != 0; the arcs are Iso arcs off the endpoint. The rank of iso-flip is read at r = 3/7 only.
The four residuals of `iso_on_arc` are keyed by the generating set (s4, s7, s8, s5^2 + 4 s1 s9 + 4 s2 s8 + 4 s3 s6),
which generates J0 and whose quadric is the W8 one: on w8-a it vanishes while s8 = 11 r, and the quadric of J0 as
declared above is then -88 r^2. Arc b-tangent lies in V(J0) at rank 8, a point of the closure outside the Iso orbit. Arc w8-a is a W8 arc with s8 != 0.

**Limit points.** One Singular run takes, for each arc, the leading coefficients of the 17 selected Pfaffians of W (the
limit in P^16) and of the 24 selected ones (the limit in P^23), and evaluates the 68 relations of K_Iso, the 144
relations of K_W8 and the reduced bases of the minimal primes of both (one prime of degree 23 with no linear form; two
of degrees 20 and 30).

| Arc | order of the 17 and the 24, all 126 | nonzero coordinates (17, 24) | relations of K_Iso nonzero | generators nonzero at the 24-limit (degree 20, degree 30) | reading |
|---|---|---|---|---|---|
| iso-line | 2, 2, 2 | 12, 16 | 0 | 0, 0 | on V_+(K_Iso) and on C_20 n C_30 |
| iso-c | 4, 4, 4 | 17, 21 | 0 | 26, 0 | on V_+(K_Iso) and on C_30 alone |
| iso-flip | 2, 2, 2 | 12, 16 | 9 | 6, 11 | off V_+(K_Iso) |
| w8-a | 2, 2, 2 | 12, 19 | 19 | 0, 27 | off V_+(K_Iso); on C_20 alone |
| iso-line, y_1 + 1 | 2, 2, 2 | 12, 16 | 11 | 1, 31 | off V_+(K_Iso) |
| iso-c, y_1 + 1 | 4, 4, 4 | 17, 21 | 18 | 26, 44 | off V_+(K_Iso) |

The Pfaffians 12, 15, 18, 125 and 126 (positions 1, 2, 3, 16 and 17 of the 17) vanish at the iso-line limit, as
predicted. On iso-line and iso-c the 17 coordinates equal the 17 shared coordinates of the 24-limit (0 mismatches), and
the 68 and 144 relations of K_Iso and K_W8 all vanish. The Iso limit of iso-c has the pattern of arc c of A5-741: it
lies on the degree-30 prime and off the degree-20 one.

**X exclusion.** Generator 4 of the X- closure ideal in map-xm-qi.sing equals 120 r^2 on iso-line and 24 r^4 on iso-c;
20 of 29 generators of each of the X+ and X- closure ideals are nonzero on each arc.

**Germ replay.** J0 has dimension 5 and multiplicity 2 in Singular; line 226 of map-im-qi.sing and J0 reduce to zero in
each direction; the W8 germ reduces to zero modulo J0, while J0 does not reduce to zero modulo the W8 germ (2
generators remain) and s8 does not reduce to zero modulo it.

## Hypotheses outside the theorem

- **L8: Gamma_0 lies in C_30 and not in C_20.** The iso-c limit supports "not in C_20" (26 degree-20 generators
  nonzero) and "reaches C_30"; the whole fiber is not tested. Open: a test of all of V_+(K_Iso), for example its dimension
  against that of C_30.
- **L9: the iso-line limit lies on C_20 n C_30.** Held at one point.

## Not run

- The linear relation of the seven W8-only coordinates to the 17 (the spanning constants of A5-731): only the equality
  of the 17 shared coordinates was tested.
- The dimension of Gamma_0 meet C_20 (an optional check of the design).
- N+ and every other incidence.

## Scope

- One basepoint, the retained N- basepoint; A5-415 carries the statement along the N- orbit. The Iso -> N+ cell waits on
  a transport of this record by the grading character chi_8, which A5-742 checks for the premises of Iso.
- Two arcs exhibit two points of Gamma_0. The deduction, not the arcs, covers the rest of the fiber.
- The deduction is that of A5-741 carried to Iso; this record has not yet had a review round, and A5-750 reads
  `survives` for that reason.
- No claim about N+, the global atlas or physics.

## Reproduce

From the repository root, with Singular 4.4 on PATH and python-flint, sympy and the repository's `parallel` module:

    "$PYTHON" -B -W error docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-real-limits/iso_nm_real_limits.py --check
    "$PYTHON" -B -W error docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-real-limits/iso_nm_real_limits.py --self-test

The recorded run takes about 88 s wall and 87 MB on the compute workstation. `--check` recomputes everything and exits
1 when the record differs or a prediction fails. `--self-test` runs without Singular. It checks that mutated arcs, a
mutated germ, a changed byte of the Iso script, a foreign Pfaffian in the selection, a moved or unmirrored C line and
twenty-one mutated records each fail. The record mutants exercise the verdict function alone; the arc, germ,
script, selection and C-line mutants recompute, and a defect of the Singular computation is caught by `--check`.
