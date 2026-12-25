# A_5 kernel bundles on the nullity-eight strata

This evidence directory executes the
[nullity-eight kernel-bundle program](../../design/a5-kernel-bundles-nullity8-program.md). The first exact result
computes the connected compact `G_2 x U(1)` tangent ranks on the five complex nullity-eight orbits from the
[regularity record](../a5-strata-regularity/README.md): `W8`, E8-bar, the isotropic orbit `Iso`, and the two branches
`X_+` and `X_-`. The record gives complete compact-orbit invariants and moduli spaces, connected stabilizer strata,
boundary-limit comparisons, unit-section topology, the principal-Pfaffian transition atlas, and ordinary and stable
bundle classes for all five orbits. The full Grassmannian attaching limit sets remain open.

Every calculation uses integer, rational, or Gaussian-rational arithmetic. The nine retained JSON files are the
`--out` products of `compact_orbit_ranks.py`, `w8_orbit_moduli.py`, `remaining_orbit_moduli.py`,
`stabilizer_fiber_samples.py`, `stabilizer_strata.py`, `boundary_specializations.py`,
`unit_section_topology.py`, `kernel_transition_atlas.py`, and `kernel_bundle_classes.py` in this directory. Each
producer carries a byte-exact `--check` and mutation-bearing `--self-test`.

The [independent verification](verification.md) re-derives all five statement groups from the Cayley-Dickson
specification at separately constructed moved points and reports no refutation. Its producer and two outputs remain
independent artifacts and are not imported by the nine producers in this record.

## Every nullity-eight orbit has generic compact rank fifteen

The connected compact symmetry acting on a unit section has fourteen compact `G_2` generators and the lifted base
phase, for dimension fifteen. The producer evaluates its tangent map at the recorded representative of each orbit
and at three exact moved points. The moves use rational exponentials of nilpotent `G_2(C)` derivations and rational
`SO(2,C)` boosts. Every moved point retains left nullity eight and the same closure-membership pattern as its
representative.

Two exact implementations compute every tangent rank. The first applies the committed 32 by 32 base matrices from
the constant kernel-symmetry solve. The second independently applies the compact octonion derivations to the two
complex seven-vector blocks and appends the direct complex phase tangent. The implementations agree on all twenty
points.

| Orbit | Unit-section dimension | Representative rank | Ranks after exact noncompact moves | Maximum observed rank | Generic local quotient dimension |
| --- | ---: | ---: | --- | ---: | ---: |
| `W8` | 23 | 12 | 15, 15, 15 | 15 | 8 |
| E8-bar | 21 | 12 | 12, 15, 15 | 15 | 6 |
| `Iso` | 21 | 15 | 15, 15, 15 | 15 | 6 |
| `X_+` | 19 | 12 | 12, 15, 15 | 15 | 4 |
| `X_-` | 19 | 12 | 12, 15, 15 | 15 | 4 |

The pointwise rows are **Observed** in the result record. The generic statement is **Inferred** from those exact
rows: rank fifteen is the largest possible rank of the fifteen-generator tangent matrix, and the nonvanishing of a
maximal minor persists on an open neighborhood. The minor is real-analytic on the connected unit section, so the
zero set of that nonzero minor is nowhere dense. Therefore every orbit has generic compact tangent rank fifteen.
The local dimensions of the principal compact-orbit quotients are the unit-section dimensions minus fifteen,
namely eight on `W8`, six on E8-bar and `Iso`, and four on both `X` branches.

The representative data also expose a real compact-orbit refinement inside four complex orbits. The recorded points
of `W8`, E8-bar, `X_+`, and `X_-` have rank twelve even though each orbit contains rank-fifteen points. The recorded
`Iso` point already lies in the full-rank locus. The calculation does not yet identify every lower-rank compact
stratum.

The falsifier was a disagreement between the two exact rank implementations, a moved point that changed nullity or
open-orbit membership, failure to reach the full compact rank on any orbit, or a phase-deletion mutation that left
every downstream rank unchanged. None occurred. The mutation lowers at least one computed tangent rank.

## `W8` has a complete eight-dimensional invariant quotient

Write the original complex seven-vector blocks as

`u=a+i b,  v=c+i d`.

The open `W8` orbit satisfies

`u dot u=v dot v=q!=0,  u dot v=0`.

The unit condition is

`norm(a)^2+norm(b)^2+norm(c)^2+norm(d)^2=1`.

A common phase multiplies `q` by its square. Choose a phase that makes `q=r>0`; the two choices differ by the
residual phase `-1`, which sends `(a,b,c,d)` to `(-a,-b,-c,-d)`. In this phase slice the real Gram matrix has the
exact form

```text
G(r,A,E,F) =
[[A,   0,  E,  F],
 [0, A-r, -F,  E],
 [E,  -F,  C,  0],
 [F,   E,  0, C-r]],

C = 1/2+r-A.
```

Consequently the Gram part of the quotient is the four-dimensional spectrahedron

`B_W={G(r,A,E,F) positive semidefinite: r>0}`.

The trace-one condition is already built into the displayed value of `C`. Positive definiteness gives the
real-frame-rank-four interior; matrix ranks three and two give its boundary strata. The exact producer reconstructs
this matrix from every fixture rather than accepting the formula as a pass flag.

Gram data alone does not classify a real four-frame under compact `G_2`. Let

`tau_ijk=phi(x_i,x_j,x_k)` and `psi_1234=psi(x_1,x_2,x_3,x_4)`

for `(x_1,x_2,x_3,x_4)=(a,b,c,d)`, where `phi(x,y,z)=<x cross y,z>` is the octonion associative three-form. The
coassociative four-form is computed from

`psi(a,b,c,d)=<a cross b,c cross d>-<a,c><b,d>+<a,d><b,c>`.

Put `lambda=(tau_234,-tau_134,tau_124,-tau_123)`. The producer verifies the exact identity

`lambda^T G lambda + psi_1234^2 = det(G)`.

After Gram–Schmidt on a rank-four frame, the four `tau` values and `psi` therefore form a point of `S^4`. The
residual common sign reverses the four `tau` coordinates and fixes `psi`, so the fiber over the rank-four interior is

`S^4 / ((tau,psi)~(-tau,psi))`,

equivalently the suspension of `RP^3`. Over a rank-three Gram matrix, one normalized three-form value lies in
`[-1,1]` and the residual sign identifies its endpoints symmetrically; over rank two, Gram data is complete.

**Inferred completeness.** Equal Gram matrices give the same lexicographic Gram–Schmidt transformation. For rank at
most two, compact `G_2` transitivity on ordered orthonormal two-frames maps one frame to the other. For rank three,
map the first two orthonormal vectors, put `h=x_1 cross x_2`, and decompose the third as
`alpha h+w`. The value `alpha=phi(x_1,x_2,x_3)` is fixed by the invariants; the `SU(2)` stabilizer of the ordered
two-frame acts transitively on the unit sphere in the four-dimensional quaternionic complement, so it maps `w`.
For rank four with `abs(alpha)<1`, that normalization fixes the residual `SU(2)` element, and the remaining four form
coordinates determine the fourth orthonormal vector. At `abs(alpha)=1`, the first three vectors form an associative
three-frame and its `SU(2)` stabilizer is transitive on the complementary three-sphere. This proves that the displayed
data separates every compact `G_2` orbit. Quotienting by the explicit common phase proves that the stratified space
above is the `G_2 x U(1)` moduli space.

The exact differential supplies an independent local check. The five `W8` unit constraints have rank five, leaving
a 23-dimensional tangent space. On every moved point with compact tangent rank fifteen, the raw Gram-and-form
invariant differential has rank nine. Its level-set tangent kernel therefore has dimension fourteen, exactly the
compact `G_2` tangent rank; the phase supplies the ninth invariant direction before the final circle quotient.

The falsifier was a failure of the form identity or Gram reconstruction, a compact tangent that changed the raw
invariants, a generic raw invariant differential whose kernel exceeded the `G_2` tangent, two equal invariant tuples
with distinct rank-stratified normal forms, or survival of the four-form or one-block-phase mutation. None occurred.
The exact fixtures cover real frame ranks two, three, and four. The mutations respectively break the form identity
and the `W8` constraint derivative.

