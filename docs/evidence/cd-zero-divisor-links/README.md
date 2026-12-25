# The unit zero divisors of A_n for every n

A_n is the real Cayley-Dickson algebra of dimension 2^n, n >= 4, with (a, b)(c, d) = (a c - d* b, d a + b c*). Put k = 2^(n-2) - 1 and m = 2 k + 1 = 2^(n-1) - 1. ZD_n is the set of
unit vectors y with a nonzero x such that y x = 0.

## Theorem 1 (one equation, known here)

A zero divisor of A_n is doubly pure: y = (p, q) with p and q in Im A_(n-1). Put z = p + i q in C^m. There is a homogeneous polynomial F_n with integer coefficients and degree
2^(n-2) - 2 such that y is a zero divisor exactly if F_n(z) = 0. So ZD_n is the unit section, the link, of one complex hypersurface of C^m.

This is proved in Lean at every level: `Tower.exists_mul_eq_zero_iff_cofactorValue` and `Tower.det_mulLeft_real` in `lean/GororobaMath/CayleyDickson/DoublyPureDeterminant.lean` of gororoba-math, where F_n is `cofactorPolynomial (n - 1)`. The argument:

Let C_z x = Im(z x) on Im A_(n-1) over C. Left multiplication by a pure element is skew, so C_z is skew, of odd size m, and C_z z = Im(z z) = 0. The vector of its signed maximal Pfaffians
spans the kernel where the rank is m - 1, which holds at a unit z = e_1. So it is F z for a rational function F, and F is a polynomial as the coordinates of z have no common factor. The degree is (m - 1)/2 - 1.
In the coordinates c +- i d* the operator L_y is the pair of bordered skew matrices ((0, -z^T), (z, C_zbar)) and its conjugate (rows A5-767 and A5-357 of the
[findings ledger](../a5-exceptional-fibers/README.md)). The Pfaffian of a bordered skew matrix is the sum of (-1)^j z_j Pf_j(C_zbar), which is F(zbar) z.zbar = F(zbar) |z|^2. It is 0 exactly if F(z) = 0.

## Theorem 2 (shape at every level)

1. ZD_n has real dimension 2^n - 5 and is (2^(n-1) - 4)-connected. So its reduced homology lies in the degrees 2^(n-1) - 3 to 2^n - 5, and the top group is Z^r, r the number of irreducible factors of F_n.
2. The projective hypersurface F_n = 0 has the Euler characteristic 2^(n-1) - 2.
3. For n >= 5 ZD_n is a co-H-space: it is a retract of a suspension. All products of classes of positive degree vanish, with any coefficients, and rationally ZD_n is a wedge of spheres, one for each reduced Betti number.

*Proof.* (1) The link of a hypersurface through 0 in C^m is (m - 3)-connected (Milnor, *Singular points of complex hypersurfaces*, Theorem 5.2). The top group counts the components of dimension 2 m - 3, which are the irreducible
factors: the link of an irreducible cone is an irreducible circle bundle over the projective variety, oriented off a set of real codimension 2.

(2) Write z = (a, mu, b) with a, b in Im A_(n-2) and w = a + i b, w' = a - i b. As e_h, h = 2^(n-2), anticommutes with L_y for y = (a, b), the square of L_z is -mu^2 + L_y^2, and L_y^2 is
B C with B and C the bordered matrices of (w, w') and (w', w). For t != 0 and D = diag(t^2, 1, ..., 1) the change (w, w') -> (t w, w'/t) turns B into D B D / t and C into t D^(-1) C D^(-1), so B C is conjugated by D. So
F_n^2, and by connectedness F_n, does not change. This C* acts on P^(2k) with the fixed points P(w), P(w') and the point w = w' = 0. A monomial of F_n that is fixed holds as many factors of w as of w', so F_n vanishes on
the first two; it does not at the third, where L_z is invertible. The Euler characteristic is that of the fixed points, k + k.

(3) Let V be the cone F_n = 0 without 0, and O the part w' != 0. The scaling (w, mu, w') -> (s^2 w, s mu, w'), a combination of the C* above and of the homotheties, keeps V, and as s goes to 0 it contracts O to the set
w = 0, mu = 0, which is C^k without 0. In the same way the part w != 0 contracts to C^k without 0. So ZD_n is the homotopy pushout of two spheres S^(2k - 1) over W = {w != 0, w' != 0} in V.
Take w0' != 0 with F_(n-1)(w0') = 0, which exists for n >= 5. The bordered matrix B of (w, w0') has the Pfaffian F_(n-1)(w0') (w.w0') = 0 for every w, so F_n(w, 0, w0') = 0 for every w. So V holds the linear space
C^k + C w0' without 0, and the sphere of w lies in a sphere of dimension 2 k + 1, in which it is null-homotopic. The same holds for the other sphere. The cofiber of S^(2k-1) v S^(2k-1) -> ZD_n is the suspension of W up to
homotopy, and as the map is null it is ZD_n v S^(2k) v S^(2k). So ZD_n is a retract of a suspension. A simply connected co-H-space has no nonzero cup products and is rationally a wedge of spheres.

At n = 4 the third part fails: F_3 = 1 has no zero, and ZD_4 = V_2(R^7) has a nonzero product of degrees 5 and 6 modulo 2.

## Number of pieces

| n | Dimension of A_n | Real dimension of ZD_n | Connected up to degree | F_n |
|---|---|---|---|---|
| 4 | 16 | 11 | 4 | irreducible of degree 2 |
| 5 | 32 | 27 | 12 | two factors, of degrees 2 and 4 |
| 6 | 64 | 59 | 28 | irreducible of degree 14 |
| 7 | 128 | 123 | 60 | irreducible of degree 30 |
| 8 | 256 | 251 | 124 | irreducible of degree 62 |

F_n is irreducible over every field of characteristic 0 for every n >= 6: `Tower.irreducible_cofactorOver` in `CofactorIrreducible.lean` of the same library. So r = 1 at every level but n = 5, and dimension 32 is the one level at which the zero
divisors fall into two pieces. A second check without that proof: the section of F_n by a random plane modulo the prime 2147483629 is irreducible with a smooth rational point for n = 6, 7 and 8.

## Theorem 3 (integral cohomology at dimension 32)

| Space | Integral cohomology in positive degrees |
|---|---|
| ZD_5 | Z in 13, 15, 16, 24 and 26; Z + Z/2 in 14 and 25; Z^2 in 27; (Z/2)^2 in 19 and 20; Z/2 in 21 and 22 |
| S(G), the unit section of the quartic factor | Z in 13, 14, 24, 25 and 27; Z/2 in 16, 19, 20, 21 and 22 |
| S(Q) = V_2(R^15) | Z/2 in 14; Z in 27 |
| S(Q) n S(G) | Z/4 in 13 and 24; Z in 14, 15 and 25; Z/2 in 18, 19, 20 and 21 |

The derivation is in [integral.md](integral.md). With Theorem 2 this gives the homotopy type of ZD_5 up to its 2-local and small-prime attaching maps: a 12-connected co-H-space of dimension 27 with these groups. The groups have no odd torsion, and the first
p-torsion of the stable stems lies in the stem 2 p - 3, so at every prime p >= 11 it is a wedge of nine spheres.

## Limits

- For n >= 6 the Betti numbers between the two ends are not computed.
- The attaching maps of ZD_5 at the primes 2, 3, 5 and 7 are not computed.
- The proofs are by hand.
