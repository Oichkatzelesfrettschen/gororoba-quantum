# Proofs: invariant forms without symmetry, Hermitian forms, and the slice compression

Paper proofs for the hypotheses of [the predictions](predictions.md) (22dc8756c) and the cross-block control of
[the second predictions file](predictions-cross-block.md). No formal proof covers them; ledger rows A5-752 and A5-753 record them as open. The exact checks that guard each step are listed in "Checks" and were run in scratch on the compute
workstation; they support the identities at the levels named and certify no level beyond them.

Notation as in the predictions: n = 2^k, V = span(e_1, ..., e_(n-1)) the pure space, A_u v = (uv - vu)/2,
L_u = [[0, -u^T], [u, Q A_u]], Q any real (n - 1) x (n - 1) matrix: neither symmetric nor invertible.
e_i e_j = s(i, j) e_(i XOR j) with s = +-1.

## Facts used

- (B1) Distinct pure basis units anticommute and e_i^2 = -1; e_i (e_i y) = -y and (y e_i) e_i = -y for basis y
  (A5-736, step 1). Hence A_(e_i) e_j = e_i e_j for j != i, A_(e_i) e_i = 0, and on V
  A_(e_i)^2 = -(I - e_i e_i^T).
- (B2) phi(a, b, c) = <a, A_b c> is totally antisymmetric on V: A_b is skew (L_x^T = L_conj(x), gororoba-math
  `dot_mul_adjoint`) and A_b c = -A_c b.
- (B3) At k = 2, A_x is the cross product and A_x A_p = p x^T - (p.x) I for all x, p in V.

## Part 1: G(Q) at every level

**Block equations.** For M = [[m, p^T], [q, N]], the four blocks of L_u^T M + M L_u are u.(q + p);
u^T N - m u^T + p^T Q A_u; N u - m u - A_u Q^T q; and N Q A_u - A_u Q^T N - u p^T - q u^T. Vanishing for every
pure u: the first gives q = -p; the second (with A_u w = -A_w u) gives N = m I + A_w, w = Q^T p, and the third is then
the same equation. Substituting, the fourth is

  m (Q A_u - A_u Q^T) + E_u = 0,  E_u = A_w Q A_u - A_u Q^T A_w - u p^T + p u^T.

The first summand is symmetric and E_u is skew (A_u, A_w skew), so both vanish (char != 2). M = m I + K_p with
K_p = [[0, p^T], [-p, A_w]] skew, and (m, p) -> M is injective. Hence **G(Q) = F(Q) (+) S(Q)**, F(Q) = { m I :
m (Q A_u - A_u Q^T) = 0 for all u } (A5-745: R I exactly at scalar Q), S(Q) = { p : E_u = 0 for all u }.

**Reduced equation.** With R = Q^T A_w, B2 gives x^T E_u v = u . e(x, v) for
e(x, v) = A_x R v - A_v R x - (p.v) x + (p.x) v, so S(Q) = { p : e = 0 }. With t(x, v) = A_x R v - (x.v) p + (p.x) v
and g(x) = t(x, x): e(x, v) = t(x, v) - t(v, x), and B2 gives g(x).v = e(x, v).x. If e = 0 then g = 0, so
t(x, v) + t(v, x) = g(x + v) - g(x) - g(v) = 0, and with t(x, v) - t(v, x) = 0 this gives t = 0. Hence

  S(Q) = { p in V : A_x R = p x^T - (p.x) I for every x in V },  R = Q^T A_(Q^T p).

Transposing, with P = A_(Q^T p) Q: **P A_x = x p^T - (p.x) I** for every x.

**Diagonal remainder and column supports.** At x = e_i multiply on the right by A_(e_i) and use B1:
P = P e_i e_i^T + e_i (A_(e_i) p)^T + p_i A_(e_i). Applied to e_j, j != i:

  P e_j = (A_(e_i) p)_j e_i + p_i s(i, j) e_(i XOR j).        (*)

Every column j of P is supported on {i, i XOR j} for every i != j. The diagonal entry P_jj vanishes (j is in neither
set), so the diagonal remainder D of P = A_p + D is zero, and the off-diagonal entries are those of A_p (read (*) at
row i and at row i XOR j and use the cyclic symmetry of B2): P = A_p, valid at every k >= 2.

