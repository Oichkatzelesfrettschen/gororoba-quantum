# Integral cohomology of the zero divisors at dimension 32

Notation of the [rational record](../a5-zero-divisor-cohomology/README.md): z = (p, mu, q) in C^7 x C x C^7 with Q = p.q + mu^2 and G = (p.p)(q.q) + 2 mu^2 (p.q) + mu^4. V = V_2(R^7) has the cohomology Z, Z/2, Z in the
degrees 0, 6, 11, and V' = V_2(R^6) has Z in 0, 4, 5, 9. NC and NC' are the null cones of C^7 and C^6: their H_c is that of the links, shifted by 1. U is the set of q in C^7 with s = q.q != 0, and N* the null q != 0. H_c is with
integral coefficients, and H^i of a unit section is H_c^(i + 1) of its cone without 0.

## Base

U retracts to M = S^6 x S^1 modulo (x, t) ~ (-x, -t), which is not orientable. Let L be its local system of the sign of the loop. Then H_c(U; Z) is Z/2, Z, Z in 8, 13, 14 and H_c(U; L) is Z, Z, Z/2 in 7, 8, 14. H_c(N*) is
Z, Z/2, Z in 1, 7, 12.

## Fibers over q of the part q != 0

With r = s p + mu^2 q one has r.r = s G and r.q = s Q.

- Over U: G = 0 is NC x C (r and mu), Q = 0 is C^6 x C (r orthogonal to q), and they meet in NC' x C.
- Over N*: G = mu^2 (2 p.q + mu^2) is the union of A: mu = 0, counted twice, and B: mu^2 = -2 p.q. Q = 0 is C': mu^2 = -p.q. Each is a C^7, and any two of them meet in the C^6 where mu = 0 and p.q = 0. The intersection
  Q = G = 0 is that C^6 counted four times.

A generator over N* maps to the generators over U with these multiplicities (A goes to 2 G, B to G, C' to Q).

## S(G)

Over U the bundle is the product U x NC x C, so its H_c is Z/2 in 16, 17, 23, (Z/2)^2 in 22, and Z in 27, 28. Over N* it is Z in 14, 25, Z/2 in 20, Z^2 in 15, 26 and (Z/2)^2 in 21. The connecting maps are:

- 15 -> 16, Z^2 -> Z/2: A goes to 0, as two sheets exchanged by mu -> -mu tend to it; B goes to 1.
- 21 -> 22, (Z/2)^2 -> (Z/2)^2: A goes to 0 for the same reason, B does not. So the rank is 1.
- 26 -> 27, Z^2 -> Z: (2, 1).

The part q = 0 adds H_c^14 = Z, which maps to (1, 2) in degree 15, a primitive vector of the kernel. This gives the row of S(G). The decomposition by mu = 0 and mu != 0 gives the same groups: there the open part is a circle times Y = {G(p, 1, q) = 0},
with H_c(Y) = Z, Z/2, Z/2, Z/2, Z in 13, 15, 20, 21, 26, and the closed part is the wedge of two copies of the 14-fold suspension of V and of the suspension of the join of V with itself.

## S(Q) n S(G)

Over U: Z, Z^2, Z, Z/2, Z/2, Z/2, Z, Z in 14, 15, 16, 20, 21, 22, 25, 26. Over N*: Z, Z/2, Z in 13, 19, 24. The connecting maps 13 -> 14 and 24 -> 25 are multiplication by 4: the second by the multiplicity, the first by a count of 2 x 2 sheets below.

*The count.* H_c^7(U; L) is dual to the cycle U_7 = {a x0 + i y : y orthogonal to x0, |y| < a}, and the class of degree 5 of the null cone to NC'_5 = {t (x1 + i y')}. The boundary of U_7 x NC'_5 x C over a null q0 = x0 + i c, at
a fixed p with p.p != 0, holds the points where p + (mu^2 / s) q lies in NC'_5(q). Here mu^2 has the two values +-(s p.p)^(1/2). Modulo q0 the condition on c in S^5 is that J(c) +- i c lies in NC'_5, for the tangent field
J(c) = i c of S^5 in C^3. Each sign has one solution, of the degree of J, so both count with one sign. With two values of mu each the count is 4.

## The union

Over U the fiber is (C^6 u NC) x C. As H^5(V; Z/2) -> H^5(V'; Z/2) is an isomorphism, its H_c is Z(L), Z(L), Z, Z^2 in 8, 9, 13, 14, without torsion. The Mayer-Vietoris sequence of the two parts over U shows that all torsion of
the spectral sequence survives: Z/2 in 21, order 8 in 22, Z/2 in 23, and Z, Z^2, Z, Z, Z^3, Z^2 in 15, 16, 17, 26, 27, 28. Over N*: Z^2, (Z/2)^2, Z^2 in 14, 20, 25 and Z^3, (Z/2)^3, Z^3 in 15, 21, 26. The connecting maps are:

- 14 -> 15, Z^2 -> Z: (2, 2) on the classes A - C', B - C'. Of the four sheets of the count above, joined to the ends of G = 0 along rays of constant phase of Q, two end on A and two on B.
- 15 -> 16, Z^3 -> Z^2: rank 1 with the odd entry of B and no odd torsion, so the cokernel is Z. The kernel holds the class (1, 2, 2) of q = 0.
- 20 -> 21: (2, 2) = 0. 21 -> 22: rank 2, A goes to 0.
- 25 -> 26, Z^2 -> Z: (2, 2), by the chains where Q, and on the other side G, is real and positive.
- 26 -> 27, Z^3 -> Z^3: A to 2 G, B to G, C' to Q; cokernel Z.

The result is the row of ZD_5. The extension in degree 20 splits: the class of A - 2 B maps to 0 before passing to cohomology.

## Checks

- The three rows fit one Mayer-Vietoris sequence, with H^16(ZD_5) = Z -> H^16(S(G)) = Z/2 onto and H^13(S(G)) = Z -> Z/4 onto.
- The ranks are the rational Betti numbers of row A5-801.
- *The top half by invariants.* By Alexander duality H^(28 - j)(ZD_5) is H_j of the complement QG != 0. The fibers of (p, q) -> (p.p, q.q, p.q) are 4-connected, so for j <= 4 it is H_j of the set
  Q (a b + 2 mu^2 Q - mu^4) != 0 in C^4. This fibers over Q in C* with the fiber C^3 minus the surface a b = mu^4 - 2 mu^2, of homology Z, Z, 0, Z^2 in 0, 1, 2, 3, and with the monodromy mu -> -mu, which is 1 on H_1 and diag(-1, 1) on H_3. So H_j is
  Z^2, Z, Z + Z/2, Z for j = 1, 2, 3, 4, which are the groups of degree 27, 26, 25 and 24.
