# W8 -> N-: two-sided real limits at the retained basepoint, with arc controls (MATH-309, ledger A5-741)

This record writes down the argument that the real kernel limits of W8 at the retained N- basepoint form the whole
closed kernel-graph fiber, in both directions, and replays two arc controls and two rejecting controls on the weight
slice. The controls are new arcs built from the W8 germ; the two controls of the earlier outside replay are not in the
tree, so this record does not claim to reproduce them.

## Setting

The weight slice of A5-421 at the N- basepoint z_0 is z_0 + sum_k s_k n_k, s in C^9, with the 15 x 15 skew matrix
C(s) of the retained slice-map scripts (the C block of [map-wm-qi.sing](../w8-induced-slice-map/map-wm-qi.sing),
bound by sha256 in [result.json](result.json)). On it:

- the W8 closure germ is J_W8 = (s4, s7, s5^2 + 4 s1 s9 + 4 s2 s8 + 4 s3 s6), a prime of dimension 6 (the
  `germ_before` and `component` lines of [map-wm-qi.log](../w8-induced-slice-map/map-wm-qi.log));
- the Iso closure germ is J_W8 + (s8) (A5-731, A5-733), so on the W8 germ the coordinate s8 measures the distance from
  Iso;
- rank C(z_0) = 6 (nullity 16), and rank C = 10 on the nullity-8 points (nullity = 28 - 2 rank, A5-356).

**Real and complex coordinates.** Write z = u + i v with u and v real. The doubly pure real locus is all of C^15
(A5-411): every complex coordinate vector z is a real A_5 element, with physical coordinates (Re z, Im z). An arc s(r)
with coefficients in Q(i) and real parameter r is therefore a real arc of A_5 elements, (Re z(r), Im z(r)). A factor i
in the chart is not an obstruction to a physical real arc. The statement does not need a rational arc over Q in the
complex chart.

## The two directions

Let W be the W8 orbit and Gamma the closure, in the slice germ times the Grassmannian, of the graph
{(z, ker C_z) : z in W near z_0}. Its fiber Gamma_0 over z_0, transported to Gr(4, K_0) by P -> P meet z_0^perp as in
A5-417, is the candidate set of limiting kernel planes.

1. **Exclusion.** A limit of ker C_z along a sequence of W8 points on the slice that tends to z_0 lies in Gamma_0, by
   the definition of the closure. Approaches that leave the slice reduce to slice approaches: A5-415 proves that at
   the N- basepoint the limits along every sequence or path in the source stratum are the slice-germ limits, through
   the G_2(C) x C^* local product (inverse function theorem at the transverse slice). A plane outside Gamma_0 is
   therefore never a limit.
2. **Realization.** The graph is complex constructible: W near z_0 is the W8 closure germ minus the closures of the
   lower orbits (A5-366), and z -> ker C_z is algebraic on the rank-10 locus. Its Euclidean closure equals its Zariski
   closure (Mumford, Red Book, section I.10, Corollary 1 of Theorem 1, as cited in A5-411). Read through
   (Re z, Im z) it is a real semialgebraic set. For every point (z_0, P) of the closure, curve selection (Basu and Roy,
   Theorem 1, as cited in A5-411) gives a continuous semialgebraic path inside the graph that ends at (z_0, P). Its
   z-part is a real arc of A_5 elements that stays in W for every positive parameter, with ker L along it tending to
   P. This covers every point of Gamma_0, the meeting points of its components included, with no density argument.

So the set of limits of ker L_a along real arcs in W8 at z_0 equals Gamma_0. This is the deduction of A5-411 and
A5-417, carried to W8.

## What identifies Gamma_0 with C_20 u C_30

Gamma_0 is the special fiber of the blowup of the slice germ along the kernel-coordinate ideal. That fiber is
Proj F(I) (A5-416), F(I) = Q(i)[y]/K on the weight slice (A5-448, A5-475), and V_+(K) = C_20 u C_30, of degrees 20
and 30 (A5-421, A5-447). The conditions under which this identification holds are listed below:

