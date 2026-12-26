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
Take w0' != 0 with F_(n-1)(w0') = 0, which exists for n >= 5. The bordered matrix B of (w, w0') has the Pfaffian F_(n-1)(w0') (w.w0') = 0 for every w, so F_n(w, 0, w0') = 0 for every w (in Lean: `Tower.evalSplit_zero_splitCofactor_eq_zero` in gororoba-math `lean/GororobaMath/CayleyDickson/SplitPlaneZeros.lean`, sha256 `b68d9ca62264329b9a83d63f47c67b3fef778244f3769184fe28a88549dde247`, commit ed6d8973a). So V holds the linear space
C^k + C w0' without 0, and the sphere of w lies in a sphere of dimension 2 k + 1, in which it is null-homotopic. The same holds for the other sphere. The cofiber of S^(2k-1) v S^(2k-1) -> ZD_n is the suspension of W up to
homotopy, and as the map is null it is ZD_n v S^(2k) v S^(2k). So ZD_n is a retract of a suspension. A simply connected co-H-space has no nonzero cup products and is rationally a wedge of spheres.

At n = 4 the third part fails: F_3 = 1 has no zero, and ZD_4 = V_2(R^7) has a nonzero product of degrees 5 and 6 modulo 2.

A check at n = 5: the piece S(Q) = V_2(R^15) has classes x_13 and x_14 modulo 2 with x_13 x_14 != 0. In ZD_5 every product vanishes, so x_13 must not extend from S(Q) to ZD_5. Its dual cycle is the
unit sphere of the isotropic space {(w, 0, 0)}, which is the sphere the plane of zeros makes null in ZD_5.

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

## Theorem 3 (homotopy type at dimension 32)

ZD_5 is a 12-connected co-H-space of dimension 27. Rationally it is the wedge

    S^13 v S^14 v S^15 v S^16 v S^24 v S^25 v S^26 v S^27 v S^27,

by Theorem 2 and the Betti numbers of row A5-801. With integral coefficients H^i(ZD_5) = 0 for 0 < i < 13, H^13(ZD_5) = Z (Hurewicz), H^27(ZD_5) = Z^2 (two pieces), and every cup product of positive degrees vanishes.
Of the two pieces, S(Q) = V_2(R^15) has the integral cohomology Z, Z/2, Z in the degrees 0, 14, 27, so 2-torsion does occur in a piece.

## Computations

[`scripts/cd_zero_divisor_links.py`](../../../scripts/cd_zero_divisor_links.py) checks at n = 4 to 8, modulo 2147483629 and at seeded points, that C_z is skew with C_z z = 0, that the signed Pfaffians are F_n z_j, the degree, the invariance under (t w, mu, w'/t), the determinant formula (n <= 6), the plane of zeros with its control, whether z.z divides F_n, and the factors of F_n on a random plane ([result.json](result.json), [predictions.md](predictions.md)).

    "$PYTHON" -B -W error scripts/cd_zero_divisor_links.py --check docs/evidence/cd-zero-divisor-links/result.json

## Limits

- H^19(ZD_5; Z) is Z/2 or (Z/2)^2 ([2-torsion](../a5-zero-divisor-cohomology/README.md#2-torsion)), so the wedge of Theorem 3 is rational only. The rest of the torsion of H^*(ZD_5; Z) between the degrees 15 and 26 is not computed, nor are the attaching maps. The rational type and the integral facts above are all that is proved.
- For n >= 6 the Betti numbers between the two ends are not computed.
- Theorems 2 and 3 are proved by hand. Theorem 1 and the irreducibility are proved in Lean.
