# Predictions: invariant forms of the twisted left multiplications without symmetry, over C, and on coordinate slices

Written 2026-12-04 (PST) before the producer `scripts/a5_twist_form_reductions.py` exists.

**What preceded this file.** The derivations below were made by hand. A scratch probe (independent Cayley-Dickson
table, python-flint ranks) then ran at k = 2, 3, 4 on 32 real twists and 30 complex twists and agreed with them:
dim G = dim F + dim S on every real twist, and the Hermitian dimensions listed under H1 to H3. Those k = 2 to 4
dimensions are therefore **retrospective checks**, marked (R) below. Everything else was not computed before this
commit: every level-5 value, the step identities N1 and N2, the certificates N4, H4 and H5, the symbolic checks T2
and T3, the controls, and all of section C.

Notation follows [the invariant-form record](../a5-twist-invariant-form/README.md): n = 2^k, a twist Q is a linear
map of the pure subspace, x <>_Q y = (xy + yx)/2 + Q((xy - yx)/2), L_u = L^Q_u = [[0, -u^T], [u, Q A_u]] on
R e_0 + pure space, A_u v = (uv - vu)/2 for pure u, v. A_u is skew and linear in u, so an equation imposed at every
pure basis unit holds at every pure u. F(Q) is the space of symmetric M with L_u^T M + M L_u = 0 for every pure
basis unit u, and G(Q) the same space without the symmetry of M (A5-745).

## Part 1: G(Q) without the symmetry of M

### Derivation

Write M = [[m, p^T], [q, N]].

1. Scalar block: q = -p. Mixed blocks: N = m I + A_w with w = Q^T p.
2. Pure block: m (Q A_u - A_u Q^T) + E_u(Q, p) = 0 with
   E_u(Q, p) = A_w Q A_u - A_u Q^T A_w - u p^T + p u^T. The first summand is symmetric and E_u is skew, so both
   vanish: **G(Q) = F(Q) + S(Q)** (direct sum), S(Q) = { p : E_u(Q, p) = 0 for every pure u }, and a member of S(Q)
   gives the skew form [[0, p^T], [-p, A_w]].
3. phi(a, b, c) = <a, A_b c> is totally antisymmetric on pure vectors (L_x^T = L_(conj x)). With R = Q^T A_w and
   e(x, v) = A_x R v - A_v R x - (p.v) x + (p.x) v, the u-component of e(x, v) is x^T E_u v. With
   g(x) = A_x R x - |x|^2 p + (p.x) x and t(x, v) = A_x R v - (x.v) p + (p.x) v:
   g(x).v = e(x, v).x, e(x, v) = t(x, v) - t(v, x), and 2 t(x, v) = e(x, v) + g(x + v) - g(x) - g(v).
   So S(Q) is the space of p with **A_x R = p x^T - (p.x) I for every pure x** (the reduced equation).
4. k = 2. A_x is the cross product, and R x cross v + x cross R v = (tr R - R^T)(x cross v) for every 3 x 3 matrix
   R. The S equation becomes R = A_p, that is Q^T A_(Q^T p) = A_p. The kernels give Q^T p = lambda p, and then
   Q^T = 1/lambda on the plane orthogonal to p. So S(Q) is nonzero exactly when
   Q = mu b b^T + (1/mu)(I - b b^T) for a unit b and mu != 0; then S(Q) = R b when mu^2 != 1 and S(Q) is the whole
   pure space when mu = 1 or -1 (Q = I or -I). No symmetry of Q is assumed: it follows.
5. k >= 3. Let p != 0 solve the reduced equation. At x = p, A_p R = -|p|^2 (I - p p^T / |p|^2) has rank n - 2, so
   rank R >= n - 2 (the pure space has dimension n - 1). Take x = p_2 e_1 - p_1 e_2 when (p_1, p_2) != 0 and
   x = e_1 otherwise: x is nonzero, orthogonal to p, and lies in the pure part of the subalgebra on e_0 .. e_7, the
   octonions, where A_x^2 = -|x|^2 (I - x x^T / |x|^2); so rank A_x >= 6. But A_x R = p x^T has rank at most 1,
   while rank(A_x R) >= 6 + (n - 2) - (n - 1) = 5. So **S(Q) = 0 for every Q at every k >= 3**.

