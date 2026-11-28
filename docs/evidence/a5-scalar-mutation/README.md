# Scalar mutation of A_5: fixed real annihilators, scaled compressions, one separating trace

`result.json` is the output of [`scripts/a5_scalar_mutation.py`](../../../scripts/a5_scalar_mutation.py) `--out`.
`--check` recomputes it and compares bytes; `--self-test` runs six controls, each a property that fails on a mutated
input, in normal and `-O` modes. Every decision is an exact rational rank, kernel, characteristic polynomial or
product; no random draw enters. [predictions.md](predictions.md) holds M1 to M9 as the author wrote them before the runs they concern; git holds them
in the same commit as the first record, so the order is documented, not established by the history.
Ledger rows A5-684 to A5-689 of [the claim ledger](../a5-exceptional-fibers/ledger.tsv) carry the statements, and
gororoba-math proves them in Lean ([machine proofs](#machine-proofs)).

The question the record answers: which conclusions of the annihilator program ([nullity
transitions](../a5-nullity-transitions/README.md), [kernel bundles](../a5-kernel-bundles/README.md), [zero-divisor
strata](../a5-zero-divisor-strata/README.md)) hold for every algebra with the same real annihilator geometry as A_5,
and which observations single out the Cayley-Dickson product. The mutation family below answers it for one
comparison class. An outside report proposed the family and statements 1, 3 and 4; it attributes the construction to
Elduque, Kamiya and Okubo (arXiv:math/0404550), a paper this record has not read. Statement 2 and the complex
instances are first computed here.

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
   t != 0 makes that the condition uv = 0. The record checks the subspaces for 23 operands (the six two-term operands
   of the Fez kernel map, the four-term nullity-16 witness e_1 - e_10 + e_18 + e_25, ten W8 points, VB, N-, N+, and
   three operands with a nonzero real part) at t = 1/2, 2, -3. At t = 0 every imaginary unit has left nullity 30: the
   symmetrized product is the degeneration the proof excludes.
2. **The kernel rule for a pure element holds for t != 0 over every field in which 2 is invertible** (`complex`,
   `finite_field`; M6 to M9). For pure x and y = a + v, x *_t y = a x - B(x, v) + t (xv + B(x, v)) and xy = a x + xv, so
   for t != 0, ker L^(t)_x = D_t ker L_x, where D_t multiplies the real coordinate by t (at t = 0, e_1 has
   nullity 30 while L_(e_1) is invertible). Over R every kernel vector of a pure
   x != 0 has a = 0, which D_t fixes; that is statement 1 again. Over Q(i) the pure square-zero element e_1 + i e_2
   keeps complex nullity 16 at every t (prediction M6, which expected a change, failed), and its kernel moves to
   D_t of itself (M7): x e_3 is a multiple of x, so the kernel holds vectors with a != 0. The non-pure zero divisor
   1 + i e_1 has complex nullity 16 at t = 1 and 1 at t = 1/2, 2, -3 (M8): its kernel is the i-eigenspace of
   L^(t)_(e_1), whose eigenvalues are +-i on <1, e_1> and +-i t on the complement. Complex zero-product geometry
   therefore separates the B_t; real geometry does not. Over F_p with p = 1 mod 4 a square root c of -1 does the same:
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

## Machine proofs

gororoba-math `lean/GororobaMath/CayleyDickson/ScalarMutation.lean` (sha256
`e08bd94dd0c0986e30c4413428d24a8a2009c4ac57016a68fce7e4e3007b9a9c` at commit
`7b76e6c6bd43a0036d984cdd37cf389c37562fe0`, pull request 160) proves statements 1 to 4 at every level k of the tower, with
`Tower.mutMul t x y = (1 + t) • (x * y) + (1 - t) • (y * x)`, twice the product above. Its build is warning-free
(Lean 4.35.0) and `sh ci/check.sh` passes, the kernel replay included. The commit is the pull request's head; the
citation moves to the merge commit once the pull request lands.

| Statement | Lean theorem | Hypotheses |
| --- | --- | --- |
| 1 | `Tower.mutMul_eq_zero_iff` (left kernels; the right kernels are the same theorem with the factors exchanged) | ordered domain (the integers included), t != 0 |
| 2 | `Tower.mutMul_eq_zero_iff_mul_scaleRe_inv`, with `Tower.scaleRe s` the scaling D_s | field, 2 != 0, t != 0, x pure |
| 3 | `Tower.dot_mutMul_of_re_eq_zero`: B(v, w *_t z) = t B(v, w z) for pure v, w, z | every commutative ring with the identity as star |
| 4 | `Tower.sq_eq_sq_of_mutMul_equiv` (a linear isomorphism from B_s to B_t forces s^2 = t^2), `Tower.star_mutMul` (conjugation reverses t), `Tower.sum_dot_mutMul_e_self` (the Gram trace (2 + (2^k - 2) t^2) B(u, u) of a pure u, 2 + 30 t^2 at k = 5 for a unit) | field with 2 != 0 and 2^k - 2 != 0, k >= 2, for the isomorphism theorem (F_p included when p divides neither 2 nor 2^k - 2); the traces over every commutative ring |

The Lean statements are general; this record holds their level-5 instances and the computations the proofs do not
cover: the unit Gram spectra, the commutant dimensions, the complex instances over Q(i) and the kernels modulo p.

## What the program's records determine

Statements 1 and 3 make these records mutation-invariant: the nullity strata and their topology, the orthogonal
projectors onto the annihilators, the underlying real kernel bundles and any transport built from the projectors
alone, commutant types and Lie closures of the compressed pencils. They do not reach structures built from more of
the product: the complex matrix C_z, the stabilizer representations commuting with L_(e_16) and the right-quaternion
structures of the [kernel-bundle record](../a5-kernel-bundles/README.md), the tangent cone G built from ambient
determinants, and the second-order forms through the pseudo-inverse L_0^+ of ledger row A5-681; each needs its own
check in B_t. They are statements about the class {B_t : t != 0}, of which A_5 is
the member t = 1. Calibrated operator magnitudes are not invariant: Gram spectra
([Gram operator witnesses](../a5-gram-operator-witnesses/README.md)), the visibilities of the Fez kernel map, and the
complex kernel map ([complex kernel map](../a5-complex-kernel-map/README.md)) separate the B_t. A characterization of
the Cayley-Dickson product among a larger admissible class (which products, which retained data, which equivalence)
stays open; this record supplies its first comparison family and one restricted reconstruction (statement 4: the real
annihilator geometry and one calibrated Gram trace determine |t|).

## Comparison families beyond scalar mutation

The review round of pull requests 1057 and 160 proposed these hypotheses; none is tested here.

- Principal isotopes x o y = (x a)(b y) for basis units a, b transport the annihilator geometry by signed
  permutations. Falsifier: every such isotope is isomorphic to some B_t. Test: the trace and quadratic-relation
  invariants of statement 4 for one nontrivial pair a, b.
- A cross-product twist (a + u) *_T (b + v) = ab - B(u, v) + a v + b u + T(uv + B(u, v)) keeps the real zero products
  when every T A_u is skew (A_u v = uv + B(u, v)); T = t I is B_t. Falsifier: the rational system
  (T A_(e_i))^T + T A_(e_i) = 0 has only scalar solutions. Test: its rank in the 961 entries of T.
- Bilinear-span rigidity: the span of x (x) y over the real zero-product pairs equals the kernel of the map
  (mu, mu^op), of dimension 1024 - 63 = 961. Falsifier: a bilinear form that vanishes on every zero pair outside that
  span. Test: an exact rank of the zero-pair tensors.

## Replay

    "$PYTHON" -B -W error scripts/a5_scalar_mutation.py --check docs/evidence/a5-scalar-mutation/result.json
    "$PYTHON" -B -W error scripts/a5_scalar_mutation.py --self-test
    "$PYTHON" -B -W error -O scripts/a5_scalar_mutation.py --self-test

The check takes about 9 seconds on 16 workers (measured on the Windows compute workstation, WSL, python-flint 0.9).