## The remaining four moduli are complete invariant-image quotients

The same ordered real four-frame

`(a,b,c,d)=(Re(u),Im(u),Re(v),Im(v))`

describes E8-bar, `Iso`, `X_+`, and `X_-`. Before the common-phase quotient, its real Gram matrix, four associative
three-form values, and coassociative four-form value form a complete compact `G_2` invariant. E8-bar also requires
the middle complex coordinate `mu`, which compact `G_2` fixes. The rank-stratified Gram-Schmidt normal-form argument
given for `W8` applies to every ordered real four-frame, so restricting the invariant map to any one of these four
orbits preserves completeness.

The common phase acts on the frame by

```text
(a,b,c,d) -> (cos(t)a-sin(t)b, sin(t)a+cos(t)b,
              cos(t)c-sin(t)d, sin(t)c+cos(t)d).
```

If `T(t)=diag(R(t),R(t))`, the Gram matrix transforms as `G -> T(t) G T(t)^T`, the associative values transform by
the third exterior power of `T(t)`, and the coassociative value stays fixed because `det(T(t))=1`. The middle pair
`(Re(mu),Im(mu))` transforms by `R(t)`. The producer checks this action exactly at a quarter turn on every fixture.

The resulting moduli spaces are therefore the following explicit invariant-image quotients:

- E8-bar: the complete invariant image in the unique phase gauge `mu>0` real. The open orbit has `mu!=0`, because
  its representative has nonzero `mu` and the `H` action only rescales that coordinate by a nonzero scalar.
- `Iso`: the complete invariant image of its unit section modulo the displayed circle action.
- `X_+` and `X_-`: the corresponding complete invariant images modulo the same circle action.

These descriptions retain the orbit equations as the defining restrictions on the invariant images; they do not
replace those images by an unproved ball or manifold model. Their principal dimensions follow from exact tangent
ranks:

| Orbit | Unit-section tangent dimension | Raw `G_2` invariant rank | Raw level-set dimension | Phase-quotient dimension |
| --- | ---: | ---: | ---: | ---: |
| E8-bar | 21 | 7 | 14 | 6 |
| `Iso` | 21 | 7 | 14 | 6 |
| `X_+` | 19 | 5 | 14 | 4 |
| `X_-` | 19 | 5 | 14 | 4 |

The table is **Observed** at every fixture with compact tangent rank fifteen. The fixtures also cover real-frame
ranks three and four on E8-bar and both `X` branches, and rank four on `Iso`. The equality between the
fourteen-dimensional invariant level-set kernel and the compact `G_2` tangent supplies the local completeness check;
the normal-form argument supplies global separation.

The falsifier was an incorrectly sized unit-section tangent, motion of an invariant along compact `G_2`, a generic
level-set kernel larger than the compact `G_2` tangent, failure of the phase direction to remove one quotient
dimension, disagreement with the explicit quarter-turn action, failure of the rank-stratified normal form, or
survival of a tangent or four-form mutation. The exact checks satisfy each measured condition. The planted
one-block phase leaves the orbit tangent, and deletion of the four-form correction breaks the form identity.

## Exact samples expose two `SU(2)` fiber representations

[`stabilizer-fiber-samples-result.json`](stabilizer-fiber-samples-result.json) solves the connected compact point
stabilizer on the representative and three exact noncompact moves in each nullity-eight orbit. For each point, the
producer independently recomputes the compact tangent rank, constructs a `J`-adapted basis of the complex rank-four
kernel, restricts the stabilizer's domain action to that basis, and verifies kernel preservation and every represented
Lie bracket.

Thirteen fixtures have full compact tangent rank fifteen. Their connected stabilizer is trivial, as the open-rank
condition also proves generically, and the fiber is `4 V_0` for the trivial group. Seven lower-rank fixtures have
compact tangent rank twelve, zero-dimensional stabilizer center, three-dimensional derived algebra, and a
negative-definite Killing form. Their connected stabilizer is `SU(2)`: each fiber contains an odd-highest-weight
doublet, so the represented group does not factor through `SO(3)`.

The inverse-Killing Casimir separates two fiber types:

| Orbit and sampled compact stratum | Connected stabilizer | Complex rank-four fiber |
| --- | --- | --- |
| `W8`, recorded representative | `SU(2)` | `2 V_1` |
| E8-bar, representative and first unipotent move | `SU(2)` | `2 V_0 + V_1` |
| `X_+`, representative and first unipotent move | `SU(2)` | `2 V_0 + V_1` |
| `X_-`, representative and first unipotent move | `SU(2)` | `2 V_0 + V_1` |
| every sampled rank-fifteen point | trivial | `4 V_0` |

The producer also evaluates the two explicit Mostow-adapted core points. Put `m=e_1-i e_2`. The `X_+` point is
`(m+e_3,0,-i m+i e_3)`, and the `X_-` point is `(m+e_3,0,i m-i e_3)`. Both points remain in their respective open
orbits, have compact `G_2 x U(1)_phase` stabilizer `SU(2)`, and give the fiber `2 V_0+V_1`. The topology producer
adds the compact boost and computes the full adapted stabilizer `SU(2)` plus one circle, of dimension four. The
bundle-class producer reads these core rows rather than the non-adapted representative rows for both `X` branches.

For `2 V_1`, the Casimir spectrum is `3/8` with multiplicity four. For `2 V_0+V_1`, the spectrum is zero with
multiplicity two and `3/8` with multiplicity two. The different representations refute a single universal fiber
type for all `SU(2)` stabilizer loci. The result is **Observed** on the twenty exact fixtures. The open-rank argument
proves the trivial connected stabilizer on a generic neighborhood in every orbit. The samples do not yet prove that
the zero and `su(2)` algebras exhaust all compact stabilizer strata, nor do they locate every jump locus in the
complete invariant quotients.

The falsifier was a stabilizer dimension different from fifteen minus the independent tangent rank, a stabilizer
direction moving the point or escaping the kernel, failure to commute with `J`, a represented-bracket mismatch, or a
mutation that survived. Those checks pass. The proposed constancy across all `SU(2)` samples fails in the measured
way above and therefore becomes a required orbit-specific stratum distinction. The moving-direction and perturbed
fiber-action mutations fail the point-fixing and bracket checks, respectively.

## Frame rank, associativity, and phase fixed points give all connected stabilizer strata

The complete invariant coordinates turn stabilizer classification into two finite conditions. First, a connected
phase projection must fix the complete `G_2` invariant tuple. Second, after the phase projection is removed, the
stabilizer is the pointwise compact `G_2` stabilizer of the real frame.

The phase projection vanishes on `W8`, E8-bar, `X_+`, and `X_-`. On `W8`, the nonzero common complex-bilinear square
rotates with phase weight two. E8-bar has nonzero `mu`, which rotates with phase weight one. Each open `X` branch lies
outside `Iso`, so at least one complex-bilinear pairing is nonzero and again has phase weight two. Any of these
nonzero scalars forces the infinitesimal phase coefficient to vanish.

The standard compact `G_2` frame isotropy gives the remaining classification. The compact group is transitive on
ordered orthonormal two-frames with pointwise stabilizer `SU(2)`; that `SU(2)` acts transitively on the unit sphere
in the quaternionic complement. Consequently the pointwise stabilizer is `SU(2)` for a real two-frame and for an
associative real three-frame, and it is trivial for a nonassociative real three-frame or a real frame of rank at
least four. The octonionic cross-product model, associative and coassociative planes, and these compact `G_2`
isotropy facts are standard inputs from Reese Harvey and H. Blaine Lawson Jr., “Calibrated Geometries,” *Acta
Mathematica* 148 (1982), 47–157, section IV. For a rank-three frame, associativity is expressed entirely in the
recorded invariants: for any independent triple of frame vectors,

`phi(x_i,x_j,x_k)^2 = det(G_{ijk})`.

The orbit equations give the frame-rank minima. `W8` has rank at least two. E8-bar and both `X` branches have rank at
least three, because at rank at most two their cross-product equation forces a lower orbit. The open `Iso` orbit has
rank four, because a positive real three-plane cannot contain two independent complex-isotropic vectors after
complexification.