### Predictions

- **N1 (step identities, new).** At k = 3, 4, 5 and seeded random rational (Q, p, x, v, u, m): the residual
  L_u^T M + M L_u of M = [[m, p^T], [-p, m I + A_w]] has zero scalar and mixed blocks and pure block
  m (Q A_u - A_u Q^T) + E_u; x^T E_u v = u.e(x, v); g(x).v = e(x, v).x; e(x, v) = t(x, v) - t(v, x);
  2 t(x, v) = e(x, v) + g(x + v) - g(x) - g(v); and each of E_u, e, g, t is nonzero at the draw. Falsifier: a
  nonzero difference in any identity.
- **N2 (dimension split).** dim G = dim F + dim S, with dim S computed from the reduced equation, on every twist of
  the test set below at k = 2, 3, 4 (R) and k = 5 (new). Falsifier: one mismatch.
- **N3 (values).** dim S = 0 on every twist at k = 3, 4 (R) and 5 (new): scalars 0, 1/2, 1, -1, 2; the reciprocal
  twists diag(mu, 1/mu, ..., 1/mu) for mu = 2 and -3; the reciprocal twist on the axis (1, 2, 2, 0, ...)/3 with
  mu = 2; two seeded random rational twists per level. At k = 2 (R): dim S = 3 at 1 and -1, 1 on the reciprocal
  twists (mu = 2, -3 on e_1; mu = 5/7 on (1, 2, 2)/3), 0 on scalars 0, 1/2, 2, on diag(2, 1/2, 1/3), on two random
  twists and on the two non-symmetric twists with eigenvalues (2, 1/2, 1/2) and one off-diagonal entry.
  Falsifier: any other dimension.
- **N4 (certificates of step 5, new).** On the index block 1..7 at k = 3, 4, 5: A_1^2 = -(I - e_1 e_1^T),
  A_2^2 = -(I - e_2 e_2^T), A_1 A_2 + A_2 A_1 = e_1 e_2^T + e_2 e_1^T, and A_1, A_2 map the block to itself. Then
  (a A_1 + b A_2)^2 = -(a^2 + b^2) I + x x^T on the block. Falsifier: a failed identity.
- **T2 (k = 2, sufficiency, symbolic, new).** With b = (2s, 2t, s^2 + t^2 - 1)/(s^2 + t^2 + 1) and symbols mu, s, t:
  M = [[0, b^T], [-b, mu A_b]] satisfies L_u^T M + M L_u = 0 at Q = mu b b^T + (1/mu)(I - b b^T) for u = e_1, e_2,
  e_3, identically. Falsifier: a nonzero entry after simplification.
- **T3 (k = 2, necessity, symbolic, new).** (a) For a 3 x 3 matrix R of nine symbols,
  R x cross v + x cross R v = (tr R - R^T)(x cross v) identically. (b) With p = e_1 and Q of nine symbols, the
  entries of Q^T A_(Q^T p) - A_p generate an ideal whose reduced Groebner basis (lex) contains q12, q13, q21, q31,
  q23, q32, q22 - q33 and q11 q22 - 1 up to sign and order. Falsifier: (a) a nonzero difference; (b) a basis that
  omits one of them or contains another generator that is not a consequence of them.
- **N5 (control).** The kernel mutant of A5-729 at k = 3, Q = I, breaks N4. Falsifier: N4 holds on the mutant.

Tiers for the write-up: N2 and N3 are computed statements; one twist with dim S = 0 at a level shows S = 0 on a
Zariski-open set of twists at that level only; "every Q at every k >= 3" rests on the prose step 5 with its
certificates N1 and N4 and is not kernel-checked.

## Part 2: complex twist, Hermitian form

Convention. The space is C^n, the units u are the real basis units, Q is a complex matrix acting C-linearly on the
pure subspace, L_u = [[0, -u^T], [u, Q A_u]] is C-linear, and H(Q) is the real vector space of Hermitian M
(M^* = M) with L_u^* M + M L_u = 0 for every pure basis unit u. The producer solves it as a real-linear system in
the symmetric real part and the skew imaginary part of M.

