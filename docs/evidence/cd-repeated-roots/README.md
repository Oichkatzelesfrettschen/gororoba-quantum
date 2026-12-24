# Zero divisors whose kernel compressions always have a repeated root

Let y be a zero divisor of the real Cayley-Dickson algebra A_n, K = ker L_y, k = dim K, and C_w the compression of L_w to K
for pure w. Its characteristic polynomial is s(x^2)^2 with s of degree k/4 (statement 9 of the
[kernel-branching record](../a5-kernel-branching/README.md)). D_y(w), the discriminant of s, is a polynomial in w. This
record decides at which y it vanishes identically, so that s has a repeated root for every w.

1. **A_5.** D_y vanishes identically at no zero divisor of A_5. (Theorem 3; exact inputs R1 and R2.)
2. **Nullity 4 and 8, every level.** At nullity 4, s has degree 1. At nullity 8, D_y vanishes identically exactly when
   the complex space M(y) of compressions defined below is 0, or is a line spanned by a multiple of a unitary matrix.
   (Theorem 4.)
3. **Doubles.** For a of nullity 4 in A_n, the double (a, 0) in A_(n+1) has D identically zero exactly when M(a) = 0. For a in
   A_5 that is Q(a) = G(a) = 0, the points where the hypersurfaces V(Q) and V(G) meet. (Theorem 5; R3 and R5.)
4. **Higher nullity, a sufficient condition.** If every member of M(y) has complex rank at most k/2 - 4, D_y vanishes
   identically, and a finite list of exact ranks certifies the bound. (Theorem 6.)
5. **Four-term points of A_6.** Among the 179,712 zero divisors e_1 +- e_a +- e_b +- e_c, 1 < a < b < c < 64, D_y vanishes
   identically at exactly 8,448: 4,032 of nullity 8 by statement 2, and 4,416 of nullity 12, 16 and 20 by statement 4. (R6.)

Whether statement 4 has a converse in some form is open: statement 3 at a double of a double gives nullity 16 with two
double roots that a kernel of C_w does not explain. That is exact at the two operands w1 and w2 of the record (self-test); that D_y vanishes for
every w there is not proved.

Evidence classes: theorems 1 to 6 are written arguments; the finite inputs are exact computations over Q in
[result.json](result.json). No proof checker has verified the theorems. The predictions are
[predictions.md](predictions.md) (R1 to R5) and [predictions-higher-nullity.md](predictions-higher-nullity.md) (R6, R7),
each committed before the code that tests it; both list the exploratory runs that came first. The first list omits one: before
R1 and R2 were written, a float run compared the rank of the compressions and the squarefreeness of s with the derivation at ten named
points of A_4 to A_6. Three of the seven directions of R2 were added after the first four had been read, so that every orbit but Iso has at
least three with s_w(0) not 0.

## Notation

The product is (a, b)(c, d) = (a c - conj(d) b, d a + b conj(c)), h = 2^(n-1), J = L_(e_h). <, > is the real inner product of
A_(n-1), extended to a complex bilinear form on A_(n-1) tensor C. V is the space of its pure elements, of odd dimension
h - 1. For pure z in V, C_z is the skew form C_z(x, x') = <z x, x'> on V. A zero divisor y = (p, q) has p and q pure (Biss,
Dugger and Isaksen, math/0511691, Lemma 9.5), and so has every element of its kernel; write z = p - i q. The strata record
uses p + i q; conjugation carries one to the other, and Q and G have real coefficients.

## Theorem 1: the compression is one complex skew matrix, linear in w

For x = (c, d) and x' in A_n write xi = c + i conj(d). For w = (a, b) with a and b pure,

    <L_w x, x'> = <a c, c'> + <d a, d'> - <conj(d) b, c'> + <b conj(c), d'>
                = Re( <a xi, xi'> + i <xi b, xi'> ),

since <d a, d'> = -<a conj(d), conj(d')> and <b conj(c), d'> = -<c b, conj(d')>. For pure b and pure xi,
b xi + xi b = -2 <b, xi> 1. On pure xi and xi' therefore <xi b, xi'> = -<b xi, xi'>, and

    <L_w x, x'> = Re <(a - i b) xi, xi'>.

