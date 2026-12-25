# Rational cohomology of the hypersurfaces of zero divisors of A_5

By row A5-357 of the [findings ledger](../a5-exceptional-fibers/ledger.tsv) the nonzero real zero divisors of the 32-dimensional Cayley-Dickson algebra A_5 are the nonzero points of V(Q) u V(G) in
C^15 = {(u, mu, v)}, u and v in C^7, with

    Q = u.u + mu^2 + v.v,    G = Q^2 - 4 ((u.u)(v.v) - (u.v)^2),

and both unit sections are connected. This record finds the rational cohomology of each, of their intersection and of their union, the set of all unit zero divisors.

## Theorem

Let P(Q) and P(G) be the projective hypersurfaces in P^14, and S(Q) and S(G) the unit sections, of real dimension 27.

| Space | Betti numbers that are not 0 |
|---|---|
| P(Q) | 1 in the degrees 0, 2, ..., 26 |
| S(Q) = V_2(R^15) | 1 in the degrees 0 and 27 |
| P(G) | 1 in the degrees 0, 2, ..., 22, 26 and 13; 2 in the degree 24 |
| S(G) | 1 in the degrees 0, 13, 14, 24, 25 and 27 |
| X = P(Q) n P(G) | 1 in the degrees 0, 2, ..., 24 except 2 in the degree 14 |
| P(Q) u P(G) | 1 in the degrees 0, 2, ..., 22, 13 and 15; 2 in the degrees 24 and 26 |
| S(Q) u S(G), the unit zero divisors | 1 in the degrees 0, 13, 14, 15, 16, 24, 25 and 26; 2 in the degree 27 |

The projective V(Q), V(G), V(Q) n V(G) and V(Q) u V(G) have the Euler characteristic 14 each.

## Proof

**V(Q).** Q is a nondegenerate quadratic form on C^15. A unit vector z = x + i y with Q(z) = 0 is a pair of orthogonal real vectors of one length, so S(Q) is V_2(R^15), with the
rational cohomology of S^27, and P(Q) is a smooth quadric of odd dimension 13.

**The part mu != 0 of V(G).** Put p = u + i v and q = u - i v. Then Q = p.q + mu^2 and G = (p.p)(q.q) + 2 mu^2 (p.q) + mu^4. Let Y be the part mu = 1 of V(G), and send (p, q) to p. As

    (p.p) G(p, 1, q) = r.r  for  r = (p.p) q + p,

the fiber over p is the cone r.r = 0 in C^7 if p.p != 0. If p.p = 0 and p != 0 it is the hyperplane 2 p.q = -1, and over p = 0 it is empty. All fibers are irreducible of dimension 6, and
the map is flat over C^7 - 0, since Y is a hypersurface with fibers of one dimension over a smooth base. The cone r.r = 0 has compactly supported rational cohomology in degree 12 alone: its link is V_2(R^7),
a rational homology sphere of dimension 11. So the direct image with compact support is one constant sheaf of rank 1 in degree 12, by the trace map, and H_c^i(Y) = H_c^(i - 12)(C^7 - 0) is Q for i = 13 and 26 and 0
otherwise.

**The part mu = 0.** It is D u D' in P^13, D = {p.p = 0} and D' = {q.q = 0}. D consists of P^6 (p = 0) and a vector bundle of rank 7 over the quadric of dimension 5, and D n D' of that quadric (p = 0) and a bundle of
null cones over it. Their Betti numbers are those of P^12 and P^11. The powers of the hyperplane class generate the cohomology of D n D', so by Mayer-Vietoris D u D' has the Betti numbers of P^12
and one more class in degree 24.

**P(G).** In the sequence H_c^i(Y) -> H^i(P(G)) -> H^i(D u D') -> H_c^(i + 1)(Y) the only connecting map that could be nonzero starts at H^12(D u D') = Q. That space is spanned by a power of the hyperplane class,
which comes from P(G), so the map is 0. This gives the table.

**S(G).** The Gysin sequence of the circle bundle S(G) -> P(G) has the hyperplane class h as its map. Multiplication by h is an isomorphism between the even degrees 0 to 22, injective from 22 to 24, surjective from 24
to 26, and 0 on degree 13. Its cokernel has rank 1 in the degrees 0, 13 and 24, and its kernel in 13, 24 and 26. A kernel in degree k adds a class in degree k + 1.