`Iso` is the exceptional phase case. Its isotropic equations make the Gram matrix circle-fixed, and the
coassociative four-form is always fixed. The third exterior power of the common phase rotation fixes the four
associative three-form values exactly when all four vanish. At such a point the real frame has rank four and hence
trivial pointwise stabilizer. Completeness of the invariant tuple then gives a unique compensating `G_2` element for
each phase; uniqueness makes these elements a circle homomorphism. Thus the connected stabilizer is the graph of
`U(1)`. Away from this coassociative locus, the connected stabilizer is trivial.

The full connected-stratum list is:

| Orbit | Invariant locus | Connected stabilizer | Complex rank-four fiber |
| --- | --- | --- | --- |
| `W8` | real-frame rank two or associative rank three | `SU(2)` | `2 V_1` |
| `W8` | nonassociative rank three or rank four | trivial | `4 V_0` |
| E8-bar | associative rank three | `SU(2)` | `2 V_0 + V_1` |
| E8-bar | rank four | trivial | `4 V_0` |
| `Iso` | all four associative three-form values zero | `U(1)` | `C_0 + 2 C_(-3) + C_(-2)` |
| `Iso` | associative three-form vector nonzero | trivial | `4 V_0` |
| `X_+`, `X_-` | associative rank three | `SU(2)` | `2 V_0 + V_1` |
| `X_+`, `X_-` | rank four | trivial | `4 V_0` |

[`stabilizer-strata-result.json`](stabilizer-strata-result.json) checks this criterion against all twenty prior
fixtures and adds exact canonical points for the missing loci. The associative rank-three `W8` frame
`(e_1,(3/5)e_3,(4/5)e_2,0)` remains in the open orbit and has the same `2 V_1` fiber as the rank-two point. A
deterministic enumeration finds seven coordinate coassociative four-planes. One signed complex null two-plane on
each plane lies in open `Iso`, has compact tangent rank fourteen, and gives the same phase-normalized circle weights
`0,-3,-3,-2`; the opposite sign lies on `B9`. These rows establish that the `Iso` circle locus is nonempty and that
the weights agree across all seven coordinate realizations.

The falsifier was a frame below the claimed rank minimum, a phase projection away from the circle-fixed invariant
locus, an unclassified open-`Iso` circle fixed point, disagreement between the rank/associativity criterion and an
exact compact rank, or survival of a three-form or phase-projection mutation. The twenty sampled rows and eight new
canonical rows satisfy the classification. Ignoring the three-form vector misclassifies sampled `Iso` points, and
deleting the measured phase projection misclassifies every coassociative `Iso` point.

## Thirteen boundary incidences have path-dependent kernel limits

[`boundary-specializations-result.json`](boundary-specializations-result.json) covers all fifteen incidences from a
nullity-eight orbit to a nullity-twelve orbit in its committed closure table. The 33 exact paths include at least two
approaches to one verified point of every boundary orbit. After substitution into the closure generators, a path of
degree `e` gives polynomials of degree at most `e` times the largest generator degree. Vanishing at one more rational
parameter than that bound proves containment of the whole curve. Each boundary point has left nullity twelve, and
the samples at parameters one, two, and three have left nullity eight and the expected open-orbit pattern.

Write the bordered skew matrix along a path as

`A(t) = A_0 + t A_1 + t^2 A_2`.

The nullity-twelve boundary kernel `K_0` has complex dimension six. When the restriction of `A_1` to `K_0` has rank
two, its four-dimensional kernel is the limiting nullity-eight kernel. When the first restriction vanishes, the
producer instead takes the kernel of the second-order effective skew form

`D_2 + C_1^T B_0^-1 C_1`,

where `B_0` is an invertible principal block of `A_0`, `C_1` is the first-order coupling to that block, and `D_2` is
the restriction of `A_2` to `K_0`. Every effective form has rank two. Every resulting four-plane lies in `K_0`,
admits the required formal first-order lift, and has an exact two-dimensional complement in `K_0`.

Exact approaches to the same boundary point give different limiting four-planes in these thirteen incidences:

- E8-bar to `B9`, `V`, `VB`, `V^a_+`, and `V^a_-`;
- `Iso` to `B9` and `VB`;
- `W8` to `B9` and `VB`;
- `X_+` to `VB` and `V^a_+`;
- `X_-` to `VB` and `V^a_-`.

Each unequal pair is an **Observed** counterexample to a path-independent inclusion. The two remaining incidences,
`X_+` to `B9` and `X_-` to `B9`, have equal limits on the two exact approaches. **Inferred:** the inclusion is
canonical by the constant-rank lemma. If `A(t)` has constant rank along the boundary orbit and `F` frames
`ker(A(0))`, then `F^T A'(0) F=0`; first-order limits depend only on the normal component. The producer verifies all
sixteen boundary-orbit tangent restrictions as zero on both branches. The reduced transverse germ is one smooth
complex normal line generated by `d`, and the producer computes

`F^T A(i d) F = i F^T A(d) F`

with both restricted forms of rank two. Hence every nonzero complex normal multiple gives a nonzero scalar multiple
of the same restricted form and has the same four-dimensional kernel. Tangential approaches whose first nonzero
normal term occurs at higher order reduce to that same form. The full three-dimensional boundary stabilizer also
preserves the limiting plane, providing a compatible necessary check. Thus a nullity-eight kernel is not
canonically a subspace of the adjacent nullity-twelve kernel in general; only these two incidences carry the
canonical inclusion established here.

For each of the thirteen path-dependent incidences, the unequal limits prove that the attaching datum is not one
inclusion of a rank-four kernel into the boundary rank-six kernel. The 33 paths do not compute the full set of limits
in `Gr(4,K_0)`, namely the fiber of the closed kernel Gauss graph over the boundary point. That limit set is the
attaching data required by roadmap item 6, and it remains open.

The two middle-coordinate sheets approaching each aligned E8-bar boundary `V^a_+` and `V^a_-` have the same
four-plane for the tested normal direction. A boundary-stabilizer unipotent move produces a four-plane whose
intersection with that sheet limit has dimension three, so each full incidence remains path-dependent. Equality of
the two tested sheet limits is one comparison inside the unknown limit set; it supplies neither the full local
attaching data nor equality of the bundles over the two sheets.

For each path, the producer also solves the connected compact stabilizer fixing every coefficient of the path and
decomposes the limiting plane, its quotient, and the full boundary kernel. Fourteen paths preserve `SU(2)` and give

`(2 V_0 + V_1) + V_1 = 2 V_0 + 2 V_1`.

The other nineteen paths have trivial preserved connected stabilizer and give

`4 V_0 + 2 V_0 = 6 V_0`.

All represented brackets agree, every limiting plane is invariant under its path stabilizer, and every direct sum
matches the independently decomposed boundary representation.

The falsifier was a missing declared incidence, an unproved degeneration, a boundary or nearby nullity other than
twelve or eight, a limiting or quotient dimension other than four or two, a plane escaping the boundary kernel, a
claimed canonical plane changed by another approach, a preserved stabilizer moving the plane, a representation sum
different from the boundary representation, or a surviving mutation. Adding a middle-coordinate term to the
`W8`-to-`B9` path breaks closure containment. Deleting the second-order Schur correction on the
E8-bar-to-`V^a_+` path changes the effective rank from two to six. Adding one split-coordinate basis vector to the
imaginary normal breaks the exact scalar relation and the downstream `X_+`-to-`B9` canonicity certificate. All three
mutations fail downstream checks.

## The unit sections retract onto three compact core types

Let

`H = G_2(C) x SO(2,C) x C^*`.

Each nullity-eight stratum is one homogeneous `H` orbit. Radial normalization removes the positive-real part of the
last factor and is a deformation retraction from the nonzero cone orbit to its unit section. A maximal compact
subgroup of `H` is

`K = G_2 x S^1_boost x S^1_phase`.

[`unit-section-topology-result.json`](unit-section-topology-result.json) solves the full complex stabilizer algebra
from all sixteen infinitesimal `H` generators. It computes the Killing kernel, tests that kernel as an ideal, tests
its matrices for nilpotence, and records the projection to the two external torus directions. The exact types are:

