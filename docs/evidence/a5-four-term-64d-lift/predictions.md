# Predictions: the four-term A_5 blocks lifted to A_6 (MATH-332)

Written 2026-12-06T04:20Z, before the first run of `scripts/a5_four_term_64d_lift.py`. The fixtures that
pool row MATH-332 first named (a retained 64D lift K (+) CK, a B12/C8 nullity record and a fold-index record) were not
found in any repository, branch or transcript searched on 2026-12-05; this record rebuilds the 64D side from
`gororoba_quantum/cd_core.py` and states its scope.

## Setting

O = e_(a_0) + e_(a_1) + e_(a_2) + e_(a_3) is a two-flat operand of A_5 (indices below 32, a_0 ^ a_1 ^ a_2 ^ a_3 = 0),
B12 = (1, 10, 20, 31) and C8 = (1, 8, 18, 27) of `pathion_four_term_block.OPERANDS`. At 32D, L_O is block diagonal
with eight signed 4 x 4 blocks B_c on the cosets c + V0 ([four-term block record](../a5-four-term-block-mutation/README.md)).
At 64D an index is x or X = 32 + x with x below 32. `cd_core.cd_sign(64, ., .)` reads, for a and x below 32:

- e_a e_x = s(a, x) e_(a ^ x), with s = `cd_sign(32, ., .)`;
- e_a e_X = s(x, a) e_(32 + (a ^ x));
- e_A e_x = (-1)^[x != 0] s(a, x) e_(32 + (a ^ x));
- e_A e_X = s(x, a) e_(a ^ x) for x != 0, and -e_a for x = 0.

The lifts under test are (O, 0), (0, O), (O, O) and (O, -O), where (p, q) is p + q placed on the indices 32 + i. The
fold is F(u, v) = (u + v, u - v) on Z^n x Z^n.

## Predictions

- **L1 (signs, (O, 0)).** L_(O, 0) has sixteen 4 x 4 blocks, every entry +-1. The block on c + V0 equals B_c entry
  for entry. The block on 32 + c + V0 has the table s(x_n, a_k), which equals the t < 0 table of the
  [scalar-mutation record](../a5-four-term-block-mutation/README.md): -B_c on a generic coset, -B_c with column 0
  restored on V0, -B_c with the entries k = n restored on a_0 + V0.
- **L2 (signs, (0, O)).** L_(0, O) maps c + V0 to 32 + c + a_0 + V0 by the block -B_c with column 0 restored where
  x_n = 0 (a column negation of B_c by the sign (-1)^[x != 0]), and 32 + c + V0 to c + a_0 + V0 by s(x_n, a_k) with the
  x_n = 0 entries set to -1. On every coset both blocks are +-B_c times diagonal sign matrices on the left and right.
- **L3 (kernel reconstruction, (O, 0) and (0, O)).** Each 64D block has the Gram spectrum of its 32D partner, so
  nullity L_(O, 0) = nullity L_(0, O) = 2 nullity L_O, and an exact kernel basis of every 64D block is the 32D kernel
  basis of its partner under the diagonal sign matrix of L1 or L2. The mechanism is the column-0 orthogonality on V0
  that the scalar-mutation record proved (S G S = G); the prediction extends to every pure two-flat operand of A_5
  (1085), checked as a census.
- **L4 (blocks of (O, +-O)).** The eight term indices a_k and 32 + a_k span V0 + <32>, so L_(O, +-O) has eight
  8 x 8 blocks on the cosets c + V0 + <32>, every entry +-1 (each input meets eight terms with distinct outputs), and
  every Gram entry is an even integer. No prediction is made for their nullity: it is the outcome the record reports,
  for B12, C8 and the 1085-operand census, with the count of operands on which (O, O) and (O, -O) differ.
- **L5 (integer parity).** The fold F has index 2^16 in Z^32 and 2^32 in Z^64 (det F = (-2)^n on Z^n x Z^n), and
  its image is the set of pairs of equal parity. For (O, +-O), the folded operator F L F^(-1) is an integer matrix on
  the image lattice only when its entries are even where the halves meet; the record reports whether F L F^(-1)
  is integral and whether it splits into two 32D operators on u + v and u - v. Predicted: it does not split, since the
  high blocks carry s(x, a) (right multiplication) where the low blocks carry s(a, x).