*(i) The kernel.* L_y x = 0 means that p xi + i xi q = 0, that is z xi - 2 i <q, xi> 1 = 0. The pure part says C_z xi = 0,
and the coordinate of 1 says <conj z, xi> = 0. So K is, as a complex space, the space of xi in ker C_z with <conj z, xi> = 0.
Since z z = -<z, z> 1, z lies in ker C_z, and <conj z, z> = |z|^2 is not 0: ker C_z = K + C z, a direct sum, and dim_C K = k/2.

*(ii) The compressions.* Let M_w be the matrix of the bilinear form <(a - i b) xi, xi'> in a unitary basis of K. It is
complex skew and complex linear in a - i b. The form is Re of it, so C_w is M_w up to sign, followed by conjugation, and C_w^2 has the eigenvalues
-sigma^2, sigma the singular values of M_w. These come in equal pairs sigma_1, ..., sigma_(k/4) (the normal form of a complex skew
matrix under unitary congruence), each pair a real 4-dimensional eigenspace, so s(t) is the product of the t + sigma_j^2. The
e_h coefficient of w adds w_h^2 to each sigma_j^2 (statement 9 of the kernel-branching record), so D_y depends on a - i b
alone, and w is taken orthogonal to e_h below.

**M(y)** denotes the complex space of the M_w. Its real dimension, 2 dim_C M(y), is the rank of the compressions of the
units other than e_0 and e_h.

## Theorem 2: the Pfaffian of M_w is a Taylor coefficient

In A_5 the signed principal Pfaffians of order 14 of C_z are P_j = Q G z_j, up to the diagonal units of the
[strata record](../a5-zero-divisor-strata/README.md) (its Theorem 3), Q of degree 2 and G of degree 4. The units enter C_z and z alike and
cancel: with D the diagonal matrix of the units, the principal Pfaffian of D C_z D without row j carries det D over the unit d_j, and the
coordinate z_j carries the same d_j. So the vector (P_j) is a multiple of z, by a factor that does not depend on j.

**Claim.** For a zero divisor y of A_5 and w = (a, b), put v = a - i b. Then (Q G)(z + t v) = c t^(k/4) (Pf(M_w) + O(t)) with
c not 0 and independent of w. If M(y) = 0, the order in t is at least k/2.

*Proof.* For a skew form B on V, of dimension 2 m + 1, and a volume form vol, B^m / m! is the contraction of vol with a vector P(B), whose
coordinates are the signed principal Pfaffians; so for independent vectors v_1, ..., v_(2m), Pf(B(v_i, v_j)) = vol(P(B), v_1,
..., v_(2m)). Take a basis of a complement R of ker C_z, on which C_z is nondegenerate, followed by a basis of K. At
B = C_(z + t v) the right side is (Q G)(z + t v) times the coordinate of z + t v along z, which is 1 + O(t), times
vol(z, v_1, ...), not 0. On the left the block of R is C_z|R + O(t), the mixed blocks are O(t), and the block of K is t C_v|K. The
Schur complement of the first block is t C_v|K + O(t^2), of size k/2, so the left side is
Pf(C_z|R) t^(k/4) (Pf(M_w) + O(t)). If C_v|K = 0 for every v, the complement is O(t^2) and its Pfaffian is O(t^(k/2)). QED.

At every level the same argument reads for the polynomial Phi_n with P(C_z) = Phi_n(z) z, which exists when C_z has rank
h - 2 for generic z. There P(C_z) spans ker C_z, so z_j P_i = z_i P_j; z_i and z_j are coprime polynomials, so z_j divides P_j, and the quotient is the
same for every j.

**Check (R2).** The claim gives s_w(0) = |Pf M_w|^2 = |F(v)|^2 / |c|^2, F the form of degree k/4 in the expansion of Q G at z. At
each of the eleven orbit representatives where F is not 0 the exact ratio s_w(0) / |F(v)|^2 takes one value in the directions read; the
leading form of another orbit gives several (self-test).

## Theorem 3: A_5

**Lemma (squarefree leading form).** If F is not 0 and has no repeated factor, D_y does not vanish identically.