| Orbit | Complex stabilizer dimension | Unipotent radical dimension | Maximal compact stabilizer | External torus rank |
| --- | ---: | ---: | --- | ---: |
| `W8` | 4 | 0 | `SU(2)` plus one circle | 1 |
| E8-bar | 5 | 2 | `SU(2)` | 0 |
| `Iso` | 5 | 3 | two-torus | 2 |
| `X_+`, `X_-` | 6 | 2 | `SU(2)` plus one circle | 1 |

For `W8`, the one-dimensional Killing kernel acts nonnilpotently and is the torus direction. For E8-bar, `Iso`, and
the two `X` branches, every matrix in the Killing kernel is nilpotent, so the kernel is the displayed unipotent
radical. The remaining reductive dimensions are three, two, and four. The prior exact compact classification
identifies the semisimple factor as `SU(2)` on `W8`, E8-bar, and the `X` branches. The two-dimensional reductive
quotient on `Iso` is a torus.

The exact external projection ranks are one on `W8`, zero on E8-bar, two on `Iso`, and one on each `X` branch. The
producer also substitutes a general compact phase `(a,b)` and boost `(c,d)` into the complete invariant tuples, with
`a^2+b^2=c^2+d^2=1`. The decisive reduced identities are:

- on `W8`, the `gram_11` difference is `b^2`, and both branches `a=+1` and `a=-1` preserve every invariant for the
  full boost circle;
- on E8-bar, the middle-coordinate differences `-4b` and `4(a-1)` force phase one, after which `gram_14` gives
  `15d^2` and `phi_123` gives `c-1`, forcing the identity boost;
- on the coassociative `Iso` core, every invariant difference vanishes modulo the two circle equations;
- at the Mostow-adapted `X_+` core, `phi_123` and `phi_124` give `ad+bc=0` and `ac-bd=1`; at the `X_-` core they
  give `ad-bc=0` and `ac+bd=1`. These equations are the connected antidiagonal and diagonal graph circles.

Completeness of the invariant tuples and connectedness of the pointwise `SU(2)` or trivial fibers then give the
full compact stabilizer component groups. They are `Z/2` on `W8` and trivial on E8-bar, `Iso`, `X_+`, and `X_-`.
Thus the `W8` stabilizer image is `{phase=+1,phase=-1} x S^1_boost`; E8-bar has identity external image; `Iso` has
the full two-torus; and both `X` images are connected graph circles. The corresponding compact cores have these
homotopy types:

| Unit section | Compact core | Core dimension | Fundamental group |
| --- | --- | ---: | --- |
| `W8` | `V_2(R^7) x S^1` | 12 | `Z` |
| E8-bar | `V_2(R^7) x T^2` | 13 | `Z^2` |
| `Iso` | `G_2` | 14 | `0` |
| `X_+`, `X_-` | `V_2(R^7) x S^1` | 12 | `Z` |

**Inferred:** Write the identity component of the algebraic point stabilizer as `S^0=L_C semidirect U`, with
unipotent radical `U`. The map `H/L_C -> H/S^0` has contractible fiber `U`, and Mostow's covariant-fibering theorem
retracts the reductive homogeneous space `H/L_C` onto `K/L`. The finite component calculation above is then applied
explicitly; on `W8` it gives the mapping torus rather than a connected homogeneous quotient. The vector fibers and
the removed radial factor are contractible, so each unit section has the homotopy type in the table. The
nonreductive covariant-fibering reference is G. D. Mostow, “Covariant Fiberings of Klein Spaces, II,” *American
Journal of Mathematics* 84 (1962), 466–474; this sequel replaces the former citation to the 1955 first paper alone.

The statement read is Theorem A of the 1962 paper, p. 473
([note](../../notes/papers/mostow-1962-covariant-fiberings-klein-spaces-ii.md)). Let `G` be a Lie group and `G'` a
closed subgroup, each with finitely many connected components, `K'` a maximal compact subgroup of `G'`, and `K` a
maximal compact subgroup of `G` that contains `K'`. Then `G'=K'E'` and `G=KFE'` are topological direct products with
closed Euclidean subspaces `F` and `E'`, and `F` is invariant under conjugation by `K'`. Page 474 deduces
`G/G'=K x_(K') F`, a bundle over `K/K'` with Euclidean fiber. The theorem assumes neither connectedness, nor
reductivity, nor self-adjointness of `G'` modulo the radical.

**Inferred:** This record needs the theorem for a stabilizer `S` with a nontrivial unipotent radical, and Theorem A as
printed covers it on E8-bar, `Iso`, and `X_+-`. `S` is an algebraic subgroup of the connected group `H`, so it is
closed with finitely many components, and `H/S` is homotopy equivalent to `K/K'`. The theorem also admits the
disconnected stabilizer on `W8`, but it takes `K'`, with its components, as input. On `W8` the finite-component step
above supplies the component group `Z/2` and the mapping torus, so the `W8` core still rests on that step.

