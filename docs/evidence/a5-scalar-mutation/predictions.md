Written 2026-11-28 before the first run of `scripts/a5_scalar_mutation.py`. Notation: A_5 is the 32-dimensional
cd_core algebra, x *_t y = (xy + yx)/2 + t (xy - yx)/2 its scalar mutation, B_t = (R^32, *_t), L^(t)_x y = x *_t y and
R^(t)_x y = y *_t x. Each line states the outcome the derivation in [README.md](README.md) predicts and what would
refute it.

- M1: for t in {1/2, 2, -3} and every operand of the record (the six two-term operands of the Fez kernel map, the
  four-term nullity-16 witness, ten W8 points, VB, N-, N+, and three operands with a nonzero real part), ker L^(t)_x =
  ker L_x and ker R^(t)_x = ker R_x as subspaces. Refuted by one operand and one t with a different kernel.
- M2: at t = 0 every imaginary unit e_i has a left kernel of dimension 30, the degeneration the derivation excludes.
  Refuted by any other dimension.
- M3: in a kernel frame K of e_1 + e_10, K^T L^(t)_w K = t K^T L_w K for all 31 imaginary units w and every t of M1,
  and the commutant of the compressed pencil has the same dimension at every such t as at t = 1: 4 at e_1 + e_10 (type
  H), 2 at e_1 + e_10 + 2(e_20 + e_31) (type C), 1 at e_1 + e_10 + e_3 + e_20 (type R). With e_0 adjoined to the frame
  the scaling fails. Refuted by a compression that is not t times the original, or a commutant dimension that moves.
- M4: for every imaginary unit e_i, trace((L^(t)_(e_i))^T L^(t)_(e_i)) = 2 + 30 t^2 and the spectrum of that Gram
  operator is 1 (twice) and t^2 (30 times); trace((L^(t)_u)^2) = -(2 + 30 t^2) |u|^2 for every pure operand u; for
  e_1 + e_10 the Gram traces at t = 1/2, 1, 2 are 19, 64, 244. Refuted by any other value.
- M5: conjugation reverses the mutation parameter: conj(x *_t y) = conj(x) *_(-t) conj(y) on all 1,024 basis pairs and
  every t of M1. Refuted by one pair.
- M6 (hypothesis): over Q(i) the kernel of L^(t) at the square-zero element e_1 + i e_2 has a complex dimension at
  t = 1/2 different from its dimension at t = 1, since the positivity argument of M1 fails over C. Refuted by equal
  dimensions at t = 1/2, 2 and -3.

First run, 2026-11-28: M1 to M5 held and M6 failed (complex nullity 16 at t = 1, 1/2, 2, -3). The failure has a
mechanism: for pure x and y = a + v, x *_t y = a x - B(x, v) + t (x v + B(x, v)) with B the bilinear form, so
ker L^(t)_x = D_t ker L_x, where D_t multiplies the real coordinate by t, over every field in which 2 is invertible;
over R the positivity of the form puts every kernel vector of a pure x at a = 0, which D_t fixes. Written after the
first run and before the second:

- M7: the complex kernels at e_1 + i e_2 satisfy ker L^(t) = D_t ker L^(1) for t in {1/2, 2, -3}, and differ from
  ker L^(1) as subspaces, since ker L_x contains a + e_3 with a nonzero (x e_3 is a multiple of x). Refuted by
  ker L^(t) != D_t ker L^(1), or by equal subspaces.
- M8: the non-pure complex zero divisor 1 + i e_1 has complex nullity 16 at t = 1 and 1 at t in {1/2, 2, -3}: its
  kernel is the i-eigenspace of L^(t)_(e_1), whose eigenvalues are +-i on <1, e_1> and +-i t on the complement.
  Refuted by any other nullity.

After the review round of 2026-11-28 and before the third run; the table is the one the codex reviewer derived:

- M9: for p in {32009, 32029}, c a square root of -1 modulo p and x_q = 1 + (c/q) e_1, the nullity of L^(s)_(x_q)
  modulo p is [q^2 = 1] + 15 [q^2 = s^2] for q, s in {1, 1/2, 2, -3}: the kernel is the eigenspace of L^(s)_(e_1) at
  q c, whose eigenvalues are +-c on <1, e_1> and +-c s, fifteen times each, on the complement. Refuted by any other
  nullity at either prime.

The chronology of M1 to M9 is as documented here by the author: the repository holds the predictions, the producer
and the first record in one commit, so git does not establish the order.