- A5-421 holds status `survives`; its owed test is named in the ledger.
- The weight slice is transverse to the N- orbit. A5-415 checks the tangent rank on the slice it names; the weight
  slice is built from torus eigenvectors of the normal space (`weight_slice_fiber_relations.py`), and an explicit
  rank check of the orbit tangent space together with the nine slice directions at z_0 is not retained (pool row
  MATH-56 holds this premise).

Ledger row A5-741 therefore carries status `survives`: the two directions above are a complete deduction from proved
rows, and the clause "Gamma_0 = C_20 u C_30" rests on those two conditions.

## Controls

[w8_nm_real_limits.py](w8_nm_real_limits.py) evaluates each arc exactly over Q(i)[r] in Singular 4.4.1. It reports the
generators of J_W8 and of the Iso germ on the arc, the rank of C at r = 0 and r = 3/7, all 3,003 principal 10 x 10
minors (each the square of a ten-Pfaffian) with the histogram of their first nonzero orders, and the 455 principal
12 x 12 minors. [predictions.md](predictions.md) was committed before the recorded run.

| Arc | Coordinates s(r) | J_W8 on arc | Iso residual | rank at 0, at 3/7 | ten-Pfaffian order | nonzero 12 x 12 minors |
|---|---|---|---|---|---|---|
| a | r (1, 2, 3, 0, 5, 7, 0, 11, -197/4) | 0 | s8 = 11 r | 6, 10 | 2 (976 minors of order 4, 776 of order 6, 1,251 zero) | 0 of 455 |
| b | r (1, 2, 0, 0, 0, 3, 0, 0, 0) + r^3 (0, ..., 5, -10) | 0 | s8 = 5 r^3 | 6, 10 | 4 (288 minors of order 8; 1,675 zero) | 0 of 455 |
| b-flip | arc b with s9 reversed | 80 r^4 | (leaves the germ) | 6, 12 | not a W8 arc | 144 of 455 |
| iso | r (1, 2, 3, 0, 5, 7, 0, 0, -109/4) | 0 | all four Iso generators 0 | 6, 10 | 2 | 0 of 455 |

Arcs a and b lie in the W8 germ, have nullity 8 off the basepoint at the sampled parameter and nullity 16 at r = 0,
and leave the Iso germ before the endpoint (s8 is 11 r and 5 r^3, nonzero for r != 0). Arc a is a line, with
ten-Pfaffian order 2. Arc b has its tangent in span(s1, s2, s6), where the first-order kernel block of C (the
restriction of C(s) - C(z_0) to ker C(z_0), 9 x 9) has rank at most 2; in an exploratory computation (minimal primes of the 4-Pfaffians of that block plus J_W8, not
retained) that plane is the whole of this rank locus on the W8 germ. Its tangent line alone (s8 = s9 = 0) has rank 8 (nullity 12), and the cubic term lifts the arc into W8,
with ten-Pfaffian order 4. The flipped arc leaves J_W8 and reaches rank 12, and the Iso line keeps every Iso generator
at zero. Both rejecting controls fail in the predicted way.

The controls illustrate the two directions; they do not prove them. The proof is the deduction above.

## Scope

- One basepoint, the retained N- basepoint. A5-415 carries the statement along the N- orbit. The N+ cell waits on a
  check that the sign map chi_8 of A5-734 carries the W8 closure and its admissible arcs to themselves; A5-734 covers
  the basepoint only.
- The arcs avoid Iso by s8 != 0. The lower orbits X+ and X- (dimension 10, germs of dimension 4 here) are not tested
  on these arcs, and the limiting planes of arcs a and b are not computed. The stored header-slice arc families of
  [kernel-limits](../../../kernel-limits/README.md) (A5-274) compute limiting planes on the other slice.
- The exploratory runs that chose the arcs used scratch scripts on the compute workstation and are not retained;
  [predictions.md](predictions.md) records their values.

## Reproduce

From the repository root, with Singular 4.4 on PATH and python-flint, sympy and the repository's `parallel` module:

    "$PYTHON" docs/evidence/a5-exceptional-fibers/working/runs/w8-nm-real-limits/w8_nm_real_limits.py --check

The recorded run took 6 s wall on the compute workstation (32 threads). `--check` recomputes every arc and exits 1
when the record differs or a prediction fails.
