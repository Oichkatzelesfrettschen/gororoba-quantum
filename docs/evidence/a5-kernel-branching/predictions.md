# Predictions for the kernel-branching record

The statements K1 to K8 below enter git in a commit of their own before the producer
`scripts/a5_kernel_branching.py` exists. The producer tests them in exact arithmetic (Python integers, Fraction and
python-flint `fmpz_mat`, `fmpq_mat`, `fmpq_poly`) on the inputs named here; no random draw enters.

## Exploratory runs before this file

Float runs on the build host on 2026-12-23 UTC (numpy `eigvalsh`, matrix ranks at tolerance 1e-9, numpy generators
seeded by literals, so none of their numbers enters the record) prompted K1 to K8. Their prediction file was written
before its run and reads, verbatim:

```text
# Predictions, written 2026-12-23T00:44:51.941Z before the run
P1 (control): the n=5 census of e1 +- ea +- eb +- ec (1<a<b<c<32, distinct from 1) reproduces the tally of sign-census.json: nullity 0 15976, 4 8568, 8 3648, 12 1016, 16 24. Falsifier: any count differs.
P2 (Kramers): on nullity-8 points, pencil commutant dimension 4 <=> every eigenvalue of i*C (C a random element of the pencil span) has multiplicity >= 2; commutant dimension 1 or 2 => all 8 eigenvalues simple. Count with commutant 4 includes the 528 W8 type-H points. Falsifier: one point where degeneracy and commutant disagree.
P3 (control): every n=5 point embedded in A_6 has exactly twice its n=5 nullity (doubling formula). Falsifier: one point that does not double.
P4 (bond dimension): for a sample of 4-term points with fixed indices, the max operator-Schmidt rank of L_y over top-down cuts is the same at n=6,7,8. Falsifier: growth with n.
Exploratory: the n=6 census tally with a,b,c < 64 (no prediction).
```

Outcomes of that run:

- P1 failed as written at nullity 0: 19,224 against 15,976. The difference, 3,248, is 406 supports containing the
  index 16 times 8 sign patterns. The retained census skips index 16 (`sign_census_chunk` of
  `scripts/a5_nullity_transitions.py`), and every zero divisor of A_5 is doubly pure
  ([strata](../a5-zero-divisor-strata/README.md), statement 1), so each of those points has nullity 0. The nonzero
  nullities matched: 8,568, 3,648, 1,016 and 24.
- P2 failed. Every one of the 3,648 nullity-8 points gave a doubled spectrum (4 distinct eigenvalues of i C out of 8):
  2,256 with commutant dimension 1, 864 with dimension 2, 528 with dimension 4. A quaternion commutant does not explain
  the doubling.
- P3 held: no point failed to double.
- P4 held: maximum bond dimension 11 at n = 5, 6, 7 and 8 on an 80-point sample.

Further exploratory reads, with no prediction written first: the layered width of the sign function was 20 top-down
and 11 bottom-up at every n = 5 to 10. A random orthonormal 8-frame and a random skew operator compressed to the
kernel of e_1 + e_10 gave 8 distinct eigenvalues in 200 of 200 draws each. The common anticommutant of the pencil was
zero at seven points. C^2 had k/4 distinct eigenvalues for kernel dimension k = 4, 8, 12, 16 in 100 of 100 pencil
elements at each of six points.

## Statements tested by the record

Notation: phi_n(a, b) in F_2 with cd_sign(2^n, a, b) = (-1)^phi_n(a, b); the interleaved variable order reads the bit
pairs (a_i, b_i) from the top bit down (top-down) or from bit 0 up (bottom-up), and the layered width at a prefix is
the number of distinct subfunctions after fixing the variables of that prefix. For an operand y the kernel frame K is
a rational basis of ker L_y, and the compression of L_w is M_w = (K^T K)^(-1) K^T L_w K. Its spectrum equals that of
the orthonormal compression. w1 = sum over u = 1 to 2^n - 1 of p_u e_u, with p_u the u-th prime; w2 = sum of u^2 e_u.