**k >= 3.** Fix j. Pick i != j, then i' outside {j, i, i XOR j} (possible since V has at least 7 basis vectors).
The sets {i, i XOR j} and {i', i' XOR j} are disjoint, so column j of P is 0. Hence P = 0, and (*) gives p_i = 0 for
every i. **S(Q) = 0 and G(Q) = F(Q) for every real Q at every k >= 3**, singular and nonsymmetric Q included: no step
inverts Q or uses its symmetry. Real arithmetic enters only through F(Q) (A5-745); the argument for S uses
characteristic != 2 alone.

**A second route, through E_u directly.** Since Q^T A_w = -P^T, E_u = P A_u + A_u P^T + p u^T - u p^T. Writing
P = A_p + D with D diagonal (the form the column formula (*) gives before its diagonal entries are read off),
E_u = [A_p, A_u] + {D, A_u} + p u^T - u p^T. At u = e_i the term {D, A_u} has entries (d_(i XOR j) + d_j) s(i, j)
at (i XOR j, j), and the term of p_m (m != i) in [A_p, A_u] + p u^T - u p^T lies on (m XOR i XOR j, j), disjoint
from it; so d_a + d_b = 0 for all a != b, hence D = 0 with three or more pure indices, and each p_m-term vanishes.
That is the equation of Part 2 at m = 1 with D in place of C, and the following witness kills every p_m.

The witness, checked by cases: for k >= 3 and every m there are i, j with
j outside {i, m, m XOR i} and e_m (e_i e_j) = -e_i (e_m e_j), so ([A_m, A_i] + e_m e_i^T - e_i e_m^T) e_j =
2 e_m (e_i e_j) != 0. With h = n/2, from (a, b)(c, d) = (ac - d^* b, da + b c^*) and B1:
- m < h: i = m + h, j in 1..h-1, j != m; then e_i e_j = (0, -e_m e_j), e_m (e_i e_j) = (0, -(e_m e_j) e_m) =
  (0, -e_j), and e_i (e_m e_j) = (0, e_m (e_m e_j)^*) = (0, e_j);
- m > h: the identity is symmetric in (m, i) up to sign, so (m, m - h, j) is the first case with roles exchanged;
- m = h, the exceptional upper unit, where m XOR h = 0 is no pure unit: take distinct i, j in 1..h-1; then
  e_h (e_i e_j) = (0, -e_i e_j) and e_i (e_h e_j) = (0, e_i e_j).
The index conditions (i XOR j != m, m XOR j != i) hold in each case. Part 2 uses this witness.

**k = 2, the quaternion family (separately).** By B3, A_x R = p x^T - (p.x) I for all x is A_x (R - A_p) = 0 for all
x, and the A_x have no common kernel, so S(Q) = { p : Q^T A_(Q^T p) = A_p }. Let p != 0. A_p has rank 2 and kernel
R p; Q^T A_w then has rank 2, so w != 0, and ker A_w = R w lies in ker(Q^T A_w) = R p: Q^T p = lambda p with
lambda != 0. Then lambda Q^T A_p = A_p, so Q^T = 1/lambda on the image of A_p, which is p^perp. With b = p / |p|
(real arithmetic: p.p != 0 splits V = R p (+) p^perp), Q^T = lambda b b^T + (1/lambda)(I - b b^T), which is
symmetric, so Q = Q^T: **S(Q) != 0 exactly at Q = mu b b^T + (1/mu)(I - b b^T)**, mu != 0, b a unit vector; the
converse is the computation with p = b. If mu^2 != 1 the eigenvalue mu has a one-dimensional eigenspace and 1/mu a
two-dimensional one, and any p in S(Q) must be an eigenvector for the simple eigenvalue lambda with 1/lambda on the
other two: lambda = mu and p in R b, so dim S = 1. At mu = +-1, Q = +-I and every p solves, dim S = 3. Singular Q:
Q = 0 gives R = 0 and A_p = 0, so p = 0; any singular Q is outside the family (mu != 0). With F (A5-745):
dim G = 4 at +-I, 1 at other scalars and on the family with mu^2 != 1, 0 elsewhere. The family is one orbit of SO(3)
for each mu, so it is the classification up to a quaternion automorphism.

## Part 2: Hermitian forms, characteristic zero

Space C^n, real basis units, Q complex, H(Q) the real space of Hermitian M with L_u^* M + M L_u = 0 for every pure
basis unit. Write M = [[m, p^*], [p, N]], m real, N Hermitian, Q = Q_1 + i Q_2 with Q_1, Q_2 real. For complex s,
A_s denotes the complex-linear extension A_s = A_Re(s) + i A_Im(s).