- **L6 (controls).** A copy of `cd_sign` with one table entry negated (s(1, 2) at 32D) fails L1 on the coset that
  meets it; a lift with one term coefficient set to 2 fails the +-1 entry check of L1 and L4.

## Not in scope

- The star-lattice boundary symmetry of order 672 at n = 32 and 64 is already retained
  ([cd-star-lattice-tower](../../notes/topics/cd-star-lattice-tower.md)); this record does not recompute it.
- The compiled-cost comparison of folded and unfolded controlled operators (the second half of MATH-332) is not
  started here: its toy cases are not defined in any retained record.
- No QPU run, and no claim about post-quantum cryptography.

## Outcome of the first run, and two checks added before their own run

The first run (7.5 s) held L1 to L6 on B12, C8 and all 1085 operands. The nullity of (O, +-O), left open under L4,
was twice the 32D nullity on every operand, and (O, O) and (O, -O) agreed. Review then found that three of the checks
cannot fail: the even Gram entries (a sum of eight +-1 products), the fold determinant, and the integrality of
F L F^(-1). The record now labels them identities. The two checks below are written 2026-12-06T04:32Z,
before their run.

- **L7 (parity of the folded kernel).** Let K be the integer kernel lattice of a lift, of rank r. F K has index
  [sat(F K) : F K] in its saturation, a power of 2 at most 2^r. Prediction for (O, O) and (O, -O): the index is 2^r,
  because every kernel vector has the form (u, D u) with D a diagonal sign matrix, so F maps it to twice a primitive
  vector. For (O, 0) and (0, O), no prediction is made; the index is an outcome. Counts against: an index below 2^r
  for (O, +-O) on any operand.
- **L8 (the 8 x 8 blocks as doubled 32D blocks).** Each 8 x 8 block of (O, +-O) on c + V0 + <32> has Gram eigenvalues
  2 mu, each with twice the multiplicity of the eigenvalue mu of its 32D partner B_c, so that char(M^T M)(lambda) =
  (16 char(B_c^T B_c)(lambda / 2))^2. Counts against: any block whose characteristic polynomial differs.

## Outcome of L7 and L8 (run after the record above)

- **L8 held** on all 1085 operands: every 8 x 8 block of (O, O) and (O, -O) has Gram characteristic polynomial
  (16 char(B_c^T B_c)(lambda / 2))^2.
- **L7 failed.** On every lift and every operand, [sat(F K) : F K] = 2^(r/2), not 2^r: 2^12 for B12 (r = 24), 2^8 for
  C8 (r = 16), and 2^4, 2^8 and 2^12 at r = 8, 16 and 24 in the census. The (u, D u) form that the prediction assumed
  does not describe the integer kernel. The observed index matches the fold's own index 2^(n/2) on Z^n, applied to a
  kernel of rank r. That reading is a hypothesis: a kernel of the form K_1 (+) K_1, folded, keeps the pairs (a, b) with
  a = b modulo 2 K_1. The record does not check that form.

## L9, added after review, before its run (2026-12-06T04:54Z)

- **L9 (one kernel for the four lifts).** The agy red team conjectured that the four lifts share one kernel:
  ker L_(O, 0) = ker L_(0, O) = ker L_(O, O) = ker L_(O, -O) as rational subspaces of Q^64, on every pure two-flat
  operand. Prediction: holds on all 1085. With equal nullities (L3, L4), the check is containment of the (O, 0) kernel
  basis in the other three kernels. Counts against: one operand where L_(0, O), L_(O, O) or L_(O, -O) moves a kernel
  vector of L_(O, 0).

Outcome: L9 held on all 1085 operands, B12 and C8 included.

After the L9 outcome, review (the Advisor) derived the L7 index from L3 and L9: the kernel is K_1 (+) D K_1 on
matched coordinates with D = I modulo 2, so the folded index is |K_1 / 2 K_1| = 2^(r/2). The record's README holds the
derivation; L7's prediction stays as written and failed.
