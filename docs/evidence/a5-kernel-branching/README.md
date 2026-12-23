# Kernel branching in the Cayley-Dickson tower: layered sign width, bond dimension, doubled compression spectra

`result.json` is the output of [`scripts/a5_kernel_branching.py`](../../../scripts/a5_kernel_branching.py) `--out`;
`--check` recomputes it and compares bytes, and `--self-test` runs the controls of its detectors in normal and `-O`
modes. [predictions.md](predictions.md) states K1 to K8 and entered git in a commit of its own (7cb8f5403) before the
producer; [predictions-revision.md](predictions-revision.md) records the failure of one control and its two
replacements, each committed before its test (762b44aef, 20be020fc). Every decision is exact: integer and rational
ranks, kernels and characteristic polynomials in python-flint, and counts of distinct rows of 0-1 sign tables. No
random draw enters.

## Why the record exists

A proposed quantum route maps the branching at a junction of the A_5 strata: along y_0 + s w the kernel of L_(y_0)
splits into directions that persist and directions that leave
([nullity transitions](../a5-nullity-transitions/README.md), statements 3 to 5), and the fraction that persists is a
Born weight on the kernel. The route block-encodes L_y as a combination of signed bit flips
([quantum contracts](../a5-quantum-contracts/README.md)), filters the kernel with a polynomial in L_y^T L_y and reads
normalized traces with one clean qubit. Its phase oracle costs O(n) gates because the sign of e_a e_b needs only a
bounded state per bit pair. The same bounded state bounds the bond dimension of L_y as a tensor chain over the bit
pairs, so at fixed support and fixed polynomial degree a classical contraction computes the same traces exactly, in
time linear in n: a polynomial of degree d in L_y^T L_y with m support terms has bond dimension at most (3 m)^(2 d). A
degree that grows with n, as a shrinking spectral gap would demand, leaves that bound and favors the quantum filter. This record measures both bounds and the census
the branching question reads, and it records a spectral law that the census exposed.

**Evidence class.** Exact for every statement below, on the inputs the loops name. The quantum estimator is
proposed; no circuit is compiled or run. The bounds of statements 1 and 3 are written arguments from the closed form
of the twist; the record checks their consequences at the listed levels.

## Conventions

The product is cd_core's, e_a e_b = cd_sign(2^n, a, b) e_(a xor b), and phi_n(a, b) in F_2 is its sign bit. The
interleaved order reads the bit pairs (a_i, b_i) from the top bit down or from bit 0 up; the layered width after a
prefix is the number of distinct subfunctions once the prefix variables are fixed. The bond dimension of an operator
on 2^n coordinates is its rank across the cut between the top t bit pairs of (row, column) and the rest. For an
operand y, K is a rational basis of ker L_y and M_w = (K^T K)^(-1) K^T L_w K is the compression of L_w to that kernel,
similar to the compression in an orthonormal frame. w1 puts the u-th prime on e_u, w2 puts u^2, over every imaginary
unit of the level.

## Statements