- Scalar block: 2 Re(u.p) = 0 for real u, so p = i r with r real.
- Mixed block: N = m I - i A_s with s = Q^* r. Hermitian N forces A_s = A_conj(s), so s is real: Q_2^T r = 0 and
  s = Q_1^T r.
- Pure block: N Q A_u - A_u Q^* N = i (r u^T - u r^T).
- **m = 0.** N = -i A_s and the pure block reads A_s Q A_u - A_u Q^* A_s = u r^T - r u^T. Its real part is the
  equation E_u(Q_1, r) = 0 of Part 1 (with w = s = Q_1^T r), so at k >= 3 r = 0 by Part 1, and M = 0.
- **m = 1.** Let Y = Q^* N. The pure block at u = e_i applied to e_i gives A_(e_i) Y e_i = -i (r - r_i e_i); applying
  A_(e_i) and B1, Y e_i = Y_ii e_i - i A_r e_i, so Y = C - i A_r with C diagonal. Since N Q = Y^*, the pure block
  becomes conj(C) A_u - A_u C = i ([A_r, A_u] + r u^T - u r^T). At u = e_i the left side is supported on the
  entries (i XOR j, j); the term of r_m (m != i) on the right is supported on (m XOR i XOR j, j), disjoint from it
  and from the other m. So each side vanishes. The left side gives conj(c_a) = c_b for all a != b, hence C = t I
  with t real (three or more pure indices). On the right, the witness of Part 1 gives
  ([A_m, A_i] + e_m e_i^T - e_i e_m^T) e_j = 2 e_m (e_i e_j) != 0 for every m at k >= 3, so r = 0, s = 0, N = I and
  Q^* = Y = t I.
- **Conclusion at k >= 3:** H(Q) = R I when Q = t I with t real, and H(Q) = 0 otherwise. A non-real scalar twist
  carries no invariant Hermitian form. Real arithmetic: m and t real by Hermitian symmetry; nothing else.
- **k = 2:** the right side vanishes identically, and Q^* = (t I - i A_r)(I - i t A_r)^(-1), t and r real with the
  inverse defined, are non-scalar twists with a form; witnesses only. **No classification at k = 2 is claimed;
  it stays open.**
- **Real twists, every k.** For real Q every L_u is real, so M = S + i K (S real symmetric, K real skew) is
  invariant exactly when S and K are: H(Q) = F(Q) + i S(Q) and dim H = dim F + dim S. At k = 2 this gives 4 at
  Q = I (F = R I, S three-dimensional), 1 at Q = 2 I, 1 on the non-scalar members of the reciprocal family and 0 at diag(2, 1/2, 1/3).

## Part 3: the slices and what compression can see

- The slices, fixed in the predictions before any value: **lo** = span(e_0, ..., e_15) (the anchor e_0 included)
  and **hi** = span(e_16, ..., e_31). The cross-block control adds the coset partition by the bit of value 8,
  **P0** = span(e_j : j AND 8 = 0) and **P1** = span(e_j : j AND 8 = 8). A_(e_1) and A_(e_2) keep all four.
- On a slice that A_u keeps, P L_u P^T is the twisted operator of the diagonal block of Q on that slice, so the
  compressed S, V and J are functions of that block alone. The Gram variance uses the anchored normalization
  (subtract the two unit rows, divide by 14) on lo and P0, and the plain one (divide by 16) on hi and P1.
- Definite half twist diag(1 below index 16, 2 from 16 on): J = 6272/625 at level 5, and J = 0 on lo and on hi;
  a scalar block masks a non-scalar twist.
- Cross-block control Q_x = I + (E_(2,10) + E_(10,2))/5: on the cosets both diagonal blocks are I, so J_c = 0 on P0
  and P1 while J(Q_x) > 0 (A5-736, definite non-scalar). On the contiguous halves both entries lie in lo, so the
  control does not apply there (J_lo > 0, J_hi = 0). The bit of value 8 is one choice: the argument holds for any
  partition into slices that A_(e_1) and A_(e_2) keep and that puts indices 2 and 10 in different slices.
- **Scope.** The two witnesses show that a scalar retained block can mask a twist. They do not show the converse, and
  it is false in general: diagonal compression discards the cross-block entries, so non-scalar compressed blocks do
  not determine Q. Any broader statement must be bound to the actual atlas frames, which these coordinate slices are
  not.

## Checks

The local review of these proofs and its resolutions are recorded in
[the reconciliation](../../archive/reviews/a5-twist-form-reductions/reconciliation.md).