### Derivation

Write M = [[m, p^*], [p, N]], m real, N Hermitian. The scalar block gives p = i r with r real; the mixed blocks give
N = m I - i A_s with s = Q^* r, and s must be real. The pure block is
N Q A_u - A_u Q^* N = i (r u^T - u r^T).

- m = 0: the two conjugate halves force Q^T A_s real, and the equation is the reduced equation of Part 1 with p = r.
  At k >= 3 there is no solution.
- m = 1: at u = e_i the equation applied to e_i gives Q^* N = C - i A_r with C diagonal, and the pure block becomes
  conj(C) A_u - A_u C = i ([A_r, A_u] + r u^T - u r^T). At u = e_i the left side is supported on the entries
  (i XOR j, j); the term of the right side from the component r_m, m != i, is supported on (m XOR i XOR j, j). Both
  sides vanish. The left side gives conj(c_a) = c_b for all a != b, so C = t I with t real.
- k >= 3: for every m there are i and j, j outside {i, m, m XOR i}, with e_m (e_i e_j) = -e_i (e_m e_j); then
  ([A_m, A_i] + e_m e_i^T - e_i e_m^T) e_j = 2 A_m A_i e_j != 0, so r_m = 0. The pair: with h = n/2, for m < h take
  i = m + h and any j in 1..h-1 other than m; for m > h take i = m - h and the same j; for m = h take distinct i, j
  in 1..h-1. It follows from the doubling (a, b)(c, d) = (ac - d^* b, da + b c^*), anticommutation of distinct pure
  basis units and e(ey) = -y, (ye)e = -y (step 1 of A5-736). Then r = 0, s = 0, N = I and Q = t I.
- So at every k >= 3: **H(Q) = R I when Q = t I with t real, and H(Q) = 0 otherwise**. A non-real scalar twist
  carries no invariant Hermitian form, so the criterion "exactly the scalar twists" fails as worded; the criterion
  that holds is "exactly the real scalar twists".
- k = 2: the right side vanishes identically, and for real t and real r with (I - i t A_r) invertible,
  Q^* = (t I - i A_r)(I - i t A_r)^(-1) is a non-scalar complex twist with a nonzero invariant Hermitian form
  (t = 0 gives Q = -i A_r). This refutes the criterion at k = 2 by witnesses; no classification at k = 2 is claimed.

### Predictions

- **H1.** dim H = 1 at the real scalars 2 and 1 for k = 3, 4 (R) and 5 (new); at k = 2 (R) dim H = 1 at 2 and 4
  at 1.
- **H2.** dim H = 0 at i I and (1 + i) I for k = 2, 3, 4 (R) and 5 (new).
- **H3.** dim H = 0 at k = 3, 4 (R) and 5 (new) on: -i A_(e_1); -i A_r with r = (1, 2, 2, 0, ...); a seeded random
  complex twist; a seeded random real twist; a seeded random Hermitian twist; diag(2, 1/2, ..., 1/2). At k = 2 (R):
  dim H = 1 on -i A_(e_1), -i A_((1,2,2)), diag(2, 1/2, 1/2) and the three family members
  (t, r) = (1/2, e_1), (2, (1/3, 2/3, -1/5)), (0, (1, 2, 2)); 0 on the random twists.
- **H4 (support and pair certificates, new).** At k = 3, 4, 5, for every m != i: the matrix
  [A_m, A_i] + e_m e_i^T - e_i e_m^T has every nonzero entry at a position (m XOR i XOR j, j); and for every m the
  pair (i, j) named above satisfies e_m (e_i e_j) = -e_i (e_m e_j) in the sign table of cd_core. Falsifier: an entry
  off that support, or a pair that fails.
- **H5 (solver calibration, new).** For every real twist of Part 1, dim H = dim F + dim S (a real invariant
  Hermitian form is a symmetric form plus i times a skew form). Control: with the transpose in place of the
  conjugate transpose (L_u^T M + M L_u = 0, M Hermitian), the dimension at Q = i I is 1 at every level, against 0
  for H. Falsifier: a mismatch, or a control that returns 0.