1. **Layered width (K1).** The maximum width of phi_n is 20 top-down and 11 bottom-up at every n = 5 to 11; at the
   boundaries between bit pairs the bottom-up width is 6 from n = 4 on. The closed form of the twist
   ([sign parity](../cd-block-sign-parity/README.md#the-twist-in-closed-form)) bounds the boundary width by 10 at
   every n: after the bits below i, the rest of the sum depends only on (d(a|i), d(b|i), d(a|i + b|i)), which takes five
   values, and on the parity so far.
2. **Mutant (K2).** phi_n + sum a_i b_(n-1-i) has maximum top-down width 26, 64, 144, 406, 619, 1,622 and 2,475 at
   n = 4 to 10. A crossed pairing term breaks the bounded state.
3. **Bond dimension (K3).** Every basis unit e_p has bond dimension at most 3 at every cut, read for all units at
   n = 2 to 8 (value 1 at n = 2, value 2 at n = 3, values 2 and 3 from n = 4 on). By the same closed form with p fixed,
   the state after the low bits is one of (q|i = 0), (q|i = p|i != 0) and (q|i nonzero and different), and r = p xor q
   is fixed bit by bit. The sign is a product of one factor per bit pair, so the sign of the low bits multiplies the low
   tensor factor and adds no state, and the bound holds at every n; a sum of m units has bond dimension at most 3 m. At n = 5 to 9 the named points have constant bond
   dimensions: e_1 + e_10 and e_3 + e_20 5 (e_1 + e_10 also at n = 4), gamma_1(1/2) and both ends of gamma_3 6,
   e_1 + e_10 + e_3 + e_20 8, e_1 + e_10 + 2 (e_20 + e_31) 11.
4. **Doubled compression spectra (K4).** For w1 and w2 the characteristic polynomial of M_w is s(x^2)^2 with s of
   degree k/4, k the kernel dimension, so every eigenvalue of the compression has even multiplicity, and its square has
   k/4 distinct eigenvalues each four times. This holds on all 3,648 nullity-8 points of the four-term family of
   statement 7, on the seven named points of statement 6 in A_5 (k = 8, 8, 8, 4, 12, 16, 16), and on 12 points
   of A_6: e_1 + e_10 (16), e_3 + e_20 (24) and the first point of each nonzero nullity 4 to 40 of statement 8. s for w1
   is squarefree at every one of these points, and so is s for w2.
5. **Controls (K5).** At e_1 + e_10 the characteristic polynomial is no square for L_(w1) built from the mutant sign of
   statement 2 on the true kernel frame, for the integer skew operator ((7 i + 13 j) mod 11) - ((7 j + 13 i) mod 11)
   and for the Vandermonde frame (i + 1)^j of rank 8. The coordinate frame e_0 to e_7 gives (x^2 + 666)^4: it spans the
   octonion subalgebra, where the compression is L_v for the pure octonion part v of w1 and alternativity gives
   L_v^2 = -|v|^2 I (666 = |v|^2). That control was predicted to be no square and failed, which
   [predictions-revision.md](predictions-revision.md) records with the replacement.
6. **Symmetry (K6).** At the seven named points of A_5 the operators X with X C_u + C_u X = 0 for the compressions of
   all 31 imaginary units form the zero space, and the commutant has dimension 4 at e_1 + e_10 and gamma_1(1/2), 2 at
   e_1 + e_10 + 2 (e_20 + e_31) and 1 at the others. The doubling of statement 4 therefore holds where the commutant is
   the scalars: neither a quaternion commutant nor one common anticommuting operator explains it. A rank over Q keeps
   its value over Q(i), and an antiunitary Theta = X conj commuting with every i C_u needs X C_u = -C_u X, so no common
   Kramers symmetry exists either; a structure that depends on w is not excluded.
7. **A_5 census (K7).** Of the 32,480 points e_1 +- e_a +- e_b +- e_c with 1 < a < b < c < 32, the 29,232 without the
   index 16 have nullity 0, 4, 8, 12 and 16 on 15,976, 8,568, 3,648, 1,016 and 24 points, the counts of the retained
   [sign census](../a5-nullity-transitions/sign-census.json), which the script reads and binds by digest, and the 3,248 with the index 16 have nullity 0, as double
   purity requires ([strata](../a5-zero-divisor-strata/README.md), statement 1).
8. **A_6 census (K8).** The 302,560 points with 1 < a < b < c < 64 have nullity 0, 4, 8, 12, 16, 20, 24, 28, 32, 36
   and 40 on 122,848, 51,448, 61,896, 25,136, 26,872, 6,144, 6,184, 1,856, 72, 72 and 32 points, and each of the 32,480
   points with c < 32 has twice its A_5 nullity, as the doubling (a, 0)(c, d) = (a c, d a) gives: for pure a,
   x a = 0 exactly when a conj(x) = 0, so the right and left kernels of a have one dimension.

## Deviations from the predictions

- The exploratory float run quoted in [predictions.md](predictions.md) predicted that the quaternion commutant
  produces the doubled spectrum (Kramers pairs). It failed on 2,256 points with commutant dimension 1 and 864 with
  dimension 2; statement 6 is the exact form of that failure.
- K8 in [predictions.md](predictions.md) gives the A_6 point count as 317,688, which is 8 C(63, 3); the indices 2 to 63
  give 8 C(62, 3) = 302,560, the sum of the predicted tally, so the tally falsifier is unaffected.
- K5 (c) failed as written (statement 5), and its first replacement could not be tested because its frame has rank
  below 8. Both outcomes keep their texts in [predictions-revision.md](predictions-revision.md).

## What the record does not show

- The square law is read at two fixed operands w per point; a proof for every w, and the mechanism, are open. The
  octonion frame of statement 5 shows one structure that forces a square on a subalgebra; whether a quaternionic
  structure that depends on (y, w) does so on ker L_y is the next check.
- The widths of statement 1 are read to n = 11 and the bond dimensions of the named points to n = 9; only the bounds
  10 and 3 m carry to every n, by their written arguments.
- No literature search on the even multiplicity is recorded; the novelty is a repository statement.

## Replay

```sh
export GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096
"$PYTHON" -B -W error scripts/a5_kernel_branching.py --check docs/evidence/a5-kernel-branching/result.json
"$PYTHON" -B -W error scripts/a5_kernel_branching.py --self-test
"$PYTHON" -B -W error -O scripts/a5_kernel_branching.py --self-test
```

The full run takes about 105 s with six workers and 2.1 GB at peak on the build host; gate
`core-a5-kernel-branching` replays it and `core-a5-kernel-branching-self-test` runs the controls.
