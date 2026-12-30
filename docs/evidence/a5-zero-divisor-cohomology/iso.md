# An affine paving of the reduced Iso model

The [N−](../a5-exceptional-fibers/working/runs/iso-induced-slice-map/relations-im-qi.log)
and [N+](../a5-exceptional-fibers/working/runs/iso-induced-slice-map/relations-ip-qi.log)
logs each supply 68 quadrics on 17 coordinates. Their sorted relation
lines, with a final newline, match the respective SHA-256 entries of the
[weight-slice record](../a5-kernel-attachments/weight-slice-fiber-relations-result.json).
The lists are conjugate term by term. A5-446 and A5-475 in the
[ledger](../a5-exceptional-fibers/ledger_resolved.tsv) identify the
degree-23 projective fourfold over Q(i). The earlier
[chart criterion](../a5-exceptional-fibers/structure/iso-k2/chart-colon/README.md)
addresses radicality at 32009. The counts at 5 and 9 and the candidate
polynomial were already recorded in November 2026. The point here is
to prove the formula by covering every branch.

Work with the reduced projective zero set of the displayed relations
over any field containing i with 2 invertible. Finite-field conclusions
concern this explicit model. They do not assert that taking the original
Rees fiber commutes with reduction, or describe a nonsplit descent.

## Triangular certificate

Use one-based indices. Within the closed locus defined by all earlier
pivots being zero, normalize the indicated coordinate to one.

| Pivot | Free coordinates | Dimension |
| --- | --- | --- |
| 4 | 1,5,6,7 | 4 |
| 1 | 2,3,7 | 3 |
| 13 | 10,14,17 | 3 |
| 17 | 15,16 | 2 |
| 7 | 12,14,15 | 3 |
| 12 | 14,15 | 2 |
| 14 | 15 | 1 |
| 15 | none | 0 |

The first nine lines of the [certificate](iso.txt) are ordered
substitution instructions. Each line starts with the pivot, followed
by entries k=j meaning solve for y_k in relation j in **log order**
(count only RELATION lines, starting at one). A star means take the
reduced zero locus of a nonzero constant times y_k². All other entries
have just one unknown term, a unit times y_k times the normalized
pivot. The units are among ±1, ±i, ±2 and ±2i. Thus these instructions
define a polynomial inverse to projection onto the free coordinates.
No variable denominator occurs.

For example on y4=1 the first five steps give
y2=y1 y5, y3=y1 y6, y8=y5²/2, y10=y5 y6/2 and y13=y6².
On y4=0 relations 26 and 31 instead force y5=y6=0 on the reduction.
The y1=1 branch is then separate. After y1 also vanishes, relations
1 and 8 force y2=y3=0. The remaining branches are handled by the
same two operations. The final line marked none sets all eight pivots
to zero. Every remaining coordinate is forced to zero, excluded in
projective space.

The [checker](iso.mjs) represents a polynomial by sorted variable
strings with Gaussian integer coefficient pairs divided by 256.
It checks exact division at each solve, permits a square step only
when the other terms sum identically to zero, and substitutes back
into **all** 68 quadrics on every branch. Thus every assignment of
the free coordinates is admissible. Conversely the solving equations
force the listed coordinates on every reduced solution. The two maps
are inverse over the indicated fields. Replacing i by −i gives the
other basepoint. The procedure discards possible nilpotents explicitly.

## Consequences

The successive remainders are closed by construction. This gives an
affine paving, even though the cell dimensions are not monotone.
For q odd containing a square root of −1 the projective count is

    1 + q + 2q² + 3q³ + q⁴.

Every extension of that field satisfies the same formula. Exponentiating
the count series gives the local zeta function

    1 / ((1−T)(1−qT)(1−q²T)²(1−q³T)³(1−q⁴T)).

With the [compact-support conventions](w8.md), induction by localization
adds one Tate graded piece in degree 2d for each affine d-cell and
keeps every odd group zero. Properness identifies the result with
ordinary cohomology. The unequal second and sixth Betti numbers
(1 and 3) exclude a smooth projective fourfold by Poincaré duality.
Thus no residual remains on this model after these justified terms.
This argument concerns ordinary cohomology. It does not compute
intersection cohomology, split motives or constrain arbitrary cuts.

## Reproduction

Run `node iso.mjs | diff -u iso.txt -` here with pipe failure detection.
The [predictions](iso-predictions.md) precede the replay. The last four
lines of the certificate give counts by cell, total, points rejecting
the changed square sign, independent search total and search nodes.
At 5 and 9 a second search normalizes in natural coordinate order
1 through 17 and branches on unknowns of the original quadrics. It
discards a branch only when a fully determined equation fails.
It removes each normalized solution from the generated set exactly
once and leaves nothing. Both searches finished below the node limit.
At 13 and 25 only direct substitution of every generated point was run,
giving 35504 and 438776 points. A dash marks the omitted second search.
The quadratic fields use a root of X²−2 and encode a+bX as a+pb.
Node 24.24.0 took 3.71 seconds on the initial full run.
