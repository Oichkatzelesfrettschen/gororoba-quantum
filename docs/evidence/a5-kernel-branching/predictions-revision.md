# Revision of K5 after the first run

The first complete run of `scripts/a5_kernel_branching.py` (2026-12-23 UTC, commit 7cb8f5403 holds K1 to K8) passed
K1 to K4 and stopped at K5: control (c), L_(w1) compressed to the coordinate frame e_0 to e_7, has the characteristic
polynomial q(x)^4 for one quadratic q, a square. K5 as written fails. The prediction keeps its bytes in
[predictions.md](predictions.md).

Mechanism. e_0 to e_7 span the octonion subalgebra A_3 inside A_5: the entry <e_i, w e_j> for i, j < 8 involves only
w_u with u = i xor j < 8, and cd_sign restricted to indices below 8 is the octonion table. The compression is therefore
L_v on A_3 for v the octonion part of w1, which is pure, and alternativity gives L_v^2 = -|v|^2 I. The control sat on
a subalgebra, where even multiplicity has this second cause.

Revised statements, written before the code that tests them:

- **K5c' (dense frame).** L_(w1) compressed to the frame F with F_ij = ((i + 1)(j + 3) mod 7) - 3, i < 32, j < 8, has a
  characteristic polynomial that is no square. Falsifier: a square.
- **K5c'' (octonion frame).** The characteristic polynomial of control (c) equals (x^2 + 666)^4, where 666 is the sum
  of the squares of the first seven primes, |v|^2 for v the octonion part of w1. Falsifier: any other polynomial.

## Second revision, before any K5c' result

K5c' cannot be tested as written: F_ij = ((i + 1)(j + 3) mod 7) - 3 depends on i only through i + 1 mod 7, so F has
at most seven distinct rows, rank below 8, and the Gram matrix F^T F of the compression is singular (flint raised
ZeroDivisionError on its inverse). No characteristic polynomial of that frame was computed. The replacement:

- **K5c' (Vandermonde frame).** L_(w1) compressed to the frame V_ij = (i + 1)^j, i < 32, j < 8, which has rank 8
  because its nodes 1 to 32 are distinct, has a characteristic polynomial that is no square. Falsifier: a square.

## Third revision: a mechanism, written before its test

The Advisor's reading of the review (record `docs/archive/reviews/a5-kernel-branching/`) proposes a mechanism from
statement 10 of the [nullity transitions](../a5-nullity-transitions/README.md): with J = L_(e_h) for the doubling unit
h = 2^(n-1), L_a J + J L_a = 0 for every imaginary unit a != h. Let J_K and C_u be the compressions to ker L_y in a
rational frame, w' = w minus its e_h term and w_h its coefficient.

