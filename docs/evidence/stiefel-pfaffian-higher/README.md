# Stiefel elements of A_6, A_7 and A_8: Pfaffian transport, the cofactor polynomial f_n and the zero-divisor locus

`result.json` is the output of
[`scripts/stiefel_pfaffian_higher.py`](../../../scripts/stiefel_pfaffian_higher.py) `--out`, and
`explore.json` is the output of its `--explore` mode. The record extends the
[A_5 Pfaffian proof](../a5-stiefel-pfaffian-germs/README.md) to A_n for n = 6, 7, 8, and its section [Every dimension](#every-dimension)
extends statements 2 to 4 to every n >= 6 and so answers Moreno's question. It establishes four
statements and settles a fifth in part:

1. the transport rank_R L_y = 2 rank_C A(z, conj z) holds in every dimension 2^n;
2. the maximal Pfaffians of C_z factor as P_j = f_n z_j with a polynomial f_n of degree 2^(n-2) - 2, and
   det L_y = N^4 |f_n(z)|^4 on doubly pure y, for n = 6, 7, 8;
3. f_n is not divisible by Q for n = 6, 7, 8, so the A_5 mechanism (the Pfaffian vanishes on the Stiefel set) is
   absent from A_6 upward. A_6 contains a Stiefel zero divisor set that is a proper hypersurface section of the
   Stiefel quadric;
4. Moreno's question has a negative answer at A_7 and A_8 as well, and the zero-divisor Stiefel set has real
   codimension exactly 2 in the Stiefel cone at n = 6, 7, 8;
5. the shape of f_n modulo Q: f_n = Q a + z_s^2 g for every n >= 4 ([Shape modulo Q](#shape-modulo-q)); at n = 6 to 9 the
   factor g is irreducible modulo Q and {Q = f_n = 0} has exactly two components
   ([Components](#components-at-n--6-to-9)); n >= 10 is open.

For every n >= 6, f_n is irreducible over Z and over every field of characteristic zero, and {Q = f_n = 0} is reducible; both
have a Lean proof ([Formalization](#formalization)).

Every decision of the gate rests on an exact computation over Z, Z[z], an exact integer rank or determinant, or a
polynomial factorization over Z. The modular inputs (the f^2 cross-checks of item 6 and the irreducibility of f_n
on a line in item 7, which settles n = 7 and 8) are stated as such. No random draw enters: every point is an explicit integer vector or an arithmetic sequence. Gate
`--check` recomputes `result.json`, and `--self-test` runs the mutation controls in normal and `-O` modes.

## Conventions

The product is the cd_core doubling (a, b)(c, d) = (ac - conj(d) b, da + b conj(c)), e_p e_q = cd_sign(dim, p, q)
e_(p XOR q). A_n has dimension 2^n; write h = 2^(n-1). An element y = (p, q) with p, q in A_(n-1) is doubly pure
when y_0 = y_h = 0. Put z = p + i q in C^(h-1), z_k = y_k + i y_(h+k), with i a scalar unit and every product of
vectors complex bilinear. Every z in C^(h-1) arises from exactly one real doubly pure y, so doubly pure elements
and points of C^(h-1) coincide as real manifolds.

- N = z . conj z = |p|^2 + |q|^2 and Q = z . z = |p|^2 - |q|^2 + 2i <p, q>. The Stiefel set (Moreno's elements)
  is {Q = 0}, an irreducible quadric cone of complex dimension h - 2 and real dimension 2h - 4.
- C_z is the (h-1) x (h-1) Im-block of left multiplication by z on Im (A_(n-1))_C; entry (a, b) is
  cd_sign(h, a XOR b, b) z_(a XOR b) for a != b. A(z, t) = [[0, -t^T], [t, C_z]] is h x h.
- s = h/2 is the index of the doubling unit of A_(n-1): s = 16, 32, 64 for n = 6, 7, 8. z_s = 0 is the
  hyperplane H^perp of [Biss, Christensen, Dugger and Isaksen](../../notes/math-0702075.md), and by their
  Theorem 1.5 every Stiefel element of H^perp is a zero divisor.
- A pair e_i + i e_j is y = e_i + e_(h+j), z = e_i + i e_j for i != j. A disjoint-support element is the integer
  Stiefel element `disjoint_stiefel` of the script: values on half of the pure coordinates and the same values,
  alternately signed and permuted by k -> r k mod m, on the other half; with `avoid` = k it leaves the coordinate
  z_k empty.

## Finite computations

Each item is an exact check in the record and states what it establishes.

1. **Left matrix** (`left_matrix_cross_checks`). L_y built from `cd_sign` equals `cd_core.cd_multiply_exact` on
   deterministic integer vectors at dimensions 64, 128 and 256.
2. **Transport** (`transport`). Phi L_y = M Phi on all 62 imaginary basis elements y of A_6 and all 126 of A_7,
   where Phi (r, s) = (r, conj s) and M is the real form of xi -> A(z, conj z) conj(xi). `--explore` repeats it for
   the 254 elements of A_8. Both sides are real-linear in y, so the identity holds on all doubly pure y. The
   self-test shows that dropping conj(s) breaks it.
3. **Cofactor identities** (`cross_matrix`, `cross_matrix_rank`, `degree_identity_*`):
   - C_z is skew and C_z z = 0 over Z[z] for n = 6, 7, 8, coefficient by coefficient;
   - at one Gaussian integer point rank_C C_z = h - 2, exact over the real form (30, 62, 126);
   - det L_y |z_j|^4 = N^4 det_R(C_z without row and column j), with det_R the determinant of the real form
     [[Re, -Im], [Im, Re]], at five points of A_6 (including two zero divisors, where both sides vanish) and at
     one Stiefel point of each of A_7 and A_8. The self-test shows that N^2 in place of N^4 fails.
4. **Small cofactor polynomials** (`small_cofactors`). Over Z[z], f_4 = Q at h = 8, f_5 = Q G at h = 16 with G =
   Q^2 - 4 (U V - W^2), and Q and G are irreducible (15 and 141 terms).
5. **Slices** (`three_coordinate_slices`, `six_coordinate_slice`, `seven_coordinate_slice`,
   `slice_without_z16`). A slice restricts f to the coordinates S, exactly over Z[z_S]; P_j / z_j is an exact
   quotient there. Results:
   - on S = {1, 2, 3}, f = Q^(2^(n-3) - 1) for n = 4, 5, 6, 7, 8 (exponents 1, 3, 7, 15, 31);
   - on S = {2, 5, 14, 16, 20, 22} of A_6, f has 792 terms, is irreducible over Q, and f = Q a + r with
     r = 256 z_5^2 z_14^4 z_16^2 z_20^2 z_22^2 (z_14^2 + z_16^2 + z_20^2 + z_22^2). Modulo Q the sum of the four
     squares equals -(z_2^2 + z_5^2), so f = -256 (z_5 z_14^2 z_16 z_20 z_22)^2 (z_2^2 + z_5^2) on Q = 0;
   - on S = {3, 4, 13, 14, 16, 22, 26}, Q does not divide f; the normal form of f modulo Q has x_16-exponent at
     least 2 in every term and exactly 2 in some term. `--explore` records the same for
     S = {3, 4, 10, 16, 21, 25, 27, 28};
   - on S = {2, 5, 14, 20, 22, 3}, which omits z_16, Q divides f.
6. **f^2 cross-checks** (`f_squared_crosschecks`). The modular route used in item 7, f^2 = det(C_z without j) /
   z_j^2 mod p, equals (Q G)^2 at two points of A_5 and the exact slice polynomial squared at a point of A_6.
7. **Irreducible lines** (`irreducible_lines`). On the arithmetic line z = a + s b of index t (t = 30 at n = 6, 52
   at n = 7, 112 at n = 8), p = 2^61 - 1, interpolating f^2 from 2d + 3 values of det(C_z without j) / z_j^2
   gives f(a + s b)^2 of degree 2d, d = 2^(n-2) - 2, and its factorization over F_p is g^2 with g irreducible of
   degree d. A factorization f = g h over Z into polynomials of positive degree would factor f(a + s b) mod p
   into two factors of positive degree, since the leading coefficient f(b) is nonzero mod p. So f_n is irreducible
   over Q for n = 6, 7, 8. At n = 6 the exact slice of item 5 proves the same without a prime.
8. **Stiefel witnesses** (`stiefel_witnesses`), all with exact integer rank of L_y:
   - the five-term element e_12 + e_15 + e_16 + e_23 + 2 e_34 of A_6 (z_12 = z_15 = z_16 = z_23 = 1, z_2 = 2i)
     has Q = 1 + 1 + 1 + 1 - 4 = 0 and rank 64;
   - the six-term element e_2 + e_5 + e_20 + e_46 + e_48 + e_54 of A_6 (z_2 = z_5 = z_20 = 1, z_14 = z_16 = z_22
     = i) has Q = 0 and rank 64;
   - the disjoint-support element has rank 64, 128 and 256 in A_6, A_7, A_8;
   - the five- and six-term index patterns in A_7 and A_8 have nullity 4 and 12 (their z_32 and z_64 vanish, so they
     lie on the BCDI hyperplane), and Moreno's Proposition 4.3 elements (e_1 + e_2, e_3 + e_4) and
     (e_1 + e_2, e_17 + e_18) of A_6 have nullity 28 (the last two are controls).
9. **Pairs** (`pair_nullities`). Exact nullity of every e_i + i e_j: 210, 930 and 3906 pairs in A_5, A_6, A_7.
   None has nullity 0. Every nullity is 4 mod 8, at most h - 4. The pairs with i = s or j = s have z_s != 0 and
   so lie outside H^perp; they all have nullity exactly h - 4 (28 pairs at A_5, 60 at A_6, 124 at A_7).
   `--explore` adds A_7 in full and A_8 (16002 pairs).
10. **Avoidance** (`avoid_nullities`). A disjoint-support Stiefel element that leaves the coordinate z_k empty has
    nullity 4 for k = s and nullity 0 for every other k, at A_6 (31 values of k) and A_7 (63 values); at A_8 for
    k in {1, 2, 64, 127}. `--explore` completes A_8 (127 values).

## Statement 1: the transport holds in every dimension

Let y = (p, q) be doubly pure in A_n and x = (r, s) in A_n, with p, q, r, s in A_(n-1), p and q pure. The doubling
product gives y x = (p r - conj(s) q, s p + q conj(r)). Put rho = conj(s), phi(x) = r + i rho and
w = r - i rho, the coefficientwise conjugate of phi(x). Since conj(s p) = -p rho and conj(q conj(r)) = -r q for pure
p and q, and rho + i r = i w,

phi(y x) = (p r - rho q) - i (p rho + r q) = p w - i w q.

For pure w' and pure q, w' q = -q w' - 2 <w', q> (the real part of w' q is -<w', q>, and conj(w' q) = q w'). The
real unit w_0 satisfies w_0 q = q w_0. With z = p + i q and t = p - i q = conj(z), the unit coordinate of
p w - i w q is -(t . w') and its pure part is t w_0 + C_z w'. That is A(z, conj z) w. So

phi(y x) = A(z, conj z) conj(phi(x)),

in every dimension 2^n. The argument uses only the doubling formula, conj(a b) = conj(b) conj(a) and the purity of p
and q. The record verifies it as an integer matrix identity on all basis elements of A_6 and A_7 (item 2), which
fixes every sign. Because phi is a real-linear bijection of R^(2h) onto C^h, rank_R L_y = 2 rank_C A(z, conj z).

## Statement 2: the cofactor polynomial f_n and the determinant identity

C_z is skew and C_z z = 0 (z z = -Q for pure z), so the vector P of signed maximal Pfaffians
P_j = (-1)^(j-1) Pf(C_z without row and column j) lies in ker C_z wherever rank_C C_z = h - 2. At the Gaussian
integer point of item 3 that rank is h - 2, so ker C_z is spanned by z there. Hence P_j z_k = P_k z_j holds on a
nonempty Zariski open subset of the irreducible space C^(h-1), so everywhere. The variables z_j and z_k are coprime,
so z_j divides P_j: P_j = f_n z_j with f_n in Z[z], homogeneous. A Pfaffian of order h - 2 with entries linear in z
has degree 2^(n-2) - 1, so deg f_n = 2^(n-2) - 2. Expanding Pf A(z, t) along its first row gives
Pf A(z, t) = -sum_j t_j P_j = -(z . t) f_n(z). Statement 1 and Pf^2 = det then give

det_R L_y = |det A|^2 = |Pf A|^4 = N^4 |f_n(z)|^4,

of degree 4 * 2 + 4 (2^(n-2) - 2) = 2^n in y. Item 3 checks the integer form of this identity at points of A_6, A_7
and A_8.

A doubly pure y != 0 has N > 0, so it is a zero divisor exactly when f_n(z) = 0. The doubly pure zero divisors are
the complex hypersurface {f_n = 0} of C^(h-1), of degree 2^(n-2) - 2.

| n | dimension | h - 1 | deg f_n | f_n | status |
| --- | --- | --- | --- | --- | --- |
| 4 | 16 | 7 | 2 | Q | exact (item 4) |
| 5 | 32 | 15 | 6 | Q G, G of degree 4 | exact (item 4), both factors irreducible |
| 6 | 64 | 31 | 14 | irreducible over Q | exact (items 5 and 7) |
| 7 | 128 | 63 | 30 | irreducible over Q | line over F_p (item 7) |
| 8 | 256 | 127 | 62 | irreducible over Q | line over F_p (item 7) |

## Statement 3: the A_5 mechanism fails from A_6 upward

At n = 5 f_5 = Q G is divisible by Q, so Pf A vanishes on the Stiefel set. At n = 6, 7, 8 it is not.

*A_6 proof.* The five-term element of item 8 satisfies Q = 0 and has rank 64, so det L_y != 0 and, by Statement 2,
f_6(z) != 0 at a point of {Q = 0}. Since Q generates a prime ideal (a quadratic form of rank 31), f_6 does not
vanish on {Q = 0}, so Q does not divide f_6. The exact slice of item 5 gives the same conclusion independently: the
normal form of f_6 modulo Q on S = {2, 5, 14, 16, 20, 22} is nonzero (four terms).

The same argument, with the disjoint-support element of rank 128 and 256, shows that Q does not divide f_7 or f_8.

**Dimension of the zero-divisor Stiefel set.** V(Q) is irreducible of complex dimension h - 2, and f_n does not
vanish on it. Every irreducible component of V(Q, f_n) is a proper closed subset, of dimension at most h - 3, and
has dimension at least h - 3 by Krull's principal ideal theorem. So the zero-divisor Stiefel cone has complex
dimension exactly h - 3, which is real dimension 2h - 6, real codimension 2 in the Stiefel cone (2h - 4). On
normalized pairs the zero-divisor set has dimension 2h - 7 = 57, 121, 249 for n = 6, 7, 8, against 2h - 5 = 59,
123, 251 for V_2(R^(h-1)). The claim a6-stiefel-generic-invertibility records the bound "at most 58" at A_6;
this gives 57 and exactness.

## Statement 4: Moreno's question at A_7 and A_8

The disjoint-support element is a Stiefel element with exact integer rank 128 in A_7 and 256 in A_8, so it is not
a zero divisor. By Statement 3 the zero-divisor Stiefel elements have real codimension 2 in the Stiefel cone at
each of n = 6, 7, 8. A_4 and A_5 are the only dimensions n >= 4 where the Pfaffian vanishes on the whole Stiefel set ([Every dimension](#every-dimension)).

**Minimal support at A_6, by search.** `explore.json` records that Q_S divides f_S for all 4495 triples and all 31465
quadruples S of coordinates of A_6, so every Stiefel element of A_6 on at most four coordinates is a zero divisor. The next
section gives the reason, in every dimension.

## Every dimension

`support.json` is the output of [`scripts/stiefel_support_bound.py`](../../../scripts/stiefel_support_bound.py) `--out`. Indices add by XOR.

**Theorem 1.** For every n >= 6 the element

    y_n = e_12 + e_15 + e_s + e_(s+7) + 2 e_(h+2),   h = 2^(n-1), s = h/2,

is an invertible Stiefel element of A_n. So Moreno's question has the answer yes for A_4 and A_5 and no for every A_n with n >= 6.

y_n has halves p = e_12 + e_15 + e_s + e_(s+7) and q = 2 e_2, with |p|^2 = |q|^2 = 4 and <p, q> = 0. Invertibility follows from a lemma.

**Units.** For basis units x, y other than 1 of any A_m, with x != y: x y = -y x, x (x y) = -y and (y x) x = -y. The first holds since conj(x y) = conj(y) conj(x) = y x and x y is again +-1 times a unit other than 1. The other two are equivalent
by conjugation, hold also for y = 1 and y = x, and follow by induction on the doubling from its four cases: (a, 0)((a, 0)(c, 0)) = (a (a c), 0), (a, 0)((a, 0)(0, d)) = (0, (d a) a), (0, b)((0, b)(c, 0)) = (-(c conj(b)) b, 0) and
(0, b)((0, b)(0, d)) = (0, -b (conj(b) d)). So left multiplication by such a unit is a signed permutation with square -1, hence skew. C_z is a principal submatrix of a combination of these matrices, so it is skew in every dimension, and C_z z = 0 since z z = -Q.

**Lemma (middle digits).** Let E be the 64 indices whose binary digits 4, .., n - 3 vanish: they are fixed by their low four digits and the
digits of s and h. Read s as the digit 4 and h as the digit 5 of an index of A_6. Let p, q be in E and let g be an index with digits only among 4, .., n - 3. The sign of e_p e_(q + g) depends on p, q (read as
indices of A_6) and on the type of g alone: g = 0, an odd number of digits 1, or an even number >= 2 of them. It does not depend on n.

*Proof.* Evaluate the sign from the highest digit down. By the doubling formula, one step for basis units with a, b, c, d in the lower half is

| step | product | effect |
|---|---|---|
| digits 0, 0 | (a, 0)(c, 0) = (a c, 0) | none |
| digits 0, 1 | (a, 0)(0, d) = (0, d a) | the order of the factors changes |
| digits 1, 0 | (0, b)(c, 0) = (0, b conj(c)) | sign -1 if c is not 1 |
| digits 1, 1 | (0, b)(0, d) = (-conj(d) b, 0) | the order changes; sign -1 if d is 1, +1 otherwise |

At the digits of h and s the steps depend on the digits of p and q and on whether a remaining factor is 1. What remains of e_p after a step is given by its lower digits, which
g does not touch; what remains of e_(q + g) is 1 only if g = 0 and the lower digits of q are 0. So these two steps see g through "g = 0 or not". At a middle digit e_p has the digit 0. If g has 0 there,
nothing happens. If g has 1 and e_p stands first, the order changes and no sign appears; if e_p stands second, the sign is -1 when the low part of p is not 0, and the order
stays. So after k >= 1 digits 1 of g the factor from e_p stands second, for odd and even k alike, and it has been conjugated k - 1 or k times, by its place at the start; each conjugation gives -1 when the low four digits of p are not all 0.
That sign depends on the parity of k. What remains is one product in A_4, of the low parts of q and p in this order when g != 0. So the sign is a function of p, q and the type. []

*Proof of Theorem 1.* By the lemma, left multiplication by an element on E maps each of the 2^(n-6) spaces spanned by e_(q + g), q in E, to itself, and it acts there by one of three
integer matrices of order 64, the same for all n (n = 6 has the first type alone, n = 7 the first two). For y_n their determinants are 2^60, 2^40 57^4 and 2^40 57^4
(`block_determinants`), so L_(y_n) is invertible, and so is right multiplication, by conjugation. The script also checks the lemma on every g for n = 6, .., 11 and the exact
rank of L_(y_n) for n = 6, .., 9. []

**Consequences for every n >= 6.** Since L_y is invertible at y_n, A(z, conj z) has rank h there, so C_z has rank h - 2 at that point. This is the only hypothesis of statement 2, so in every
A_n, n >= 4, P_j = f_n z_j with f_n in Z[z] of degree 2^(n-2) - 2 and det L_y = N^4 |f_n(z)|^4 on doubly pure y. As y_n lies on {Q = 0} and f_n does not vanish
there, Q does not divide f_n, and the dimension argument of statement 3 gives the zero divisors among the Stiefel elements as a cone of pure real dimension 2^n - 6, of codimension 2 in the Stiefel cone, for every n >= 6.
{Q = f_n = 0} then has at least two components over C for every n >= 6: {Q = z_s = 0}, by BCDI, and one through e_s + i e_1, which is a zero divisor by Theorem 2 below and has z_s != 0.

**Theorem 2 (supports).** Let n >= 5 and let y be a nonzero Stiefel element of A_n with support S = {k : z_k != 0}. If S and s lie in one index group of order 16, y is a
zero divisor.

*Proof.* Enlarge the group so that H has order 16 and contains S and s, and let K be the indices of H below s, a group of order 8; H is K and s + K.

1. *Reduction.* The span B of e_k, k in K, is a subalgebra of A_(n-2) closed under conjugation, and the span D of e_j, j in H or h + H, is the double of the double of B, by the
   doubling formula. It contains y, so a zero divisor in D is one in A_n.
2. *Two cases.* By the identities for units above, {p, q, p + q} is a quaternion
   triple for each of the seven lines of K, and the product on B is one of 2^7 orientations of these lines. Changing the sign of a unit and permuting the units by a collineation
   leaves two classes, of 16 and 112 orientations: the octonions, and the span of e_0, e_1, e_2, e_3, e_12 .. e_15 in A_4, here called quasi-octonions. Such a change is an isomorphism
   that commutes with conjugation. It extends to both doublings, and it keeps Q.
3. *Identity.* The transport and cofactor arguments above use the doubling formula, conj(ab) = conj(b) conj(a), the skewness of C_z, C_z z = 0 and one point where C_z has rank 14.
   The first four pass to B and its doubles; the last holds since the maximal Pfaffian is a nonzero polynomial (995 terms in both cases). So they hold on D with a polynomial f_D of
   degree 6, and Q divides f_D over Z[z] for one K of each class (`identities`). A Stiefel element has Q(z) = 0, so f_D(z) = 0 and L_y is singular on D. []

**Corollary.** In A_n, n >= 4, every nonzero Stiefel element on at most four coordinates is a zero divisor, and for n >= 6 five coordinates suffice for an invertible one. For n = 4 every
Stiefel element is a zero divisor. For n >= 5, if s is not in S, y lies on H^perp, and BCDI Theorem 1.5 applies, with their Proposition 5.11 where one of the two components of y vanishes.
If s is in S and S has at most four elements, S generates a group of order at most 16, and Theorem 2 applies.
An invertible Stiefel element on five coordinates has s in its support by BCDI, and its support generates a group of order 32 by Theorem 2.

**Controls.** The set {0, .., 31} has 31 index groups H of order 16, each giving a subalgebra D of A_6 (the index set {0, .., 63} of A_6 itself has 651). Q divides f on the 15 that contain 16 and on {0, .., 15}, and does not on the other 15 (`groups_of_order_16_in_A_6`); there D holds elements
with Q = 0 that are invertible in D, and BCDI Theorem 1.5 finds their annihilators outside D. For the octonion class f_D / Q is the factor G = Q^2 - 4 (U V - W^2) of A_5; for the other class it is a
quartic that has the same number of terms, 141, and not that form.

**Nearest works** (search of 2026-12-23 over arXiv and OpenAlex, 210 titles, with the 15 works that OpenAlex lists as citing math/0512517, and zbMATH Open): Agourakis and Agourakis (doi:10.5281/zenodo.21665205) classify the coordinate subspaces of A_n that contain no zero divisor, a
question about the opposite property of index groups; Koebisu (arXiv:2608.08232) gives det L_x on A_5. Wilmot (arXiv:2505.11747) finds, beside the octonions, subalgebras of eight units in three labeled forms, P4, P12 and P14, called quasi-octonions after Cawagas; sign changes and
collineations carry all of them into the one second class above. None treats Stiefel elements, and no work found answers Moreno's question.

## What the zero divisors on the Stiefel set look like

The decisive object is f_n modulo Q. The record gives the following, with different strengths.

- **Established, from the cited theorem.** BCDI Theorem 1.5 puts every Stiefel element of H^perp in the zero
  divisors, so f_n vanishes on the whole complex quadric {Q = 0, z_s = 0} (every point of C^(h-1) is a real
  element y). That quadric is irreducible of rank h - 2, so (Q, z_s) is prime and f_n lies in the ideal (Q, z_s).
  The slice computations agree: Q divides f on S without z_16, and fails to on S with it.
- **Established, off the hyperplane.** The pairs of item 9 with i = s or j = s have z_s != 0 and nullity h - 4: the
  Stiefel zero divisors include elements outside H^perp, so the BCDI slice is a proper subset of the zero-divisor
  Stiefel set.
- **Established on slices.** On the six- and seven-coordinate slices of A_6, f lies in (Q, z_16^2) and not in
  (Q, z_16^3). On the six-coordinate slice f equals -256 (z_5 z_14^2 z_16 z_20 z_22)^2 (z_2^2 + z_5^2) on Q = 0,
  a product of coordinate squares and one sum of two squares.
- **Observed modulo p, not exact.** On isotropic lines (a, b) of {Q = 0} over F_p, the root of z_s(a + s b) is a
  root of f of multiplicity 2 at n = 6 and n = 7 (`special_root_multiplicity` in `explore.json`). This is
  consistent with f = Q a + z_s^2 g for a polynomial g not divisible by z_s. The form itself is proved in
  [Shape modulo Q](#shape-modulo-q).
- **Hyperplane specificity.** The avoidance table (item 10) shows that z_s = 0 is the only coordinate hyperplane
  z_k = 0 whose Stiefel elements are all zero divisors in the tested family: for every k != s a disjoint-support
  Stiefel element avoiding z_k is invertible.

Together: a Stiefel element of A_6 is a zero divisor exactly when f_6(z) = 0 on {Q = 0}. The set {Q = f_6 = 0}
has pure complex dimension 29. It contains the irreducible component {Q = z_16 = 0}, which has dimension 29 as well.
The pair e_16 + i e_1 is a zero divisor with z_16 != 0, so it lies on a second component. So {Q = f_6 = 0} has at
least two irreducible components over C, one of them the BCDI hyperplane section.

## Exploration

`explore.json` is not a gate. It holds:

- every one of the 4495 triples and 31465 quadruples S of coordinates of A_6 has Q_S dividing f_S (exact slices);
- all 1365 five-element subsets of {1, ..., 16} that contain 16 have Q_S dividing f_S;
- on the eight-coordinate slice {3, 4, 10, 16, 21, 25, 27, 28} (4695 terms), Q does not divide f, and the normal
  form of f modulo Q has 390 terms with x_16-exponent at least 2 and exactly 2 in some term;
- the transport identity on all 254 imaginary basis elements of A_8;
- all 3906 pairs of A_7 and 16002 pairs of A_8: no nullity 0; every nullity is 4 mod 8 and at most h - 4; the 124
  and 252 pairs through z_s have nullity 60 and 124, which is h - 4;
- the avoidance table of A_8 for all 127 coordinates: nullity 4 at k = 64 and 0 elsewhere;
- on three isotropic lines of {Q = 0} over F_p at each of n = 6 and n = 7, the root of z_s(a + s b) has
  multiplicity exactly 2 in f(a + s b);
- the first arithmetic line with f_n irreducible over F_p: t = 52 at n = 7 and t = 112 at n = 8, the values the
  gate verifies.

## Shape modulo Q

For every n >= 4 there are polynomials a, g in Z[z] with f_n = Q a + z_s^2 g; here f_3 = -1. Write z = w + z_s e_s with w_s = 0, and read z as
an element of the complexified A_(n-1).

1. Left multiplication by z is L_z = A(z, z), so det L_z = Pf A(z, z)^2 = Q^2 f_n(z)^2.
2. With J = L_(e_s), J^2 = -1 and L_w J = -J L_w (the Lean theorem `Perp.mul_newest_mul` of `StiefelSupport.lean`). So
   J^-1 L_z J = -L_(w - z_s e_s), and det L_z is even in z_s.
3. On z_s = 0 write z = (u, v) as a double. For real u, v it is a doubly pure element of A_(n-1) with N = |u|^2 + |v|^2 = Q(z)
   and conj(f_(n-1)(u + i v)) = f_(n-1)(u - i v), so the determinant formula one level below reads
   det L_z = Q^4 f_(n-1)(u + i v)^2 f_(n-1)(u - i v)^2. Both sides are polynomials, so this holds for complex u, v. Hence
   f_n = +-Q f_(n-1)(u + i v) f_(n-1)(u - i v) there, which is not the zero polynomial.
4. By 1 and 2, f_n(w - z_s e_s) = +-f_n(z), and by 3 the sign is +. So f_n - f_n(w) = z_s^2 b, and
   f_n(w) = (Q - z_s^2) c with c = +-f_(n-1)(u + i v) f_(n-1)(u - i v) in Z[u, v]. Take a = c and g = b - c. []

So f_n vanishes on {Q = z_s = 0} to order at least 2 modulo Q, which gives the zero divisors of BCDI Theorem 1.5 on Stiefel
elements again. Lean proves the statement ([Formalization](#formalization)). A check at four points modulo each of the primes 998244353 and
2013265921, for n = 4 to 7, agrees with the evenness and with step 3 with the sign +; it is not retained as a script.

## Components at n = 6 to 9

[`components.py`](components.py) writes [`components.json`](components.json). Let K be algebraically closed of characteristic zero, z = w + z_s e_s,
w = (p, q), a = p + i q, b = p - i q and D = a.b, so Q = z_s^2 + D. The coefficients of f_n in (a, b) lie in Z[i, 1/2].

**A circle symmetry.** f_n(c a, b/c, z_s) = f_n(a, b, z_s) for every nonzero c. With w~ = e_s w, Moreno shows L_w L_(w~) + L_(w~) L_w = 0 and
L_(w~)^2 = L_w^2, so L_(r w + r' w~)^2 = (r^2 + r'^2) L_w^2 (math/0512517, Corollaries 2.4 (1) and 2.5, there for real r^2 + r'^2 = 1).
The identity is polynomial in r and r', so it holds for complex ones, and the pairs with r^2 + r'^2 = 1 give every nonzero c = r + i r', up to the
sign of i. The rotation multiplies a by c and b by 1/c. As L_z^2 = L_w^2 - z_s^2, it keeps det L_z^2 = Q^4 f_n^4 and Q. So f_n changes
by a fourth root of unity, which is 1 over C by continuity from c = 1, and then over K, since the coefficients lie in Z[i, 1/2]. Hence the coefficient of z_s^(2k) in f_n has the same degree, 2^(n-3) - 1 - k, in a and in b.
**An eigenvalue reading.** L_w acts on A_(n-1) over K, a space of dimension h = 2^(n-1), and det(L_w^2 - T) = (T + D)^4 f_n^4 at z_s^2 = T, both of degree h in T. So -D = -w.w is always an eigenvalue of L_w^2, with multiplicity at least 4, and a Stiefel
element z with D != 0 is a zero divisor exactly when that (algebraic) multiplicity is above 4. For real w the matrix L_w^2 is symmetric, and the multiplicity
counts independent vectors x with w(w x) = -(w.w) x.

**Theorem.** For n = 6, 7, 8, 9 the set {Q = f_n = 0} in K^(h-1) has exactly two irreducible components, {Q = z_s = 0} and {Q = g = 0}.

*Reduction.* K[z]/(Q) = K[a, b][z_s]/(z_s^2 + D) is free of rank 2 over K[a, b]. As f_n is even in z_s, on Q = 0 it equals a polynomial h(a, b), and
h = -D g by [Shape modulo Q](#shape-modulo-q), with g read on Q = 0 as a polynomial in the vectors a and b (the polynomial named a there
vanishes from the formula on Q = 0 and is not the vector a here). So {Q = f_n = 0} is the preimage of {D = 0} and of {g = 0} under (a, b, z_s) -> (a, b). The first
preimage is {Q = z_s = 0}. The second is irreducible if g is irreducible and -D is not a square in the function field of {g = 0}.

*The computation modulo p.* On a fixed plane in (a, b)-space over F_p, exact interpolation gives h, D and g. In every run g keeps its full degree 2^(n-2) - 4,
D does not divide it, it is irreducible over F_p, and it has a smooth F_p-point. Factors conjugate over an extension would all pass through that point, so g is
irreducible over the closure of F_p on the plane, and then on the whole space, since no factor loses degree. If -D were a square in the function field of the plane curve over the closure, it
would be c v^2 with c in F_p and v in the function field over F_p. At a smooth F_p-point with D != 0 the local ring is a discrete valuation ring in which v is a unit, so the
character of -D there would be that of c. Both characters occur, so the preimage of the plane curve is irreducible. Let P be such a point. The two points (P, z_s) with
z_s^2 = -D(P) lie on that preimage and are smooth on {Q = g = 0}, since dg is nonzero at P and dQ/dz_s = 2 z_s is nonzero. So each lies on one component of
{Q = g = 0} alone, the one that holds the preimage. The projection to (a, b) is finite and flat (free of rank 2), so every component has the dimension of {g = 0}, maps onto it and holds a point
over P. So there is one component.

*The lift.* Q and g are homogeneous and define a projective scheme over the localization O of Z[i] at the prime (p, i - iota), with iota the
square root of -1 that the script fixes modulo the odd prime p. Q, g is a regular sequence modulo p, so the scheme
is flat over O, and its special fiber is geometrically integral: irreducible by the last step, smooth at (P : z_s), where P is nonzero since D(P) is, and Cohen-Macaulay, hence reduced. For a proper flat morphism of
finite presentation the points with a geometrically integral fiber form an open set (EGA IV 12.2.4 (viii)), so the generic fiber is geometrically integral, and so is its cone. []

| n | primes | degree of g | g on the plane | D divides g |
|---|---|---|---|---|
| 6 | 500000041, 1000000009 | 12 | irreducible | no |
| 7 | 500000041 | 28 | irreducible | no |
| 8 | 500000041 | 60 | irreducible | no |
| 9 | 500000041 | 124 | irreducible | no |

The row of n = 9 was predicted before its run ([`prediction-n9.md`](prediction-n9.md)), which took 32 minutes on 32 virtual CPUs (EPYC 7B13, python-flint 0.9.0). A second run at the prime 1000000009, recorded in the same file, gives the same degrees and an irreducible g.

At n = 5, f_5 = Q G gives h = 0, which the self-test uses as a control. The theorem is a written proof over an exact modular computation; it has no Lean proof.

## Formalization

gororoba-math proves in Lean, at commit `fabd7215b` and over the real numbers unless stated otherwise:

| Statement | Theorem | File, sha256 |
|---|---|---|
| det L_y = N^4 abs(f_n(z))^4, `f_4 = Q`, `f_5 = Q G`, Q does not divide f_n for n >= 6 | `det_mulLeft_real`, `cofactorPolynomial_three`, `cofactorPolynomial_four`, `not_normPolynomial_dvd_cofactorPolynomial` | `lean/GororobaMath/CayleyDickson/DoublyPureDeterminant.lean`, `4e83a6ce191bcfa6c116fd9263dd8cca58bdc53ada3c17ffec7ae55e21445f33` |
| f_n is irreducible over Z and over every field of characteristic zero, for every n >= 6; Q in at least 7 variables is irreducible over every field of characteristic zero, and G over every algebraically closed field of characteristic zero | `irreducible_cofactorPolynomial`, `irreducible_cofactorOver`, `irreducible_normOver_of_charZero`, `irreducible_quarticOver` | `lean/GororobaMath/CayleyDickson/CofactorIrreducible.lean`, `6dbec21548c214b4a8ecb243b57985d16df0c50d7be013ff68307861c48234e3` |
| f_n = Q a + z_s^2 g over Z for every n >= 4; for every n >= 6 the Stiefel zero divisors are {Q = z_s = 0}, which is irreducible, and a second closed set through e_s + i e_1, and neither contains the other | `exists_cofactorPolynomial_eq`, `stiefelZeroDivisorSet_eq_union`, `vanishingIdeal_newestSet`, `exists_two_minimalPrimes`, `twoTermPoint_eq` | `lean/GororobaMath/CayleyDickson/StiefelComponents.lean`, `c08634f5e9eaacd43e45e496cb007d44f49a4ec63c7a1bb22b1aa63cc38e4dfb` |
| rank_R L_y = 2 rank_C A(z, conj z) | `finrank_range_mulLeft_eq_two_mul_rank` | `lean/GororobaMath/CayleyDickson/DoublyPureRank.lean`, `ae120e3dc88e2a0b152f568940c63e8a4d0bbe93215ad5b7077445cdaa05f5c9` |
| An invertible Stiefel element for every n >= 6 | `exists_stiefel_invertible_real` | `lean/GororobaMath/CayleyDickson/StiefelEveryDimension.lean`, `6c981ea20de6b1c7f0eea3c910c6cf119893a5a334542f704caefd1b30f9c4b2` |
| Dimension 2^n - 6 of the Stiefel zero divisors for every n >= 6, and 2^n - 7 on unit pairs; degree 2^(n-2) - 2 of f_n; nullity at least 4 at n = 5 | `dimH_stiefelZeroDivisorSet`, `dimH_stiefelSet`, `totalDegree_cofactorPolynomial`, `four_le_finrank_ker_stiefel` | `lean/GororobaMath/CayleyDickson/StiefelZeroDivisorDimension.lean`, `bf4ec450d81709e8bc3330b1c1bf96a48c53c75ffcc37891f5a4aa2a412e6256` |
| Theorem 2 (index groups of order 16) for every n >= 5 | `stiefel_zero_divisor_of_index_group` | `lean/GororobaMath/CayleyDickson/StiefelIndexGroup.lean`, `e120c6afc234d34287d851818281c4a1c1f74b3f2b4813c4001dbb652e59d34e` |
| The corollary on four coordinates for every n >= 4, with five the least support for n >= 6 | `stiefel_zero_divisor_of_card_le_four`, `isLeast_card_stiefel_regular` | `lean/GororobaMath/CayleyDickson/StiefelSupport.lean`, `9759f22d15bb9365fc04fccf2bff339132ba9b200b8b8203fb9b5a78e628e27f` |

The dimension is the Hausdorff dimension in every neighborhood of every point of the set, in the coordinates z. The zero
divisors are the y with y x = 0 for some x != 0. Not formalized: the ranks at the explicit points of A_6 to A_8 and the other
finite controls of this record. The [A_5 README](../a5-stiefel-pfaffian-germs/README.md) lists what is open there. The rank
transport also stands in terms of C_z: `nullity_mk_add_two_rank_add_four` of
`lean/GororobaMath/CayleyDickson/CzComplexKernel.lean` (sha256
`3c4d8eac72c7dffdea59ad3479f8d018f0a880a8363658aeea5717f4d08de9e7`).

The Lean proof of irreducibility goes by induction on n over an algebraically closed field of characteristic zero and descends to its
subfields and to Z. It uses the coordinates a = p + i q, b = p - i q of the halves of z, where Q = z_s^2 + a.b. The constant
coefficient of f_n in z_s is +-(a.b) f_(n-1)(a) f_(n-1)(b), and the symmetries z_s -> -z_s and a <-> b leave few ways to divide it
between two factors. At a = b = 0 every zero of f_n in z_s is 0, so a factor whose constant coefficient is a constant is itself
constant. An evaluation at a = b = beta e_1 excludes the constant coefficient a.b alone. At n = 6 two more cases remain, because
f_5 = Q G has two factors; one element of A_5 whose squared left multiplication has the eigenvalues 0, -10 and -20 excludes both.

## Open questions

- The components of {Q = f_n = 0} for n >= 10. [Components](#components-at-n--6-to-9) settles n = 6 to 9 and reduces every n to two facts: g is
  irreducible, and -D is no square on {g = 0}. An argument by induction on n is missing.
- Products of the Stiefel elements with alternative elements (for example (e_1 + e_2) times an octonion
  element), listed in the task, were not run.

## Literature

The A_5 README's [Literature](../a5-stiefel-pfaffian-germs/README.md#literature) section holds the search and the
relation to Biss, Christensen, Dugger and Isaksen (math/0702075) and Koebisu (2608.08232). The search behind
[Every dimension](#every-dimension) is stated there; the other sections used no network access. This record's relation to those sources:

- BCDI Theorem 1.5 covers the hyperplane H^perp at every n, which the record uses as the input of the ideal
  inclusion above and cross-checks on slices and on the disjoint-support family.
- Koebisu's D_14 equals N |f_5|^2 on doubly pure elements (the A_5 record); the doubly pure form of det L_y at
  every n is N^4 |f_n|^4.

## Replay

```sh
"$PYTHON" -B -W error scripts/stiefel_pfaffian_higher.py --check docs/evidence/stiefel-pfaffian-higher/result.json
"$PYTHON" -B -W error scripts/stiefel_pfaffian_higher.py --self-test && "$PYTHON" -B -W error -O scripts/stiefel_pfaffian_higher.py --self-test
"$PYTHON" scripts/stiefel_pfaffian_higher.py --explore docs/evidence/stiefel-pfaffian-higher/explore.json
"$PYTHON" -B -W error scripts/stiefel_support_bound.py --check docs/evidence/stiefel-pfaffian-higher/support.json
"$PYTHON" -B -W error scripts/stiefel_support_bound.py --self-test
```

`"$PYTHON" -B -W error docs/evidence/stiefel-pfaffian-higher/components.py --check docs/evidence/stiefel-pfaffian-higher/components.json` recomputes the
planes of n = 6 and 7 and tests anew, at the retained points of n = 8, that g vanishes, that its zero set is smooth there and that -D has the stated character. At n = 9 it tests the zeros and the
characters and leaves the smoothness to `--out`. It trusts the factorizations stored for n = 8 and 9, which `--out` recomputes: minutes for n = 8, and half an hour on 32 virtual CPUs for n = 9.

The check of `stiefel_pfaffian_higher.py` recomputes everything and compares the record, minus its `versions` field. It measured 5.5 s on 12 CPUs
and 9.9 s serially (`GOROROBA_WORKERS=1`) at a machine load of about 12, with python-flint 0.9.0, numpy 2.5.4 and
Python 3.14.7 (under a load of 40 to 50 it took 16 s and 30 s). The self-test measured 2.0 s in normal mode and in
`-O` mode. The exploration measured about 8 minutes at a load of 20 to 50.