*Proof.* Suppose it does, and restrict to w orthogonal to e_h, which D_y does not see. R[w][t], w the remaining real coordinates, is a unique factorization domain and s is monic in t, so s = f^2 g
with f monic in t of degree at least 1. s is homogeneous when t has weight 2, so f is, and f(0; w) is homogeneous of
degree at least 2; it is not 0 since s(0; w) = |F|^2 / |c|^2 is not. Then f(0; w)^2 divides F(v) times its conjugate in
C[v, conj v]. A factor of F contains v alone and a factor of the conjugate contains conj v alone, so the product has
no repeated factor. Contradiction. QED.

**Theorem.** D_y vanishes identically at no zero divisor y of A_5.

*Proof.* A zero divisor is not 0. At nullity 4, s has degree 1. The points z other than 0 of nullity at least 8 form twelve orbits of
H = G_2(C) x SO(2, C) x C^* (Theorem 2 of the [regularity record](../a5-strata-regularity/README.md)). H acts linearly and
multiplies Q G by a character, so the order of Q G at z, and whether its leading form is squarefree, are constant on each
orbit. R1 reads them at one point of each. At eleven orbits the order is k/4 and the leading form is squarefree, and the lemma
applies. At the twelfth, the generic isotropic planes (Iso, nullity 8), the order is 3. It exceeds k/4 = 2, so Pf(M_w) = 0 for every w and
s = t (t + sigma^2), whose discriminant is sigma^4. It is less than k/2 = 4, so M(y) is not 0 by Theorem 2, and sigma is not
identically 0. QED.

| Orbit | nullity | order of Q, G | irreducible factors of the leading form (degrees) | dim_C M |
| --- | --- | --- | --- | --- |
| W8 | 8 | 0, 2 | 2 | 3 |
| Ehat, X_+, X_- | 8 | 1, 1 | 1, 1 | 4 |
| Iso | 8 | 1, 2 | order above k/4 | 3 |
| B9 | 12 | 1, 2 | 1, 1, 1 | 6 |
| VB | 12 | 1, 2 | 1, 1, 1 | 4 |
| V, V^a_+, V^a_- | 12 | 1, 2 | 1, 2 | 7 |
| N_+, N_- | 16 | 1, 3 | 1, 3 | 9 |

The factors are over Q; a repeated factor over C would be one over Q.

## Theorem 4: nullity 8 at every level

**Theorem.** For k = 8, D_y vanishes identically exactly when M(y) = 0, or dim_C M(y) = 1 and M M^* is scalar for a member M
that is not 0.

*Proof.* D_y vanishes identically exactly when sigma_1 = sigma_2 for every member. For M(y) = 0 both are 0. On a line, the members are
the multiples of one M, and sigma_1 = sigma_2 there says that M M^* is scalar. If dim_C M(y) is at least 2, the Pfaffian, a
quadratic form on M(y), has a zero M other than 0; there sigma_1 sigma_2 = |Pf M| = 0 and M is not 0, so sigma_1 and sigma_2 differ. QED.