- **H6 (witness, new).** At k = 2, for (t, r) = (1/2, e_1), the explicit M = [[1, -i r^T], [i r, I - i A_s]] with
  s = Q^* r is Hermitian, nonzero and satisfies the equation exactly. Falsifier: a nonzero residual.

At k = 5 the Hermitian system has 1024 real unknowns; the producer may take its rank modulo the prime 2^61 - 1.
The rank over Q is at least the rank modulo a prime, so a nullity 0 modulo the prime proves dim H = 0, and a nullity
1 modulo the prime together with the exhibited solution I proves dim H = 1.

## Part 3: the twist invariants on coordinate slices

The pool phrase "retained 16-dimensional slices" names no single object in the repository: it came from the pasted
question whether the invariants survive projection and compression. The slices are fixed here, before any
compressed number exists, and are not changed afterwards:

- **lo** = span(e_0, ..., e_15), the embedded A_4 of A5-222;
- **hi** = span(e_16, ..., e_31), its orthogonal complement.

The irreducible 16-dimensional module of A5-624 is left out: the commutant there has dimension 4, so the invariant
16-dimensional subspaces form a family and no record retains one member.

Definitions at k = 5, for the units u = e_1, e_2 of A5-736 and P the coordinate projection of the slice:
C_u = P L^Q_u P^T (16 x 16), S_c(u) = Tr(C_u^T C_u) + Tr(C_u^2);
on lo, V_c(u) = (Tr((C_u^T C_u)^2) - 2)/14 - ((Tr(C_u^T C_u) - 2)/14)^2 (the level-4 formula of A5-736);
on hi, where no scalar row enters, V_c(u) = Tr((C_u^T C_u)^2)/16 - (Tr(C_u^T C_u)/16)^2;
J_c = S_c(e_1) + S_c(e_2) + V_c(e_1)^2 + V_c(e_2)^2. "Survives" means: J_c = 0 at every scalar twist and J_c > 0 at
a non-scalar definite twist.

### Derivation

A_u for u = e_1, e_2 maps each slice to itself. So on lo, C_u = L^(Q_lo)_u at level 4 with Q_lo the leading
15 x 15 block of Q; on hi, C_u = Q_hi A_u restricted, with Q_hi the trailing 16 x 16 block. The compressed
invariants are functions of one diagonal block of Q; the other diagonal block and the off-diagonal blocks do not
enter.

### Predictions (all new)

- **C1.** On lo, C_u equals the level-4 operator L^(Q_lo)_u entry by entry, and J_lo(Q) equals the level-4 J of
  Q_lo, on every twist of the test set (scalars 1/2, 1, 2; tridiagonal 3 I + T; the two half twists; Q1 to Q4;
  qind). Falsifier: a difference.
- **C2.** J_lo = J_hi = 0 at the scalars. Falsifier: a nonzero value.
- **C3 (lost separation, witnesses).** The definite half twist diag(1 below index 16, 2 from 16 on) and the
  indefinite half twist have J = positive, respectively 0, at level 5 (A5-736) and J_lo = J_hi = 0. The twist
  Q' = tridiagonal on the lo block and I on the hi block has J_hi = 0; the twist with the blocks exchanged has
  J_lo = 0. Falsifier: a nonzero compressed value at one of them.
- **C4 (what survives).** J_lo > 0 and J_hi > 0 at 3 I + T. Falsifier: a zero.
- **C5 (block dependence).** Replacing the off-diagonal blocks and the other diagonal block of 3 I + T by seeded
  random rational entries leaves S_c, V_c and J_c of the slice unchanged. Falsifier: a changed value.
- **C6 (hi, indefinite member).** Q_hi = diag(+1 on 16..19, -1 on 20..31) with Q_lo = I commutes with A_1 and A_2
  on hi and has Q_hi^2 = I, so J_hi = 0 at a non-scalar block. Falsifier: J_hi != 0.
- Q1 to Q4 and qind: J_lo and J_hi are recorded with no prediction.

Summary predicted: S, V and J survive on each slice as invariants of the compressed block, with the definite-twist
separation of A5-736 intact for that block on lo; they lose the separation of Q itself exactly when a non-scalar Q
has a scalar block, and C3 retains the exact witnesses.
