# Scalar mutation of A_5: fixed real annihilators, scaled compressions, one separating trace

`result.json` is the output of [`scripts/a5_scalar_mutation.py`](../../../scripts/a5_scalar_mutation.py) `--out`.
`--check` recomputes it and compares bytes; `--self-test` runs eleven controls, each a property that fails on a mutated
input, in normal and `-O` modes. Every decision is an exact rational rank, kernel, characteristic polynomial or
product; no random draw enters. [predictions.md](predictions.md) holds M1 to M20 as written before the runs they concern.
M1 to M9 share a commit with the first record, so their order is documented by the author; M10 to M20 entered git in
commits of their own ahead of the producer that tests them. M6, M10 (b), M12 (b), M17 and M18 failed, and each failure is
kept with its mechanism. Ledger rows A5-684 to A5-695 of [the claim ledger](../a5-exceptional-fibers/ledger.tsv) carry
the statements, and gororoba-math proves statements 1 to 4 in Lean ([machine proofs](#machine-proofs)).

The question the record answers: which conclusions of the annihilator program ([nullity
transitions](../a5-nullity-transitions/README.md), [kernel bundles](../a5-kernel-bundles/README.md), [zero-divisor
strata](../a5-zero-divisor-strata/README.md)) hold for every algebra with the same real annihilator geometry as A_5,
and which observations single out the Cayley-Dickson product. The mutation family below answers it for one
comparison class. An outside report proposed the family and statements 1, 3 and 4. The construction is the scalar
mutation A^(alpha), x . y = alpha xy + (1 - alpha) yx, of Albert (1948) and McCrimmon (1966), with alpha = (1 + t)/2;
Elduque, Kamiya and Okubo (arXiv:math/0404550, Section 5, page 12) record that for a flexible quadratic algebra
Q = Q(V, (.|.), x) the mutation is Q(V, (.|.), (2 alpha - 1) x), the vector product scaled by t, and that rescaling V
makes it isomorphic to the algebra with the bilinear form scaled by 1/t^2. The record claims none of this as new.
Statement 2, the complex instances and statements 5 to 8 are first computed here.

## Conventions

The product is the cd_core doubling (a,b)(c,d) = (ac - conj(d) b, da + b conj(c)). For a rational t,

    x *_t y = (xy + yx)/2 + t (xy - yx)/2,

B_t = (R^32, *_t), L^(t)_x y = x *_t y and R^(t)_x y = y *_t x; B_1 = A_5. B(x, y) is the coordinate bilinear form,
re x the coordinate of e_0, and x is pure when re x = 0. For pure u and v, uv + vu = -2 B(u, v), so

    u *_t v = -B(u, v) + t (uv + B(u, v)).

Every B_t keeps the unit, the conjugation and every square (x *_t x = x^2), so it keeps the quadratic relation
x^2 - 2 re(x) x + B(x, x) = 0.

## Statements

1. **Real annihilators are fixed** (`kernels`, `degenerate_t0_left_nullity`; M1, M2). For t != 0 and real x, y:
   x *_t y = 0 exactly when xy = 0, so ker L^(t)_x = ker L_x and ker R^(t)_x = ker R_x as subspaces. Proof:
   L^(t)_(a + u) = a I + S with S skew for pure u (left and right multiplication by a pure element are skew for B,
   [TraceForm](https://github.com/Oichkatzelesfrettschen/gororoba-math/blob/main/lean/GororobaMath/CayleyDickson/TraceForm.lean)
   `dot_mul_left_of_star_eq_neg`), so B(x *_t y, y) = a B(y, y) and a zero product with y != 0 forces a = 0; the
   right-hand argument forces re y = 0; for pure factors the real and pure parts of u *_t v vanish separately, and
   t != 0 makes that the condition uv = 0. The record checks the subspaces for 22 distinct operands (the six two-term
   operands of the Fez kernel map, e_1 + e_10 among them and also a W8 point, the four-term nullity-16 witness
   e_1 - e_10 + e_18 + e_25, nine further W8 points, VB, N-, N+, and three operands with a nonzero real part) at
   t = 1/2, 2, -3. At t = 0 every imaginary unit has left nullity 30: the
   symmetrized product is the degeneration the proof excludes.
2. **The kernel rule for a pure element holds for t != 0 over every field in which 2 is invertible** (`complex`,
   `finite_field`; M6 to M9). For pure x and y = a + v, x *_t y = a x - B(x, v) + t (xv + B(x, v)) and xy = a x + xv, so
   for t != 0, ker L^(t)_x = D_t ker L_x, where D_t multiplies the real coordinate by t (at t = 0, e_1 has
   nullity 30 while L_(e_1) is invertible). Over R every kernel vector of a pure
   x != 0 has a = 0, which D_t fixes; that is statement 1 again. Over Q(i) the pure square-zero element e_1 + i e_2
   keeps complex nullity 16 at every t (prediction M6, which expected a change, failed), and its kernel moves to
   D_t of itself (M7): x e_3 is a multiple of x, so the kernel holds vectors with a != 0. The non-pure zero divisor
   1 + i e_1 has complex nullity 1 + 15 [t^2 = 1] at t = 1, 1/2, 2, -3, -1 (M8, M13): its kernel is the
   i-eigenspace of L^(t)_(e_1), whose eigenvalues are +-i on <1, e_1> and +-i t on the complement, and at t = -1 the
   conjugate image B_(-1) of A_5 recovers 16. A pure complex operand keeps its complex nullity at every t != 0, since
   D_t is invertible, so the complex nullities of the [complex kernel map](../a5-complex-kernel-map/README.md), whose
   operands e_i + i e_j are pure, are mutation-invariant. The non-pure 1 + i e_1 separates t^2 = 1 from t^2 != 1;
   real geometry separates nothing. Over F_p with p = 1 mod 4 a square root c of -1 does the same:
   at both retained primes 32009 and 32029 the point x_q = 1 + (c/q) e_1 has nullity [q^2 = 1] + 15 [q^2 = s^2] in B_s
   modulo p for q, s in {1, 1/2, 2, -3} (M9), since its kernel is the eigenspace of L^(s)_(e_1) at q c. The mod-p
   zero-product geometry of elements thus separates the B_s pairwise up to s^2; whether the
   [exceptional-fiber](../a5-exceptional-fibers/README.md) ideal computations at those primes separate them is a
   separate question this record does not test.
3. **Kernel compressions scale by t** (`compressions`; M3). For a frame K of ker L_x, x a real zero divisor, and pure
   w: K^T L^(t)_w K = t K^T L_w K, since the symmetric part of w *_t k is the real number -B(w, k) and every kernel
   vector is pure. A common nonzero scalar leaves the commutant and the generated real Lie and associative algebras of
   the pencil unchanged: the record finds commutant dimension 4, 2, 1 at the W8 points e_1 + e_10 (type H),
   e_1 + e_10 + 2(e_20 + e_31) (type C) and e_1 + e_10 + e_3 + e_20 (type R) at t = 1, 1/2, 2, -3. With e_0 adjoined
   to the frame the scaling fails. The type rule of [statement 24 of the nullity-transition
   record](../a5-nullity-transitions/README.md) and the sp(2) closure of its statement 5 are therefore properties of
   every B_t with t != 0. Quantities of the pencil itself move with t: its Pfaffian scales by t^4 (its zero locus is
   fixed), and a complex structure built as a compression scales by t.
   The scaling holds as a matrix congruence (`congruence`, `second_order`; M14): for pure x,
   L^(t)_x = t D_t^-1 L_x D_t^-1, which the record checks for every pure operand. At a pure base point x the kernel is
   pure and e_0 lies in the image, so both projectors of the Moore-Penrose inverse commute with D_t and
   (L^(t)_x)^+ = t^-1 D_t L_x^+ D_t. For pure w and a pure frame K, L^(t)_w K = t D_t^-1 L_w K, so the second-order form
   K^T L^(t)_w (L^(t)_x)^+ L^(t)_w K of ledger row A5-681 is t times its value in A_5; at VB the record checks all 31
   imaginary units at t = 1/2, 2, -3. The correspondence of A5-681 between zero second-order forms and line nullities
   therefore holds in every B_t.
4. **One trace separates the algebras** (`gram`, `trace_square`, `conjugation_failures`; M4, M5). For a pure
   unit e_i the Gram operator (L^(t)_(e_i))^T L^(t)_(e_i) has eigenvalue 1 twice (on <1, e_i>) and t^2 thirty times,
   so its trace is 2 + 30 t^2, and |e_i *_t e_j|^2 = t^2 for distinct imaginary units. For every pure
   u = sum u_i e_i, trace((L^(t)_u)^2) = -(2 + 30 t^2) B(u, u): L^(t)_(e_i) maps the basis index j to i xor j, so for
   i != j the product L^(t)_(e_i) L^(t)_(e_j) moves every index by i xor j != 0 and has zero trace, and the square
   terms are -(2 + 30 t^2) u_i^2 by the skewness of L^(t)_(e_i). The record checks the identity on every pure
   operand; at e_1 + e_10 the Gram traces at t = 1/2, 1, 2 are 19, 64, 244. An
   isomorphism B_s -> B_t fixes 1, so it preserves the coefficients of the quadratic relation of each non-real
   element, hence re and B, and it conjugates left multiplications, so it preserves trace((L_u)^2): s^2 = t^2.
   Conjugation maps B_t onto B_(-t) (conj(x *_t y) = conj(x) *_(-t) conj(y) on all 1,024 basis pairs, and fails with
   the parameter kept). The family is classified up to isomorphism by |t|.
   The derivations do not separate it (`derivations`; M20): a derivation of B_t satisfies the Leibniz identity for
   (x, y) and for (y, x), and their sum and difference make it a derivation of both halves of the product, hence of
   A_5, and conversely, so Der(B_t) = Der(A_5) for t != 0. The record finds the derivation system of 32,768 equations in
   the 1,024 entries of D of nullity 14 modulo 32009 at t = 1 and t = 1/2 and for both stacked; the 14 derivations of
   A_5 (g_2) solve it over Q, so the rational nullity is 14 as well.

## Machine proofs

gororoba-math `lean/GororobaMath/CayleyDickson/ScalarMutation.lean` (sha256
`7539050c357e848f6cea1841e9d70f7e361cae7d0301a4897a82e7ce6251033c` at commit
`04a9584ce3c0dcceb9d10c613309c962b35b6f2a`, pull request 160) proves the identities behind statements 1 to 4 at every
level k of the tower, with `Tower.mutMul t x y = (1 + t) • (x * y) + (1 - t) • (y * x)`, twice the product above:
statements 1, 2 and 4 as stated, and statement 3 as the entrywise compression identity, from which the commutant and
Lie-closure consequences follow by linear algebra. Its build is warning-free (Lean 4.35.0) and `sh ci/check.sh` passes
at that commit, the kernel replay of 104 modules included. Later commits of the pull request add only its review record
and leave the file's digest unchanged; the citation moves to the merge commit once the pull request lands.

| Statement | Lean theorem | Hypotheses |
| --- | --- | --- |
| 1 | `Tower.mutMul_eq_zero_iff` (left kernels; the right kernels are the same theorem with the factors exchanged) | ordered domain (the integers included), t != 0 |
| 2 | `Tower.mutMul_eq_zero_iff_mul_scaleRe_inv`, with `Tower.scaleRe s` the scaling D_s | field, 2 != 0, t != 0, x pure |
| 3 | `Tower.dot_mutMul_of_re_eq_zero`: B(v, w *_t z) = t B(v, w z) for pure v, w, z | every commutative ring with the identity as star |
| 4 | `Tower.exists_mutMul_equiv_iff` (B_s and B_t are isomorphic exactly when s^2 = t^2, through the identity or `Tower.conjEquiv`), `Tower.sq_eq_sq_of_mutMul_equiv` (its necessity half), `Tower.star_mutMul` (conjugation reverses t), `Tower.sum_dot_mutMul_e_self` (the Gram trace (2 + (2^k - 2) t^2) B(u, u) of a pure u, 2 + 30 t^2 at k = 5 for a unit) | field with 2 != 0 and 2^k - 2 != 0, k >= 2, for the isomorphism theorem (F_p included when p divides neither 2 nor 2^k - 2); the traces over every commutative ring |

The Lean statements are general; this record holds their level-5 instances and the computations the proofs do not
cover: the unit Gram spectra, the commutant dimensions, the complex instances over Q(i) and the kernels modulo p.

## What the program's records determine

Statements 1 to 3 make these records mutation-invariant: the nullity strata and their topology, the orthogonal
projectors onto the annihilators, the underlying real kernel bundles and any transport built from the projectors
alone, commutant types and Lie closures of the compressed pencils, the second-order forms of ledger row A5-681, the
ideal selector contrast N/16 of the Fez kernel map (N is a real nullity), and the complex nullities of pure operands,
the whole complex kernel map among them. They do not reach structures built from more of the product: the complex
matrix C_z, the stabilizer representations commuting with L_(e_16) and the right-quaternion structures of the
[kernel-bundle record](../a5-kernel-bundles/README.md), and the tangent cone G built from ambient determinants; each
needs its own check in B_t. They are statements about the class {B_t : t != 0}, of which A_5 is the member t = 1.
These separate the B_t: Gram spectra and traces ([Gram operator witnesses](../a5-gram-operator-witnesses/README.md)),
calibrated magnitudes such as the Pfaffian scale t^4, the complex nullity of the non-pure point 1 + i e_1, and the
mod-p nullities of x_q (A5-689). Within {B_t}, the real annihilator geometry and one calibrated Gram trace determine
|t| (statement 4). Statements 5 to 8 below place {B_t} inside larger classes with the same real zero products.

## Larger classes with the same real zero products

5. **Definite twists keep every real zero product and can change the pencils** (`q_family`, `q_moving_family`; M10,
   M16). For a symmetric definite map Q of the pure subspace let x <>_Q y = (xy + yx)/2 + Q((xy - yx)/2); Q = t I is
   B_t. For pure u, v the pure part of (a + u) <>_Q (b + v) is a v + b u + Q(uv + B(u, v)), and B(uv, u) = B(uv, v) = 0,
   so pairing it with Q^-1 v and Q^-1 u leaves the Gram system of (v, u) in the definite form B(., Q^-1 .), which forces
   a = b = 0 for independent u, v; the real and pure parts then vanish separately, so (a + u) <>_Q (b + v) = 0 exactly
   when the A_5 product vanishes. For dependent u, v the product uv is real, the Q term vanishes and <>_Q agrees with
   A_5. For pure operands xy = 0 gives yx = 0, so ker L_x lies in ker L^Q_x for every Q; definiteness excludes the
   new kernel vectors. The family has 496 parameters (the symmetric 31 x 31 maps of one sign). The record
   checks every left and right kernel of its 22 operands for Q = diag(7/5, 1/5) on (e_2, e_3) and for
   Q' = diag(7/5, 1/5) on (e_4, e_5). Definiteness carries the argument: the indefinite Q = -1 on e_10 moves the kernels
   of 1 + e_1 and e_1 + e_10 (a self-test control). On a pure kernel frame K, K^T L^Q_w K = (Q K)^T L_w K, the A_5 pencil
   when Q acts as the identity on the kernel. Q does so on the kernel of e_1 + e_10, which lies on e_4 to e_7, e_12 to
   e_15, e_20 to e_23 and e_28 to e_31, so its pencil is the A_5 pencil with commutant H (prediction M10 (b), which
   expected a change, failed for that reason). Q' acts on that kernel:
   15 imaginary units give compressions that are no multiple of A_5's, and the commutant falls from 4 to 1. Commutant
   types and Lie closures are therefore invariants of {B_t}, not of the real annihilator geometry. The unit Gram traces
   of <>_Q are 2 + sum_k d_k^2 - d_i^2 (32, 776/25 and 824/25 at e_1, e_2, e_3 for Q). An isomorphism fixes 1 and the
   quadratic relation, so it is orthogonal, and it carries the constant trace function 2 + 30 t^2 of B_t on the unit
   sphere to that of the image; a nonconstant function rules out every B_t. A review round proposed the wider family
   (a + u) o (b + v) = ab - g(u, v) + a v + b u + P(uv + B(u, v)), with P of definite symmetric part and g a positive
   form that vanishes on the zero pairs (statement 7 supplies such g beyond B); the same pairing argument covers it
   (hypothesis: no instance is computed here).
6. **The skew-twist condition admits only scalars** (`twist_nullity_mod_p`; M11). The linear maps T of the pure
   subspace with T A_(e_i) skew for B for all 31 imaginary units, A_u v the pure part of uv, form a space of nullity 1
   modulo 32009, which bounds the rational nullity above; the scalars solve it, so the space is the scalars. That
   sufficient condition yields B_t alone. The definite twists of statement 5 satisfy the weaker condition that
   Q A_u is skew for B(., Q^-1 .).
7. **The span of the real zero pairs has dimension 868** (`bilinear_span`; M12, M17 to M19). A zero divisor of a
   doubling has both halves pure (Lemma 9.5 of Biss, Dugger and Isaksen, arXiv:math/0511691; gororoba-math
   `Tower.re_halves_eq_zero_of_mk_mul_eq_zero`), so every zero tensor x (x) y lies in W (x) W, W the 30-dimensional
   complement of <1, e_16>, and satisfies B(x, y) = 0 and xy + B(x, y) = 0. On the pure tensors the forms
   x_16 y_i +- x_i y_16, B and the 31 cross-product coordinates are 93 independent forms (the record computes their
   rank), which bound the span by 961 - 93 = 868. The zero tensors of 3,861 sampled zero divisors (counted with
   repetition) reach rank 868
   modulo 32009, which bounds the rational rank below: 824 from the 606 axis-aligned zero divisors and the record's
   operands, 868 after one round of kernel neighbors (595 more), unchanged by 2,500 W8 normal-form points
   y(alpha) of the [type-rule record](../a5-nullity-transitions/README.md) and by 160 fresh ones, with no tensor
   touching e_0 or e_16. The span is exactly 868. Predictions M12 (b), M17 and M18 expected 961, the kernel of
   x (x) y -> (xy, yx), whose rank is 63 (M12 (a)); that kernel holds tensors with a real coordinate, which no zero pair
   reaches. Consequence: a bilinear map f with f(x, y) = 0 on every real zero pair of A_5 is exactly
   f_0 + c B + sum_k c_k (e_k component of the pure part of xy), with c, c_k in R^32 and f_0 any bilinear map whose
   coordinates are combinations of x_0 y_j, x_i y_0, x_16 y_j and x_i y_16. Which of these have no further zero pairs
   stays open; statements 5 and 6 answer it for two subfamilies.
8. **A principal isotope transports the geometry and is no B_t** (`isotope`; M15). The isotope
   x o y = (x e_1)(e_2 y) has the annihilators of A_5 moved by the signed permutations R_(e_1)^-1 and L_(e_2)^-1, and
   the two-sided unit e_2 e_1 = -e_3; for 250 of 498 test elements x o x leaves the span of that unit and x, so the
   isotope is not quadratic and is isomorphic to no B_t.

## Replay

    "$PYTHON" -B -W error scripts/a5_scalar_mutation.py --check docs/evidence/a5-scalar-mutation/result.json
    "$PYTHON" -B -W error scripts/a5_scalar_mutation.py --self-test
    "$PYTHON" -B -W error -O scripts/a5_scalar_mutation.py --self-test

The check takes about 120 seconds on 16 workers, most of it the zero-pair and derivation ranks, and the two self-tests about 9
seconds (measured on the Windows compute workstation, WSL, python-flint 0.9).