The input `K'` is the compact stabilizer `K cap S` at a point where it is a maximal compact subgroup of the full `S`.
The dimension comparison below, called Mostow-adapted, establishes this for the identity components. That `K cap S`
meets every component of `S` is a further condition, which `unit_section_topology.py` does not check;
[Component groups of the stabilizer](#component-groups-of-the-stabilizer) supplies it.

For a connected subgroup the first paper suffices: G. D. Mostow, “On Covariant Fiberings of Klein Spaces,” *American
Journal of Mathematics* 77 (1955), 247–278, Theorem 3.1, p. 260
([note](../../notes/papers/mostow-1955-covariant-fiberings-klein-spaces.md)). For a connected Lie group `G`, a closed
connected subgroup `C`, and a maximal compact subgroup `M` of `G` that contains a maximal compact subgroup of `C`,
`G/C` has a strong deformation retraction onto a subset homeomorphic to `M/(M cap C)`. The theorem has no
reductivity hypothesis. **Inferred:** it applies to `H/S^0` directly, unipotent radical included, at every point where
`K` contains a maximal compact subgroup of `S^0`. On E8-bar, `Iso`, and `X_+-`, whose compact stabilizers are
connected, that is the orbit `H/S` itself when the component condition above holds. The theorem states nothing on a
quotient by a finite component group.

The recorded `X_+` and `X_-` representatives are not Mostow-adapted: their intersection with the fixed compact form
is only `SU(2)`, of dimension three. The explicit points `(m+e_3,0,-i m+i e_3)` and
`(m+e_3,0,i m-i e_3)`, with `m=e_1-i e_2`, are adapted: their full compact stabilizers are `SU(2)` plus one circle,
of dimension four, matching the reductive quotient after the two-dimensional unipotent radical is removed. The
selected `W8`, E8-bar, and coassociative `Iso` points are adapted as well. The non-adapted representatives alone
would give the wrong core and are no longer used for the `X` bundle-class input.

The cellular and Kunneth calculations give the groups needed by the bundle invariants. The `V_2(R^7)` factor uses
the committed cells in degrees `0,5,6,11` and boundary `d_6=2`. For `G_2`, the producer takes one cell in each of the
degrees `0,3,5,6,8,9,11,14`, with boundaries `d_6=d_9=2`, as an **Inferred** input. The first source below prints the
cells. Neither source prints the boundaries; they are inferred from the two together:

- Mamoru Mimura and Tetsu Nishimoto, “On the cellular decomposition of the exceptional Lie group G_2,” *Proceedings
  of the American Mathematical Society* 130 (2002), 2451–2459, Theorem 4.2, p. 2458
  ([note](../../notes/papers/mimura-nishimoto-2002-cellular-decomposition-g2.md)): a cellular decomposition of `G_2`
  with one cell in each of these eight degrees. The paper gives no incidence numbers.
- Armand Borel, “Sur l'homologie et la cohomologie des groupes de Lie compacts connexes,” *American Journal of
  Mathematics* 76 (1954), 273–342, Théorème 17.2, pp. 327–328
  ([note](../../notes/papers/borel-1954-homologie-groupes-de-lie-compacts.md)): `H^*(G_2;Z)` has infinite cyclic
  summands generated in degrees `3,11,14` and summands of order two generated in degrees `6,9`, beside `H^0=Z`.

**Inferred:** among the eight degrees only `5,6` and `8,9` are adjacent, so every boundary other than `d_6` and `d_9`
is zero. `H^6` is the cokernel of the transpose of `d_6: Z -> Z`, because the complex has no cell of degree seven, and
`H^9` is the cokernel of the transpose of `d_9`, because it has none of degree ten. Both groups are `Z/2`, so `d_6`
and `d_9` are multiplication by 2 up to sign.

Mamoru Mimura and Hirosi Toda, *Topology of Lie Groups, I and II*, Translations of Mathematical Monographs 91, American
Mathematical Society, 1991 ([note](../../notes/papers/mimura-toda-1991-topology-of-lie-groups.md)), is a check on this
input and no source for the cells or the boundaries. Theorem 6.2 of Chapter VII, p. 420, is the mod 2 cohomology
`H^*(G_2;Z_2)=Z_2[x_3]/(x_3^4) tensor Lambda(x_5)` with `x_5=Sq^2 x_3`. Theorem 5.10 of Chapter VI, p. 347, makes the
rational cohomology an exterior algebra on classes of degrees `3,11`, and Theorem 5.12 of Chapter VII, p. 416, lists 2
as the only torsion prime. The pages read, and a search of the scan's text layer, show no cellular decomposition of
`G_2` and no incidence number. **Inferred:** the mod 2 cohomology has one class in each of the eight degrees, so `d_6`
and `d_9` are even; `Sq^1 x_5=x_3^2` and `Sq^1(x_3 x_5)=x_3^3` are nonzero, so each is 2 times an odd number; and
without odd torsion each is 2 up to sign, in agreement with Borel.

The producer computes:

| Core | Nonzero integral cohomology | `K^0` | `K^1` | Reduced `K^0` |
| --- | --- | --- | --- | --- |
| `V_2(R^7) x S^1` | `H^0,H^1,H^11,H^12=Z`; `H^6,H^7=Z/2` | `Z^2 + Z/2` | `Z^2 + Z/2` | `Z + Z/2` |
| `V_2(R^7) x T^2` | `H^0,H^2,H^11,H^13=Z`; `H^1,H^12=Z^2`; `H^6,H^8=Z/2`; `H^7=(Z/2)^2` | `Z^4 + (Z/2)^2` | `Z^4 + (Z/2)^2` | `Z^3 + (Z/2)^2` |
| `G_2` | `H^0,H^3,H^11,H^14=Z`; `H^6,H^9=Z/2` | `Z^2` | `Z^2` | `Z` |

The Stiefel K-groups come from the committed Hodgkin calculation, and free Kunneth factors introduce no `Tor` term.
For `G_2`, Hodgkin's exterior-algebra theorem gives `K^0(G_2)=K^1(G_2)=Z^2`; see Luke Hodgkin, “On the K-Theory of
Lie Groups,” *Topology* 6 (1967), 1–36, Theorem A, p. 1
([note](../../notes/papers/hodgkin-1967-k-theory-lie-groups.md)): for a compact connected Lie group `G` with `pi_1(G)`
torsion-free, `K^*(G)` is the exterior algebra on its primitive elements, which have degree one, and for `G`
semi-simple of rank `l` the classes `beta(rho_1),...,beta(rho_l)` of the basic representations are a basis of them.
**Inferred:** `G_2` is simply connected of rank two, so there are two generators in `K^1`, and the even and odd parts
are each `Z^2`. Statement (11.1), p. 85, of Hodgkin's 1975 paper
([note](../../notes/papers/hodgkin-1975-equivariant-kunneth-theorem.md)) restates the theorem for generators of `R(G)`.

The falsifier was a complex stabilizer dimension different from sixteen minus the committed orbit dimension, a
Killing kernel that failed to be an ideal, a claimed unipotent direction represented by a nonnilpotent matrix, a
maximal compact dimension inconsistent with the semisimple and external-torus ranks, a compact core with the wrong
dimension, or cohomology inconsistent with the committed Stiefel boundary. Deleting the compact boost generator
changes the full compact ranks. Replacing the Stiefel boundary `2` by `1` removes the downstream order-two
cohomology. Both mutations fail the integrated record.

## `Q_1` homology screen of the recorded K-groups

**Observed:** on the seven spaces (`G_2`, `V_2(R^7)`, `S^1 x V_2`, `T^2 x V_2`, `S^6`, `M_-`, `S^1 x M_-`) the `F_2`
dimension computed from the recorded K-groups equals `dim H(Q_1)` in both parities; no discrepancy. `M_-` is the
mapping torus of the antipodal map of `S^6`, and `V_2` is `V_2(R^7)`.

**Inferred**, as the assumption of the screen: for a finite CW complex `X` a spectral sequence runs from `H^*(X;F_2)`
to `K^*(X;F_2)`, its first differential is `Q_1=Sq^1 Sq^2+Sq^2 Sq^1` and its even differentials vanish, so
`dim H(Q_1)` bounds `dim K^*(X;F_2)` from above in each parity. The `F_2` dimension of `K^i(X;F_2)` is the free rank of
`K^i(X)` plus the numbers of 2-primary cyclic summands of `K^i(X)` and `K^(i+1)(X)`. A source for the screen has to
state both for finite CW complexes. The
[Atiyah and Hirzebruch note](../../notes/papers/atiyah-hirzebruch-1961-vector-bundles-homogeneous-spaces.md) records the
integral sequence with `d_3=Sq^3`, and the [dimension count](../exceptional-lie-k-theory/README.md#dimension-count)
states the `Q_1` form for compact Lie groups without a citation.

The prediction predates the run (2026-12-25T00:37Z, kept outside the repository, sha256
`8426c71c3c49276b835e27fd0225203426e813af7ff452c9ac7b45277463d06f`).

The test has low power: `Q_1` is nonzero only on `G_2`; it cannot tell `Z/2` from `Z/4` nor the parity of the torsion;
for `G_2` it is the same count as the exceptional-group record and so does not establish the K-groups independently. On the other six spaces it
compares a recorded K-group with the recorded cohomology of the same space. A record with fewer summands than the truth
passes the upper bound. The `G_2` count of the [exceptional-group record](../exceptional-lie-k-theory/README.md) is
the same computation from the same ring.

The degrees, the `Sq` data and the K-groups are inputs, and the producer derives none of them from a space. Each row of
the JSON names its sources under `input_sources`.

| Space | `(even, odd)` | Degrees and `Sq` input | K-group input |
| --- | ---: | --- | --- |
| `G_2` | `(2,2)` | ring and `x_5=Sq^2 x_3` of [Mimura and Toda](../../notes/papers/mimura-toda-1991-topology-of-lie-groups.md), p. 420; `Sq^1 x_5=x_6` of [Borel](../../notes/papers/borel-1954-homologie-groupes-de-lie-compacts.md), p. 328; **Inferred:** `Q_1 x_3=x_3^2`, `Q_1 x_5=0` | [Hodgkin 1967](../../notes/papers/hodgkin-1967-k-theory-lie-groups.md), Theorem A, p. 1; **Inferred** application to `G_2` |
| `V_2(R^7)` | `(2,2)` | cells and `d_6=2` of the [nullity-16 record](../a5-kernel-bundles/nullity-sixteen-bundle-result.json) | the same record, **Inferred** there |
| `S^1 x V_2` | `(4,4)` | Kunneth on the `V_2(R^7)` cells | [unit-section record](unit-section-topology-result.json), **Inferred** |
| `T^2 x V_2` | `(8,8)` | Kunneth on the `V_2(R^7)` cells | [unit-section record](unit-section-topology-result.json), **Inferred** |
| `S^6` | `(2,0)` | cells in degrees 0 and 6, [nullity-16 record](../a5-kernel-bundles/nullity-sixteen-bundle-result.json) | [Hatcher](../../notes/papers/hatcher-2017-vector-bundles-k-theory.md), Corollary 2.12, p. 55 |
| `M_-` | `(2,2)` | Wang sequence, [topology record](../a5-kernel-bundles/v-topology-representation-result.json); **Inferred:** mod 2 degrees 0, 1, 6, 7 | the same record, **Inferred**; derivation in the [Hatcher note](../../notes/papers/hatcher-2017-vector-bundles-k-theory.md) |
| `S^1 x M_-` | `(4,4)` | Kunneth on the `M_-` cells | [topology record](../a5-kernel-bundles/v-topology-representation-result.json), **Inferred** there |

On every space but `G_2`, `Q_1` vanishes on each generator and, being a derivation, on each product. The vanishing is
by degree; on `T^2 x V_2` the class `Q_1 y_5` lies in degree 8 and is pulled back from `H^8(V_2(R^7))=0`.
[`q1_homology_screen.py`](q1_homology_screen.py) writes
[`q1-homology-screen-result.json`](q1-homology-screen-result.json), which stores the ring, `Q_1` and K-group inputs of
each space. It requires `rational <= recorded <= dim H(Q_1)` in each parity (the lower bound tests nothing here:
in all seven rows the rational pair equals the free ranks of the recorded K-groups), equal shortfalls in the two
parities,
since an odd differential lowers both by its rank, and a pair of degrees for a differential wherever a shortfall
occurs. It records equality with the upper bound as `saturates_count`, which is 7, so no shortfall arose. It does not
test whether a differential `d_r` with `r >= 5` accounts for a shortfall; `degree_open_d_r` lists the pairs of degrees
that leave one possible. Both `--out` and `--check` compare the K-group inputs with the retained records, `S^6` with a
typed pair, and the computed rows with a typed table. `--self-test` checks the degree map of `RP^n` for `n=3,...,12`
and of `SU(3)`, with `Q_1` derived from `Sq^1` and `Sq^2`, the `Tor` terms on asymmetric inputs, the `G_2` bound with
and without `Q_1 x_3`, and rejection of unequal shortfalls, exchanged parities and K-groups with the torsion moved.

## Component groups of the stabilizer

[`stabilizer_component_groups.py`](stabilizer_component_groups.py) records the inputs below in
[`stabilizer-component-groups-result.json`](stabilizer-component-groups-result.json). `S` is the stabilizer in `H` of
an orbit representative. `pi_0(S)` is `Z/2` on `W8` and trivial on E8-bar, `Iso`, `X_+`, and `X_-`. At the core points
that this record uses, `K cap S` has the same component group and the dimensions `4, 3, 2, 4, 4`.

### `pi_0(S)`: a written argument on exact rational inputs

Write `lambda` for the phase and `sigma` for the boost, and put `s=u'+v'` and `d=u'-v'`. The vector `s` has weight
`lambda sigma`, `d` has weight `lambda/sigma`, and `mu'` has weight `lambda`. `S` maps to the torus of pairs
`(lambda, sigma)` with kernel `S_pt`, the stabilizer of `(s,d)` in `G_2(C)`.

`S_pt` is connected on all five orbits:

- The stabilizer of `e'_1` acts faithfully on the three-dimensional eigenspace `V+` of `L_(e'_1)`, whose dual is `V-`,
  and preserves a nonzero cubic form there. Its dimension is eight, so it is `SL_3(C)`.
- On `W8`, `S_pt` fixes a vector `x` of `V+` and a covector `xi` with `xi(x)` nonzero, so it is `SL_2`.
- On E8-bar, `X_+`, and `X_-`, `S_pt` fixes `e'_1` and the null eigenvector `A`, so it is `SL_2 semidirect C^2`.
- On `Iso`, write `n=s`, `V` for the seven-dimensional space, `L_n a = n x a`, `F1=<n>`, `F3=ker L_n`, `F4` for the
  `eta`-orthogonal of `F3`, and `F6` for that of `n`. `S_pt` fixes `n` and `d` and preserves `eta` and the cross
  product, so it preserves the flag `F1<F3<F4<F6` and commutes with `L_n`. The record's `iso_flag` fields give the
  inclusions, the dimensions `3, 4, 6`, and the rest of the ranks used here:
  - `S_pt` acts trivially on `F1`, and on the line `V/F6`, because `eta(n,g a)=eta(n,a)`.
  - `F6/F4` carries the two-form `eta(n x a,b)`, which `S_pt` preserves. It is nondegenerate (`form_rank_on_F6=2`,
    `f4_in_radical`), and `S_pt` fixes the nonzero class of `d` there (`v_in_F6`, `v_outside_F4`; the record names
    `d` as `v`). The action on this plane is therefore unipotent.
  - `L_n` induces an isomorphism `F6/F4 -> F3/F1` (`n_cross_F6_in_F3`, `n_cross_F4_in_F1`,
    `image_rank_F6_mod_F1=2`), so the action on `F3/F1` is unipotent.
  - `L_n` maps `F4/F3` isomorphically to `F1` (`F3` is its kernel by definition), so the action on `F4/F3` is trivial.

  Every element of `S_pt` is then unipotent on `V`, on which `G_2` is faithful. A unipotent group in characteristic
  zero is connected.

The image of `S` in the torus is:

- `W8`: `eta(s,d)=-2` forces `lambda^2=1`, and the projection has rank one. The image is `{lambda=+1,-1} x C^*`.
- E8-bar: `mu'` is nonzero, which gives `lambda=1`, and `eta(s,s)` is nonzero, which gives `sigma=+1` or `-1`. The
  value `sigma=-1` negates `A` and `e'_1` but fixes `A x e'_1`, which is `+A` or `-A`, a contradiction. The image is
  trivial.
- `Iso`: the projection has rank two, so the image is the full torus.
- `X_+` and `X_-`: an element of `S` acts on `s` by `(lambda sigma)^(-1)` and on `d` by `sigma/lambda` through its
  `G_2` part, which preserves the cross product. On `X_+` the record gives `cross_over_d=2`, that is `s x d=2d`, so
  `lambda^(-2)=sigma/lambda` and `lambda sigma=1`. On `X_-` it gives `cross_over_s=-2`, that is `s x d=-2s`, so
  `lambda^(-2)=(lambda sigma)^(-1)` and `lambda=sigma`. The external torus projection has rank one (`torus_rank=1`),
  so each image is the whole one-dimensional torus that its relation cuts out, a connected `C^*`.

On `W8`, `mu'=0`, so the element of `H` with `G_2` part `1`, boost `-1`, and phase `-1` acts trivially. It lies in
`K cap S` and in the component with `lambda=-1`. Hence `pi_0(S)` is `Z/2` on `W8` and `K cap S` meets both components.
The other four torus images are connected.

This argument is not machine checked, and it has had one reader besides its author.

### `K cap S`: an exact Groebner basis

The producer computes a Groebner basis of the ideal of the `(phase, boost)` pairs that fix every compact `G_2`
invariant of this record, so the result rests on the completeness of that list. At the five core points the solutions
are the unit-circle points of the torus images above: `lambda^2=1` on `W8`, the identity on E8-bar, the full torus on
`Iso`, `lambda sigma=1` on `X_+`, and `lambda=sigma` on `X_-`. With the connected pointwise compact stabilizers,
`K cap S` has the component group of `S` at each core point.

The dimensions `4, 3, 2, 4, 4` of `K cap S` are those of a maximal compact subgroup of `S^0`, read from the table
under [the compact core types](#the-unit-sections-retract-onto-three-compact-core-types). A Lie group with finitely
many components has maximal compact subgroups, all conjugate, each meeting every component. **Inferred:** this
standard theorem, used here without a source opened for it, makes `K cap S` maximal compact in `S` at the core points.
The hypothesis on `K'` of Theorem A of Mostow 1962, p. 473
([note](../../notes/papers/mostow-1962-covariant-fiberings-klein-spaces-ii.md)), therefore holds there.

### Recorded representatives of `Iso`, `X_+`, and `X_-`

At these representatives the compact stabilizer has an extra `Z/2`, generated by the same element (`G_2` part `1`,
boost `-1`, phase `-1`), which acts trivially when `mu'=0`. The points are not adapted: the dimensions of `K cap S`
there are `0, 3, 3`, against `2, 4, 4` at the core points. The `Z/2` of `W8` is that element.

### Finite-field orbit counts

The orbits of the pairs `(s,d)` over `F_3` under the rational root unipotents of `G_2` have `176904`, `19656`,
`157248`, `19656`, and `19656` points on `W8`, E8-bar, `Iso`, `X_+`, and `X_-`. Dividing `|G_2(F_3)|` by these gives
`24, 216, 27, 216, 216`, upper bounds on the pointwise stabilizers that equal the orders a connected `S_pt`
predicts. The counts agree with the argument and are not a
proof in characteristic zero.

The falsifier is an orbit on which `S` has a component that `K cap S` misses at the core point.

## Order-twelve principal Pfaffians give 1,820 rank-four charts

Let `A=A(z,conjugate(z))` be the bordered skew matrix. Every nullity-eight point has `rank(A)=12`. The
principal-rank theorem for skew matrices therefore supplies a twelve-index set `I` for which the principal block
`B_I=A_(I,I)` has nonzero Pfaffian. All twelve-index sets give a finite cover with

`binomial(16,12)=1,820`

charts on each orbit. If `C_I` contains the pivot-to-free entries, the free rows complementary to `I` normalize the
four-column frame

`F_I=[-B_I^(-1) C_I; I_4]`.

The [`kernel-transition-atlas-result.json`](kernel-transition-atlas-result.json) replay checks three simultaneous
charts at one exact representative of every orbit. The first three nonzero principal Pfaffians found there are:

| Orbit | Principal Pfaffians |
| --- | --- |
| `W8` | `4`, `-4`, `4` |
| E8-bar | `-320`, `-320 i`, `320 i` |
| `Iso` | `4 i`, `-4`, `4` |
| `X_+`, `X_-` | `8`, `8 i`, `-8 i` |

Every frame has complex rank four, lies in `ker(A)`, and realifies through the committed `psi^-1` map to eight
independent vectors in `ker(L_y)`. The identity `det(B_I)=pf(B_I)^2` makes the Pfaffian zero set exactly the chart
denominator locus.

Let `P_I` restrict a vector to the four free rows of chart `I`. The normalization `P_I F_I=I_4` gives the overlap
matrix without another solve:

`g_IJ=P_I F_J`, so `F_J=F_I g_IJ`.

Restricting the reconstruction identity to other free-row sets proves

```text
g_IJ g_JI = I_4,
g_IJ g_JK = g_IK.
```

These formulas are rational-function identities on every overlap. The exact representatives exercise 45 ordered
double-overlap matrices: 15 identities and 30 genuine overlaps. They also exercise 135 ordered triple-overlap
identities, including repeated-chart cases; 30 triples have three distinct charts. Every transition determinant is
nonzero, and every realification commutes with the fiber complex structure `J`.

The ambient Euclidean metric induces the Hermitian Gram matrix `G_I=F_I^* F_I`. Frame reconstruction gives

`G_J=g_IJ^* G_I g_IJ`.

The metric-normalized frames therefore have unitary transitions. The raw structure group is `GL(4,C)`, its real
form is the centralizer of `J` in `GL(8,R)`, and the canonical metric reduction is `U(4)`. Orbit-specific reductions
and ordinary bundle classes require the class calculation; the sampled determinants alone do not establish a
global `SU(4)` or symplectic reduction.

The falsifier was a nullity-eight point outside every principal chart, a frame that lost rank or escaped either
kernel, a singular overlap, failure of reconstruction, inversion, cocycle, complex-linearity, or Hermitian metric
transport, or a surviving mutation. Deleting an effective bordered-matrix entry breaks a frame identity, perturbing
one transition entry breaks reconstruction, inversion, and the cocycle, and replacing the Hermitian adjoint by a
transpose breaks metric transport.

## The order-two Stiefel class occurs on E8-bar and both `X` branches

Put

`xi=G_2 x_(SU(2)) C^2 -> V_2(R^7)`

and `x=[xi]-2`. The committed Hodgkin calculation gives `2x=0` and `x!=0` in
`reduced K^0(V_2(R^7))=Z/2`. The compact-core stabilizer representations computed above determine the ordinary
associated bundles on the Stiefel factor:

- `W8` has `2 V_1`, hence `2 xi`;
- E8-bar, `X_+`, and `X_-` have `2 V_0+V_1`, hence `C^2+xi`;
- `Iso` uses its graph-torus section and gives `C^4`.

The external circles add no extra class. The exact constant phase lift is right multiplication by `e_16`; its
matrix squares to `-I_32`, so its exponential has period `2 pi` and returns as the identity on every kernel. On
`W8`, the disconnected stabilizer makes the core a mapping torus: choose the compensating element in the connected
centralizer of the pointwise `SU(2)` and join it to the identity. The monodromy on `xi tensor C^2` is the constant
fiber map `1 tensor m` for some `m` in connected `GL(2,C)`. The mapping torus is therefore isomorphic to the pullback
of `2 xi` from `V_2(R^7)`, even though the full phase loop represents twice the generator of the core circle.

E8-bar has identity external stabilizer image, while the two `X` branches have primitive connected graph circles.
The remaining E8-bar boost direction is an `SU(2)`-equivariant family over `S^1`; the `X` multiplicity family is
likewise over its quotient circle. Their isotypic automorphism group is `GL(2,C) x GL(1,C)`, which is connected, so
the multiplicity bundles are trivial. The kernel bundles are consequently pullbacks of the displayed
Stiefel-factor bundles.

For `Iso`, the maximal compact stabilizer projects onto both external circles. Writing that stabilizer as the graph
of a two-torus homomorphism gives an explicit section `g -> (g,1,1)` after identifying the quotient with `G_2`.
Every associated complex bundle is therefore trivial.

**Inferred.** The ordinary and stable classifications, including the written free K-coordinates and the full `Iso`
row, are:

| Orbit | Compact core | Ordinary complex bundle | Reduced complex K-class | Ordinary conclusion | Underlying real bundle |
| --- | --- | --- | --- | --- | --- |
| `W8` | `V_2(R^7) x S^1` | `2 xi` | `(0,2x)=(0,0)` in `Z+Z/2` | stably trivial; the ordinary class remains `2 xi` | `2 xi_R`, stably trivial |
| E8-bar | `V_2(R^7) x T^2` | `C^2+xi` | free coordinates zero, torsion `(x,0)` | complex nontrivial | `R^4+xi_R=R^8` |
| `Iso` | `G_2` | `C^4` | `0` in `Z` | complex and real trivial | `R^8` |
| `X_+`, `X_-` | `V_2(R^7) x S^1` | `C^2+xi` | `(0,x)` in `Z+Z/2` | complex nontrivial | `R^4+xi_R=R^8` |

The real equality on E8-bar and the two `X` branches is geometric rather than a stable-cancellation claim. Over
`V_2(R^7)`, the ordered frame `(x_1,x_2)` and its cross product `x_1 x x_2` span a trivial associative three-plane,
while `xi_R` is its orthogonal complement. Thus
`xi_R + span(x_1,x_2,x_1 x x_2)=R^7`; adjoining one more trivial real line gives
`R^4+xi_R=R^8`.

The rank-four cancellation inequality does not apply to `2 xi` on the eleven-dimensional Stiefel factor because
`11>2*4`. The result therefore records the ordinary `W8` class as the concrete associated bundle `2 xi` and makes
no equality claim with `C^4`. The same limitation applies to the actual real triviality of `2 xi_R`. This residual
is an unstable equivalence question; the zero reduced complex K-class alone cannot decide it.

**Inferred.** Each bundle has total Chern class one. The bundle `xi` has `SU(2)` structure, its `c_2` pulls back from
`H^4(V_2(R^7))=0`, and its higher Chern classes vanish by rank. The phase and boost multiplicity bundles are
trivial, so the torus factors add no line class. Every underlying real bundle consequently has total
Stiefel-Whitney and Pontryagin classes one. These characteristic classes do not detect the three nonzero order-two
complex K-classes.

The associated descriptions reduce the structure group below the canonical `U(4)` atlas. On `W8`, the reduction is
the diagonal `SU(2)=Sp(1)` inside `Sp(2)` and `SU(4)`. On E8-bar and the `X` branches, it is
`diag(I_2,Q)`, also inside `Sp(2)` and `SU(4)` after pairing the two trivial complex lines into a quaternionic line.
The `Iso` graph section reduces the group to the identity.

The order-two class of the nullity-sixteen `N_+` and `N_-` bundles therefore propagates upward as the same Stiefel
generator on E8-bar, `X_+`, and `X_-`. `W8` contains two copies and cancels stably; `Iso` contains none. The word
"propagates" identifies the same generator on the compact cores and is not a path-independent restriction across a
rank jump.

The E8-bar sheet question has two different answers at two different levels. As abstract bundles, both local sheets
restrict the single global pullback class `C^2+xi`; neither external circle contributes a Kunneth cross-term. As
attaching data inside a boundary rank-six kernel, the sheets have no canonical global extension: every one of the
five E8-bar boundary incidences is path-dependent. The two middle-coordinate sheet-normal limits agree at each
aligned boundary representative, but a boundary-stabilizer unipotent path changes the limiting plane. Thus the
sheets do not define different abstract rank-four bundles, while their limiting embeddings depend on the approach.

The falsifier was a compact-core representation other than the recorded multiplicities, a nonperiodic phase lift,
a disconnected isotypic automorphism group, a Stiefel generator order other than two, a nonzero external Kunneth
coordinate, a Chern class incompatible with the associated description, or a canonical E8-bar attaching plane.
Adding one E8-bar doublet changes the fiber dimension, killing the order-two generator changes the E8-bar residue,
flipping one phase-matrix entry breaks the exact square, and removing one E8-bar path-dependence result changes the
boundary count. The path-dependence mutation changes geometric inputs: it replaces every retained limiting-plane
matrix of the E8-bar-to-`B9` incidence by the same plane, then the downstream plane comparison lowers the recomputed
path-dependent incidence count from five to four. All four mutations fail downstream checks in
[`kernel-bundle-classes-result.json`](kernel-bundle-classes-result.json). The standard associated-bundle, Kunneth,
and cancellation inputs are the same ones cited in the
[high-nullity bundle record](../a5-kernel-bundles/README.md#standard-topology-references).

## No nullity-eight orbit is compact homogeneous

**Inferred.** A connected compact orbit has dimension at most fifteen. Each nullity-eight unit section has dimension
at least nineteen, and the exact probe reaches the upper bound fifteen. Consequently none of the five nullity-eight
orbits is transitive under the connected compact symmetry. This answers one standing program question but does not
classify the quotient spaces.

The falsifier was a unit section of dimension at most fifteen or an exact compact tangent rank above fifteen. The
committed unit-section dimensions are 23, 21, 21, 19, and 19, and every computed rank is at most fifteen.

## Replay

```sh
export GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096
export GOROROBA_WORKERS=4
export PYTHON="${PYTHON:-python3}"
"$PYTHON" -B -W error docs/evidence/a5-kernel-bundles-nullity8/compact_orbit_ranks.py --self-test
"$PYTHON" -B -W error -O docs/evidence/a5-kernel-bundles-nullity8/compact_orbit_ranks.py --self-test
"$PYTHON" docs/evidence/a5-kernel-bundles-nullity8/compact_orbit_ranks.py \
    --check docs/evidence/a5-kernel-bundles-nullity8/compact-orbit-ranks-result.json
"$PYTHON" -B -W error docs/evidence/a5-kernel-bundles-nullity8/w8_orbit_moduli.py --self-test
"$PYTHON" -B -W error -O docs/evidence/a5-kernel-bundles-nullity8/w8_orbit_moduli.py --self-test
"$PYTHON" docs/evidence/a5-kernel-bundles-nullity8/w8_orbit_moduli.py \
    --check docs/evidence/a5-kernel-bundles-nullity8/w8-orbit-moduli-result.json
"$PYTHON" -B -W error docs/evidence/a5-kernel-bundles-nullity8/remaining_orbit_moduli.py --self-test
"$PYTHON" -B -W error -O docs/evidence/a5-kernel-bundles-nullity8/remaining_orbit_moduli.py --self-test
"$PYTHON" docs/evidence/a5-kernel-bundles-nullity8/remaining_orbit_moduli.py \
    --check docs/evidence/a5-kernel-bundles-nullity8/remaining-orbit-moduli-result.json
"$PYTHON" -B -W error docs/evidence/a5-kernel-bundles-nullity8/stabilizer_fiber_samples.py --self-test
"$PYTHON" -B -W error -O docs/evidence/a5-kernel-bundles-nullity8/stabilizer_fiber_samples.py --self-test
"$PYTHON" docs/evidence/a5-kernel-bundles-nullity8/stabilizer_fiber_samples.py \
    --check docs/evidence/a5-kernel-bundles-nullity8/stabilizer-fiber-samples-result.json
"$PYTHON" -B -W error docs/evidence/a5-kernel-bundles-nullity8/stabilizer_strata.py --self-test
"$PYTHON" -B -W error -O docs/evidence/a5-kernel-bundles-nullity8/stabilizer_strata.py --self-test
"$PYTHON" docs/evidence/a5-kernel-bundles-nullity8/stabilizer_strata.py \
    --check docs/evidence/a5-kernel-bundles-nullity8/stabilizer-strata-result.json
"$PYTHON" -B -W error docs/evidence/a5-kernel-bundles-nullity8/boundary_specializations.py --self-test
"$PYTHON" -B -W error -O docs/evidence/a5-kernel-bundles-nullity8/boundary_specializations.py --self-test
"$PYTHON" docs/evidence/a5-kernel-bundles-nullity8/boundary_specializations.py \
    --check docs/evidence/a5-kernel-bundles-nullity8/boundary-specializations-result.json
"$PYTHON" -B -W error docs/evidence/a5-kernel-bundles-nullity8/unit_section_topology.py --self-test
"$PYTHON" -B -W error -O docs/evidence/a5-kernel-bundles-nullity8/unit_section_topology.py --self-test
"$PYTHON" docs/evidence/a5-kernel-bundles-nullity8/unit_section_topology.py \
    --check docs/evidence/a5-kernel-bundles-nullity8/unit-section-topology-result.json
"$PYTHON" -B -W error docs/evidence/a5-kernel-bundles-nullity8/stabilizer_component_groups.py --self-test
"$PYTHON" -B -W error -O docs/evidence/a5-kernel-bundles-nullity8/stabilizer_component_groups.py --self-test
"$PYTHON" docs/evidence/a5-kernel-bundles-nullity8/stabilizer_component_groups.py \
    --check docs/evidence/a5-kernel-bundles-nullity8/stabilizer-component-groups-result.json
"$PYTHON" -B -W error docs/evidence/a5-kernel-bundles-nullity8/kernel_transition_atlas.py --self-test
"$PYTHON" -B -W error -O docs/evidence/a5-kernel-bundles-nullity8/kernel_transition_atlas.py --self-test
"$PYTHON" docs/evidence/a5-kernel-bundles-nullity8/kernel_transition_atlas.py \
    --check docs/evidence/a5-kernel-bundles-nullity8/kernel-transition-atlas-result.json
"$PYTHON" -B -W error docs/evidence/a5-kernel-bundles-nullity8/kernel_bundle_classes.py --self-test
"$PYTHON" -B -W error -O docs/evidence/a5-kernel-bundles-nullity8/kernel_bundle_classes.py --self-test
"$PYTHON" docs/evidence/a5-kernel-bundles-nullity8/kernel_bundle_classes.py \
    --check docs/evidence/a5-kernel-bundles-nullity8/kernel-bundle-classes-result.json
"$PYTHON" -B -W error docs/evidence/a5-kernel-bundles-nullity8/q1_homology_screen.py --self-test
"$PYTHON" -B -W error -O docs/evidence/a5-kernel-bundles-nullity8/q1_homology_screen.py --self-test
"$PYTHON" docs/evidence/a5-kernel-bundles-nullity8/q1_homology_screen.py \
    --check docs/evidence/a5-kernel-bundles-nullity8/q1-homology-screen-result.json
```

The measured `--check` wall times on the 2026-10-27 build host with four workers were 3.09 seconds for compact
ranks, 1.42 seconds for `W8` moduli, 1.90 seconds for remaining-orbit moduli, 5.31 seconds for stabilizer/fiber
samples, 1.73 seconds for stabilizer strata, 8.36 seconds for boundary specializations, 3.34 seconds for unit-section
topology, 5.44 seconds for the transition atlas, and 1.03 seconds for bundle classes. Each check builds the sorted,
two-space-indented JSON plus its final newline in memory, compares the UTF-8 bytes with the retained record, writes
no repository file, and exits nonzero on a difference.
