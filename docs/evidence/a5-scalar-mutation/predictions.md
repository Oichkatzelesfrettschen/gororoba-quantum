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

After the second review round of 2026-11-28 (codex and agy Neon on cb2387c73) and before the fourth run; this block
enters git in a commit of its own, ahead of the producer that tests it. Q is the diagonal map on the pure subspace with
Q e_2 = (7/5) e_2, Q e_3 = (1/5) e_3 and Q e_i = e_i for every other pure unit; x <>_Q y = (xy + yx)/2 + Q((xy - yx)/2),
whose antisymmetric part is pure.

- M10: (a) for every operand of the record, ker L^Q_x = ker L_x and ker R^Q_x = ker R_x as subspaces, since for pure u,
  v the pairings of the pure part of (a + u) <>_Q (b + v) with Q^-1 v and Q^-1 u give a Gram system in the positive
  form B(., Q^-1 .) that forces a = b = 0; (b) in the kernel frame K of e_1 + e_10, K^T L^Q_w K is not a multiple of
  K^T L_w K for at least one imaginary unit w, and the commutant of the Gram-normalized pencil there has a dimension
  other than 4; (c) the Gram trace of L^Q_(e_i) is 2 + 31 - d_i^2: 32 at e_1, 776/25 at e_2 and 824/25 at e_3, so the
  trace function on the unit sphere is not constant and <>_Q is isomorphic to no B_t (an isomorphism fixes 1 and the
  quadratic relation, so it is orthogonal and carries the constant function 2 + 30 t^2 of B_t to that of <>_Q).
  Refuted by one operand with a moved kernel, a pencil that scales, commutant dimension 4, or other traces.
- M11: the linear maps T of the pure subspace with T A_(e_i) skew for B for all 31 imaginary units (A_u v the pure part
  of uv) form a space of dimension 1, the scalars, so that sufficient condition of the cross-product twist adds nothing
  beyond B_t. Refuted by a larger solution space.
- M12: the map x (x) y -> (xy, yx) from R^32 (x) R^32 to R^64 has rank 63 (the real parts of xy and yx agree), and the
  tensors x (x) y over the real zero pairs (x a zero divisor of the record or a two-term zero divisor e_i +- e_j, y a
  basis vector of ker L_x) span its whole kernel, of dimension 961, by a rank modulo 32009, which bounds the rational
  rank from below. Then every bilinear product that vanishes on every real zero pair of A_5 is A(xy) + B(yx) for
  linear maps A, B of R^32. Refuted by a rank below 961 (inconclusive for the span, since the sample may miss a cohort)
  or a rank of the pair map other than 63.
- M13: 1 + i e_1 has complex nullity 16 at t = -1, so its nullity is 1 + 15 [t^2 = 1]; prediction M8, which listed
  t = 1 alone, missed the isomorphic member B_(-1). Refuted by another nullity.
- M14: for every pure operand x and every t of the record, L^(t)_x = t D_t^-1 L_x D_t^-1 as matrices. At the VB point
  e_3 + e_20 the Moore-Penrose inverse obeys (L^(t)_x)^+ = t^-1 D_t L_x^+ D_t, and for each of the 31 imaginary units w
  the second-order form K^T L^(t)_w (L^(t)_x)^+ L^(t)_w K of ledger row A5-681 is t times its value in A_5. Refuted by
  one matrix entry.
- M15: the principal isotope x o y = (x e_1)(e_2 y) has the two-sided unit e_2 e_1, and some element x with three or
  fewer basis terms has x o x outside the span of that unit and x, so the isotope is not quadratic and is isomorphic
  to no B_t. Refuted by a missing unit or by x o x in that span for every tested x.

Fourth run, 2026-11-28 (producer of this branch before its retained run): M10 (a) and (c), M11, M13 and M14 held;
M10 (b) failed (every compression at e_1 + e_10 is the A_5 one and the commutant stays 4); M12 held for the pair map
(rank 63) and stayed inconclusive for the span (rank 824 modulo 32009 from 5,212 zero tensors of 606 zero divisors);
M15 was not decided, since the producer compared the tuple that cd_core returns with a list and reported no unit, a
producer defect fixed before the retained run. The M10 (b) failure has a mechanism: the kernel of e_1 + e_10 is
supported on e_4 to e_7, e_12 to e_15, e_20 to e_23 and e_28 to e_31, so Q fixes every kernel vector, and
K^T L^Q_w K = (Q K)^T L_w K is the A_5 compression. Written after that run and before the next:

