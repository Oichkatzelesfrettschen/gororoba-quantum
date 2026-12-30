# Counts in the original z coordinates

[A5-357](../a5-zero-divisor-strata/README.md) supplies the equations. A5-801
already [states the counts](README.md#points-over-finite-fields) and tests
five primes. Here is a direct argument including the nonsplit case.
[A5-611 and A5-763](../a5-exceptional-fibers/ledger_resolved.tsv) count other
objects (scrolls above VB at 13 and 17, and tower idempotents and null lines).
No priority claim is intended.

Take u,v in seven-space over an odd finite field, μ a scalar and
U=u·u, V=v·v, W=u·v, Δ=UV−W², Q=U+V+μ², G=Q²−4Δ.
Write I for the intersection and ε=χ(−1), χ(0)=0. These integral
equations define a 15-coordinate model. Even when i exists, the map
(p,r) ↦ p+i r forgets a second block after base change. When i is absent
it takes values in an extension. This counts neither the 30-coordinate
base change nor all algebra zero divisors.

## Proof including the vertex

For a nonsingular quadratic form with matrix determinant d in dimension
2m or 2m+1, the count at t is respectively

    q^(2m−1) + χ((−1)^m d) q^(m−1) (q[t=0]−1),
    q^(2m)   + χ((−1)^m d t) q^m.

Indeed insert additive character orthogonality for the equation and
diagonalize. Each diagonal coefficient c at frequency s≠0 contributes
χ(sc)g with g the quadratic Gauss sum. Its square is εq (in the double
sum put the second variable equal to the first times a ratio and sum
the first). The final frequency sum is q[t=0]−1 or χ(−t)g.
Thus Q has q^14 zeros and U has n(U)=q^6+χ(−U)q³ representatives.

* For U≠0 project v onto u and its complement of determinant class U.
  At fixed V,W the complement norm is Δ/U, so the count per u is
  q^5+s q²(q[Δ=0]−1), s=χ(−U). On G,
  (V+μ²−U)²+(2W)²=−4Uμ². Summing the binary count over μ gives q².
  Among these triples Δ=0 forces Q=0 and conversely. Substitution gives
  W²+Uμ²=−U² with q−s solutions. Hence each u gives q^7−q³ on G
  and (q−s)(q^5+s q²(q−1)) on I. Multiplying by n(U) and summing
  gives (q^7−q^6)(q^7−q³) and (q−1)(q^12−q^9+(q−1)q^6).
* For u=0 both totals are Σμ n(−μ²)=q^7+(q−1)q³.
* For each of q^6−1 other null u, split off a hyperbolic plane
  containing u. At W≠0 the other plane coefficient is determined by V
  after choosing five coordinates freely. Each μ,W gives 1+ε choices
  of V on G and none on I. At W=0 one coefficient is free and the
  five-dimensional complement has determinant class −1, giving
  q^5+χ(−V)q³ choices of v. Here V=−μ² on either locus.
  Thus I contributes q^6+(q−1)q³ per u and G adds (1+ε)(q−1)q^6.

Addition gives G=q^14+ε(q−1)(q^12−q^6) and I=q^13+(q−1)q^7.
For W8 (μ=W=0, U=V) the nonzero norm cells give q^11−q^5 each
and the zero cell gives q^6+(q^6−1)q^5, totaling q^12.

## Projective counts and local factors

Subtract one and divide by q−1. With P_d=1+…+q^d and B=ε(q^12−q^6),
Q gives P_13, G gives P_13+B, I gives P_12+q^7 and the union gives
P_12+2q^13−q^7+B. For q=p^r, ε=χ_p(−1)^r. Write L_j=1−p^j T,
M_j=1−χ_p(−1)p^j T and H_d=∏_{j=0}^d L_j^(-1).
Exponentiating Σ_r N_r T^r/r gives

    Z_Q=H_13, Z_G=H_13 M_6/M_12, Z_I=H_12/L_7,
    Z_union=Z_Q Z_G/Z_I=H_12 L_7 M_6/(L_13² M_12).

By the [trace formula](https://stacks.math.columbia.edu/tag/03SJ)
the alternating trace has zero residual after these Tate and quadratic
Artin twists at every odd prime power. At a single prime, cancellation
leaves individual cohomology groups undetermined.

For all but finitely many primes the [Betti numbers](README.md#theorem)
settle them, although factors cancel in the formulas above. The Betti
numbers hold there by comparison and generic base change. Each space is
projective of dimension d, so for i ≤ d the ith power of the hyperplane
class is nonzero in degree 2i and has eigenvalue qⁱ. Take these classes
out of the trace. P(G) keeps one class x in degree 24 and one class a in
degree 13, the union keeps x, y in degrees 24, 26 and a, b in 13, 15, and
P(Q) n P(G) keeps one class in degree 14. The counts over every
extension then give equalities of multisets of eigenvalues,

    P(G):   {x, εq⁶} = {a, εq¹²},
    union:  {x, y, εq⁶, q⁷} = {a, b, εq¹², q¹³}.

The eigenvalues εq⁶, q⁷, εq¹², q¹³ are distinct, so {x,y} and {a,b} are
determined. On a proper variety the degree i carries weights at most i,
which places them. With ε=±1 the quadratic sign of the count:

| Space | Degree | Frobenius eigenvalues beside q^(i/2) once in each even degree i |
|---|---:|---|
| P(G) | 13 and 24 | εq⁶ and εq¹² |
| P(Q) n P(G) | 14 | a second q⁷ |
| P(Q) u P(G) | 13, 15, 24, 26 | εq⁶, q⁷, εq¹² and a second q¹³ |

In the union q⁷ has weight 14, so it lies in degree 15 and leaves εq⁶
for degree 13. Neither motivic splitting nor global automorphy follows. The [reciprocity verification status](https://math.mit.edu/~drew/gln/)
is independent of this argument.

## W8 section and replay

The [prediction](gram-predictions.md) restricts u,v to imaginary quaternions.
The support lies on the units 1, 2, 3 and 9, 10, 11. An entry of C_z at
(a,b) is a signed z at a XOR b, and XOR with a support index keeps the
bit of value four. So C_z is block diagonal between the units
{1,2,3,8,9,10,11}, the imaginary octonions, and {4,5,6,7,12,13,14,15}.
Over an algebraic closure the block on imaginary octonions has rank four
for nonzero z with U=0. Indeed z is null, so left multiplication squares to zero
and has rank four by anticommuting with a vector pairing nontrivially with z
(the anticommutator is invertible). Its image equals its kernel and contains
a vector with nonzero scalar part since the scalar row is nonzero.
Restriction to imaginary inputs therefore keeps rank four, and projection
loses nothing since no nonzero scalar lies in the kernel. On the other
eight coordinates, written as two quaternion coefficients b,d of the
extra octonion unit, doubling gives (bu−dv,−du−bv). Taking sum and
difference with i splits this into right multiplications by u±iv, up to
order. Both multipliers are null, since (u±iv)²=V−U∓2iW vanishes on W8.
A nonzero null multiplier has rank two on the matrix algebra of split
quaternions. For U≠0 both multipliers are nonzero, since v=±iu gives
V=−U against V=U≠0 in odd characteristic. The two blocks therefore add
rank four to the octonion block. For U≠0 the octonion
block has norm 2U and its imaginary block has rank six by the cross
product square identity z×(z×w)=(z·w)z−Qw.

When U=0 the two vectors span a totally null space of dimension at most
one. There are q² pairs with u=0 and q(q²−1) others. One multiplier
vanishes away from zero exactly at v=±iu, giving (1+ε)(q²−1) points.
The W8 count in dimension three is q^4 by the same complement calculation
(nonzero norm cells q³−q and zero cell q²+(q²−1)q). Thus the predicted
rank counts have no further residual on this section.

Run `node gram.mjs | diff -u gram.txt -` here. [Output](gram.txt) matches
the separate 9, 25 and 49 targets (adjoin a square root of 2, 2 and 3
respectively) and both new primes. All 17 fields reject the omitted W²,
asserted field by field. The reversed character differs from G by
2(q−1)(q^12−q^6), which is nonzero arithmetic once G matches the stated
sum, so it is no separate run control.
At 3, 5, 7 and 9 all Gram cells match coordinate convolution and every
section rank histogram matches. A dash means ranks untested. Node 24.24.0
took 2.48 seconds locally on the initial replay.
