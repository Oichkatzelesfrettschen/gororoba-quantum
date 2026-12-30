# A_5 partner-sphere attachments

This record studies the attaching data of the partner-sphere bundles across the nullity-changing closure incidences
of the A_5 zero-divisor strata. The [program](../../design/a5-kernel-attachments-program.md) defines the ordered
deliverables and the claim boundary. Every result below names its falsifier and retained evidence.

## The first-order effective forms are complex-linear at the tested boundary points

The exact [incidence census](incidence-census-result.json) derives 33 nullity-changing incidences from the committed
closure order rather than copying a frontier table: 15 passages from nullity 8 to 12, 8 passages from nullity 12 to
16, and 10 passages from nullity 8 to 16. The producer tests the canonical representative and two exact moved points
of each of the seven boundary orbits. One moved point uses a rational unipotent `G_2(C)` automorphism whose 60
candidate nilpotent derivations span the 14-dimensional derivation algebra; the other uses the rational boost with
`c=5/4` and `s=3/4`. All 21 points retain the expected closure-membership pattern and real left nullity.

Write the bordered skew matrix as

`A(z, conjugate(z)) = A^(1,0)(z) + A^(0,1)(conjugate(z))`.

The antiholomorphic part occupies only the scalar border. At every tested point, an exact principal-Pfaffian frame
`F` of the boundary kernel has zero scalar-coordinate row. The producer also multiplies the matrices directly and
obtains

`F^T A^(0,1)(conjugate(d)) F = 0`

identically in all 15 ambient directions. The retained point rows record both exact restricted matrices. Therefore
all 33 incidence rows have a complex-linear first-order effective form at their three tested boundary points, and no
verdict reverses under either non-compact move. This exact first-order certificate does not establish that a closed
Gauss-graph fiber is complex-algebraic: higher-order effective forms, the real curve-selection image, and variation
over the rest of each boundary orbit remain open.