- M16: Q' with Q' e_4 = (7/5) e_4, Q' e_5 = (1/5) e_5 and Q' e_i = e_i otherwise keeps every left and right kernel of
  the record; in the kernel frame K of e_1 + e_10, (Q' K)^T L_w K is no multiple of K^T L_w K for some imaginary unit w,
  and the commutant of the Gram-normalized pencil has a dimension other than 4 (hypothesis: Q' K leaves the span of K,
  so the pencil changes by more than a common scalar); the Gram traces of L^(Q')_(e_4) and L^(Q')_(e_5) are 776/25 and
  824/25 and the other 29 are 32. Refuted by a moved kernel, a pencil that scales, commutant 4, or other traces.
- M17: adding as left factors every kernel basis vector y found in the M12 sample (each is a zero divisor, since
  xy = 0 for pure x, y gives yx = conj(xy) = 0) and the sum of each kernel basis, one round, raises the rank of the
  zero tensors modulo 32009 to 961. Refuted by a rank below 961 (inconclusive for the span) or above it (a defect,
  since 961 bounds the rational rank).

Fifth run, 2026-11-28: M15 held (the isotope has the two-sided unit -e_3, and 250 of the 498 tested elements have a
square outside the span of that unit and themselves) and M16 held (kernels kept, 15 units with a compression no
multiple of A_5's, commutant 1); M17 failed (the widened sample of 1,201 zero divisors and 9,904 tensors reaches rank
868). Every zero divisor sampled so far has small integer coordinates on few basis units. Written after that run and
before the next:

- M18: adding the W8 normal-form points y(alpha) = (t, kt, alpha t, (alpha k) t) of the type-rule record
  (t = e_4, k = e_3) for every integer quaternion alpha with coordinates in {-1, 0, 1, 2} and alpha^2 != -1, with
  their kernel neighbors, raises the zero-tensor rank modulo 32009 to 961. Refuted by a rank below 961 (inconclusive
  for the span; the lower bound stands) or above it (a defect).

Sixth run, 2026-11-28: M18 failed. The 2,500 normal-form zero divisors and their neighbors left the rank at 868, so the
sample had saturated. An exploratory computation, then, read the annihilator: 868 independent zero tensors have a
rational null space of dimension 93 on the pure tensors, spanned exactly by the form B, the 31 coordinates of the cross
product and the 61 independent forms x_16 y_i +- x_i y_16. No sampled zero divisor has an e_16 coordinate, while 28
have an e_8 and 29 an e_24 coordinate, and none of 1,640 elements built with an e_16 term is a zero divisor. The
mechanism is a lemma for every doubling: for a nonzero zero pair x = (a, b), y = (c, d) of A_n, ac = conj(d) b and
d a = b c, so B(d a, a) = |a|^2 re d and B(b c, a) = -B(b, conj(d) b) = -|b|^2 re d, hence re d = 0, and re b = 0 by
yx = 0. The pure tensors on the complement W of <1, e_16> with B = 0 and cross product 0 then bound the span by
961 - 93 = 868. Written after that run and before the next:

- M19: on a fresh sample, the W8 normal-form points y(alpha) for alpha with coordinates in {-2, 3} and their kernel
  neighbors, (a) no zero divisor has an e_16 coordinate, and (b) adding their tensors to the earlier ones leaves the
  rank modulo 32009 at 868. Refuted by one zero divisor with x_16 != 0, or by any other rank.

Seventh run, 2026-11-28, the retained one: M19 held (no zero divisor of the fresh sample has an e_16 coordinate, and
the rank stays 868), and the earlier outcomes repeat. The outcomes of M1 to M19 are the HELD table of the producer.

After the Advisor's review of 2026-11-28 and before the eighth run:

- M20: the derivations of B_t equal those of A_5 for t != 0: a derivation D of B_t satisfies the identity for (x, y)
  and for (y, x), whose sum and difference make D a derivation of the symmetric and of the antisymmetric half of the
  product, hence of A_5, and conversely. The linear system D(e_i *_t e_j) = D(e_i) *_t e_j + e_i *_t D(e_j) over all
  basis pairs, in the 1,024 entries of D, has nullity 14 modulo 32009 at t = 1 and t = 1/2, and the two systems stacked
  have nullity 14 as well (one common solution space, the 14-dimensional derivation algebra of the octonions, g_2).
  Refuted by another nullity at either t or a larger stacked rank.

Eighth run, 2026-11-28, the retained one: M20 held (nullity 14 at t = 1, at t = 1/2 and stacked).