C_u^2 = -conj(M_u M_u^*) up to transposition, so the record tests whether C_u^2 is scalar for one unit u with C_u not 0. R4 and R6
compare the criterion with exact discriminants at two operands w, read at one point of each class of sign patterns ("Reading the
record"). They agree on the classes of all 61,896 nullity-8 four-term points of A_6, of which 4,032 have a line without scalar squares,
and of 640 points of A_7, none of which meets the criterion.

## Theorem 5: doubles

**Theorem.** For a zero divisor a of A_n, M((a, 0)) is the complex span of the compressions to ker L_a of all pure elements of A_n, e_h
included, and its complex dimension is 1 + 2 dim_C M(a). For a of nullity 4, D vanishes identically at (a, 0) exactly when
M(a) = 0.

*Proof.* (a, 0)(c, d) = (a c, d a). For (c, d) in the kernel c and d are pure (Notation), and d a = 0 exactly when a d = 0 for pure a and d, so the kernel is the complexification
of ker L_a. By Theorem 1 the forms are <v xi, xi'> with v any complex pure element of A_n. The compressions of the pure
elements form the real space spanned by J and the compressions of the pure elements orthogonal to e_h, of real dimension 2 dim_C M(a). J commutes with itself and
anticommutes with the others, so the sum is direct. At nullity 4 the double has nullity 8, and Theorem 4 needs dimension
at most 1, so M(a) = 0; then the line is spanned by J, and J^2 = -1. QED.

In A_5, M(a) = 0 at nullity 4 says by Theorem 2 that Q G vanishes to order 2: there M_w is a 2 x 2 skew matrix, which is 0 exactly when its
Pfaffian is. V(Q) is smooth off 0 and the singular points of V(G)
have nullity at least 8 (statement 5 of the regularity record), so this says Q(a) = G(a) = 0. R3 finds
the two conditions equal at all 8,568 nullity-4 four-term points, 1,344 of them positive. The first point of statement 13 of the
kernel-branching record, e_1 + e_10 + e_23 + e_24, is the double of such a point. The doubles of these 1,344 four-term points are
all of the four-term points of A_6 with nullity 8, dim_C M = 1 and D_y identically zero: each double is such a point, being the same
sum of units read in A_6, and there are 1,344 of those.

## Theorem 6: a rank bound

**Theorem.** If every member of M(y) has complex rank at most r = k/2 - 2 e with e at least 2, D_y vanishes identically. The
bound holds as soon as sum x_i M_i has rank at most r at each of the C(D + d - 1, d) points x with non-negative integer
coordinates of sum d = r/2 + 1, where M_1, ..., M_D is a complex basis of M(y).

*Proof.* The bound makes e of the k/4 numbers sigma_j equal to 0 for every w, so s has a root of multiplicity at least 2. A complex skew matrix has a principal submatrix of full rank whose order is its rank, so the bound fails somewhere exactly when a principal Pfaffian of order
r + 2, a homogeneous polynomial of degree d in x, is not the zero polynomial, and a homogeneous polynomial of degree d that vanishes at these
points is 0: for D = 0 the space is 0 and there is nothing to show, and for D at least 1 setting x_D = d - x_1 - ... - x_(D-1) gives a polynomial of degree at most d in D - 1 variables that vanishes on
the principal lattice of order d. QED.

| Points | nullity | dim_C M | rank bound | root -w_h^2 | lattice points |
| --- | --- | --- | --- | --- | --- |
| 1,344 of A_6 | 12 | 3 | 2 | double | 6 |
| 384 of A_6 | 12 | 4 | 2 | double | 10 |
| 960 of A_6 | 12 | 5 | 2 | double | 15 |
| 864 of A_6 | 16 | 7 | 2 | triple | 28 |
| 864 of A_6 | 20 | 9 | 6 | double | 495 |
| 64 of the first A_7 box | 16 | 0 | 0 | quadruple | 0 |
| 64 of the first A_7 box | 16 | 3 | 4 | double | 10 |
| 64 of the second A_7 box | 16 | 1 | 2 | triple | 1 |

For every other class of points of nullity 12 or more, in A_6 and in the two A_7 boxes, s is squarefree at one of the two operands at the
point read. That proves that D_y is not identically zero on the class, since a character carries y and w together. R7 holds: in the A_7 boxes every
repeated root is -w_h^2 with a certificate. At each certified point, of A_6 as well, gcd(s, s') is a power of t + w_h^2 at both operands.

## Reading the record

- Points that differ by a sign character of the index group are read once and counted with the size of their class; the
  characters are automorphisms, so nullity, dim M and the vanishing of D_y agree on a class.
- "repeated True" says that s has a repeated root at both w1 and w2, the operands of the kernel-branching record, at the point read; at the other points of its class the operands are the images of w1 and w2. It
  proves nothing about other w; the criterion or the certificate beside it does.

## What the record does not show

- A characterization at nullity 12 and above. The lemma of Theorem 3 and Theorem 6 are one condition for each side, and both
  can fail.
- How large the set with D_y identically zero is in A_6 beyond the four-term points. Theorem 5 gives the doubles of the
  points of nullity 4 with Q = G = 0, a set of complex dimension 13 in C^15.
- A kernel-checked proof of Theorems 1 to 6.
- The novelty of the theorems is not claimed. The sources read are those of the kernel-branching record.

## Replay

```sh
export GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096
"$PYTHON" -B -W error scripts/cd_repeated_roots.py --check docs/evidence/cd-repeated-roots/result.json
"$PYTHON" -B -W error scripts/cd_repeated_roots.py --self-test
```

The check reads about 180 CPU seconds. Gates: `core-cd-repeated-roots` and `core-cd-repeated-roots-self-test`.
