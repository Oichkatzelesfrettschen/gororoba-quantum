# Rational cohomology of the hypersurfaces of zero divisors of A_5

By row A5-357 of the [findings ledger](../a5-exceptional-fibers/ledger.tsv) the nonzero real zero divisors of the 32-dimensional Cayley-Dickson algebra A_5 are the nonzero points of V(Q) u V(G) in
C^15 = {(u, mu, v)}, u and v in C^7, with

    Q = u.u + mu^2 + v.v,    G = Q^2 - 4 ((u.u)(v.v) - (u.v)^2),

and both unit sections are connected. This record finds the rational cohomology of each.

## Theorem

Let P(Q) and P(G) be the projective hypersurfaces in P^14, and S(Q) and S(G) the unit sections, of real dimension 27.

| Space | Betti numbers that are not 0 |
|---|---|
| P(Q) | 1 in the degrees 0, 2, ..., 26 |
| S(Q) = V_2(R^15) | 1 in the degrees 0 and 27 |
| P(G) | 1 in the degrees 0, 2, ..., 22, 26 and 13; 2 in the degree 24 |
| S(G) | 1 in the degrees 0, 13, 14, 24, 25 and 27 |

The projective V(Q), V(G), V(Q) n V(G) and V(Q) u V(G) have the Euler characteristic 14 each.

## Proof

**V(Q).** Q is a nondegenerate quadratic form on C^15. A unit vector z = x + i y with Q(z) = 0 is a pair of orthogonal real vectors of one length, so S(Q) is V_2(R^15), with the
rational cohomology of S^27, and P(Q) is a smooth quadric of odd dimension 13.

**The part mu != 0 of V(G).** Put p = u + i v and q = u - i v. Then Q = p.q + mu^2 and G = (p.p)(q.q) + 2 mu^2 (p.q) + mu^4. Let Y be the part mu = 1 of V(G), and send (p, q) to p. As

    (p.p) G(p, 1, q) = r.r  for  r = (p.p) q + p,

the fiber over p is the cone r.r = 0 in C^7 if p.p != 0. If p.p = 0 and p != 0 it is the hyperplane 2 p.q = -1, and over p = 0 it is empty. All fibers are irreducible of dimension 6, and
the map is flat over C^7 - 0, since Y is a hypersurface with fibers of one dimension over a smooth base. The cone r.r = 0 has compactly supported rational cohomology in degree 12 alone: its projective quadric
of dimension 5 has the Betti numbers of P^5. So the direct image with compact support is one constant sheaf of rank 1 in degree 12, by the trace map, and H_c^i(Y) = H_c^(i - 12)(C^7 - 0) is Q for i = 13 and 26 and 0
otherwise.

**The part mu = 0.** It is D u D' in P^13, D = {p.p = 0} and D' = {q.q = 0}. D consists of P^6 (p = 0) and a vector bundle of rank 7 over the quadric of dimension 5, and D n D' of that quadric (p = 0) and a bundle of
null cones over it. Their Betti numbers are those of P^12 and P^11. The powers of the hyperplane class generate the cohomology of D n D', so by Mayer-Vietoris D u D' has the Betti numbers of P^12
and one more class in degree 24.

**P(G).** In the sequence H_c^i(Y) -> H^i(P(G)) -> H^i(D u D') -> H_c^(i + 1)(Y) the only connecting map that could be nonzero starts at H^12(D u D') = Q. That space is spanned by a power of the hyperplane class,
which comes from P(G), so the map is 0. This gives the table.

**S(G).** The Gysin sequence of the circle bundle S(G) -> P(G) has the hyperplane class h as its map. Multiplication by h is an isomorphism between the even degrees 0 to 22, injective from 22 to 24, surjective from 24
to 26, and 0 on degree 13. Its cokernel has rank 1 in the degrees 0, 13 and 24, and its kernel in 13, 24 and 26. A kernel in degree k adds a class in degree k + 1.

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

The coefficients are rational: the link of the cone r.r = 0 is V_2(R^7), which has 2-torsion, and torsion is not computed. The cohomology of V(Q) n V(G), and with it that of the union, is not computed beyond the Euler characteristic.
The proof is by hand and not formalized. No published source for S(G) was searched for beyond the notes held here.

## Reproduce

    "$PYTHON" -B -W error scripts/a5_zero_divisor_cohomology.py --check docs/evidence/a5-zero-divisor-cohomology/result.json