Run 2026-12-08 (UTC) on the compute workstation, python-flint 0.9.0 and SymPy 1.14.0, eight pool workers, 211 s;
[review_checks.py](review-checks/review_checks.py) against the scripts of this branch at 3fb646637, output
[result.json](review-checks/result.json) (sha256: review_checks.py `8a0f1f8b42f6cca8ca4dbe35e84b85c76fc3198fd1f69a5f96223e2f52d6bfcf`, result.json `644ad9e5bd3d8e0f4472b76aca483f5d6db2c5115e52ce6bfab09ae55dbdc3ff`), with zero failures. The script is the lint repair of [issue 1122](https://github.com/Oichkatzelesfrettschen/gororoba-quantum/issues/1122): closure inputs bound as arguments, every `zip` strict, reused names renamed. Its output equals, in every key but `seconds`, both the first run of 2026-12-05 (script `7f1a8d7b00e82cbdaf0519037318a1d03e58683da67d91c9b9aeb39a7d082df2`, result `e23dd698ce3e701d0c27c674cc699c626344f9406dc17bc3dcb4eb50579af6d7`, 299 s) and a control rerun of that script on 2026-12-08. Every random input is drawn before the rank cases map through `parallel.py`, from seeds docs/evidence/anu_qrng/draw-2026-11-30T214535Z.json indices 20 to 23; earlier runs with other seeds reached the same verdicts, and only the sample values of the random off-block twist differ (J > 0 at every slice in each). Signs come from an
independent doubling recursion that agrees with `cd_core.cd_sign` entry by entry at k = 1 to 5. Ranks are exact
over Q at k <= 4; at k = 5 the form spaces are nullities modulo 2^61 - 1, upper bounds that prove the zeros and,
with the exhibited form I, the ones.

| Check | Levels | Result |
|---|---|---|
| B1 (A_i^2 = -(I - e_i e_i^T)), anticommutation, e_i^2 = -1 | k = 2 to 8 | holds |
| B2 (phi totally antisymmetric) | k = 2 to 6, every triple | holds |
| B3 (A_x A_p = p x^T - (p.x) I) | k = 2, basis pairs | holds |
| N1: four general block formulas, the split, E_u skew, x^T E_u v = u.e, g, t polarization, all terms nonzero | k = 3, 4, 5, one seeded draw each | holds |
| disjoint column supports for every (j, i) | k = 3 to 9; none at k = 2 | holds |
| witness e_m (e_i e_j) = -e_i (e_m e_j) with the index conditions, every m, the case m = n/2 included | k = 3 to 9 (independent table), k = 3 to 5 (cd_core) | holds |
| N2, N3: dim F, dim S (reduced equation), dim G (full system), G = F + S | k = 2, 3, 4 exact (15, 14, 14 twists), k = 5 mod p (19 twists) | holds; added singular and nonsymmetric twists (zero, rank one, a singular random, shear, rotation) behave as proved |
| k = 2 family on three rational unit axes; the same twists plus E_(1,2)/11 | k = 2 | dim S = 1; 0 |
| H1, H2, H3, H5 control (transpose at i I gives 1) | k = 2, 3, 4 exact, k = 5 mod p | holds; the first runs fed diag(2, 1/2, 1/3) for the H3 twist diag(2, 1/2, 1/2) and failed that entry; the checker now feeds the named twist (expected 1) and keeps diag(2, 1/2, 1/3), whose 0 the real splitting of Part 2 derives |
| H4 support, H6 witness residual | k = 3 to 5; k = 2 | holds |
| T2 (sufficiency, symbolic), T3a (cross identity), T3b (Groebner basis equals the eight generators) | k = 2 | holds |
| N5 control: the kernel mutant of A5-729 breaks B1 | k = 3 | broken, as required |
| C1 to C6 | k = 5 | hold; J(definite half) = 6272/625 with J_lo = J_hi = 0 |
| X1 to X5 (cross-block control) | k = 5 | hold: J(Q_x) = 38007762977/316406250000, J on P0 and P1 = 0, J_lo = 361846669/3001250000, J_hi = 0; Q_y gives J_P0 = 601946669/3001250000, J_P1 = 0; at 2 I on P0 the anchored V is 0 and the plain one 63/64 |

Recorded without a prediction: the definite half twist is seen by the coset partition (J_P0 = 23328/2401,
J_P1 = 81/8), so which twists a scalar block masks depends on the partition; C6 has J = 0 at level 5 as well, a
non-scalar indefinite twist with vanishing J, consistent with A5-736, which separates definite twists only; qind gives
J = 8 at level 5, on lo and on P1, and 0 on hi and P0.