**The intersection X.** On X, mu^2 = -p.q and (p.p)(q.q) = (p.q)^2. Let A' be the P^6 where q = 0, and send the rest of X to q in P^6. Over a null q the fiber is p.q = 0, mu = 0, a C^6. Over
any other q, p = t q + w with w null and orthogonal to q, and mu^2 = -t (q.q), so the fiber is C (the coordinate mu) times the null cone of C^6. That cone has compactly supported cohomology in the degrees 5, 6 and 10, the
first two from the two rulings of its quadric. A loop of q around the null quadric exchanges the rulings, so these two classes form a local system L of order 2. The direct images with compact support are the
constant sheaf in degree 12 and L, extended by 0, in the degrees 7 and 8. H_c of P^6 minus the null quadric with coefficients in L is Q in degree 6 alone: the double cover is the affine quadric of
dimension 6. So the terms are one class in each of the degrees 12, 14, ..., 24 and one more in 13 and in 14, and the only possible differential goes from 12 to 13.

It is not 0. If it were, a class of degree 12 with compact support on X - A' would be nonzero on every fiber. Restrict it to the real unit vectors q in S^6 and remove the factor C: the space is the cone bundle
over S^6 with the link V_3(R^7), and the class would come from H^9(V_3(R^7)). But V_3(R^7) = SO(7)/SO(4) has rational cohomology in the degrees 0, 4, 11 and 15 alone. So H_c(X - A') has rank 1 in the degrees 16, 18, ..., 24 and 2 in
degree 14, and A' adds the degrees 0 to 12.

**The union.** In the Mayer-Vietoris sequence the powers of h fill H(X) except for one class in degree 14, which P(Q) and P(G) do not reach, as their H^14 is spanned by h^7. It gives the class in degree 15. The kernels give the other degrees.

**The unit zero divisors.** Multiplication by h on the cohomology of the union has two steps that need an argument. From degree 13 to 15 it is 0: the
involution s: v -> -v exchanges p and q and fixes h, and it acts by -1 on the first class and by +1 on the second. Its fixed points on P(G) are the quadrics u.u + mu^2 = 0 (v = 0) and v.v = 0 (u = 0, mu = 0), of the dimensions 6 and
5, and the same points are its fixed points on X. So its Lefschetz number is 8 + 6 = 14 on both. On P(G) the even degrees other than 24 give 13 and degree 24 gives 0, as s exchanges D and D', so degree 13 has the trace -1. On X the powers of h give 13, so the other class of
degree 14 has the trace +1, and the Mayer-Vietoris map carries it to degree 15. From degree 24 to 26 it has rank 1: a class of degree 24 is a multiple a h^12 on P(Q) and a class y on P(G) with equal integrals over X. X is cut
from P(G) by a quadric, so these are 8 a = 2 int(y h), and the product with h has the integral 2 a over P(Q) and 4 a over P(G). The Gysin sequence gives the last row. The Euler characteristic of the row is 0, as it must be for a circle bundle.

**Euler characteristics.** The maximal torus of SO(7) and the rotation p -> t p, q -> q / t act on P^14 and keep Q and G. Together they have 15 fixed points: the seven weight vectors in p, the seven in q, and the point p = q = 0. Q and G vanish at
the first fourteen and not at the last. The Euler characteristic is the number of fixed points. QED.

So the piece V(G) is not a rational homology sphere like V(Q). The class in degree 24 comes from the two components of its section mu = 0, and the class in degree 13 from the missing point p = 0.

## Points over finite fields

Let e = 1 if -1 is a square in F_q and e = -1 otherwise. For odd q

    #V(Q) = q^14,    #V(G) = q^14 + e (q^13 - q^12 - q^7 + q^6),    #(V(Q) n V(G)) = q^13 + q^8 - q^7.

The projective count of V(G) is (q^14 - 1)/(q - 1) + e (q^12 - q^6): the two terms with e are the classes in the degrees 24 and 13. [`scripts/a5_zero_divisor_cohomology.py`](../../../scripts/a5_zero_divisor_cohomology.py) finds
the counts at q = 3, 5, 7, 11 and 13 from the exact distribution of (u.u, v.v, u.v), counts all 3^15 points over F_3 directly, and checks the fibers of Y over F_5 at sampled p ([result.json](result.json)). They agree with
the formulas and with [predictions.md](predictions.md).

## Limits

The coefficients are rational: the link of the cone r.r = 0 is V_2(R^7), which has 2-torsion, and torsion is not computed. The script checks the numbers of points and the fibers, and its test the arithmetic of the exact sequences; the maps in them rest on the proof, which is by hand and not formalized. No published source for S(G) was searched for beyond the notes held here.

## Reproduce

    "$PYTHON" -B -W error scripts/a5_zero_divisor_cohomology.py --check docs/evidence/a5-zero-divisor-cohomology/result.json