- **K1 (layered width).** The maximum layered width of phi_n is 20 top-down and 11 bottom-up at every n = 5 to 11.
  At the boundaries between bit pairs the bottom-up width is at most 10 for every n, because the closed form of the
  twist ([sign parity](../cd-block-sign-parity/README.md#the-twist-in-closed-form)) reads each pair with the state
  (d(a|i), d(b|i), d(a|i + b|i)), which takes five values, and one parity bit. Falsifier: another maximum at some
  n = 5 to 11, or a boundary width above 10.
- **K2 (width mutant).** phi_n + sum over i of a_i b_(n-1-i) has a top-down maximum width that increases strictly from
  n = 4 to n = 10. Falsifier: equal or decreasing maxima at two consecutive n.
- **K3 (bond dimension).** The operator-Schmidt rank of L_(e_p) across every top-down cut between bit pairs is at most
  3 for every unit at every n = 2 to 8. For e_1 + e_10 the maximum over cuts is 5 at every n = 4 to 9. For each named
  point of the record the maximum over cuts is the same at n = 6, 7, 8 and 9. Falsifier: a unit above 3, a value
  other than 5, or a named point whose maximum changes with n.
- **K4 (doubled compression spectra).** For w1 and w2, the characteristic polynomial of M_w over Q equals s(x^2)^2 for
  a polynomial s of degree k/4, where k is the kernel dimension. This holds on every nullity-8 point of the A_5
  four-term family e_1 +- e_a +- e_b +- e_c (1 < a < b < c < 32, the index 16 excluded), at the A_5 points
  e_1 + e_10 + (e_9 + e_26)/2, e_3 + e_20, e_3 + e_20 - e_12 + e_27 and e_3 + e_20 + e_12 - e_27, and at the A_6
  points e_1 + e_10, e_3 + e_20 and the first point, in enumeration order, of each nonzero nullity of the A_6 census.
  At every A_5 point, s for w1 is squarefree. Falsifier: a characteristic polynomial that is no such square, or a
  repeated root of s for w1 at an A_5 point. The squarefree degree at A_6 is read without a prediction.
- **K5 (controls).** At e_1 + e_10 in A_5 these compressions have characteristic polynomials that are no square:
  (a) L_(w1) built from the mutant sign phi_5 + sum a_i b_(4-i) on the true kernel frame; (b) the integer skew operator
  S_ij = ((7 i + 13 j) mod 11) - ((7 j + 13 i) mod 11); (c) L_(w1) compressed to the coordinate frame e_0 to e_7.
  Falsifier: any of the three is a square.
- **K6 (symmetry).** At the seven points e_1 + e_10, e_1 + e_10 + e_3 + e_20, e_1 + e_10 + 2 (e_20 + e_31),
  e_1 + e_10 + (e_9 + e_26)/2, e_3 + e_20 and e_3 + e_20 -+ (e_12 - e_27), the space of X with X C_u + C_u X = 0 for
  the compressions C_u of all 31 imaginary units is zero. The commutant has dimension 4, 1 and 2 at the first three
  ([nullity transitions](../a5-nullity-transitions/README.md), statement 13). Falsifier: a nonzero anticommutant, or
  another commutant dimension.
- **K7 (A_5 census).** Exact integer nullities of the 32,480 points e_1 +- e_a +- e_b +- e_c with 1 < a < b < c < 32:
  the 29,232 without the index 16 give 15,976, 8,568, 3,648, 1,016 and 24 at nullity 0, 4, 8, 12 and 16, the counts
  of the retained sign census, and the 3,248 with the index 16 all have nullity 0. Falsifier: any other count.
- **K8 (A_6 census).** Exact integer nullities of the 317,688 points with 1 < a < b < c < 64 give the exploratory
  tally 0: 122,848, 4: 51,448, 8: 61,896, 12: 25,136, 16: 26,872, 20: 6,144, 24: 6,184, 28: 1,856, 32: 72, 36: 72,
  40: 32, and every point with c < 32 has twice its A_5 nullity. Falsifier: any other count, or a point that does
  not double.