The falsifier was a closure-derived incidence missing from the census; a point leaving its declared boundary orbit or
source closure; a wrong nullity; a nonzero scalar-coordinate frame row; a nonzero restricted antiholomorphic form; a
moved point reversing the verdict; or a surviving input mutation. The producer adds `a_1(E_12-E_21)` to the
antiholomorphic derivative input. The restriction at the canonical `B9` point becomes nonzero, the complex-linearity
verdict changes, and the mutation fails the baseline check. Evidence: [`incidence_census.py`](incidence_census.py),
[`incidence-census-result.json`](incidence-census-result.json), and the
[item-1 ledger row](ledger.md#ledger-rows).

## Every partner of a nonzero doubly pure element is doubly pure

The zero scalar row seen in the 21 incidence-census frames is structural. Write the repository bordered matrix as

`A(z, conjugate(z)) = [[0, -conjugate(z)^T], [conjugate(z), C_z]]`.

The exact [`partner_purity.py`](partner_purity.py) replay reconstructs `C_z` directly from the repository
Cayley-Dickson signs and matches the interior block of the bordered-matrix implementation. It verifies symbolically
that `C_z` is skew and `C_z z=0`; hence `z^T C_z=0`. If the complex kernel vector `(a,u)` represents a partner, its
lower kernel equation is

`a conjugate(z) + C_z u = 0`.

Multiplication by `z^T` gives `a z^T conjugate(z)=0`. On the real A_5 locus, the second factor is the sum of the 30
squares of the real and imaginary coordinates of `z`, so the factor is positive for a nonzero left element.
**Inferred:** `a=0`, and inversion of the split-complex coordinate map gives zero `e_0` and `e_16` coordinates for
every partner. The antiholomorphic derivative occupies only the scalar border, so its restriction to every such
kernel vanishes. The item-1 complex-linearity conclusion therefore holds at every nonzero doubly pure boundary point,
while higher-order and real curve-selection questions remain open.

The falsifier was a mismatch with the repository bordered block, a failure of skew-symmetry or either annihilator
identity, a Hermitian pairing unequal to the Euclidean sum of squares, a partner-coordinate term surviving the
projection, or a surviving input mutation. Flipping the Cayley-Dickson signs for the `e_1 e_2` skew pair preserves
skew-symmetry but changes `C_z z` and leaves `-2 u_1 z_2 z_3 + 2 u_2 z_1 z_3` in the projected equation. Evidence:
[`partner-purity-result.json`](partner-purity-result.json) and the [ledger](ledger.md#ledger-rows).

## The bordered kernel is a Hermitian hyperplane in the holomorphic kernel at every retained sample

For the holomorphic, skew, linear block `C_z`, the proposed replacement for the bordered kernel is

`ker C_z = C z (+) ker A(z, conjugate(z))`,

where the bordered kernel is identified with the Hermitian complement of `z` in `ker C_z`. The exact
[`holomorphic_kernel_lemma.py`](holomorphic_kernel_lemma.py) replay checks this description at all nine
path-supported nullity-twelve basepoints and at parameters 1, 2, and 3 on all 33 retained nullity-eight arcs. It also
checks the coordinate-isotropic-plane representative of each nullity-sixteen orbit so that every claimed rank occurs
in the retained result.

Gaussian-rational row reduction and an independent python-flint rational rank of the realified matrices agree at all
110 samples. The nullity-eight arc samples have `rank C_z=10` and `dim ker C_z=5`; the nullity-twelve basepoints have
rank 8 and kernel dimension 7; the two nullity-sixteen fixtures have rank 6 and kernel dimension 9. At every sample,
`C_z z=0`, the Hermitian pairing with `z` has rank one on `ker C_z`, and its complement has complex dimensions 4, 6,
or 8 respectively. Direct exact span comparison identifies that complement with the kernel of the bordered matrix
and identifies `ker C_z` with its orthogonal direct sum with `C z`.

The falsifier was a wrong `C_z` rank, nonzero `C_z z`, a mismatch between the bordered kernel and the Hermitian
complement, a failed direct-sum comparison, disagreement between Gaussian-rational and FLINT ranks, or a pairing
mutation that preserves the bordered kernel. At each sample the producer replaces `z` in the pairing by the first
recorded vector of `ker C_z` independent of `z`; all 110 mutated complements differ from the bordered kernel. The
capped producer took 1.55 seconds wall time and 39,100 KiB peak resident memory. This finite verification supports the
holomorphic reformulation on the retained exact sample set; it neither proves the lemma at every stratum point nor
computes a holomorphic Gauss fiber. Evidence:
[`holomorphic-kernel-lemma-result.json`](holomorphic-kernel-lemma-result.json) and the
[ledger](ledger.md#ledger-rows).

## Nine exact basepoints support all retained nullity-8 degenerations

The retained nullity-8 paths do not all end at the canonical representatives used by the regularity record. Directly
identifying those kernels would assume a lift of a non-compact rank-stratum symmetry that the kernel-symmetry record
rules out. The [basepoint certificate](path-supported-basepoints-result.json) instead groups the 33 retained paths by
their literal boundary coefficients and selects a path-supported point for each of the 15 incidences. Nine distinct
exact points suffice.

At every selected point, [`path_supported_basepoints.py`](path_supported_basepoints.py) recomputes the closure pattern,
real left nullity, orbit dimension, and a coordinate slice complementary to the exact orbit tangent space. A bounded
Singular deformation to the normal cone then reproduces the germ dimension, multiplicity, embedding dimension, and
component count recorded at the canonical representative. Every retained path direction projects into that
point-specific tangent cone. This establishes an exact input surface for the subsequent Gauss-map computations; it
does not transport a kernel between points and does not yet determine any full limit set.

The falsifier was a missing path-supported point, a wrong orbit pattern or nullity, a non-complementary slice, a local
invariant differing from the orbit-constant regularity result, an admitted direction outside the recomputed tangent
cone, or a surviving mutation. Deleting the first independent tangent-cone generator for `W8` to `B9` changes the
recomputed linear tangent dimension from three to four, so the mutation fails. Evidence:
[`path_supported_basepoints.py`](path_supported_basepoints.py),
[`path-supported-basepoints-result.json`](path-supported-basepoints-result.json), and the
[ledger](ledger.md#ledger-rows).

## Eight first-order maps resolve after one blow-up

At each path-supported point, [`first_order_normal_cones.py`](first_order_normal_cones.py) restricts the linear
bordered-matrix derivative to the exact six-dimensional boundary kernel. A bounded Singular calculation eliminates
the transverse tangent cone through independent coordinates of that skew form. Every rank-four Pfaffian reduces to
zero, so each nonzero image form has rank two and its kernel is a four-plane. The retained path limits agree with
those kernel planes whenever their first-order form is nonzero.

The [retained result](first-order-normal-cones-result.json) gives the following complex-projective first-order images.
“None” in the degeneracy column means that only the affine cone vertex maps to zero. An empty image means that the
first-order map vanishes on the whole tangent cone; its displayed affine scheme can still be nonreduced at the origin.

| Incidence | First-order image: dimension, degree, components | Projective degeneracy dimension | First-order outcome |
| --- | --- | ---: | --- |
| E8-bar to `B9` | 1, 2, 1 | none | one blow-up resolves |
| E8-bar to `V` | 2, 2, 2 | none | one blow-up resolves |
| E8-bar to `VB` | empty; degree-4 origin, 1 component | 3 | identically zero; higher order required |
| E8-bar to `V^a_+` | 2, 2, 2 | 0 | higher order required at one projective direction |
| E8-bar to `V^a_-` | 2, 2, 2 | 0 | higher order required at one projective direction |
| `Iso` to `B9` | 1, 1, 1 | none | one blow-up resolves |
| `Iso` to `VB` | 1, 1, 1 | 1 | higher order required |
| `W8` to `B9` | 2, 1, 1 | none | one blow-up resolves |
| `W8` to `VB` | 1, 1, 1 | 2 | higher order required |
| `X_+` to `B9` | 0, 1, 1 | none | one blow-up resolves to the known canonical plane |
| `X_+` to `VB` | empty; reduced origin | 2 | identically zero; higher order required |
| `X_+` to `V^a_+` | 2, 2, 2 | none | one blow-up resolves |
| `X_-` to `B9` | 0, 1, 1 | none | one blow-up resolves to the known canonical plane |
| `X_-` to `VB` | empty; reduced origin | 2 | identically zero; higher order required |
| `X_-` to `V^a_-` | 2, 2, 2 | none | one blow-up resolves |

Thus eight first-order maps have no projective base direction, while seven need a higher-order exceptional analysis.
The `VB` passages from E8-bar and both `X` branches are stronger than isolated degeneracies: their full tangent cones
map to zero at first order. This table is an exact complex-algebraic upper bound on the first-order limits. It does not
prove that real exact arcs fill each image, and it omits every additional plane produced over a degeneracy direction;
the table therefore remains short of the two-sided semialgebraic certificate required for deliverable 1.

The falsifier was a basepoint or germ mismatch, a surviving rank-four Pfaffian, a retained path outside the tangent
cone, a first-order plane differing from its retained exact limit, an incorrectly empty degeneracy locus, or a
surviving restricted-form mutation. All baseline checks pass. Replacing the rank-two `W8`-to-`B9` restricted form by
zero changes the projected effective rank to zero, removes the retained first-order four-plane comparison, and fails.
Evidence:
[`first_order_normal_cones.py`](first_order_normal_cones.py),
[`first-order-normal-cones-result.json`](first-order-normal-cones-result.json), and the
[ledger](ledger.md#ledger-rows).

## Holomorphic Schur blow-ups reproduce all eight resolved first-order images

The exact [`holomorphic_gauss_fibers.py`](holomorphic_gauss_fibers.py) replay constructs the holomorphic `C_z`
matrix on the path-supported transverse slice of each first-order-resolved incidence. At every boundary point,
`C_z` has rank eight and the bordered matrix has rank ten. An exact principal eight-dimensional block `B(t)` has a
nonzero Pfaffian at the origin. In the fixed complement-plus-kernel basis, the replay forms the cleared seven-by-seven
Schur numerator

`Pf(B) D + C^T adj_Pf(B) C`.

Its 21 upper-triangle entries have common origin order one, total degree at most five, and at most 83 terms in either
Gaussian-rational component. Direct polynomial multiplication verifies `B adj_Pf(B)=Pf(B) I`, skew-symmetry, and
agreement between the exceptional restriction and the committed bordered first-order form.

The ordinary blow-up chart with exceptional coordinate `t_j` substitutes `t_j=e` and every other slice coordinate
as `e u_k`, removes the common factor `e`, and sets `e=0`. The producer implements the resulting exceptional
coordinates by taking the degree-one homogeneous Schur terms and setting `t_j=1`. Singular checks every affine
exceptional chart first modulo 32003 and then over `Q(i)`. Every nonempty chart is basepoint-free, every rank-four
Pfaffian vanishes on the exceptional divisor, and the two characteristics give the same image invariants:

| Incidence | Holomorphic exceptional fiber: projective dimension, degree, components |
| --- | --- |
| E8-bar to `B9` | 1, 2, 1 |
| E8-bar to `V` | 2, 2, 2 |
| `Iso` to `B9` | 1, 1, 1 |
| `W8` to `B9` | 2, 1, 1 |
| `X_+` to `B9` | 0, 1, 1 |
| `X_+` to `V^a_+` | 2, 2, 2 |
| `X_-` to `B9` | 0, 1, 1 |
| `X_-` to `V^a_-` | 2, 2, 2 |

These dimension, degree, and component triples equal the committed first-order image triples. All 17 retained arc
directions give a nonzero exceptional point. Because the exceptional coordinates have no projective basepoint on
these eight tangent cones, the holomorphic kernel map extends after the single ordinary blow-up, and its exceptional
fiber is the projectivization of the displayed image. The replay does not cover the seven incidences with a
first-order base locus, variation along a boundary orbit, or the global bordered-kernel Gauss fiber beyond the
holomorphic-kernel identification established on the retained sample set.

The falsifier was a wrong boundary rank or zero pivot Pfaffian; a failed Pfaffian-adjugate, skewness, or bordered-form
comparison; a surviving rank-four Pfaffian; a nonempty exceptional chart retaining a basepoint; a modular or rational
dimension, degree, or component count differing from the committed image; a retained arc with zero exceptional
coordinates; or a derivative-input mutation that leaves the map resolved. Deleting the `t2` coefficient from the
`W8`-to-`B9` holomorphic slice input creates a one-dimensional affine degeneracy locus and a basepoint in chart two
in both characteristics. The successful capped run took 0.82 seconds wall time and 66,868 KiB peak resident memory.
Two prior capped attempts stopped before retention: the first exposed an unpicklable task-aggregation factory at
0.61 seconds and 40,052 KiB, and the second exposed a python-flint integer at JSON serialization at 0.83 seconds and
66,688 KiB. Evidence: [`holomorphic-gauss-fibers-result.json`](holomorphic-gauss-fibers-result.json) and the
[ledger](ledger.md#ledger-rows).


## Every Schur-entry form decides the rank-four Pfaffians in both fields

The 2c and 2i records retain only a basis of the first-order Schur entries: six or seven of the 15 forms of the 6 x 6
effective form and six or seven of the 21 forms of the 7 x 7 holomorphic leading form (seven at the three two-component
incidences, six at the other five). [`schur_entry_forms.py`](schur_entry_forms.py)
imports both producers, rebuilds each skew matrix at the retained basepoint and slice columns, and writes all 15 and
all 21 entry forms of the eight incidences to [`schur-entry-forms-result.json`](schur-entry-forms-result.json) as
coefficient rows over the slice variables, over `Q(i)` and as residues modulo 32009 (`i = 10754`). The 2i matrix
reproduces the retained `coordinate_sha256`, and both retained bases reappear at their retained indices.

[`attaching_maps_resolved.py`](attaching_maps_resolved.py) forms the 35 principal 4 x 4 Pfaffians of the 7 x 7 matrix
and the 15 of the 6 x 6 matrix as quadrics and tests each against the degree-2 part of the ideal of the retained
tangent-cone generators, in both fields. All 400 quadrics (8 incidences, 50 each) lie in the ideal, so the first-order
form has rank exactly two on the cone and the real nullity is exactly 8, over `Q(i)` and modulo 32009; the retained
2i and 2c flags agree with that decision. An independent Singular `reduce(Pfaffians, std(T))` run on the same entry
forms returns the zero remainder in characteristic 0 and 32009 and a nonzero remainder after one coefficient of an entry
form changes. The passage from the first-order form to the germ stays inferred.

## Second jets can change the limiting plane on a fixed first-order direction

The seven exceptional first-order rows need the Schur-corrected form

`F^T A(e) F + C_1^T B_0^-1 C_1`

for an arc with first coefficient `d` and second coefficient `e`. The exact
[`schur_degeneracy_witnesses.py`](schur_degeneracy_witnesses.py) replay supplies two degree-at-most-two arcs at the
path-supported point of every exceptional incidence. All 14 arcs remain in the declared source closure, enter its
nullity-8 orbit away from the boundary, and have projectively nonzero normal projections on the coordinate-slice
tangent cone. Every projected first-order form vanishes. Every Schur-corrected form is skew of rank two and yields a
four-plane inside the six-dimensional boundary kernel. Every approach already retained by the nullity-8 record
reproduces its retained plane.

Five paired limits agree. The two E8-bar-to-`VB` directions give distinct four-planes with two-dimensional
intersection. The sharper result occurs for `W8` to `VB`: two exact quadratic arcs have the same projective first
coefficient and different second coefficients, but their four-planes intersect in dimension three. Thus the
projective first-order degeneracy direction does not determine the limit plane. The control pair for `Iso` to `VB`
also fixes its first coefficient and varies its second coefficient, but both arcs give the same plane. Higher-jet
dependence is incidence-specific.

The exact-arc family is a lower bound on each Gauss fiber. The replay does not classify every formal arc above the
coordinate-slice degeneracy locus and does not supply the required two-sided real curve-selection certificate. The
falsifier was an exact arc leaving its declared source or nullity, a projected direction outside the tangent cone or
with nonzero first-order rank, a non-skew or wrong-rank Schur form, a retained-plane mismatch, a pairwise equality
inconsistent with exact union rank, an overstated completeness claim, or a surviving Schur-block mutation. Deleting
`C_1^T B_0^-1 C_1` from the E8-bar-to-`V^a_+` witness changes the effective rank from two to six and fails. Evidence:
[`schur-degeneracy-witnesses-result.json`](schur-degeneracy-witnesses-result.json) and the
[ledger](ledger.md#ledger-rows).

## The reduced positive-sign X-to-VB modular elimination exceeds the five-minute gate

The reduced construction parameterizes the smooth transverse germ by three holomorphic conic parameters and three
formal-conjugate parameters. It forms the fifteen augmented-Pfaffian numerators as Gaussian pairs of python-flint
`fmpz_mpoly` values, removes the common pivot-Pfaffian factor because its value at the origin is the local unit
`-60 I`, and presents the Rees graph with fifteen Plucker coordinates and one auxiliary. The resulting elimination
has 22 variables. The coordinates have total degree at most 26 and at most 560 terms in either Gaussian component.

The exact pre-elimination controls pass: the conic chart has Jacobian rank three and a verified rational inverse; the
boundary matrix has rank ten; an admitted real sample has bordered rank twelve and rank-two augmented-Pfaffian form;
all fifteen polynomial Plucker relations vanish; and the retained null-fiber arc has order two and reproduces its
recorded Schur vector. Zeroing the first nonzero augmented-Pfaffian generator breaks the arc comparison.

Singular modulo 32003 reached the 300-second gate and was terminated after 300.879 seconds without producing a
fiber, so the producer skipped characteristic zero. The outer `/usr/bin/time -v` measurement reports 5:01.59 wall
time and 43,240 KiB peak resident memory for the Python controller. The killed inner timing wrapper emitted no
Singular peak-resident-memory report, so the elimination process's peak remains unmeasured. This cost record proves
neither a complex-algebraic exceptional fiber nor the real semialgebraic Gauss fiber. Completion within five minutes
and 16 GiB, or any claimed fiber from this record, falsifies the recorded outcome. The holomorphic-kernel
formulation supersedes this real elimination, so its cost record is not retained; the
[ledger](ledger.md#ledger-rows) row 2g carries the measurement.

## Nakayama-reduced Rees fibers of six higher-order incidences

[`nakayama_rees_fibers.py`](nakayama_rees_fibers.py) computes the fiber over the boundary point `p` of the closed
holomorphic Gauss graph for `X+->VB`, `X-->VB`, `Iso->VB`, `W8->VB`, `E8bar->Va+` and `E8bar->Va-`, writing
[`nakayama-rees-fibers-result.json`](nakayama-rees-fibers-result.json). The fiber is the special fiber
`Proj (+)_d I^d / m I^d` of the blow-up of the ideal `I` of the 21 Schur coordinates in the germ ring `k[t]/J`; each
graded piece is annihilated by `m`, so the polynomial ring in a global ordering computes it exactly. The producer
picks Schur coordinates whose classes form a basis of `I / (m I + J)`, so by Nakayama they generate `I` at `p`;
removes the slice variables that `J` solves linearly (`elimpart`); eliminates `a` from `J + (y_i - a g_i)`; sets
`t = 0`; saturates by the target variables; and decomposes with `minAssGTZ`. The constant terms of `lift(J + m I +
(g), f)` give the `21 x s` matrix that embeds the reduced fiber in `P^20`; its rank equals `s` on every row. Each
committed target comes from the full first and second arc coefficients in the fixed boundary `C_z` frame, because
substituting those coefficients into the coordinate-slice variables changes the second-order Schur correction of
an arc that leaves the slice.

| Incidence | Minimal generators `s` | Fiber over `p` in the reduced coordinates | Committed arcs in the fiber |
| --- | --- | --- | --- |
| `X+->VB`, `X-->VB` | 3 | all of `P^2` | 2 of 2 each |
| `Iso->VB` | 4 | all of `P^3` | 2 of 2 |
| `W8->VB` | 5 | all of `P^4` | 2 of 2 |
| `E8bar->Va+`, `E8bar->Va-` | 6 | two disjoint planes, `{y1=y2=y6=0}` and `{y3=y4=y5=0}` | 2 of 2 each, both in the second plane |

The modulo-32003 and `Q(i)` calculations agree on every row. On the four `VB` rows `s` equals the germ dimension
and the fiber is the whole projective space of the span, which accounts for the second-order dependence of the
`W8`-to-`VB` limit plane in `schur-degeneracy-witnesses-result.json`. The two `E8bar` planes match the two smooth
sheets of the source germ; no committed arc witnesses the first plane. A standard basis point outside each embedding
column span fails the containment test, and deleting one generator of the `W8`-to-`VB` Rees ideal changes the fiber
and breaks both committed arc containments. A changed generator count, embedding rank, fiber component, arc
containment or characteristic comparison falsifies the record.

`E8bar->VB` stays open here as a Rees elimination; the exceptional-fiber track carries its Hilbert ladder: the fiber cone equals k[y]/K2 through degree 5 at p = 32009 and p = 32029 by the linear-algebra truncated rank ([exceptional-fiber evidence](../a5-exceptional-fibers/README.md)) and in every degree at both primes, since both components of V(K2) lie in the fiber (`A5-015`, `A5-016`) and k[y]/K2 is Cohen-Macaulay (`A5-010`, `A5-005`); over Q(i) the same equality holds at the retained basepoint and slice (`A5-597`). Its minimal generator count is 10 against a germ of dimension 4 whose tangent cone is
non-reduced (`t8^2` lies in it, `t8` does not), so its fiber is a proper subvariety of `P^9`. Modulo 32003 the
reduced Rees elimination exhausts 4 GiB; `slimgb` reaches a 15-minute timeout at 346 MB; plain `std` under 16 GiB
reaches a 30-minute timeout at 14 GB; and the degree-by-degree fiber cone takes 107 s for degree 2 and exhausts
8 GiB in degree 3. The withdrawn iterated-blow-up draft took `sat(...)[1]`, which in Singular 4.4 keeps one
generator of the saturation, so its earlier E8-bar residual-base measurement carries no information.

## Nullity-16 basepoints, germs, and Schur-coordinate counts

[`nullity16_basepoints.py`](nullity16_basepoints.py) selects the canonical `N+` or `N-` census endpoint reached by a
committed path for each of the 18 incidences into nullity 16 and writes
[`nullity16-basepoints-result.json`](nullity16-basepoints-result.json). At each endpoint the producer constructs the
nine-dimensional coordinate slice complementary to the boundary orbit, intersects the reduced source-closure
components through the origin, and computes the germ through the global-ordering deformation to the normal cone.
The boundary matrix `C_z` has rank six and a nine-dimensional kernel. For a nullity-12 source the producer uses the
36 upper-triangle entries of the rank-two Schur form; for a nullity-8 source it uses the 126 principal four-Pfaffians
of the rank-four form. The Nakayama count is the dimension of the coordinate ideal modulo the source-germ maximal
ideal.

All 18 reduced germs reproduce the committed `(dimension, multiplicity, embedding dimension, components)` tuple.
Ten Nakayama calculations complete, while the other eight reach the 300-second limit after their germ calculation
has completed:

| Incidence family | Reduced germ | Nakayama count or blocked stage |
| --- | --- | --- |
| `B9->N+`, `B9->N-` | `(3,1,3,1)` | 3 |
| `V->N+`, `V->N-` | `(2,2,3,1)` | 3 |
| `VB->N+`, `VB->N-` | `(1,1,1,1)` | 1 |
| `Va+->N+`, `Va-->N-` | `(1,1,1,1)` | 1 |
| `E8bar->N+`, `E8bar->N-` | `(5,3,8,1)` | blocked at `nakayama_count` |
| `Iso->N+`, `Iso->N-` | `(5,2,6,1)` | 17 |
| `W8->N+`, `W8->N-` | `(6,2,7,1)` | blocked at `nakayama_count` |
| `X+->N+`, `X-->N-` | `(4,2,7,1)` | blocked at `nakayama_count` |
| `X+->N-`, `X-->N+` | `(4,1,4,1)` | blocked at `nakayama_count` |

The retained generation pooled four workers and measured these row costs. Each peak is the largest completed
Singular timing-wrapper measurement for the row. A timeout kills the Nakayama wrapper with its process group, so the
starred peaks measure the completed germ stage only; the timed-out Nakayama process's peak resident memory remains
unmeasured.

| Incidence | Row wall time (s) | Measured Singular peak RSS (KiB) | Outcome |
| --- | ---: | ---: | --- |
| `B9->N+` | 0.546 | 20,368 | completed |
| `B9->N-` | 0.616 | 20,372 | completed |
| `V->N+` | 0.745 | 22,932 | completed |
| `V->N-` | 0.804 | 22,648 | completed |
| `VB->N+` | 0.786 | 20,044 | completed |
| `VB->N-` | 0.757 | 19,860 | completed |
| `Va+->N+` | 0.623 | 20,324 | completed |
| `Va-->N-` | 0.708 | 20,140 | completed |
| `E8bar->N+` | 312.797 | 35,416* | blocked at `nakayama_count` |
| `E8bar->N-` | 321.191 | 34,760* | blocked at `nakayama_count` |
| `Iso->N+` | 20.146 | 159,428 | completed |
| `Iso->N-` | 10.382 | 160,008 | completed |
| `W8->N+` | 301.466 | 19,392* | blocked at `nakayama_count` |
| `W8->N-` | 300.675 | 19,800* | blocked at `nakayama_count` |
| `X+->N+` | 301.544 | 21,068* | blocked at `nakayama_count` |
| `X+->N-` | 300.696 | 21,176* | blocked at `nakayama_count` |
| `X-->N+` | 300.646 | 21,160* | blocked at `nakayama_count` |
| `X-->N-` | 300.909 | 20,732* | blocked at `nakayama_count` |

The full capped generation took 10:36.31 and reached 160,008 KiB peak resident memory. Every Singular call had a
4 GiB address-space cap and a 300-second timeout; the producer imposed no wall-clock gate. Deleting the first exact
generator of the `Va+` source closure changes the `Va+->N+` germ from `(1,1,1,1)` to `(2,1,2,1)`, so the mutation
control is detected. The record has `pass=false` because eight counts remain blocked, while all ten completed rows
pass. The record certifies basepoints, slices, reduced germs, and the ten completed local generator counts. It
computes neither a nullity-16 Gauss fiber nor an attaching map. A changed germ or completed count, a blocked row that
fails to name its stage, or a surviving source-ideal mutation falsifies the retained outcome.

## The nullity-16 Rees fibers: eight complete, ten block at the modular fiber

[`nullity16_rees_fibers.py`](nullity16_rees_fibers.py) applies the one-pass normal-form reduction to the 126
four-Pfaffian coordinates of the eight rows that timed out above, then computes the Nakayama-reduced Rees special
fiber over `Q(i)` and modulo the split prime 32009 under both square roots of -1 (10754 and 21255). The retained
[`nullity16-rees-fibers-result.json`](nullity16-rees-fibers-result.json) certifies these survivor selections:

| Incidence family | Independent survivors | Coefficient monomials |
| --- | ---: | ---: |
| `E8bar->N+`, `E8bar->N-` | 103 of 126 | 3,741 |
| `W8->N+`, `W8->N-` | 124 of 126 | 2,589 |
| `X+->N+`, `X-->N-` | 69 of 126 | 727 |
| `X+->N-`, `X-->N+` | 69 of 126 | 731 |

Eight incidences complete, with the rational fiber and both modular fibers agreeing in component count, degree and
projective dimension:

| Incidence | Embedding rank | Special fiber |
| --- | ---: | --- |
| `B9->N+`, `B9->N-` | 3 | the plane `P^2` |
| `V->N+`, `V->N-` | 3 | the conic `y2^2 - y1*y3` in `P^2` |
| `VB->N+`, `VB->N-`, `Va+->N+`, `Va-->N-` | 1 | one point |

The generator-deletion mutation on `B9->N+` drops the first Nakayama generator (original coordinate 23) and changes
the fiber from degree 2 to degree 1, so the check detects a missing generator. The ten incidences from the nullity-8
sources `E8bar`, `Iso`, `W8`, `X+` and `X-` complete the Nakayama count and embedding and then reach the 300-second
timeout at `modular_rees_fiber`; the self-test admits exactly that stage for them. Every Singular call runs in a cgroup scope with a 16 GiB `MemoryMax`, no swap and a 300-second timeout, and the row
analyses run one at a time; the record's `execution_contract` binds these limits.

The record has `pass=false` because ten rows block. It certifies the survivor ranks, the eight fibers above, their
characteristic agreement and the detected mutation. It certifies no fiber for the ten blocked rows, no real fiber
and no attaching map. A completed modular fiber for a blocked row, a characteristic disagreement, a standard basis
point inside an embedding span, or a surviving mutation falsifies it.

## On the retained slice germ the real limit set at fourteen incidences is the whole holomorphic fiber

For every nonzero doubly pure `z`, the kernel of the bordered matrix is the Hermitian complement of `z` in
`ker C_z`: the partner-purity identities (`C_z` skew, `C_z z = 0`, hence `a z^T conjugate(z) = 0` and `a = 0`) leave
the equations `C_z u = 0` and `conjugate(z)^T u = 0`, and `conjugate(z)^T z > 0` gives
`ker C_z = C z (+) ker A(z, conjugate(z))`. The identity holds at every point, where the
[holomorphic-kernel record](holomorphic-kernel-lemma-result.json) verified it at 110 samples.

Three consequences follow at a boundary point `z_0` with `K_0 = ker C_(z_0) meet z_0^perp`.

1. **Inferred:** the map `P -> P meet z^perp` on planes through `z` is continuous in `(z, P)`, and every limit of
   `ker C_z` along `z -> z_0` contains `z_0`. The limits of the bordered kernel are therefore the planes
   `P meet z_0^perp` for `P` a limit of the holomorphic kernel, and `P -> P meet z_0^perp` identifies the 5-planes of
   `ker C_(z_0)` through `z_0` with `Gr(4, K_0)`.
2. **Inferred:** the five source closures are complex-algebraic subvarieties cut out by holomorphic polynomials in
   `z` alone (`strata_regularity.py`, the generators of `W8`, `Ehat`, `Iso`, `Xp` and `Xm`), each named source is
   the dense locally closed orbit in its closure, and the doubly pure real locus is all of `C^15`. The graph of
   `z -> ker C_z` over the source germ is therefore a complex constructible set, whose Zariski closure equals its
   closure in the classical topology (Mumford, The Red Book of Varieties and Schemes, second expanded edition,
   section I.10, Corollary 1 of Theorem 1, page 60: a constructible subset of a variety has the same closure in
   both topologies; the statement was read in the reading copy with sha256
   `28a2ca3ac335162ce26faa3f6e8a081a548e82dc7e8426e8f2b81bd626d2f00b`), so
   every point of the computed fiber lies in the Euclidean closure of the graph. The graph is also a real
   semialgebraic set, and the curve selection lemma
   ([Basu and Roy, Theorem 1](../../notes/1803.00505.md)) gives a continuous semialgebraic path that starts at the
   fiber point and lies in the graph for positive parameter. Its `z` component is an arc of real A_5 points in the
   source, and the kernel along it converges to the fiber point. Every point of the holomorphic fiber is a real
   limit on the slice germ.
3. **Inferred:** a limit along any arc in the same slice germ lies in the closed graph fiber, so on that germ the
   fiber excludes every other plane.

[`real_limit_sets.py`](real_limit_sets.py) verifies the identities symbolically, checks the splitting exactly at
`z = e_1 + i e_2` (kernel dimension 7, Hermitian complement 6), and collects the fourteen computed fibers in
[`real-limit-sets-result.json`](real-limit-sets-result.json). On all 29 retained arcs of these incidences the
holomorphic limit equals the retained bordered limit plus the boundary line. The record's `pass` covers these
computed checks; the three consequences are deductions from them and the two cited theorems. On the retained
transverse slice germ at each selected basepoint, the real limit set in `Gr(4, K_0)` is:

| Incidence | Real limit set on the slice germ: projective dimension, degree, components |
| --- | --- |
| E8-bar to `B9` | 1, 2, 1 |
| E8-bar to `V` | 2, 2, 2 |
| E8-bar to `V^a_+`, E8-bar to `V^a_-` | 2, 2, 2 (two disjoint planes) |
| `Iso` to `B9` | 1, 1, 1 |
| `Iso` to `VB` | 3, 1, 1 (a `P^3`) |
| `W8` to `B9` | 2, 1, 1 |
| `W8` to `VB` | 4, 1, 1 (a `P^4`) |
| `X_+` to `B9`, `X_-` to `B9` | 0, 1, 1 (the canonical plane) |
| `X_+` to `VB`, `X_-` to `VB` | 2, 1, 1 (a `P^2`) |
| `X_+` to `V^a_+`, `X_-` to `V^a_-` | 2, 2, 2 |

The first plane of E8-bar to `V^a_+` and to `V^a_-` is a real limit by consequence 2, and no arc of the two fiber
records reaches it; the [sheet record below](#each-e8-bar-sheet-at-va-carries-one-fiber-plane-and-an-exact-arc-reaches-the-first)
supplies an exact arc. Each fiber is computed on the retained
transverse slice at the selected path-supported basepoint. The record does not cover E8-bar to `VB`, whose fiber is
the open Rees elimination; the variation of a fiber along its boundary orbit; or the exclusion of limits along arcs
that leave the slice, which holds where the boundary orbit carries a local product structure that acts on `ker C_z`.
The [equivariance record below](#g_2-and-scaling-act-on-the-holomorphic-kernel-and-the-boost-does-not) gives the
that structure at the basepoints on `B9`, `V^a_+`, `V^a_-`, `N+` and `N-` by an exact rank check and the inverse
function theorem, so the exclusion holds there; on `V` and `VB` it stays open.

The falsifier is a failed identity; a failed Hermitian splitting at an exact point; a retained arc whose holomorphic
limit differs from its bordered limit plus the boundary line; a source stratum whose equations involve
`conjugate(z)`; or a fiber invariant on which the two characteristics disagree. Replacing the Hermitian pairing by
the bilinear pairing `z^T u` at the isotropic point `e_1 + i e_2` puts `z` in its own complement, and the splitting
fails. The `--out` run took 1.5 seconds wall time (one process) and 77,448 KiB peak resident memory. Evidence:
[`real_limit_sets.py`](real_limit_sets.py), [`real-limit-sets-result.json`](real-limit-sets-result.json), and the
[ledger](ledger.md#ledger-rows).

## The same identification gives eight real limit sets into nullity 16

The deduction of the previous section uses only the kernel identity, the holomorphic source closures and the two
cited theorems, so it applies at a nullity-16 boundary point `z_0`, where `ker C_(z_0)` has dimension 9 and
`K_0 = ker C_(z_0) meet z_0^perp` has dimension 8. The limits of the bordered kernel of a nullity-12 source are the
planes `P meet z_0^perp` for `P` a limit of the 7-plane `ker C_z`, in `Gr(6, K_0)`. The closures of `B9`, `V`, `VB`,
`V^a_+` and `V^a_-` are cut out by holomorphic polynomials in `z` (`strata_regularity.py`). **Inferred:** on the
retained slice germ at the census-supported `N+` or `N-` basepoint, the real limit set of each of the eight
incidences with a completed Rees fiber is that whole fiber:

| Incidence | Real limit set on the slice germ: projective dimension, degree, components |
| --- | --- |
| `B9` to `N+`, `B9` to `N-` | 2, 1, 1 (a `P^2`) |
| `V` to `N+`, `V` to `N-` | 1, 2, 1 (the conic `y2^2 - y1*y3`) |
| `VB` to `N+`, `VB` to `N-` | 0, 1, 1 (one point) |
| `V^a_+` to `N+`, `V^a_-` to `N-` | 0, 1, 1 (one point) |

The four one-point rows carry a canonical limiting six-plane on the slice germ. No retained arc ends at these
basepoints, so no arc comparison enters, and the ten incidences from the nullity-8 sources (`E8bar`, `Iso`, `W8`,
`X+`, `X-` into `N+` and `N-`) have no fiber in the nullity-16 Rees record; the
[next section](#the-ten-blocked-fibers-into-nullity-16-are-the-fiber-cones-of-the-exceptional-fiber-record)
imports their fibers from the exceptional-fiber record. The boundaries of the previous section hold
here as stated for the slice germ; the
[equivariance record below](#g_2-and-scaling-act-on-the-holomorphic-kernel-and-the-boost-does-not) removes the
last two at the `N+` and `N-` basepoints, where the limits along paths that leave the slice are limits along the
slice germ and the fiber of holomorphic kernel limits `P` is transported along the orbit by `G_2(C) x C^*`; the
bordered-kernel limits at `g z_0` are the planes `g P meet (g z_0)^perp`. A characteristic disagreement on one of
the eight fibers, a source closure with an equation in
`conjugate(z)`, or an exact real arc in a slice germ with a limit outside the listed fiber falsifies a row.
Evidence: the `nullity_16` block of [`real-limit-sets-result.json`](real-limit-sets-result.json),
[`nullity16-rees-fibers-result.json`](nullity16-rees-fibers-result.json), and the [ledger](ledger.md#ledger-rows).

## The ten blocked fibers into nullity 16 are the fiber cones of the exceptional-fiber record

The special fiber of the Rees algebra of the Nakayama generator ideal `(G)` on the germ `V(J)` is `Proj F`,
`F = sum_d (G)^d / m (G)^d`. That graded ring is the fiber cone `F(I)` which
[`../a5-exceptional-fibers`](../a5-exceptional-fibers/README.md) determines degree by degree, by rank computations
and arc families, from headers that [`fiber_inputs.py`](fiber_inputs.py) emits from the phase-one script of
`nullity16_rees_fibers.py`. The elimination that reaches the 300-second limit and the degree-by-degree record
therefore compute one object from one `J` and one `G`. [`nullity8_fiber_import.py`](nullity8_fiber_import.py)
regenerates the header of each of the ten blocked incidences and of `E8bar->VB` at the cells
`(32009, i = 10754)`, `(32009, i = 21255)` and `(32029, i = 9115)` and writes
[`nullity8-fiber-import-result.json`](nullity8-fiber-import-result.json). **Observed:** 31 of 31 regenerated
headers equal the retained file byte for byte; the selected Pfaffian coordinates are the same, in the same order, at
every cell and equal the chosen coordinates of the nullity-16 record; the generator count equals that record's Nakayama count and
embedding rank. The header regenerated at `i = 21255` differs from the retained header at `i = 10754` at all nine
incidences that have both, so the comparison detects the conjugate embedding. The generation takes 74 seconds and
124 MiB of resident memory on twelve cores, against the eliminations the exceptional-fiber ledger records as
exhausted (`A5-042`, `A5-048`, `A5-070`, `A5-071`, `A5-328`).

| Incidences | Generators | Fiber `V_+(K2)`: projective dimension, degree, reduced components | `F = k[y]/K2` decided | Characteristic 0 |
| --- | ---: | --- | --- | --- |
| `X+->N-`, `X-->N+` | 3 | 2, 1: the plane `P^2`, `K2 = 0` | every degree at 32009 and 32029 (`A5-001`) | decided: `Q(i)[y1, y2, y3]` (`A5-270`) |
| `X+->N+`, `X-->N-` | 15 | 3, 12: one threefold; the scheme has nilpotents `y1`, `y5`, `y6` | every degree (`A5-304`) | decided: 69 quadrics over `Q(i)` reducing to `K2` (`A5-305`) |
| `Iso->N+`, `Iso->N-` | 17 | 4, 23: one geometrically prime fourfold, Cohen-Macaulay | every degree (`A5-007`, `A5-067`) | header slice open: dimension at least 5 and the 68 quadrics (`A5-293`, `A5-294`); weight slice decided: `Q(i)[y]/K` (`A5-446`, `A5-475`) |
| `W8->N+`, `W8->N-` | 24 | 5, 50: two fivefolds of degrees 20 and 30, Cohen-Macaulay | every degree (`A5-008`, `A5-066`) | header slice open: dimension at least 6 (`A5-293`); weight slice decided: `Q(i)[y]/K` (`A5-448`, `A5-475`) |
| `E8bar->N+`, `E8bar->N-` | 21 | 4, 11: a fourfold of degree 11 and a threefold of degree 4 | degrees 1 to 7 (`A5-009`, `A5-335`, `A5-339`) | header slice open: lower bounds on `h_d` for `d` at most 7 (`A5-346`); weight slice decided: `Q(i)[y]/K` in every degree (`A5-457`, `A5-507`) |
| `E8bar->VB` | 10 | 3, 7: threefolds of degrees 3 and 4, Cohen-Macaulay | every degree (`A5-005`) | open: the 21 quadrics at 32029 (`A5-315`) |

The record binds, for each row, the Hilbert and Cohen-Macaulay rows of `k2-hilbert.jsonl` and `k2-cm.jsonl` and the
status of each deciding ledger row; a status that changes in the ledger fails the record until it is regenerated.
The results on the `N+` header pass to the `N-` header by the sign automorphism `phi(a, b) = (a, -b)` (`A5-013`).
`X+->N+` has no retained `K2` at 32009.

**Inferred:** the limiting kernel planes form the fiber itself. The nullity-16 record expresses all 126 principal
four-Pfaffians of the rank-four Schur form, the Pluecker coordinates of the limiting plane, as a constant matrix
applied to the selected generators modulo `m (G)`, of rank equal to the generator count over `Q(i)` and modulo
32009. The map from `Proj F` to the Grassmannian is therefore the restriction of a linear embedding of
`P^(g - 1)` into `P^125`: it is injective on the whole fiber and its image is `V_+` of the defining ideal of `F`
in those linear coordinates. The sampled kernel-limit records of the exceptional-fiber track (`A5-272` to
`A5-275`, `A5-292`, `A5-296`) are instances.

### The polynomial-ring computation equals the fiber cone of the local ring

The cited sources define the fiber cone for an ideal of a Noetherian local ring, and the scripts compute in the
polynomial ring `P = k[s]` with `m = (s_1, ..., s_9)`, `A = P / J` and `I = (G) A`. The two agree for three
reasons, none of which needs a grading with positive weights.

- **Each graded piece is already local.** `M_d = I^d / m I^d` is a finitely generated `A`-module that `m`
  annihilates, so it is a vector space over the field `A / m = k`, every element of `A` outside `m` acts on it as
  a nonzero scalar, and `M_d -> (M_d)_m` is an isomorphism. Localization is exact, so
  `(M_d)_m = I^d A_m / m I^d A_m`, the degree-`d` piece of the fiber cone of `I A_m`. The same holds for the
  relation spaces: a form `f` of degree `d` in `k[y]` is a relation exactly when `f(G)` lies in `J + m (G)^d`,
  and that membership in `P` is equivalent to the one in `P_m`.
- **Components away from the origin drop out.** The Rees scripts replace `J` by the intersection of its minimal
  primes through the origin. A finite intersection commutes with localization and a prime outside `m` generates
  the unit ideal of `P_m`, so the local ring is that of the reduced germ `V(J)` at the origin, the object of this
  section.
- **The weight truncation is exact on homogeneous input.** The scripts decide `f(G) in J + m (G)^d` after adding
  the monomials of slice weight above the weight of `f(G)`. `J`, the generators `G` and `m` are generated by
  elements homogeneous for the slice weight (the scripts print `INHOMOGENEOUS` for a Pfaffian that is not, and
  the exponent differences of the rulebook's engine review cover `J` for `E8bar` at `N-`), so `J + m (G)^d` is a
  homogeneous ideal, and adding a homogeneous ideal generated in higher weights leaves its pieces of lower weight
  unchanged. The slice variable of weight 0 is allowed here, since the argument compares pieces of one weight and
  never needs them to have finite dimension.

The Rees scripts take the other route to the same ring: they compute the Rees ideal of `I` over `A` by
saturation at the pivot generator and set `s = 0`, which is `R(I) tensor A / m`, the sum of the `M_d` above.
The weight 0 of one slice variable matters only for the saturation certificate of those scripts
([run rulebook](../../runbooks/run-rulebook.md), "Rees special fibers on the weight slice at N-").

### Real limit sets of the ten incidences

The deduction of the two previous sections applies with `ker C_z` of dimension 5 inside the 9-dimensional
`ker C_(z_0)`: the limits of the bordered kernel are the planes `P meet z_0^perp` in `Gr(4, K_0)`, `K_0` of
dimension 8, for `P` in the closed-graph fiber, and the
[equivariance record](#g_2-and-scaling-act-on-the-holomorphic-kernel-and-the-boost-does-not) makes the limits
along every sequence in the source stratum the limits along the slice germ at the `N+` and `N-` basepoints. The
closed-graph fiber is the set of complex points of `Proj` of the fiber cone over `Q(i)`. **Inferred:** for
`X+->N-` and `X-->N+` the real limit set is the complex plane `P^2`, and for `X+->N+` and `X-->N-` it is the set
of complex points of the degree-12 threefold cut out by the 69 quadrics of `A5-305`; both statements rest on the
closure theorem cited above (Corollary 1 of section I.10 of the Red Book). For `Iso`, `W8` and `E8bar` the same deduction identifies
the real limit set with the complex points of the characteristic-0 fiber, and that fiber is determined modulo
32009 and 32029, and over `Q(i)` as far as the
[weight-slice record](#on-a-torus-weight-slice-the-quadrics-of-all-ten-fiber-cones-are-computed-over-qi) reaches:
the whole fiber cone of `Iso->N+` and `Iso->N-` (`A5-446`), the quadrics, Hilbert numerator and minimal primes of
the quadric ideal for `W8` and `E8bar` (`A5-421`) with its radicality (`A5-447`), `h_1` to `h_7` of `E8bar`
(`A5-423`), the whole fiber cone of `W8->N+` and `W8->N-` by one arc family in each component (`A5-448`), and,
conditional on `A5-421` and the slice premise of `A5-423`, the complex point set of the `E8bar` fiber, the union of
both components of its quadric scheme after a complex-linear change of generators
([arc record](../a5-char0-transfer/README.md#both-components-of-the-e8-bar-quadric-scheme-lie-in-the-fiber-over-qi-ledger-a5-425),
`A5-425`). Every incidence of `A5-418` is thereby decided as a set of points under those conditions; open on the
header slices, the scheme structure of the `E8bar` fiber is `S / K2` in every degree at 32009 and 32029 (`A5-559`,
which settles `A5-009`), and `A5-449` shows it is not reduced. On the weight slice the three fiber cones are `S / K` as schemes without the slice premise (`A5-457`,
`A5-475`), and `A5-507` describes the `E8bar` fiber.

Evidence: [`nullity8-fiber-import-result.json`](nullity8-fiber-import-result.json),
[`nullity16-rees-fibers-result.json`](nullity16-rees-fibers-result.json), the header receipts under
[`../a5-exceptional-fibers/working/build/inputs`](../a5-exceptional-fibers/working/build/inputs), and the
[ledger](ledger.md#ledger-rows). A regenerated header that differs from its retained file, a selection that differs
from the nullity-16 record, a changed Hilbert row or deciding status, a generator of the defining ideal of the
`E8bar` fiber cone in degree 8 or above, or a fiber cone over `Q(i)` whose reduction differs from `K2` falsifies
the corresponding statement.

## Each E8-bar sheet at Va carries one fiber plane, and an exact arc reaches the first

[`sheet_fiber_planes.py`](sheet_fiber_planes.py) decomposes the reduced slice germ of E8-bar at the `V^a_+` and
`V^a_-` basepoints into its two prime sheets (dimension 4 each; their intersection is the germ ideal) and computes
the special fiber of each sheet by the recipe of the Nakayama record, over `Q(i)` and modulo 32003. Each sheet gives
exactly one of the two fiber planes: the sheet `t6 = t7, t4 = -t5, t1 = t3, t2^2 + t8^2 + 2 t2 = 0` at `V^a_+`
(with `t1 = -t3` at `V^a_-`) gives `{y1 = y2 = y6 = 0}`, the plane no arc of the fiber records reached, and the
other sheet gives `{y3 = y4 = y5 = 0}`.

The line `t = (1, 0, 1, -2, 2, 3, 3, 0) u` at `V^a_+`, and `t = (1, 0, -1, -2, 2, 3, 3, 0) u` at `V^a_-`, lies on
the first sheet: the sheet, germ and closure generators vanish identically in `u`, `rank C_z` is 8 at `u = 0` and 10
at `u = 1, 2, 3`, and the 21 Schur coordinates vanish to order one with leading vector equal to the embedded point
`[0 : 0 : 2i : -10 : 2 : 0]` (respectively `[0 : 0 : -10i : 2 : -2 : 0]`) of the first plane. That line
lies in the closure of `X+` (respectively `X-`), a lower stratum of nullity 8 inside the E8-bar closure: rank 10
holds on E8-bar, `X+` and `X-` alike, and every generator of the `X+` closure vanishes on the line. The sheet's
conic `t2^2 + t8^2 + 2 t2 = 0` admits no other line through the origin, so the arc in the open orbit is curved:
`t2 = -2 u^2 / (1 + u^2)`, `t8 = -2 u / (1 + u^2)` with the same coefficients elsewhere. On it the E8-bar closure,
germ and sheet generators vanish identically, each of the nine closures strictly inside the E8-bar closure (`X+`,
`X-`, `B9`, `V`, `VB`, `V^a_+`, `V^a_-`, `N+`, `N-`) keeps a nonvanishing generator, `rank C_z` is 8 at `u = 0` and
10 at `u = 1, 2, 3`, and the leading vector is the same plane point. The first plane is therefore reached by an
exact arc in the open E8-bar source and by an exact arc in `X+` or `X-`. One arc witnesses one point of each plane;
the realization of the remaining points rests on the previous section. Adding 1 to the `t5` coefficient of the conic
arc leaves a sheet generator nonzero, and the check fails. A sheet whose fiber meets both planes, an arc generator
that does not vanish, a lower closure that contains the conic arc, or a leading vector outside the first plane
falsifies the record. The replay takes 1.6 seconds wall time and 4.2 CPU seconds with the default worker pool on
the 12-core build host. Evidence: [`sheet-fiber-planes-result.json`](sheet-fiber-planes-result.json) and the
[ledger](ledger.md#ledger-rows).

## G_2 and scaling act on the holomorphic kernel, and the boost does not

[`kernel_equivariance.py`](kernel_equivariance.py) tests which symmetries of the strata act on `ker C_z`. In original
coordinates the `G_2` automorphism `g` of the census, a product of three unipotent automorphisms with trace 12 and
so not itself unipotent, satisfies `g^T g = I` and
`C_(g z) = g^(-T) C_z g^(-1)` on the 15 basis directions, hence for every `z` by linearity, and
`ker C_(g z) = g ker C_z` at the twelve canonical points. The boost `b` (`c = 5/4`, `s = 3/4`) preserves each
nullity and fails the congruence for the four candidate matrices tested; `b ker C_z` differs from `ker C_(b z)` at
`B9`, `V`, `VB`, E8-bar, `X+` and `X-`, with the smallest witness at `VB` (two 7-planes meeting in dimension 6).

The linear system for an infinitesimal congruence, `C_(X e_k) + R^T C_k + C_k R = 0` in `(X, R)`, has a
15-dimensional solution space whose `X` projection holds the 14 `G_2` derivations and the scaling and excludes the
boost generator. **Inferred:** no rational one-parameter family of congruences through the identity exists for
the boost group, since its derivative would be a solution of that system; a congruence for a single boost element
outside the four candidates tested is not excluded. At each canonical point the tangent span of
`G_2` and the scaling has the dimension of the orbit, except at `V` (7 against 8), `VB` (6 against 7) and E8-bar
(10 against 11), where the boost generator supplies the missing direction.

The group `G_2(C) x C^*` acts on the kernel bundle. For each of the 14 `G_2` derivations `X` in original coordinates
the pair `(X, R) = (X, X)` solves the infinitesimal system exactly and `X` is skew, so
`F(t) = exp(tX)^T C_(exp(tX) z) exp(tX)` has derivative zero and `exp(tX)` satisfies the congruence with `rho = g`
for every `t`. **Inferred:** the exponentials generate the connected group `G_2(C)` and the congruence is closed
under products, so `ker C_(g z) = g ker C_z` for every `g` in `G_2(C)` and every `z`; the scaling has lift
`R = -I/2` and fixes each kernel. The solution space and its `X` projection both have dimension 15, so each lift
is unique. Replacing a lift by its negative leaves a nonzero residual for all 15 generators.

At the retained basepoint of each of the 33 incidences the record compares the tangent span of `g_2` and the scaling
with the boundary orbit and with the slice. At the 27 basepoints on `B9`, `V^a_+`, `V^a_-`, `N+` and `N-` the
tangent span has the orbit dimension and spans `C^15` together with the slice. **Inferred:** the map
`(xi, s) -> exp(xi) s`, from a complement of the stabilizer algebra times the slice, is then a local biholomorphism
at the basepoint `z_0` by the inverse function theorem, so every `z` near `z_0` is `g(z) s(z)` with `g(z)` tending
to the identity and `s(z)` in the slice. The source strata are invariant under the group, so `s(z)` stays in the
source slice germ and `ker C_z = g(z) ker C_(s(z))`. The limits of `ker C_z` along any sequence or continuous path
in the source tending to `z_0` are therefore limits along the slice germ (the fiber over `z_0` of the closed graph
equals that of its restriction to the slice), and the fiber of holomorphic kernel limits over `g z_0` is `g`
applied to the fiber over `z_0`. The bordered-kernel limits over `g z_0` are the planes `g P meet (g z_0)^perp` for `P` in the fiber over `z_0`: `g` is
complex orthogonal and need not be unitary, so it does not carry `P meet z_0^perp` to that plane. Hence
at those basepoints the closed-graph fibers of the two sections above are the limit sets over all approaches;
their identification with the limits along real arcs keeps the condition of those sections,
and they are transported along the whole boundary orbit by the group: `G_2(C) x C^*` is a direct factor of the
connected group `G_2(C) x SO(2, C) x C^*` whose orbit is the boundary orbit, so its tangent rank is constant along
that orbit, its orbits there are open, and a connected set holds only one of them. At the 6 basepoints on `V` and `VB` the tangent
span is one short of the orbit (7 against 8, 6 against 7) and reaches rank 14 with the slice; there the kernel can
vary along the boost direction, and the variation of the fiber is open.
Using the split-coordinate matrix in place of `g` leaves 1,458 nonzero residual entries. A nonzero residual for
`g`, a kernel that `g` fails to transport, or the boost generator inside the `X` projection falsifies the record.
The replay of commit `542a51836` takes 8.2 seconds wall time and 51 CPU seconds (Python 3.14.7, python-flint 0.9.0,
12 workers) on the 12-core build
host. Evidence:
[`kernel-equivariance-result.json`](kernel-equivariance-result.json) and the [ledger](ledger.md#ledger-rows).

**Computed (`A5-453`):** [`g2_derivation_tables.py`](g2_derivation_tables.py) writes each of the 14 derivations as
its images of the basis units `e_0, ..., e_15` of the sedenions
([g2-derivation-tables.json](g2-derivation-tables.json)). Every entry is a Gaussian integer, each table has 8
nonzero entries, `D(e_0) = 0`, the matrix is skew, the 14 tables are independent over `Q(i)`, and the Leibniz
rule `D(e_a e_b) = D(e_a) e_b + e_a D(e_b)` holds on all 256 pairs of basis units for the product of
`gororoba_quantum/cd_core.py`. Both sides are bilinear, so each table is a derivation of the sedenions over every
commutative ring that contains a square root of -1. Six tables are real and eight are not. Without the phase map
of the original coordinates, eleven of the 14 split-coordinate matrices (those of the eight tables that are not
real and of three of the real six) fail the rule on 96 pairs each; that and the identity map are the negative
controls. Check the record with
`"$PYTHON" docs/evidence/a5-kernel-attachments/g2_derivation_tables.py --check` (1 second).

## A composed limit through a nullity-12 stratum lies in a linear section of the nullity-16 fiber

Every row into `N+`, and every row into `N-`, uses one basepoint `z_0`, one slice and one frame of the
9-dimensional `ker C_(z_0)`, so the fibers of all sources at that basepoint live in one space. A nullity-12
stratum `M` has the rank-two Schur form `S` and the limiting 7-plane `Q = ker S_0`; a nullity-8 source has the
rank-four form `T`, the limiting 5-plane `P = ker T_0`, and the Pfaffian vector `pi` of `T`. A limit of 5-planes
taken first at points `w` of `M` and then along `w -> z_0` lies in the limit of `ker C_w`, so a composed limit
through `M` is a plane `P` inside some `Q`. With `S_0 = alpha ^ beta` the containment reads
`(iota_v S_0) ^ pi = 0` for every `v`, which is linear in the fiber coordinates `y` of the source for a fixed
point `m` of the fiber of `M`. [`composed_limit_sections.py`](composed_limit_sections.py) evaluates that linear
section of `V_+(K2)` from the two embedding matrices of the nullity-16 record and the retained quadrics, modulo
32009 and 32029, and writes [`composed-limit-sections-result.json`](composed-limit-sections-result.json): 41
chains, 136 sections, 2 seconds. Each K2 relation file is bound to the canonical header it is written
against: the K2 digest of `k2-hilbert.jsonl` is certified by a degree-2 receipt (or, for `E8bar->N+` at 32009, by
the sign-isomorphism witness from `E8bar->N-`) whose `input_sha256` is the digest of the regenerated header of
[`nullity8-fiber-import-result.json`](nullity8-fiber-import-result.json) and whose `generator_order_sha256` is the
digest of a `gens.txt` that lists the header's G ideal in the header's order (`k2_bindings` in the record, 11
source and prime pairs). **Observed:** the sections agree between the primes for the 19 source and stratum pairs
that both primes carry. The three pairs of `X+->N+` (through `B9`, `VB` and `V^a_+`) exist at 32029 only, since no K2
file of `X+->N+` is retained at 32009 (the sign map carries `X-->N-` there); the record marks those chains
`single_prime_excluded_from_agreement` and leaves them out of the agreement. Each value below holds at every prime
that carries the pair:

| Source | Through `VB` (one `Q`) | Through `V^a_+` or `V^a_-` (one `Q`) | Through `B9` at a point off the `VB` form | Through `V` at a point off the `VB` form |
| --- | --- | --- | --- | --- |
| `X` opposite sign (`P^2`) | the whole `P^2`, no condition | no such chain | a line | no such chain |
| `X` same sign (threefold of degree 12) | a plane | a plane with section degree 2 | two lines | no such chain |
| `Iso` (fourfold of degree 23) | a `P^3` with section degree 2 | no such chain | a plane and a `P^3` | no such chain |
| `W8` (fivefolds of degrees 20 and 30) | a `P^4` with section degree 2 | no such chain | a `P^3` and a `P^4` | no such chain |
| `E8bar` (fourfold of degree 11, threefold of degree 4) | threefolds of degrees 3 and 4 | a plane with section degree 2 | a plane and a quadric surface | a plane with section degree 2 |

The `E8bar` sections are sections of `V_+(K2)`, which is the special fiber only given `F(I) = k[y]/K2` in degrees
8 and above (`A5-009`, `survives`); a Hilbert function that agrees through degree 7 does not fix the fiber.

The section through `VB` has the reduced components of the fiber of the same source over `VB`, computed
independently at a `VB` basepoint: `P^2`, `P^3` and `P^4` (the Nakayama record) and the cubic and quartic
threefolds of `E8bar->VB` (`A5-005`). The section through `V^a_+` or `V^a_-` is one plane of degree 2 where the
fiber over that stratum is two disjoint planes. The third generator of `B9->N` and of `V->N` is the form of `VB`,
and at that point of either fiber the section is the section through `VB`. The containment equations vanish on
an exact plane inside a 7-plane and have 1,000 and 1,112 nonzero coefficients on a plane sharing one covector
and on a transverse plane.

**Inferred:** a composed limit through `M` lies in the section of some point `m`.

`hypothesis:` through `VB` the composed limit set is the whole reduced section. Computed: the section and the
fiber of the source over `VB` have equal dimension, degree and component count at the retained `VB` basepoint
(and, for `Iso`, `W8`, `X+` and `X-`, at the three sampled boosts below). Missing: a flat family of the fibers over
the points of `VB` near `z_0` whose special fiber specializes componentwise, so that the limit of the fibers is a
closed subscheme of the section with the same dimension and degree; constant nearby dimension and total degree do not
supply it. The inference is plausible for the irreducible linear `Iso`, `W8` and `X` sections. For `E8bar` the
degree-3 and degree-4 components need separate tracking, since equal total degree 7 admits a collision of components
or a multiplicity. The group action transports the fiber along six of the seven orbit directions of `VB`, and the
boost record below samples the seventh for `Iso`, `W8`, `X+` and `X-`. A flat relative Rees or Grassmannian family
over `VB`, or an exact one-parameter limit, decides it.

Through `V^a_+` and `V^a_-` the two planes of the fiber have one
limit plane. The record does not decide which planes of a section through `B9` or `V` are composed limits: there
the fiber of the source over the middle stratum is smaller than the section (one point for `X`, a line for
`Iso`, a plane for `W8` and a conic for `E8bar` over `B9`), and the missing datum is the limit of that fiber
along `w -> z_0`. A section through `VB` whose reduced components differ from the fiber over `VB`, or a section
that differs between the primes at a pair both primes carry, falsifies the observation.

## Along the boost the four whole-space fibers into VB keep their shape at three sampled basepoints

At a basepoint on `VB` the orbit of `G_2(C) x C^*` has dimension 6 in the 7-dimensional boundary orbit, and the
missing direction is the boost `u -> c u + s v`, `v -> s u + c v` with `c^2 - s^2 = 1`, which preserves every
stratum and has no lift to the kernel (the section above). [`boost_fiber_variation.py`](boost_fiber_variation.py)
moves the retained `VB` basepoint of `Iso->VB`, `W8->VB`, `X+->VB` and `X-->VB` by the boosts
`(c, s) = (5/4, 3/4)`, `(5/3, 4/3)` and `(13/12, -5/12)`, keeps the retained slice columns, and recomputes the
Nakayama-reduced Rees special fiber over `Q(i)` and modulo 32003; the record is
[`boost-fiber-variation-result.json`](boost-fiber-variation-result.json). **Observed:** at all sixteen basepoints
(the retained one and three moved ones per incidence) the moved point lies on the `VB` orbit, the slice is
complementary to it (rank 15 with the orbit tangent space), the germ keeps its dimension, and the special fiber
is the whole projective space of the generators in both characteristics: `P^3` for `Iso`, `P^4` for `W8`, `P^2`
for `X+` and `X-`, with embedding rank equal to the generator count. The selected Pfaffian coordinates are the
same at every basepoint for `Iso`, `X+` and `X-`; for `W8` they are `8, 12, 16, 17, 18` at the retained basepoint
and `3, 8, 12, 17, 18` at each moved one, so the retained `W8` basepoint is special for the selection and not for
the fiber. A slice with one column removed has rank 14 and fails the check. The generation takes 45 seconds and
204 MiB.

The record samples the boost orbit. It compares no limiting plane between basepoints, so it does not decide
whether the family of fibers over the boost orbit is a product; it covers neither `E8bar->VB`, whose fiber at the
retained basepoint is the cubic and quartic threefold pair of the import table above and whose quadric scheme the
[next section](#along-the-boost-the-quadric-schemes-of-e8bar-vb-at-four-sampled-basepoints-are-projectively-equivalent)
samples, nor `E8bar->V`, where the
Nakayama route ran 31 minutes at the retained basepoint without output and was stopped. A sampled basepoint whose
fiber is a proper subvariety, or whose slice is not complementary, falsifies the observation.

## Along the boost the quadric schemes of E8bar->VB at four sampled basepoints are projectively equivalent

[`boost_e8_vb_quadrics.py`](boost_e8_vb_quadrics.py) samples the boost for `E8bar->VB`, which the section above
leaves out, through the relations of low degree of its fiber cone; the record is
[`boost-e8-vb-quadrics-result.json`](boost-e8-vb-quadrics-result.json). At the retained `VB` basepoint and at the
boosts `(5/4, 3/4)`, `(5/3, 4/3)` and `(13/12, -5/12)` of it the script keeps the retained slice columns, emits the
presolved slice ideal and the Nakayama generators by the phase-one script of the nullity-16 Rees record, and
computes the degree-2 relations `{q : q(G) in J + m I^2}` modulo 32029 with `i = 9115`.

**Observed (`A5-428`):** at all four basepoints the moved point lies on the `VB` orbit with a complementary slice
(rank 15), and the fiber cone has 10 generators and 21 quadrics whose ideal has dimension 4, multiplicity 7, first
Hilbert numerator `1, 0, -21, 70, -105, 84, -35, 6`, is saturated and radical, has two minimal primes of dimension
4 and degrees 3 and 4, and has a linear symmetry algebra of dimension 15. At the retained basepoint the echelon
form of the relations equals the retained `K2` of the exceptional-fiber record. The four computations read four
different inputs (the digest of the moved point, the Schur coordinates and the slice columns differs at each).
At the boost `(5/4, 3/4)` the degree-3 relations number 140 of 220 products, so
`h_3 = 80`, the value of the quadric ring.

Three scalars `a`, `b`, `d` are read from each echelon basis. The linear spans
of the two components are cut out by `y7, y3, y4 + y6` and by `y10 + a y1, y9 + b y5, y8 + b y2, y6 - y4 + d y1`;
the substitution `y = M w` that takes those seven forms to `w1, w2, w3` and `w4 - (d/2) w7, w5, w6, w7`, and
`y1, y2, y5` to `w8, w9, w10`, is invertible, and after it the four quadric ideals have the same reduced echelon
basis. So `M_k M_0^{-1}` carries the quadric ideal at basepoint `k` onto the one at the retained basepoint: the four
quadric schemes are projectively equivalent over `F_32029`, by explicit matrices. The frame of the retained
basepoint, applied at each moved basepoint, gives a different ideal: the control shows that each moved quadric ideal differs from the retained one, so the
equivalence is not the identity.

**Inferred, modulo 32029:** the fiber of `E8bar` over each sampled point lies in one quadric scheme up to a linear
change of the 10 generators, and at `(5/4, 3/4)` the fiber cone agrees with the quadric ring through degree 3.
`hypothesis:` the family of fibers of `E8bar` over the boost orbit is constant up to projective equivalence, in
characteristic 0 as well. The record compares the quadric schemes at four sampled points in one characteristic; it
compares no limiting plane and decides the fiber cone above degree 3 at no moved point. An invariant that differs
at a rational boost, a degree-3 count other than 140, or a sampled basepoint whose adapted frame fails to carry
its quadric ideal onto the common one falsifies the observation; a sampled boost whose quadric scheme is
inequivalent to the retained one, or a fiber that leaves its quadric scheme in a higher degree at one basepoint
and not at another, falsifies the hypothesis.

The replay takes 19 minutes 51 seconds of wall time, 1,083 CPU seconds and 0.33 GiB on two workers under an 8 GiB
memory scope (Python 3.14.9, python-flint 0.9.0, Singular 4.4.1) on the build host; each degree-2 basepoint takes
12 seconds and the degree-3 count 18 minutes. Evidence:
[`boost-e8-vb-quadrics-result.json`](boost-e8-vb-quadrics-result.json) and the [ledger](ledger.md#ledger-rows).

## On a torus weight slice the quadrics of all ten fiber cones are computed over Q(i)

At the `N+` or `N-` basepoint `z_0` the stabilizer in `g_2` + scaling + boost contains a two-dimensional torus
that acts on `ker C_(z_0)`. [`weight_slice_fiber_relations.py`](weight_slice_fiber_relations.py) takes the
nine-dimensional normal slice along joint eigenvectors of that torus and writes the Schur form in a frame of torus
eigenvectors. **Computed:** the 126 principal 4-Pfaffians are then homogeneous for the weight
`(1, 0, 3, 2, 2, 1, 4, 4, 3)` on the slice coordinates. The germ ideal `J` of a source closure is replaced by the
intersection of its minimal primes through the origin, and the Nakayama generators `G`, their products and the
relations `{q : q(G) in J + m I^2}` come from standard bases truncated above the largest weight present. **Inferred:**
the truncation changes no normal form of a product, because every ideal involved is graded by the weight and the
added monomials lie above the largest product weight; and membership in the polynomial ring equals membership in
the local ring, because the class of `q(G)` modulo `J + m P` is killed by the maximal ideal, so the local units
`det B`, `1 + i s_2` and `1 - s_2^2` act on it as nonzero constants. The component step changes the germ ideal of
the two `X` sources only (at `N-`: `E8bar`, `W8` and `Iso` are radical already). The table runs over `Q(i)` in 60 s; the ungraded standard
basis of `J + m P` took 1,507 s for `Iso` (`A5-294`) and did not finish for `W8` and `E8bar`.

| Source | Generators | Quadrics at `N+` and `N-` | Quadric ideal over `Q(i)` |
|---|---|---|---|
| `W8` | 24 | 144 | dimension 6, multiplicity 50, radical, primes of degrees 20 and 30 |
| `E8bar` | 21 | 148 | dimension 5, multiplicity 11, not radical, primes of dimension 5 degree 11 and dimension 4 degree 4 |
| `Iso` | 17 | 68 | prime, dimension 5, degree 23 |
| same-sign `X` | 15 | 69 | `A5-305` |
| opposite-sign `X` | 3 | 0 | `A5-270` |

The counts equal the modular ones of the [import record](#the-ten-blocked-fibers-into-nullity-16-are-the-fiber-cones-of-the-exceptional-fiber-record).
**Computed (`A5-447`):** each quadric ideal is compared with the intersection of its minimal primes. The `W8` ideal
equals it, the `E8bar` ideal is strictly smaller, so `Q(i)[y]/K` has nilpotents for `E8bar`, and the `Iso` ideal has
one minimal prime and equals it at both basepoints. All three are saturated.
For `W8` and `E8bar` the quadric ideal has the Hilbert numerator of the modular `K2`, and at `N-` the
`Q(i)` relation space reduced at `(32009, i = 10754)` equals that of the modular cell of the same run (ranks 144 and 148, joint ranks the
same). Two controls run in the record: a permuted weight vector leaves 59 Pfaffians inhomogeneous, and without the
component step `X+->N-` returns 12 generators in place of 3.

**Inferred (`A5-446`; proved on the weight slice by `A5-475` with `A5-474`, which removes the conditions `A5-293`, `A5-450` and the slice premise of `A5-423` that this paragraph's arc argument needs):** the fiber cone of `Iso->N+` and of `Iso->N-` over
`Q(i)` is `Q(i)[y]/K` with `K` the ideal of the 68 quadrics. `K` is prime of dimension 5 and degree 23 over `Q(i)`
by the computation above and lies in the relation ideal `L`, whose quotient has dimension at least 5 at both
basepoints (`A5-293`); a proper quotient of the domain `Q(i)[y]/K` has dimension below 5, so `L = K`. The
arcs live on the header slice and the quadrics on the weight slice, and the isomorphism that joins them is known
over C alone (`A5-423`), so the comparison runs over C: `K` is absolutely prime (`A5-450`), and the same argument
holds there.

**Inferred (`A5-448`; proved on the weight slice by `A5-475` with `A5-474`, which removes the conditions `A5-450` and the slice premise of `A5-423` that this paragraph's arc argument needs):** the fiber cone of `W8->N+` and of `W8->N-` over
`Q(i)` is `Q(i)[y]/K` with `K` the ideal of the 144 quadrics. Two arc families over `Q(i)`
([`w8_component_arcs_qi.py`](../a5-char0-transfer/w8_component_arcs_qi.py),
[record](../a5-char0-transfer/w8-component-arcs-qi.json)) each have a 6-dimensional set of limits in `V(L)`, which
lies in `V(K)`: one spans 15 dimensions and the other 20. The two components of `V(K)` span `24 - 9 = 15` and
`24 - 4 = 20` dimensions, so the first family fills the degree-20 component and the second the degree-30 one.
`V(L)` then contains both, `L` lies in the intersection of the two primes, and that intersection is `K` because `K`
is radical (`A5-447`); hence `L = K`. The comparison runs over C, where the slice isomorphism of `A5-423` is
known: both primes are absolutely prime (`A5-450`), so `V(K)` has exactly two components over C, and each family,
geometrically irreducible of dimension 6, is the component of its span.

**Computed (`A5-456`):** [`w8_component_models.py`](w8_component_models.py) writes the two minimal primes of the
`W8` quadric ideal as linear images of two parametrized models, over `Q(i)` at both basepoints
([record](w8-component-models-result.json)). The prime of degree 20 is the ideal of the hyperplane section
`w12 + w34 = 0` of the closure of `{(a a^T, a ^ c)}` in `S^2 C^4 + L^2 C^4`, with `a` and `c` in `C^4`: 15
coordinates, and nine linear forms cut out their span. The prime of degree 30 is the ideal of the closure of
`{(lam a_p a_q, a ^ c, nu a_p a_q a_r)}` with `a = (a1, a2, 0, a4)` on the same section, without the coordinate of
`a4^3`: 20 coordinates and four linear forms. `K` equals the intersection of the two images, neither image
contains the other, and each altered map of the four controls leaves `K` outside its image. The maps at `N+` are
the complex conjugates of those at `N-`. **Inferred:** each model is the kernel of a map to a polynomial ring
modulo an irreducible quadric, a domain over every field of characteristic 0, so both images are absolutely
prime; two incomparable primes with intersection `K` are its minimal primes. This gives the radicality of
`A5-447` and the absolute primality of `A5-450` for `W8` without a primary decomposition.

**Computed (`A5-450`):** every minimal prime of the three quadric ideals holds a smooth `Q(i)`-rational point.
[`weight_slice_smooth_points.py`](weight_slice_smooth_points.py) lists the maximal sets of generators that contain
no monomial of any quadric; each spans a coordinate subspace inside `V(K)`. At one rational point of each it
computes the rank of the Jacobian of the quadrics and the minimal primes through the point
([record](weight-slice-smooth-points-result.json)), the same at `N+` and `N-`:

| Source | Prime (dimension, degree) | Points on it alone | Jacobian rank |
|---|---|---|---|
| `Iso` | 5, 23 | 3 | 12 = 17 - 5 |
| `W8` | 6, 20 | 1 | 18 = 24 - 6 |
| `W8` | 6, 30 | 3 | 18 = 24 - 6 |
| `E8bar` | 5, 11 | 3 | 16 = 21 - 5 |
| `E8bar` | 4, 4 | 4 | 17 = 21 - 4 |

**Inferred:** at such a point the local ring of `V(K)` is regular, so one geometric component passes through it;
the Galois group permutes the geometric components of the prime transitively and fixes the point, so the prime has
one geometric component and stays prime over C. A rerun in which a prime has no such point falsifies the record;
check it with `"$PYTHON" docs/evidence/a5-kernel-attachments/weight_slice_smooth_points.py --check`.

**Inferred (`A5-449`, with `K` inside `L` by `A5-474`):** the fiber cone of `E8bar` is not reduced. Its two minimal primes
hold 9 and 14 linear forms in 21 generators, so at least `9 + 14 - 21 = 2` linear forms lie in both; each is
nilpotent modulo `K`, hence modulo the relation ideal `L`, and none lies in `L`, whose degree-1 part is zero. So
`L` is not the intersection of the two primes. The limit set of `A5-418` is the reduced support and needs
`V(L) = V(K)` alone; `L = K` in every degree is the separate statement about the scheme.

**Computed (`A5-451`):** [`e8_quadric_nilradical.py`](e8_quadric_nilradical.py) computes the nilradical of the
`E8bar` quadric ideal over `Q(i)` at both basepoints ([record](e8-quadric-nilradical-result.json)). The radical is
`K` plus five linear forms: the generators `y3`, `y5`, `y6`, `y7` and `2 y12 + i y13 + i y17` (its conjugate at
`N+`). The square of the radical lies in `K`. The annihilator of the nilradical has dimension 4 and degree 2, with
16 linear generators and one quadric, so the nilpotents live on a quadric threefold in projective terms. `K` has
three primary components: the two minimal primes and one embedded component of dimension 4 and degree 4 over a
prime of degree 2. **Inferred:** the five forms are nilpotent and nonzero in the fiber cone, since `K` lies in `L`
and `L` holds no linear form; whether their products with the other generators vanish in the fiber cone as they
do modulo `K` was the open scheme statement above degree 7; `A5-457` settles it on the weight slice (`L = K`).

**Computed (`A5-454`):** the same producer records the annihilator `A = K : R` of the nilradical module `R / K`
(`R` the radical of `K`) and the first Hilbert numerators of `S/K`, `S/R` and `S/A`. `A` is prime: `minAssGTZ`
returns one prime and `A` equals its radical. The numerators satisfy `N_K - N_R = N_A - (1 - t)^21` at both
basepoints, so `dim (R/K)_d = dim (S/A)_d` in every degree `d >= 1` (5, 14, 30, 55, 91, 140, ...). **Inferred:**
an associated prime of `R / K` is an associated prime of `K` that contains `A`; of the three, the prime of
dimension 5 is too large and the minimal prime of dimension 4 has degree 4 against 2, so the embedded prime is the
only one and equals `A`. `R / K` is therefore a torsion-free module of rank 1 over the domain `S/A`, the coordinate
ring of a quadric threefold.

**Inferred (`A5-455`, conditional on `A5-425`, with `K` inside `L` by `A5-474`):** the relation ideal `L` lies between `K` and `R`,
and it equals `K` at both minimal primes, where `K` is already prime. `L / K` is then a submodule of the rank-1
torsion-free module `R / K`, so it is zero or of rank 1, and `L = K` in every degree exactly when the nilradical
`R / L` of the fiber cone is nonzero at the generic point of `V(A)`. Everything that was open about the `E8bar` fiber cone
above degree 7 (`A5-009`) is that one condition. A sufficient test needs no standard basis of the Rees ideal: a
family of arcs in the slice germ whose limit points are dense in `V(A)` and along which one of the five nilpotent
linear forms has order strictly between `nu` and `nu + e` (`nu` the order of the generators, `e` the order of the
slice coordinates). The retained arc families fill the two prime components; `A5-457` runs the test on `V(A)` with an order function,
and on the header slices at 32009 and 32029 the family w = W s, rho = R s^2, sigma = S s^2, zeta = Z s^2,
e = -1 + E1 s of the arc package runs it
([`relation_ideal_orders.py`](../a5-exceptional-fibers/arcs/relation_ideal_orders.py), `A5-559`).

**Computed (`A5-474`):** [`weight_slice_relation_membership.py`](weight_slice_relation_membership.py) certifies that
every degree-2 relation `q` of the ten weight-slice cells satisfies `q(G)` in `J + m I^2`
([record](weight-slice-relation-membership-result.json)): 858 relations, 0 failures. For each relation the polynomial
`q(G)`, formed from the unreduced products, reduces to zero modulo the standard basis of `H + T`, with
`H = J + m (G_a G_b)` and `T` the truncation ideal of the producer. The generators of `J` and the selected Pfaffians
are weight-homogeneous, every generator of `T` is a monomial of weight above the largest product weight `E`, and every
term of every `q(G)` has weight at most `E`. **Inferred (truncation lemma):** `H` is homogeneous for a grading with
nonnegative integer weights; if `f = h + t` with `h` in `H` and `t` in `T`, the component of each weight `v <= E`
reads `f_v = h_v + t_v`, where `h_v` lies in `H` and `t_v = 0`, so `f` lies in `H`. Membership holds in the
polynomial ring and therefore in the local ring: `K` lies in the relation ideal `L` for every cell. The row covers
the membership half of `A5-421`. The same producer checks two further facts. Each of the 126 principal
4-Pfaffians reduces to zero modulo the standard basis of `J + T' + m (Pfaffians) + (G)`, so the selected generators
generate the Pfaffian ideal in the local ring (the lemma, then Nakayama). The coefficient matrix of the normal forms
of the `n` products has rank `n` minus the number of relations in every cell (`83 = 231 - 148` for `E8bar`), and the
relations are independent, so they are a basis of the degree-2 forms `q` with `q(G)` in `H`; with the passage from
the local ring to `H` of the section on the polynomial ring computation, they span the degree-2 part of `L`.

**Computed (`A5-475`):** [`iso_w8_relation_ideal_orders.py`](iso_w8_relation_ideal_orders.py) applies the order-function
argument of `A5-457` to `Iso` and `W8` at both basepoints ([record](iso-w8-relation-ideal-orders-result.json)). Both
germs are quadric cones, `s5^2 + 4 s3 s6 + 4 s1 s9 = 0` for `Iso` and the same with `4 s2 s8` added for `W8` at `N-`
(`s4, s5` and `s7, s8` exchanged at `N+`). The map sets `s1 = x`, `s3 = y`, `s5 = y b`, `s9 = y c` (`s8 = y d` for
`W8`), `s2 = x b / 2 - t`, and solves the quadric for `s6`.

| source | weights | `nu` | `e` | Jacobian rank of `V` | `Q_w` |
|---|---|---|---|---|---|
| `Iso` | `(1, 2, 0, 0, 2)` on `(x, y, b, c, t)` | 4 | 1 | 5 | `K`, the prime of dimension 5 and degree 23 |
| `W8` | `(1, 1, 0, 0, 0, 1)` on `(x, y, b, c, d, t)` | 2 | 1 | 6 | the minimal prime of degree 20 |
| `W8` | `(1, 2, 0, 0, 1, 2)` on `(x, y, b, c, d, t)` | 4 | 1 | 6 | the minimal prime of degree 30 |

The coordinate `t = s1 s5 / (2 s3) - s2` is what the bounded search of `A5-458` lacked: on maps that keep `s2` as a
coordinate, the leading parts of two pairs of generators coincide and every small weight vector gives rank at most 4
for `Iso`. The controls give rank 4 (`Iso`, weights `(1, 1, 0, 0, 1)`) and rank 2 (`W8`, equal weights), and the
other prime of `W8` stays nonzero on each family of initial forms. **Inferred:** `L` lies in every `Q_w`, hence in
the intersection of the minimal primes, which is `K`; with `K` in `L` (`A5-474`), `L = K` for `Iso` and `W8` on the
weight slice. `A5-446` and `A5-448` state the same fiber cones under the slice premise of `A5-423`; this route uses
neither that premise nor the arcs of the header slice.

**Computed (`A5-457`):** [`e8_relation_ideal_orders.py`](e8_relation_ideal_orders.py) evaluates three weighted
order functions on the `E8bar` germ over `Q(i)` at both basepoints
([record](e8-relation-ideal-orders-result.json)). A polynomial map `phi` from the affine space of five parameters
`(pa, pb, pl, pz, pm)` to the slice satisfies the germ ideal and sends the origin to the origin; at `N-` it reads
`s = (pa, pz, pl pa, pl pm, pl (2 pz - i pm^2 / 8), pb, i pl^2, pl^2 (-pz + i pm^2 / 8), -pl pb)`, and at `N+` it is
the complex conjugate with `s4, s5` exchanged and `s7, s8` exchanged. A weight vector `w` on the parameters gives
the order `v_w(x)`, the lowest weight of a term of `phi^* x`. With `nu` the least order of the 21 generators and `e`
the least order of the nine slice coordinates, the initial forms `V_a` (the weight-`nu` part of `phi^* G_a`) define
the limit ideal `Q_w = ker(y_a -> V_a)`.

| weights on `(pa, pb, pl, pz, pm)` | `nu` | `e` | Jacobian rank of `V` | `Q_w` | orders of the five nilpotent forms |
|---|---|---|---|---|---|
| `(1, 1, 2, 1, 2)` | 5 | 1 | 5 | the minimal prime of dimension 5, degree 11 | 7, 7, 7, 7, 7 |
| `(1, 1, 1, 1, 0)` | 2 | 1 | 4 | the minimal prime of dimension 4, degree 4 | 3, 4, 3, 3, 4 |
| `(2, 2, 1, 2, 1)` | 4 | 2 | 4 | the embedded prime `A` | 5, 5, 5, 5, 5 |

Each identification of `Q_w` rests on two computed facts: the generators of the prime vanish on `V`, and the
Jacobian matrix of `V` has the rank of the prime's dimension at the point `(2, 3, 5, 7, 11)`. The controls: equal
weights give `e = 1` and nilpotent orders `4 = nu + e`, the map of the other basepoint leaves 12 generators of the
germ ideal nonzero, and a second associated prime stays nonzero on each `V`. **Inferred:** `v_w` is additive on
products and zero on units, and every element of `m I^d` has order at least `d nu + e`. A form of `L` therefore
vanishes on `V`, so `L` lies in every `Q_w`, hence in the radical `R` of `K`; `K` lies in `L` (`A5-474`). A form `c` with `c y6` in `L` has
order at least `deg(c) nu + 1` under the third weight vector, so it vanishes on `V` and lies in `A`. A nonzero
class of `L / K` and the class of `y6` in the rank-1 torsion-free module `R / K` (`A5-454`) would satisfy a
relation with both coefficients nonzero in `S / A`, which gives such a `c` outside `A`. Hence `L = K`: the `E8bar`
fiber cone on the weight slice is `S / K` in every degree, with dimension 5, multiplicity 11 and the nilradical
of `A5-454`. The statement on the header slices in characteristic `p` (`A5-009`) stays with its own row, since the
passage between the slices rests on the premise of `A5-423`.

**Computed (`A5-501` to `A5-504`):** [`e8_component_geometry.py`](e8_component_geometry.py) computes over `Q(i)`
at both basepoints how the three associated primes of the `E8bar` quadric ideal sit together
([record](e8-component-geometry-result.json)). The embedded prime `A` contains the minimal prime of degree 11 and
not the one of degree 4; its quadric has rank 4 in five variables, so `V(A)` is the cone over a quadric threefold
with one singular point. The two minimal primes add up to 18 linear forms: the two components meet in a linear space
of dimension 3, which lies on `V(A)` and is also where the degree-4 component meets `V(A)`. The degree-4 prime is 14
linear forms and six quadrics with Betti table `1; 6, 8, 3` and a singular locus equal to the origin. The degree-11
prime is nine linear forms and 25 quadrics in 12 variables with second Hilbert numerator `1 + 7t + 3t^2` and a
resolution of length 7, the codimension. Its singular locus is a plane and a line through the origin, with Jacobian
rank 6 and 4 against 7 at a smooth point; both lie in the linear space where the components meet and in `V(A)`, and
the line is the vertex of `V(A)`. **Inferred:** the degree-4 component is the cone over the smooth scroll
`S(1,1,2)`, the only smooth threefold of minimal degree in `P^6` that is a scroll with three positive degrees of sum
4 (the header-slice description in
[`arcs/README.md`](../a5-exceptional-fibers/arcs/README.md) reaches the same scroll in its own coordinates). The
degree-11 component is Cohen-Macaulay of type 3 (Auslander-Buchsbaum), not Gorenstein, and normal (Serre's
criterion, singular locus of codimension 3).

**Inferred (`A5-507`):** with `L = K` (`A5-457`) the exceptional fiber of `E8bar` on the weight slice is one
explicit scheme in `P^20`: a normal Cohen-Macaulay fourfold of degree 11 in a `P^11` and a smooth scroll
`S(1,1,2)` in a `P^6` that meet in a plane; a nilradical of square zero, torsion free of rank 1, on a quadric
threefold of rank 4 that lies in the fourfold and contains the plane; and the fourfold singular exactly along a
line of that plane and at the singular point of the quadric.

**Computed (`A5-508`, `A5-509`, `A5-511`):** the same producer records three further facts. The six quadrics of
the scroll prime are the `2 x 2` minors of the matrix with rows `(y19, y16, y15, y14)` and `(y18, y15, y10, y9)`,
and on the meeting of the two components the second row is `-i` times the first (`i` at `N+`), so the meeting is a
ruling plane of the scroll. The partial derivatives of the 25 quadrics of the degree-11 prime have no common zero
but the origin, so that component is not a cone. Its tangent cone, computed in a global ordering by the deformation
to the normal cone, has multiplicity 4 at the isolated singular point, 2 at a point of the singular line and 1 at a
point of the meeting plane.

**Refuted (`A5-510`), proved (`A5-512`):** the five-parameter map of `A5-457` is dominant onto the degree-11
component and is not birational as an affine map: its 21 initial forms are weighted homogeneous of degree 5 for the
weights `(1, 1, 2, 1, 2)`, so the fifth roots of unity act on every fiber and a general fiber holds at least five
points. [`e8_birational_degree.py`](e8_birational_degree.py) proves that the induced map from the weighted projective
space `P(1, 1, 2, 1, 2)` is birational onto the component ([record](e8-birational-degree-result.json)). It holds the
17 nonzero initial forms at each basepoint as exact `Q(i)` coefficients, extracts them from the slice to confirm the
fixture, and checks four facts. The ten parameters of the two factors are `(p, q)`.

- Each of the 17 forms is divisible by `pl`. After the change of variable `m = 4 pz^2 - pm` at `N-` or
  `m = -(pm + 4 pz^2)` at `N+` the quotients span 12 monomials of weighted degree 3 (14 before the change) with
  coefficient matrix of rank 12 over `Q(i)`.
- **Inferred from that rank:** the monomials `a^3, a^2 b, a^2 z, a l, a m` fix `b/a`, `z/a`, `l/a^2` and `m/a^2`, so
  two points with the same image and `pa * pl != 0` differ by a weighted scalar `t` with `t^5 = 1`. A fiber over such
  a point is one orbit of five points, the affine map has degree 5, the projective map is birational onto its image,
  and the image is the component, since it lies in the irreducible degree-11 prime of `A5-457` and has the same
  dimension. The component is a rational fourfold.
- The 12 monomials span a toric variety of degree 11: the normalized volume of their hull in the lattice of weighted
  degree 3 is 11 over a triangulation of 11 unimodular simplices, which the module verifies in exact integers (every
  interior facet lies in two simplices on opposite sides, every boundary facet supports the hull), and the edges
  span the lattice.
- The saturation of the ideal of the 17 differences `V_k(p) - V_k(q)` by `pa * pl * qa * ql` equals the ideal of the
  five graphs `q = zeta p` of the fifth roots of unity (dimension 5, multiplicity 5; two components of degrees 4 and
  1 over `Q(i)`, each dominating both factors; dimension 8 before the saturation). A mutated difference gives a
  saturation whose variety has dimension 4 and lies strictly inside the graphs, and for the graphs of the fourth roots of unity neither
  ideal contains the other.

The fixture checks run in the pull-request lane; the Singular stage runs in the module and in the replay gate
`core-a5-e8-birational-degree`. The scratch runs modulo 32009 at both basepoints agree and are not retained.

**Proved (`A5-543`, `A5-549`):** the rank 12 of `A5-512` makes the degree-11 component the image, under an injective linear
map `M`, of the toric fourfold of the 12 monomials. [`e8_toric_face_strata.py`](e8_toric_face_strata.py) computes
the polytope of the monomials and matches its faces with the strata above
([record](e8-toric-face-strata-result.json)).

- In the lattice of weighted degree 3 the hull of the 12 monomials has dimension 4, nine vertices and seven facets,
  found by testing every four of the points for a supporting hyperplane in exact integers. The four other monomials
  of weighted degree 3 (`a z^2`, `b z^2`, `z^3`, `z m`) lie outside it. The vertex `z l`, the edge from `a m` to
  `b m` and the triangle they span are faces.
- At each basepoint the column of `M` at `z l` spans the isolated singular point, the columns at `a m` and `b m`
  span the singular line, and no other column lies on either; the test evaluates the minimal generators of the two
  components, held as constants by `e8_component_geometry.py`, on the columns over `Q(i)`. The generators of the
  other basepoint reject the faces.
- **Proved (`A5-549`):** Singular regenerates the 148 quadrics, takes their two minimal primes and prints the minimal
  generators of the sum, 18 linear forms: the meeting plane of the two components. The forms have rank 18 and vanish
  on the columns of `M` at `z l`, `a m` and `b m`, of rank 3, and on no other column, so the meeting plane is the
  image of the triangle. The forms of the other basepoint vanish on no column.
- Over `Q` the toric ideal of the monomials has 25 quadrics, dimension 5 and multiplicity 11, and its local
  multiplicity is 4 at the vertex `z l`, 2 at a point of the edge and 1 at a point of the triangle, the tangent-cone
  multiplicities above. Each is the multiplicity of the tangent cone of the affine chart, computed in a global ordering by the deformation
  to the normal cone. The vertex `a^3`
  is a smooth point, and the 11 monomials without `z l` give multiplicity 7.

The polytope, the strata and the meeting forms held as constants run in the pull-request lane; the Singular stages
(the toric ideal, the quadrics and their primes) run in the module and in the replay gate
`core-a5-e8-toric-face-strata`.

**Method (`A5-505`):** the singular locus comes from kept minors of the sparse quadrics (an outer bound), a
decomposition of the bound, and the Fitting ideal of the pruned Jacobian cokernel on each component. `slocus` and
dense minors ran out of a 20 GB address space on the same ideal.

**Refuted (`A5-506`), restated (`A5-542`, survives):** scratch runs modulo 32009 at three values of the slice coordinate
`s2` find 32 minimal generators of `y`-degree 1 of the `E8bar` Rees ideal at `N-` beyond the germ products and the
`2 x 2` minors, in 11 bidegrees of the two slice weights, and bidegree blocks of at most 33,899 monomials in
`y`-degree 2. The row is refuted as stated modulo 32009, the field of all of these runs, since at `s2 = 0` the
same script finds 86 generators in 24 blocks and
generators with `tw` up to 11. No fixed `s2` reaches the 148 quadrics: `s2` lies in the maximal ideal, and the fibers
at `s2 = 0` and `s2 = 7013` have dimension 61 and 34 in `y`-degree 2 against 83. The surviving statement is for
generic `s2`: over the function field in `s2`, or at a value that a nonzero minor certifies as outside the
exceptional set, the count is 32 generators in 11 blocks. The polynomial ring in `s2` is another regime: there `s2`
lies in the maximal ideal, and the `y`-degree-2 generators modulo every slice coordinate must be the 148 quadrics.
A scratch run over the function field `GF(32009)(s2)`, the same script with `s2` a transcendental parameter (24
minutes, 240 MB), finds the 32 generators in the same 11 bidegrees, none with `tw` above 8, and a table of the 75
blocks equal to that at `s2 = 3567`; the count over the function field therefore holds modulo 32009. The retained
runs that replace these scratch runs (`A5-542`) read the same 32 generators modulo 32029 as well, at the three values
of `s2` and over the function field, inside the bidegree box (14, 8); characteristic 0 stays open.

**Second route at `N-` (`A5-422`, superseded by `A5-446`; conditional on `A5-293` and `A5-294`):** the reduction `K'` of the saturated lattice of `K` has the Hilbert function of `K` and contains the
modular `K2`, which is prime of dimension 5 (`A5-060`); `K` lies in the relation ideal `L`, whose quotient has
dimension at least 5 (`A5-293`), so `K' = K2`. The quotient of the lattice by its saturated part is
torsion-free over the prime above 32009, so each nonzero class is a power of that prime times a class that stays
nonzero modulo it, and the reduction is a domain; hence `K` is prime, `V(L)` is a closed subset of the irreducible
`V(K)` of the same dimension, and `L = K`. The counterexample of `A5-316` lacks exactly the primality and dimension inputs this uses.

**Inferred (`A5-423`):** for `E8bar->N+` and `E8bar->N-` the 148 quadrics bound `h_d` over `Q(i)` above by the
Hilbert function of their ideal, 21, 83, 225, 495, 952, 1666, 2718 for `d = 1..7`, and the arc-jet ranks of
`A5-346` bound it below by the same numbers. The quadrics live on the weight slice and the arcs on the header
slice; `h_d` is an invariant of the ideal germ, and the two slices are joined by the transverse-slice isomorphism of
the [equivariance section](#g_2-and-scaling-act-on-the-holomorphic-kernel-and-the-boost-does-not), under which the
Pfaffian ideal is invariant (`pf4(W) = det(B)^2 pf4(S)`).

Evidence: [`weight-slice-fiber-relations-result.json`](weight-slice-fiber-relations-result.json) and the
[ledger](ledger.md#ledger-rows). The relation lines are named by digest and regenerated by the producer; no map
from its generators to the header generators of the modular record is retained. A rerun with different counts,
numerator, minimal primes or reduction ranks, a weight-inhomogeneous Pfaffian, or a relation that fails the
untruncated membership falsifies the table; a prime at which the saturated lattice of `K` reduces off `K2`
falsifies the `Iso` statement.

## The modular weight-slice cells of E8bar->N+ and Iso->N-

`weight_slice_fiber_relations.py` writes modular cells for W8 and E8bar at N- only, so the relation lines that the
Rees runs of A5-573 (E8bar->N+) and A5-574 (Iso->N-) print were bound to no tracked producer output (A5-577).
`weight_slice_modular_cells.py` is the successor record for those two cells at (32009, i = 10754): it calls the
producer's own functions (`orbit_task`, `fiber_script`, `run_singular`, `summarize_fiber_run`, `hilbert_script`),
regenerates E8bar->N- first as the known-good calibration, and requires the digests of the runs.

| Cell | Generators | Relations | Relation digest | Required digest | Dimension, multiplicity |
|---|---|---|---|---|---|
| E8bar->N- (calibration) | 21 | 148 | `42b1d8ff03d4...` | the weight-slice record cell | 5, 11 |
| E8bar->N+ | 21 | 148 | `b9b7372bce35...` | REL lines of the run of A5-573 | 5, 11 |
| Iso->N- | 17 | 68 | `4b9f84948f9f...` | REL lines of the run of A5-574 | 5, 23 |

All three digests agree, and each cell reproduces the selected Pfaffians and the generator weights of its Rees run
log. Known-bad control: E8bar->N+ regenerated at the other root of -1, 21255, reads `42b1d8ff03d4...`, another digest
than the cell at 10754; it equals the calibration digest of E8bar->N- at 10754, the sign pairing of A5-590 seen on the
producer. [weight-slice-modular-cells-result.json](weight-slice-modular-cells-result.json) holds the cells
with their selections, generator weights and Hilbert data, and `weight-slice-modular-cells.log` the run (Python
3.14.4, sympy 1.14.0, python-flint 0.9.0, Singular 4.4.1, aarch64 Linux, 70 s at 90 MB). A5-577 is certified.

    "$PYTHON" docs/evidence/a5-kernel-attachments/weight_slice_modular_cells.py OUT.json

## Over Q(i) the linear symmetries of the fiber-cone quadrics are sl2 over a solvable radical with a torus of rank 4 to 6

[`symmetry_algebra_qi.py`](symmetry_algebra_qi.py) regenerates the quadrics `K` of the
[weight-slice record](#on-a-torus-weight-slice-the-quadrics-of-all-ten-fiber-cones-are-computed-over-qi) for the
eight cells that have any (`W8`, `E8bar`, `Iso` and same-sign `X` at `N+` and `N-`), checks each digest against that
record, and computes over `Q(i)` the Lie algebra `g` of matrices in `gl_n` whose derivation
`y_i -> sum_j A_ij y_j` maps `K` into `K`; the record is
[`symmetry-algebra-qi-result.json`](symmetry-algebra-qi-result.json). The linear system is formed modulo 32009, a
spanning set of its rows is formed over `Q(i)`, and every basis matrix of the null space of those rows is applied to
every basis quadric and reduced exactly, so the null space equals `g` whatever the modular selection did. The
structure is computed by the definitions of the modular record of the
[quadric census](../a5-exceptional-fibers/quadric-census/README.md#structure-of-the-symmetry-algebras-over-f_p-a5-347-a5-348-a5-349),
in exact arithmetic over `Q(i)`.

**Observed (`A5-424`), the same numbers at `N+` and `N-`:**

| Source | Generators | dim g | derived series | radical r | nilpotent ideal u | g / r | Cartan subalgebra | center |
|---|---:|---:|---|---:|---:|---|---|---:|
| `W8` | 24 | 26 | 26, 22 | 23 | 19 | sl2 | 5, toral | 1 |
| `E8bar` | 21 | 34 | 34, 29, 26, 23 | 31 | 26 | sl2 | 6, toral | 1 |
| `Iso` | 17 | 17 | 17, 14, 13 | 14 | 11 | sl2 | 4, toral | 1 |
| same-sign `X` | 15 | 23 | 23, 19, 18 | 20 | 16 | sl2 | 5, toral | 1 |

On each cell `r = {x : kappa(x, [g, g]) = 0}` is an ideal whose derived series reaches 0, `[g, g] + r = g`, and
`g / r` has dimension 3 and holds `h, e, f` over `Q(i)` with `[h, e] = 2e`, `[h, f] = -2f` and `[e, f] = h`, so `r`
is the radical and the quotient is the split `sl2`. `u`, the part of `r` orthogonal to `g` under the trace form, is
an ideal whose lower central series reaches 0. The Fitting null component of one fixed element is abelian and each
of its basis matrices has a squarefree minimal polynomial. The center is the line of the Euler field, and the
diagonal matrix of the torus weights of the generators lies in `g`. The basis of `g` reduced at
`(32009, i = 10754)` has the same structure numbers under the modular script, the stabilizer of the reduced quadrics
has the dimension of `g`, and the same number of quadrics with hash-stream integer coefficients keeps the Euler
field alone modulo 32009, which bounds its stabilizer over `Q(i)` by 1. The numbers equal those of the modular
record (`A5-347`) for `X`, `Iso`, `E8bar -> N+-` and `W8 -> N-`, which that record computes in header coordinates
at 32009 and 32029.

**Inferred:** in characteristic 0 the stabilizer of `K` in `GL_n` is smooth, so `g` is its Lie algebra and a Cartan
subalgebra of `g` is the Lie algebra of a Cartan subgroup, the centralizer of a maximal torus. That Cartan
subalgebra consists of semisimple matrices on every cell, so the maximal tori of the group of linear symmetries of
`K` have rank 5, 6, 4 and 5, and the Levi factor of its identity component has Lie algebra `sl2`. The torus is a
subgroup of `GL_n`, and an element `g` of it that fixes every point of the cone has `g - 1` vanishing on the cone,
so the rows of `g - 1` lie in the linear part of the radical of `K`; for `Iso->N-`, where `K` is prime and is the
whole relation ideal (`A5-422`, conditional on `A5-293` and `A5-294`), that part is zero, `g = 1`, and the torus of rank 4 acts effectively on the
5-dimensional fiber cone (`A5-348`).

**Observed (`A5-426`), a Levi subalgebra and a split maximal torus, the same at `N+` and `N-`.** The triple of
`g / r` lifts to elements `h, e, f` of `g` that satisfy the `sl2` relations exactly (corrections solved along the
derived series of `r`). `h` has integer eigenvalues on the generators, symmetric about 0, and they split the
generators into irreducible `sl2` summands:

| Source | Generators | Weights of `h` (weight: multiplicity) | Summands of dimension 1, 2, 3, 4 |
|---|---:|---|---|
| `W8` | 24 | 0: 6, +-1: 6, +-2: 2, +-3: 1 | 4, 5, 2, 1 |
| `E8bar` | 21 | 0: 5, +-1: 6, +-2: 1, +-3: 1 | 4, 5, 1, 1 |
| `Iso` | 17 | 0: 3, +-1: 4, +-2: 2, +-3: 1 | 1, 3, 2, 1 |
| same-sign `X` | 15 | 0: 3, +-1: 4, +-2: 1, +-3: 1 | 2, 3, 1, 1 |

`h` commutes with the derivation `D` of the slice-torus weight `2 w_1 - w_2`. A Cartan subalgebra of `g` that
contains `h` and `D` (the Fitting null component of an element of their common centralizer, abelian with semisimple
basis matrices and of the dimension of the table above) has all its eigenvalues in `Q(i)`, and its joint eigenspaces
fill the generators: the maximal torus is split over `Q(i)`. Its weights on the generators, written on a basis of
the lattice they generate, are integer vectors of full rank 5, 6, 4 and 5; the Euler field, `h` and `D` are integer
cocharacters. The weights are pairwise distinct for `E8bar` (21), `Iso` (17) and same-sign `X` (15), and `W8` has
23 distinct weights on 24 generators (one of multiplicity 2). On torus eigen-coordinates the quadric space is the
direct sum of its weight spaces: the ranks on the monomials of each weight add up to 144, 148, 68 and 69. The
record lists every weight, and per weight the dimensions of the monomial space and of the quadrics in it: 6, 37
and 10 weights of `W8`, `E8bar` and same-sign `X` hold a single monomial that lies in the quadric space, and no
weight of `Iso` does.

**Inferred:** on `Iso` the torus has rank 4 and the cone dimension 5, so the action has complexity one (`A5-348`),
and the coordinates are torus eigenvectors of pairwise distinct weights. The weight list of the record is the input
of a description by polyhedral divisors, which no record computes.

`hypothesis:` the `sl2` is the image of the derived algebra of the `gl_2` part of the stabilizer of the base point
in `g_2` plus scaling; the [stabilizer record](#the-base-point-stabilizer-maps-onto-the-levi-factor-of-the-symmetry-algebra)
tests it. `dim g` exceeds `dim G_2 = 14` on every cell. The record does not cover `E8bar->VB`, whose
quadrics over `Q(i)` come from the 650-second run of `A5-315` and are not retained. A matrix of the retained basis
that fails to stabilize the regenerated quadrics, a structure number that differs from the tables, a reduction with
other numbers, a control of dimension above 1, a triple with a nonzero defect, a Cartan basis matrix with an
eigenvalue outside `Q(i)`, weights of rank below the Cartan dimension, or a quadric space that is not the sum of
its weight spaces falsifies the record. The replay takes 3 minutes 55 seconds of wall time, 419 CPU seconds and
0.63 GiB on two workers under a 12 GiB memory scope (Python 3.14.9, python-flint 0.9.0, Singular 4.4.1) on the build
host. Evidence: [`symmetry-algebra-qi-result.json`](symmetry-algebra-qi-result.json) and
the [ledger](ledger.md#ledger-rows).

## The base-point stabilizer maps onto the Levi factor of the symmetry algebra

[`stabilizer_action_qi.py`](stabilizer_action_qi.py) computes the action of the stabilizer `p` of the basepoint
`z_0` in `g_2(C)` plus the scaling on the generators of each fiber cone, and compares its image with the symmetry
algebra `g` of the [section above](#over-qi-the-linear-symmetries-of-the-fiber-cone-quadrics-are-sl2-over-a-solvable-radical-with-a-torus-of-rank-4-to-6);
the record is [`stabilizer-action-qi-result.json`](stabilizer-action-qi-result.json). `C(z)` is linear in `z`, so
along the field `z -> X z` the Schur form moves by the product rule, a generator `G_a = pf4(W)` moves to a polynomial
`dG_a` on the slice, and `rho(X)` is the matrix with `dG_a = sum_b rho(X)_ab G_b` modulo `J + m (all Pfaffians)`.
**Inferred:** the field leaves the slice, and the correction that returns it is a combination, with coefficients
in `m`, of the fields of `g_2` and the scaling, each of which maps the Pfaffian ideal into itself; those fields
span the tangent space of the boundary orbit at `z_0`, because the boost generator of the stabilizer torus fixes
`z_0` and so moves `z_0` as a derivation of `g_2` does. The class modulo `m I` is therefore the action on the slice
germ. The normal forms are taken modulo the weight truncation and the sixth power of the slice coordinate
of weight zero, a quotient that is Artinian and local; the generators stay independent there (rank equal to their
number on every cell), which makes each `rho(X)` unique.

**Observed (`A5-427`), the same at `N+` and `N-` and on `W8`, `E8bar`, `Iso` and same-sign `X`:**

- `p` has dimension 9: a part of grading weight 0 of dimension 4 (two torus elements and the root vectors of
  weights `(1, 2)` and `(-1, -2)` under the two torus characters), and a part of dimension 5 of grading weights
  -1, -1, -2, -3, -3.
- Every one of the nine basis elements has a matrix, and every matrix lies in `g` (it maps each basis quadric into
  the quadric space, exactly). The brackets of the images equal the images of the brackets on all 36 pairs.
- The image of the grading element `2 t_1 - t_2` is the diagonal matrix of the generator weights that the producer
  measures, with no multiple of the Euler field added.
- `rho` is injective (image of dimension 9). The image and the radical of `g` together span `g` (dimension 26, 34,
  17, 23). The weight-zero part maps to a subalgebra of dimension 4 whose image modulo the radical has dimension 3,
  and the part of nonzero weight maps into the radical.
- Control: the diagonal matrix 1, 2, ..., 15, a direction outside `g_2`, the scaling and the boost, has no matrix
  on any cell.
- A derivation of `g_2` that moves `z_0` has a matrix on every cell, and that matrix lies outside `g` on every cell.
- The boost generator of the stabilizer torus, which is outside `g_2` plus scaling and has no lift to the kernel,
  has a matrix in `g` on `W8`, `Iso` and same-sign `X`, where it adds one dimension to the image (10), and has no
  matrix on `E8bar`. No invariance argument covers the boost, so its matrices are statements about this truncated
  quotient (weight margin 4, sixth power of the weight-zero coordinate) and a larger quotient could lose them; the
  absence of a matrix on `E8bar` holds in every larger quotient.

**Inferred:** the Levi factor `sl2` of `g` is the image of the `sl2` in the weight-zero part `gl_2` of `p`, whose
compact form is the `SU(2)` of the stabilizer `(SU(2) x U(1)) / Z_2` of the base point in `G_2 x U(1)`
([kernel bundles](../a5-kernel-bundles/README.md)); the hypothesis of the section above holds on these eight cells.
The derived algebra of all of `p` has dimension 8 and maps injectively, so it is larger than the Levi factor. The rest of `g` (dimension 17, 25, 8 and 14 beyond the
image) is not explained by `g_2` plus scaling. `hypothesis:` the boost acts on the fiber cones of `W8`, `Iso` and
same-sign `X` because their closures are cut out by forms that the boost preserves as an ideal, and fails on
`E8bar`; no record tests the mechanism.

A stabilizer element without a matrix, an image outside `g`, a bracket that fails, a grading image that differs
from the weight derivation, an image that misses the Levi factor, or a diagonal control with a matrix falsifies the
record. Evidence: [`stabilizer-action-qi-result.json`](stabilizer-action-qi-result.json) and the
[ledger](ledger.md#ledger-rows). The replay takes 2 minutes 34 seconds of wall time and
0.47 GiB on two workers under a 12 GiB memory scope (Python 3.14.9, python-flint 0.9.0, sympy 1.14.0, Singular
4.4.1) on the build host.

## The limit-set rows use the Hermitian norm of a real element and no kernel swap

The vector `z` in `C^15` carries two readings, and a statement about one can fail for the other.

- **A real element.** `z` is the complex coordinate of a real doubly pure element of `A_5`: 30 real coordinates,
  the real and imaginary parts of `z`. Every point of `C^15` is such an element, so an arc of points `z` is an arc
  of real elements. The limit sets of the ledger rows `A5-411`, `A5-412`, `A5-415`, `A5-417` and `A5-418` are sets
  of limits of the left kernel of real elements.
- **A sedenion with complex coefficients.** `holomorphic_kernel_lemma._c_matrix` fills entry `(r, c)` of `C_z` with
  `cd_sign(16, r xor c, c) z_(r xor c)`, the coefficient of `e_r` in `z e_c`: `C_z` is the pure block of left
  multiplication by `sum_p z_p e_p` in the sedenions over `C`. That algebra has elements of norm zero, such as
  `e_1 + i e_2`.

The theorem that a real Cayley-Dickson element `a` has `a z = 0` exactly when `z a = 0` (Biss, Dugger and Isaksen,
Corollary 9.3) rests on the order of the real numbers. Over a ring with a square root of -1 it holds from level 2
on exactly when `2 = 0` (`kernel_swap_iff_two_zero` of the [Rocq bundle](../cd-tower-ring/README.md), with the
witness `a = e_1 + i e_2`, `w = -1 - i e_3`, `a w = 0`, `w a = -2 a`); what holds over every commutative ring is
`ker R_a = conj(ker L_a)` for pure `a` (`pure_kernel_conj`, `pure_kernel_conj_right`).

**Audited:** the five rows and their seven producers stay on the side of each statement where it holds.

| Step | Reading it uses | Where the source fixes it |
| --- | --- | --- |
| `C_z` is skew and `C_z z = 0` | polynomial identities in `z`, true for every complex `z` | `partner_purity.py` proves both with `z` and its conjugate as independent symbols |
| the scalar coordinate of a bordered kernel vector is zero, and `ker C_z = C z (+) ker A(z, conjugate(z))` | the Hermitian norm `conjugate(z)^T z`, the sum of the 30 squared real coordinates, positive for a nonzero real element | the positive-norm certificate of `partner_purity.py`; the splitting fails for the bilinear form `z^T u` at `e_1 + i e_2` ([`real-limit-sets-result.json`](real-limit-sets-result.json)) |
| every point of a computed fiber is a limit along real elements | the graph of `z -> ker C_z` is a constructible set whose points all lie over real elements | the closure theorem and the curve selection theorem of the [slice-germ section](#on-the-retained-slice-germ-the-real-limit-set-at-fourteen-incidences-is-the-whole-holomorphic-fiber), both read at their locators |
| `G_2(C)` and the scaling transport the fibers | complex-linear congruences of `C_z`; `g` is complex orthogonal and need not be unitary | [`kernel_equivariance.py`](kernel_equivariance.py) transports the bordered plane as `g P meet (g z_0)^perp` |
| a right annihilator, or the passage from `a z = 0` to `z a = 0` | none of the five rows uses one | the search `rg -n -i` for the pattern `\bR_a\b\|ker R\|right[ _-](kernel\|annihil\|mult)\|commut\|z a\b` over the seven producers has no match; each of the 29 matches of `right` is a parameter name, a local matrix product or the identity `C_z z = 0` |

The seven producers are `real_limit_sets.py`, `partner_purity.py`, `holomorphic_kernel_lemma.py`,
`kernel_equivariance.py`, `nullity8_fiber_import.py`, `nullity16_rees_fibers.py` and
`../a5-strata-regularity/strata_regularity.py`. The audit does not cover the identification of each computed
fiber with the fiber of the Zariski closure of the graph, which each fiber row carries, or the slice premise of
`A5-423`. With the closure theorem read, rows `A5-411`, `A5-412` and `A5-417` hold as proved, with a real arc read as a
continuous semialgebraic path; `A5-418` survives under the conditions its row states. A producer of the five rows that evaluates a right annihilator, a step that takes positivity from
`z^T z` or from an independent conjugate variable, or a retained point at which `conjugate(z)^T z` differs from
the squared Euclidean norm falsifies the audit (`A5-452`).

## Over Q(i) the quadric rings of the weight slice are Cohen-Macaulay exactly when they are reduced

Ledger row A5-548 states that a quadric ring of the fiber track is Cohen-Macaulay exactly when its quadric ideal is
radical. The [run case](weight-slice-quadric-rings-case.md), written before the run, records the eight predictions and
the falsifier; [`weight_slice_quadric_rings.py`](weight_slice_quadric_rings.py) decides both properties for the
quadric ideal K of each cell over Q(i), and the record is
[`weight-slice-quadric-rings-result.json`](weight-slice-quadric-rings-result.json) (Singular 4.4.1, 43 minutes on the
Windows workstation; [run output](weight-slice-quadric-rings-run.txt), [memory sampler](weight-slice-quadric-rings-memory.txt)).

The Cohen-Macaulay test is the length of the Artinian linear section: forms that lower the dimension to 0 are a system of
parameters, whose quotient has length at least the degree, with equality exactly when the ring is Cohen-Macaulay.
Reducedness is the equality of K with the intersection of its minimal primes from `minAssGTZ`; the Seidenberg chart
certificate of the program decides none of the twelve rings, so the radical probe decides all of them. Four calibration
ideals with known answers run first and reproduce.

| Cell | Dimension, degree | Section length | Cohen-Macaulay | Reduced | Radical beyond K | Prediction |
|---|---|---|---|---|---|---|
| X- -> N-, X+ -> N+ | 4, 12 | 15 | no | no | three linear forms | holds |
| Iso -> N-, Iso -> N+ | 5, 23 | 23 | yes | yes | none | holds |
| W8 -> N-, W8 -> N+ | 6, 50 | 50 | yes | yes | none | holds |
| E8-bar -> N-, E8-bar -> N+ | 5, 11 | 20 | no | no | five linear forms | holds |

All eight cells are decided, none reached the Singular time limit, and no cell is reduced without being
Cohen-Macaulay or the reverse, so A5-548 holds over Q(i) on the weight slice (rows A5-565 to A5-569). The rows for Iso,
W8 and E8-bar agree with the reducedness already proved in A5-446, A5-447 and A5-451. The run tests the equivalence and
leaves the rank-one nilradical clause of A5-548 and E8-bar -> VB, which is not a weight-slice cell, to the next
section.
Its falsifier is a cell that is reduced and not Cohen-Macaulay or the reverse.

The gate `core-a5-weight-slice-quadric-rings` of [ci/gates.json](../../../ci/gates.json) recomputes the record under
Singular and compares it through `ci/replay_check.py`, skipping the Singular banner and the timing and load fields;
`tests/test_a5_weight_slice_quadric_rings.py` re-derives every verdict from the stored numbers without Singular and
rejects 27 mutations. The [review record](../../archive/reviews/pr936/README.md) holds the reviewers, the heads
they read and the disposition of each finding.

## Over Q(i) the nilradical module is an irrelevant ideal, and E8-bar -> VB completes the nine cells

Two programs run the tests that the eight-cell record leaves to A5-548.

[`weight_slice_module_map.py`](weight_slice_module_map.py) takes the four nonreduced cells (X- -> N-, X+ -> N+,
E8-bar -> N- and N+) with K the weight-slice quadric ideal, R its radical, N the linear forms of R and
B = Q(i)[y] / (K : R). It solves the linear system for a map theta from the coordinates of B to the span of N that
respects the Koszul relations and, for E8-bar, the Euler relation of the quadric of K : R. Those relations generate
the syzygies of the irrelevant ideal m of B, so a solution extends to a B-linear map m -> R / K. On every cell the
solution space has dimension one, its generator is invertible with entries 1, -1, 2 and +-i, R = K + N, the
sign-flipped control system has the zero solution alone, and N_K - N_R = N_A - (1 - t)^n; the map is therefore an
isomorphism of graded modules ([`weight-slice-module-map-result.json`](weight-slice-module-map-result.json),
Singular 4.4.1, 34 s; ledger row A5-640). The program also runs each cell modulo (32009, 10754) and (32029, 9115):
with every map normalized by the leading coefficient of its first image, the modular map equals the Q(i) map with i
sent to the root. The same system on the header slices modulo 32009, 32029 and 32057 is the
`module-map` row kind of the [structure probes](../a5-exceptional-fibers/structure/README.md) (A5-638).

[`e8_vb_quadric_ring_qi.py`](e8_vb_quadric_ring_qi.py) reruns the Q(i) relations of E8-bar -> VB from
`../a5-char0-transfer/quadric_lift.py` (A5-315), requires their reduction at (32029, 9115) to equal the retained K2,
and passes the 21 quadrics on 10 generators to `weight_slice_quadric_rings.decide`: dimension 4, degree 7, linear
section of length 7, so Cohen-Macaulay, and K radical
([`e8-vb-quadric-ring-qi-result.json`](e8-vb-quadric-ring-qi-result.json), 171 s; A5-641). With the eight cells
above, the nine quadric rings of the fiber track are Cohen-Macaulay exactly when reduced over Q(i).

The gates `core-a5-weight-slice-module-map` and `core-a5-e8-vb-quadric-ring-qi` of
[ci/gates.json](../../../ci/gates.json) replay the two records, skipping the Singular banner;
`tests/test_a5_weight_slice_module_map.py` and `tests/test_a5_e8_vb_quadric_ring_qi.py` apply each program's check
to a fixture and reject 12 and 7 mutations.

[`slice_module_map_comparison.py`](slice_module_map_comparison.py) compares the E8-bar module maps of the two slices
entry by entry. The substitution G of the 21 generators that the change of slice induces (A5-598, retained over Q(i)
in `../a5-exceptional-fibers/working/runs/e8-induced-slice-map/`) is reduced at a prime and a root of -1 together
with the weight-slice relations; the program solves the system on the reduced weight-slice ideal and on the retained
header-slice ideal and tests G(theta_w(x)) = c theta_h(G(x)) on the five coordinates x of B_w, with G(x) taken modulo
the linear forms of K_h : R_h. On N- at 32009, 32029 and 32057 and on N+ at 32009 and 32029 the solved maps equal the
retained ones in their own normalizations (the Q(i) map of A5-640 with i sent to the root; the header map of A5-638
with its free coordinate set to 1), and one scalar relates them: c = i / 2, i the root of -1 of the cell
([`slice-module-map-comparison-result.json`](slice-module-map-comparison-result.json), Singular 4.4.1, 25 s on one worker
and 4.5 s on five; ledger row A5-643). The identity is forced by A5-598 and the one-dimensional solution spaces, since G carries the radical,
its linear forms and the colon ideal of one slice to those of the other; the run confirms that the two retained
maps, found in unrelated coordinates, are one intrinsic map, and adds no independent evidence for those rows. Three controls find no scalar: two weight-slice images
exchanged, G perturbed on the leading variable of the first image, and two header coordinates of B_h exchanged.
The gate `core-a5-slice-module-map-comparison` replays the record.

With `--family x` the program runs the same test on same-sign X, under the substitution of the 15 generators that
[`x-induced-slice-map/`](../a5-exceptional-fibers/working/runs/x-induced-slice-map/README.md) retains over Q(i)
(ledger row A5-644): three coordinates of B, a plane with no Euler term, and R taken as the one minimal prime. On
X- -> N- and X+ -> N+ at 32009, 32029 and 32057 the solved maps equal the retained ones and one scalar relates them:
c = 1 / 2 for X- -> N- and c = -1 / 2 for X+ -> N+ at every prime
([`x-slice-module-map-comparison-result.json`](x-slice-module-map-comparison-result.json), Singular 4.4.1, 2.5 s on six
workers; ledger row A5-645). The value i / 2 of E8-bar, written down before the run, did not occur; the scalar depends
on the two normalizations, and its sign follows the signs by which the retained X+ maps differ from the X- maps. The
same three controls find no scalar, and the identity is forced in the same way, so the run confirms A5-638, A5-640
and A5-644 together and is no independent evidence for any of them. The gate
`core-a5-x-slice-module-map-comparison` replays the record, and `tests/test_a5_slice_module_map_comparison.py`
rejects 22 mutations of an E8-bar fixture and 10 of an X fixture.

[`x_sign_transport.py`](x_sign_transport.py) locates the opposite signs of that scalar. The sign isomorphism of the
two header presentations that `../a5-exceptional-fibers/witnesses.jsonl` retains (negate t9; signs c on the 15
generators) carries K_h(X-) onto K_h(X+), and with the slice maps G-, G+ of A5-644 it defines the substitution
S_w = G+^{-1} S_h G- of the weight-slice generators. Over Q(i) S_w is a diagonal matrix of signs
(-1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, -1, -1, -1) and carries K_w(X-) onto K_w(X+); the complex conjugate of
K_w(X-) is K_w(X+) as well. Each substitution carries the module map of X- to a scalar multiple of the module map of
X+, both in the normalization of their retained records: lambda_h = -1 on the header slice and lambda_w = 1 on the
weight slice, at 32009, 32029 and 32057, with c+ / c- = lambda_h / lambda_w = -1
([`x-sign-transport-result.json`](x-sign-transport-result.json), Singular 4.4.1, 4 s on the default worker pool, at most one worker for each of its ten items, and 11 s on one worker;
ledger row A5-647). The three values were written down before the run and held. The identity is forced by A5-644,
A5-645 and the one-dimensional solution spaces, so the run is no independent evidence for them; its content is where
the sign sits: the retained header-slice maps of X- and X+ differ by a sign under the isomorphism, and the retained
weight-slice maps agree. Both scalars can be read off the retained maps and the sign vector without a run; the run
adds the matrix of S_w, the transport of the ideals over Q(i) and the controls. S_w followed by complex conjugation
is then a semilinear involution that maps K_w(X-) to itself (a deduction from the two measured facts). The run also finds the J and G sign vectors of the witness at 32057, where
`witnesses.jsonl` has no row, and no substitution with one more generator negated carries ideal to ideal, on either
slice. The gate `core-a5-x-sign-transport` replays the record, and `tests/test_a5_x_sign_transport.py` rejects 24
mutations of a fixture.

## Investigated questions

### Does the antiholomorphic first-order part survive on a boundary kernel?

The question matters because a surviving antiholomorphic restriction would make the first-order Gauss map only
real-linear and would rule out a complex-algebraic description at that order. The cheapest decisive probe splits the
bordered-matrix derivative and restricts its antiholomorphic part to exact kernel frames at canonical and moved
points. The restriction vanishes at all 21 points, for the scalar-row mechanism above. A nonzero restriction at any
exact point falsifies the result. Evidence: [`incidence-census-result.json`](incidence-census-result.json).

### Is the zero scalar row sampled or structural?

The question matters because a sampled vanishing result gives no control between tested representatives. The cheapest
decisive probe is the symbolic projection of the bordered-kernel equation above. **Inferred:** every partner of every
nonzero doubly pure element has zero scalar coordinate, so the antiholomorphic restriction vanishes on the whole
nonzero locus. A valid partner with nonzero `e_0` or `e_16` coordinate, or a failed identity in the retained proof
record, falsifies the result. Evidence: [`partner-purity-result.json`](partner-purity-result.json).

### Can canonical-representative local data be applied to every retained degeneration?

The question matters because the non-compact stratum symmetry does not lift to kernels, and several retained paths
end at exact points different from the canonical regularity representatives. The cheapest decisive probe groups paths
by their literal boundary coefficients and recomputes the transverse germ at the selected points. Nine exact points
support all 33 paths and reproduce every tested orbit and germ invariant. The result licenses point-specific local
analysis, not kernel transport. A mismatched local invariant or a path outside the recomputed tangent cone falsifies
the result. Evidence: [`path-supported-basepoints-result.json`](path-supported-basepoints-result.json).

### Does one blow-up resolve every nullity-8 to nullity-12 kernel Gauss map?

The question matters because a projective direction on which the first-order form vanishes carries additional
higher-order limits. The cheapest decisive probe eliminates each tangent cone through the exact first-order form and
measures the zero fiber. Eight incidences have no projective zero direction, while seven do. Three of those seven have
an identically zero first-order map. Therefore one blow-up does not resolve the whole family. A nonempty degeneracy
locus in any of the eight resolved rows, or an empty locus in a row classified exceptional, falsifies the result.
Evidence: [`first-order-normal-cones-result.json`](first-order-normal-cones-result.json).

### Which exceptional passages are invisible on their whole first-order tangent cone?

The question matters because an isolated base direction needs a local correction, whereas an identically zero map
needs a full second-order model. The cheapest decisive probe compares the first-order image dimension with the
tangent-cone and zero-fiber dimensions. E8-bar, `X_+`, and `X_-` into `VB` have empty projective first-order images;
their zero fibers equal their whole tangent cones. A nonzero effective form on any of those three cones falsifies the
result. Evidence: [`first-order-normal-cones-result.json`](first-order-normal-cones-result.json).

### Do the two E8-bar sheets collapse to one first-order image component?

The question matters because a collapse would identify the sheetwise attaching data before higher-order corrections.
The cheapest probe compares the minimal components of each two-sheet germ with the eliminated image. Along `V`,
`V^a_+`, and `V^a_-`, both the germ and the first-order image have two minimal components. **Inferred:** the sheets
therefore have distinct first-order image closures: the Zariski-continuous image of an irreducible sheet has
irreducible closure, so two image components cannot come from one collapsed common closure. The statement does not
exclude higher-order intersections or equality after adding exceptional limits. A radical replay yielding one image
component, or a sheet mapping wholly into the other sheet’s image, falsifies the result. Evidence:
[`first-order-normal-cones-result.json`](first-order-normal-cones-result.json) and the
[regularity record](../a5-strata-regularity/README.md#theorem-6-transverse-germs).

### Does a first-order degeneracy direction determine its higher-order plane?

The question matters because a positive answer would make one normal blow-up sufficient after a pointwise correction.
The cheapest decisive probe fixes the first coefficient and varies exact second coefficients. The `W8`-to-`VB`
witnesses give different four-planes with three-dimensional intersection, so the answer is negative in general. The
`Iso`-to-`VB` control pair gives the same plane, so second-jet dependence is not automatic. Equality of the two `W8`
planes, or failure of either exact arc, falsifies the result. Evidence:
[`schur-degeneracy-witnesses-result.json`](schur-degeneracy-witnesses-result.json).

## Replay

```sh
export GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096
export GOROROBA_WORKERS=4
export PYTHON="${PYTHON:-python3}"
"$PYTHON" -B -W error docs/evidence/a5-kernel-attachments/incidence_census.py --self-test
"$PYTHON" -B -W error docs/evidence/a5-kernel-attachments/boost_e8_vb_quadrics.py --check
"$PYTHON" -B -W error -O docs/evidence/a5-kernel-attachments/incidence_census.py --self-test
"$PYTHON" docs/evidence/a5-kernel-attachments/incidence_census.py \
    --check docs/evidence/a5-kernel-attachments/incidence-census-result.json
"$PYTHON" -B -W error docs/evidence/a5-kernel-attachments/partner_purity.py --self-test
"$PYTHON" -B -W error -O docs/evidence/a5-kernel-attachments/partner_purity.py --self-test
"$PYTHON" docs/evidence/a5-kernel-attachments/partner_purity.py \
    --check docs/evidence/a5-kernel-attachments/partner-purity-result.json
prlimit --as=17179869184 -- "$PYTHON" -B -W error \
    docs/evidence/a5-kernel-attachments/holomorphic_kernel_lemma.py --self-test
prlimit --as=17179869184 -- "$PYTHON" -B -W error -O \
    docs/evidence/a5-kernel-attachments/holomorphic_kernel_lemma.py --self-test
prlimit --as=17179869184 -- "$PYTHON" docs/evidence/a5-kernel-attachments/holomorphic_kernel_lemma.py \
    --check docs/evidence/a5-kernel-attachments/holomorphic-kernel-lemma-result.json
"$PYTHON" -B -W error docs/evidence/a5-kernel-attachments/schur_entry_forms.py --self-test
"$PYTHON" -B -W error docs/evidence/a5-kernel-attachments/schur_entry_forms.py \
    --check docs/evidence/a5-kernel-attachments/schur-entry-forms-result.json
prlimit --as=17179869184 -- "$PYTHON" -B -W error \
    docs/evidence/a5-kernel-attachments/holomorphic_gauss_fibers.py --self-test
prlimit --as=17179869184 -- "$PYTHON" -B -W error -O \
    docs/evidence/a5-kernel-attachments/holomorphic_gauss_fibers.py --self-test
prlimit --as=17179869184 -- "$PYTHON" docs/evidence/a5-kernel-attachments/holomorphic_gauss_fibers.py \
    --check docs/evidence/a5-kernel-attachments/holomorphic-gauss-fibers-result.json
"$PYTHON" -B -W error docs/evidence/a5-kernel-attachments/path_supported_basepoints.py --self-test
"$PYTHON" -B -W error -O docs/evidence/a5-kernel-attachments/path_supported_basepoints.py --self-test
"$PYTHON" docs/evidence/a5-kernel-attachments/path_supported_basepoints.py \
    --check docs/evidence/a5-kernel-attachments/path-supported-basepoints-result.json
"$PYTHON" -B -W error docs/evidence/a5-kernel-attachments/first_order_normal_cones.py --self-test
"$PYTHON" -B -W error -O docs/evidence/a5-kernel-attachments/first_order_normal_cones.py --self-test
"$PYTHON" docs/evidence/a5-kernel-attachments/first_order_normal_cones.py \
    --check docs/evidence/a5-kernel-attachments/first-order-normal-cones-result.json
"$PYTHON" -B -W error docs/evidence/a5-kernel-attachments/schur_degeneracy_witnesses.py --self-test
"$PYTHON" -B -W error -O docs/evidence/a5-kernel-attachments/schur_degeneracy_witnesses.py --self-test
"$PYTHON" docs/evidence/a5-kernel-attachments/schur_degeneracy_witnesses.py \
    --check docs/evidence/a5-kernel-attachments/schur-degeneracy-witnesses-result.json
prlimit --as=17179869184 -- "$PYTHON" -B -W error \
    docs/evidence/a5-kernel-attachments/nullity16_basepoints.py --self-test
prlimit --as=17179869184 -- "$PYTHON" -B -W error -O \
    docs/evidence/a5-kernel-attachments/nullity16_basepoints.py --self-test
prlimit --as=17179869184 -- "$PYTHON" docs/evidence/a5-kernel-attachments/nullity16_basepoints.py \
    --check docs/evidence/a5-kernel-attachments/nullity16-basepoints-result.json
prlimit --as=17179869184 -- "$PYTHON" -B -W error \
    docs/evidence/a5-kernel-attachments/nullity16_rees_fibers.py --self-test
prlimit --as=17179869184 -- "$PYTHON" -B -W error -O \
    docs/evidence/a5-kernel-attachments/nullity16_rees_fibers.py --self-test
prlimit --as=17179869184 -- "$PYTHON" docs/evidence/a5-kernel-attachments/nullity16_rees_fibers.py \
    --check docs/evidence/a5-kernel-attachments/nullity16-rees-fibers-result.json
"$PYTHON" -B -W error docs/evidence/a5-kernel-attachments/nullity8_fiber_import.py \
    --check docs/evidence/a5-kernel-attachments/nullity8-fiber-import-result.json
"$PYTHON" -B -W error docs/evidence/a5-kernel-attachments/boost_fiber_variation.py \
    --check docs/evidence/a5-kernel-attachments/boost-fiber-variation-result.json
"$PYTHON" -B -W error docs/evidence/a5-kernel-attachments/composed_limit_sections.py \
    --check docs/evidence/a5-kernel-attachments/composed-limit-sections-result.json
"$PYTHON" -B -W error docs/evidence/a5-kernel-attachments/weight_slice_fiber_relations.py \
    --check docs/evidence/a5-kernel-attachments/weight-slice-fiber-relations-result.json
```

The `--check` command constructs the sorted, two-space-indented JSON plus its final newline in memory and compares
the UTF-8 bytes with the retained record. The command writes no record. The result contains integers, rationals,
exact symbolic expressions, and booleans; it contains no floating-point observations.