- **K9 (doubling unit).** At the seven named points of A_5 (h = 16) and at e_1 + e_10 and e_3 + e_20 of A_6 (h = 32):
  (a) J_K^2 = -I; (b) J_K C_u + C_u J_K = 0 for every imaginary unit u != h; (c) M_w^2 = M_(w')^2 - w_h^2 I for w1
  and w2; (d) the common anticommutant of the compressions of the units other than h has dimension at least 1.
  Falsifier: any of (a) to (d) failing at one of these nine points.
- If K9 holds, the argument reads: on each eigenspace of C_(w')^2 with eigenvalue -alpha^2 != 0, C_(w')/alpha and J_K
  are anticommuting complex structures, so the eigenspace is a quaternionic space of dimension divisible by 4, and
  C_w^2 = -(alpha^2 + w_h^2) there; on ker C_(w') the operator C_w = w_h J_K. Then every eigenvalue of C_w has even
  multiplicity whenever k is divisible by 4 and ker L_y is J-stable, for every w. The first-point A_6 cases of K4 are
  read without a prediction.

## Fourth revision: every level and generic w, written before their tests

The merged record left two items open: the anticommutation of the doubling unit was checked only at levels 16 to 64,
and squarefreeness of s was read at two operands per point.

Known theorems at every level. [DDD] is Biss, Dugger and Isaksen, Large annihilators in Cayley-Dickson algebras
(arXiv math/0511691v1, read at sha256 3caddaf6d09b32b7..., note docs/notes/math-0511691.md); its product
(a, b)(c, d) = (a c - d* b, d a + b c*) is the product of `cd_core` and of the gororoba-math tower. With
J = L_(e_h), h = 2^(n-1), and C_n = span(e_0, e_h):

- J(x, y) = (-conj(y), conj(x)) and J^2 = -I, and L_y J = -J L_y for every y orthogonal to C_n ([DDD] Lemma 6.4;
  gororoba-math `rocq/quantum/KernelParity.v` theorems `turn_pair`, `turn_twice`, `anticommute`, sha256
  13897d47cd3ec1fc..., commit ac1345cd6, rocq.yml green on that commit);
- every zero divisor is doubly pure ([DDD] Lemma 9.5; gororoba-math
  `rocq/open/theories/CDTowerZeroDivisors.v:tower_zero_divisor_doubly_pure`, sha256 c3a115f28fbd7add...);
- dim ker L_y is divisible by 4 for n >= 2 ([DDD] Theorem 9.8, reproving Moreno's Corollary 1.17;
  `KernelParity.v:kernel_codimension`);
- L_x^T = L_(conj x) ([DDD] Lemma 3.4; gororoba-math
  `lean/GororobaMath/CayleyDickson/LeftMulMatrix.lean:CayleyDickson.Tower.toMatrix_mulLeft_star`).

Written consequences. (F) For every n >= 2, every y with L_y singular and every pure w, the compression of L_w to
ker L_y has characteristic polynomial s(x^2)^2: the argument of statement 9 of the README, whose hypotheses the four
theorems supply at every level. (G) The coefficients of s are polynomials in the coordinates of w (the monic square root
of a monic polynomial), so the discriminant D_y(w) of s is a polynomial; one w with s squarefree makes s squarefree for
every w off the hypersurface D_y = 0, and w = e_h, where the compression is J_K and s = (t + 1)^(k/4), lies on that
hypersurface whenever k >= 8.

Predictions; K10 and K11 replay the theorems under the repository's own implementation, K12 and K13 test (G).

- **K10 (convention).** At n = 2 to 11 the table of `cd_sign` equals the table built by the doubling rule alone,
  S_n = [[S, S^T], [S G, -S^T G]] with G = diag(1, -1, ..., -1) and S_0 = [1]. On that table L_(e_u) is skew for every
  u != 0, conjugation reverses products of units, and J anticommutes with every L_(e_u), u not in {0, h}. These are
  identities of basis units, so at each checked level they are the theorems themselves by linearity. Falsifier: one
  entry of any of these at any of the ten levels.
- **K11 (a fresh level).** In A_7 (h = 64): (a) over the 14,848 points e_1 +- e_2 +- e_b +- e_c with 2 < b < 32 and
  64 <= c < 128, the 232 points with c = 64 have nullity 0 and every nullity is divisible by 4; (b) e_1 + e_10 and
  e_3 + e_20 have nullity 32 and 48 (statement 8's doubling); (c) at those two points and at the first point of each
  nonzero nullity of the scan in enumeration order, ker L_y is J-stable, J_K^2 = -I, J_K anticommutes with every unit
  compression other than e_64, C_w^2 = C_(w')^2 - w_64^2 I, and the characteristic polynomial is s(x^2)^2 for w1 and
  w2. Falsifier: any failure of (a), (b) or (c). A scan with no nonzero nullity leaves its part of (c) untested, and
  the record says so.
- **K12 (generic squarefree).** At each of the 1,016 nullity-12 and 24 nullity-16 four-term points of A_5 (the
  nullity-8 points are K4), s is squarefree for w1 and for w2. Falsifier of the prediction: one point and one operand
  with s not squarefree. For (G) one squarefree operand per point suffices; a point where both fail leaves D_y
  undecided there and does not show D_y = 0 identically.
- **K13 (every w fails).** At the seven named A_5 points the compression of L_(e_16) has characteristic polynomial
  (x^2 + 1)^(k/2), so s = (t + 1)^(k/4), squarefree only at k = 4. Falsifier: a different polynomial.

## Fifth revision: an A_7 box with k = 4 mod 8, written before its test

The review of the fourth revision (agy, gemini-4-neon-low) noted that every nullity of the K11 scan is divisible by 8.
An exploratory run then tallied the box e_1 +- e_2 +- e_b +- e_c with 32 < b < 41 and 64 < c < 128 and found the
nullities 0, 8, 16, 24, 28, 32, 40, 48 and 56 on 1,696, 448, 400, 448, 144, 192, 176, 240 and 288 points, so the
8-divisibility belongs to the K11 box. Those counts were read before this prediction and count as no test of it. The
spectra of this box have not been computed.

- **K14.** Over the 4,096 points e_1 +- e_2 +- e_b +- e_c with 32 < b < 41 and 64 <= c < 128 of A_7: (a) the 64 points with
  c = 64 have nullity 0; (b) at the first point of each nonzero nullity in enumeration order, including nullity 28, where
  k = 4 mod 8, ker L_y is J-stable, J_K^2 = -I, J_K anticommutes with every unit compression other than e_64,
  C_w^2 = C_(w')^2 - w_64^2 I, the compression of L_(e_64) has characteristic polynomial (x^2 + 1)^(k/2), and the
  characteristic polynomial is s(x^2)^2 for w1 and w2. Falsifier: any failure of (a) or (b).

## Sixth revision: the squarefree locus is a cylinder over w_h, written before its test

The review of the fifth revision (agy, claude-sonnet-5-5-high) derived from the argument of statement 9 that the roots
of s are -(alpha_j^2 + w_h^2), where alpha_j^2 runs over the eigenvalues -alpha_j^2 of C_(w')^2 and w' is w without its
e_h term. A change of w_h then shifts every root by the same amount, so the discriminant D_y(w) depends on w' alone,
and s is squarefree exactly when every eigenspace of C_(w')^2 has dimension 4 (the kernel 0 or 4). No run has tested
this.

- **K15.** At the seven named points of A_5 and at +e1 +e2 +e33 +e66 of A_7 (nullity 28), for w in {w1, w2} and t in
  {0, 1, 7, w_h}, where w_h is the e_h coefficient of w and w_t = w' + t e_h: the characteristic polynomial of the
  compression of L_(w_t) is s_t(x^2)^2 with s_t(u) = s_0(u + t^2) as polynomials over Q, and s_t is squarefree for all
  four t or for none. Falsifier: a pair (point, w) at which some s_t differs from s_0(u + t^2) or the squarefree flag
  changes with t.

## Seventh revision: nullity divisible by 8, and points where s is never squarefree, written before its test

Exploratory runs preceded this revision and count as no test of it: integer points at n = 5 to 7 (2,300 points, exact
ranks) agreed with (H) outside its exception, and exact runs at the two A_6 points of K18 gave a repeated s for every w
tried. The derivation follows; no run of the boxes of K17 has been made.

Written consequences. (H) Let m >= 2, A = A_m, p a nonzero pure element of A and q a basis unit other than e_0 of
A_(m+1), so (p, q) = p + e_(2h) q lies in A_(m+2), h = 2^m. Write R_p for right multiplication and N(a) = dim ker L_a.
For |p| != 1:

- q = r in A: dim ker L_((p,q)) = 2 dim ker L_((p,r)), the second kernel taken in A_(m+1); this also holds for |p| = 1
  when p is not orthogonal to r;
- q = e_h r with r != e_0 in A: dim ker L_((p,q)) = 2 (N(p + r) + N(p - r)) in A;
- q = e_h: dim ker L_((p,q)) = 2 dim ker(R_p^2 + 1) in A.

Each second factor is divisible by 4, so 8 divides the nullity. Argument. L_q^2 = R_q^2 = -1 for a basis unit q, so the
kernel equations p c = conj(d) q and d p = -q conj(c) give d = -q (conj(c) p) and make x = conj(c) range over
ker(S^2 + 1), S = L_q R_p on A_(m+1) = A + A e_h. Two facts serve every case: p z = -z p + 2 Re(z) p + 2 Re(p z) for
pure p, so L_p z = -R_p z when z is orthogonal to 1 and p; and L_u, R_u are skew for pure u.

- q = r: S^2 is block diagonal with blocks S_1^2 and S_2^2, S_1 = L_r R_p, S_2 = R_r R_p. Let U_i = ker(S_i^2 + 1).
  A u in U_1 lies in U_2, and conversely, once <u,1>, <u,r>, <u p,1> and <u p,r> vanish. On U_1, (S u) p = r u, and
  <u,1> = <(S u) p, r> = -|p|^2 <u,1>, so <u,1> = 0. On U_2, (S u) p = u r, and with b = <p,r>,
  (1 - |p|^2) <u,1> = -2 b <u p, r>. Each U_i therefore meets the other in codimension at most 3 unless b = 0 and
  |p| = 1. dim U_1 = dim ker L_((p,r)) and dim U_1 + dim U_2 are divisible by 4, so dim U_1 = dim U_2.
- q = e_h r: S exchanges the two halves, so the nullity is 2 dim V, V = {c : p z = c r, z = (c p) r}, and dim V is even
  because 4 divides the nullity. Compare W = {c : z p = -c r} = ker(S_2^2 - 1) = ker R_(p+r) + ker R_(p-r), of
  dimension N(p + r) + N(p - r). On V, <c,1> = -|p|^2 <c,1> and (|p|^2 - 1) <z,1> = 2 b <c,1>, so <z,1> = 0. On W,
  (1 + |p|^2) <c,1> = -2 b <z,1> and (1 + |p|^2) <z,1> = -2 b <c,1>, and 2 |b| < 1 + |p|^2, so <z,1> = 0. One condition,
  <z,p> = 0, is left on each side, so the dimensions differ by at most 1; dim V is even and 4 divides dim W, so they
  are equal.
- q = e_h: V = {c : p z = c}, z = c p, W = {c : z p = -c} = ker(R_p^2 + 1). On V, <c,1> = -|p|^2 <c,1> and
  |p|^2 <z,1> = -<z,1>; on W, |p|^2 <c,1> = <c,1> and |p|^2 <z,1> = <z,1>. Both pairs vanish, so V = W, and 4 divides the
  dimension of an eigenspace of R_p^2, conjugate to L_p^2 (Proposition 3.20 of arXiv 0905.2987).

In the K11 box p = e_1 +- e_2 +- e_b lies in A_5 with |p|^2 = 3, which is why 8 divides every nullity there. In the K14
box b >= 32 puts p outside A_5, and (H) says nothing.

- **K16 (the K11 box by formula).** At every point of the K11 box with c > 64 the nullity equals the value of (H). The
  nullities were read by K11; the formula values were not computed over the box with every case included. Falsifier: one
  point that differs.
- **K17 (fresh boxes).** (a) In A_6 (m = 4), at all 6,510 points p = e_a + 2 e_b, a != b in 1 to 15, q = e_s, s = 1 to
  31, and (b) in A_8 (m = 6), at all 2,540 points p = e_5 +- e_b +- 2 e_17, b in {6, 9, 23, 40, 58}, q = e_s, s = 1 to
  127, the nullity equals the value of (H) and is divisible by 8. (c) The hypothesis |p| != 1 is needed: over p = e_a, a
  = 1 to 15, q = e_s, s = 1 to 31 in A_6, some nullity is 4 modulo 8. Falsifier: one point of (a) or (b) that differs, or
  (c) with every nullity divisible by 8.
- **K18 (s never squarefree).** With C_u the compression of L_(e_u) to ker L_y in A_6, (a) at y = e_1 + e_10 + e_23 +
  e_24, of nullity 8, C_u C_v + C_v C_u is a scalar matrix for all u, v outside {0, 32}, so C_(w')^2 is scalar for every w
  and s has a double root for every w; (b) at y = e_1 - e_12 + e_24 + e_43, of nullity 8, C_u = 0 for every u outside
  {0, 32}, so s = (t + w_32^2)^2 for every w; (c) the control e_1 + e_10 fails the scalar test. D_y then vanishes
  identically at both points, which answers the open question of statement 11 in the negative. Falsifier: one pair u, v
  of (a), or one u of (b), that fails.

## Eighth revision: an A_8 box with nonzero kernels, written before its test

K16 to K18 held as written, but every one of the 2,540 points of K17 (b) has nullity 0, so that box tests the zero case
of (H) alone.

- **K19.** In A_8, at the 762 points p = e_1 + e_2 +- e_b, b in {33, 41, 50}, q = e_s, s = 1 to 127, the nullity equals
  the value of (H) and is divisible by 8, and some nullity is nonzero. Falsifier: one point that differs, or a box of
  zeros, which leaves (H) at A_8 untested on kernels.
