# Four-term A_5 blocks lifted to A_6: signs, kernels and the fold at 64D

`result.json` is the output of [`scripts/a5_four_term_64d_lift.py`](../../../scripts/a5_four_term_64d_lift.py) `--out`.
[predictions.md](predictions.md) holds L1 to L6, committed before the first run (58f3f900b), and L7 and L8, committed
before their run (3c021bc78), and L9 after review, before its run (95dfe7971), with the outcomes. The record answers the
exact half of pool row MATH-332. The fixtures that row first named (a retained 64D lift, a B12/C8 nullity record and a
fold-index record) were not found, so this record rebuilds the 64D side from `gororoba_quantum/cd_core.py`.

It extends [the four-term block record](../a5-four-term-block-mutation/README.md), whose operands B12 = e1 + e10 +
e20 + e31 and C8 = e1 + e8 + e18 + e27 split L_O at 32D into eight signed 4 x 4 blocks.

## Findings-ledger row

- A5-754: the four-term blocks of every pure two-flat operand O of A_5 survive at A_6 with their signs and kernels on
  the lifts (O, 0) and (0, O).
  - Each lift splits into sixteen 4 x 4 blocks of +-1 entries, each a row- and column-signed copy of its 32D partner,
    with the partner's kernel under the column signs.
  - On (O, O) and (O, -O), each 8 x 8 block has the 32D partner's Gram spectrum doubled in value and multiplicity.
  - All four lifts have nullity twice that of L_O: 24 for B12 and 16 for C8.
  - The four lifts share one kernel, and the fold F(u, v) = (u + v, u - v) maps that integer kernel of rank r onto a
    sublattice of index 2^(r/2) in its saturation.

## What the record establishes

Products are exact (cd_core.left_mult_matrix_exact at 64D). Ranks, kernels and characteristic polynomials are exact
integer computations (python-flint). The predicted tables come from cd_core.cd_sign at 32D alone.

- **L1, (O, 0), held.** The block on c + V0 equals B_c, and the block on 32 + c + V0 is the table s(x, a) of right
  multiplication. That is the t < 0 table of the four-term block record.
- **L2, (0, O), held.** The blocks are the predicted tables. Each is +-B_c up to diagonal row and column signs.
- **L3, kernels, held.** The [A_5 to A_6 stabilizer record](../a5-a6-stabilizer/README.md) reads the doubling
  identity for the nullity of a real doubling (y, 0). Here, every 64D block of (O, 0) and (0, O) has the Gram characteristic polynomial of its 32D
  partner. The 32D kernel basis, under the block's column signs, is a kernel basis of the 64D block. Hence nullity
  L_(O, 0) = nullity L_(0, O) = 2 nullity L_O.
- **L4, (O, +-O).** The predicted shape held: eight 8 x 8 blocks on c + V0 + <32> with +-1 entries. The even Gram
  entries are an identity, a sum of eight +-1 products. The nullity, which the predictions left open, is twice the 32D
  nullity on every operand, and (O, O) and (O, -O) agree.
- **L8, added before its run, held.** Each 8 x 8 block has Gram characteristic polynomial
  (16 char(B_c^T B_c)(lambda / 2))^2: eigenvalues 2 mu, each with twice the multiplicity of mu in its 32D partner. This
  accounts for the doubled nullity. A signed equivalence of each block to diag(B_c, B_c) is consistent with L8 but is
  not checked.
- **L5, fold, held; identities.** The fold has determinant 2^16 on Z^32 and 2^32 on Z^64, so its image, the pairs of
  equal parity, has index 2^16 and 2^32. F L F^(-1) = F L F / 2 is an integer matrix for (O, +-O), because the four
  half-blocks share one +-1 support. Both facts hold by construction. As predicted, F L F^(-1) does not split into
  operators on u + v and u - v, since the high half carries right-multiplication signs.
- **L7, added before its run, failed.** The prediction was that the folded integer kernel F K has index 2^r in its
  saturation for (O, +-O), where r is the kernel rank. The observed index is 2^(r/2) on all four lifts and all 1085
  operands: 2^12 for B12 and 2^8 for C8. This matches the fold's index 2^(n/2) on Z^n, applied to the kernel.
- **L9, added after review, before its run, held.** The four lifts share one kernel: every kernel vector of L_(O, 0)
  lies in the kernels of L_(0, O), L_(O, O) and L_(O, -O), and the nullities are equal. The agy red team proposed it.
  Since L_(O, +-O) = L_(O, 0) +- L_(0, O), its independent content is ker L_(O, 0) in ker L_(0, O); the other two
  containments follow.
- **Why the fold index is 2^(r/2) (inferred from L3 and L9, not a separate computation).** By L3 the kernel of
  L_(O, 0) is the direct product K = K_1 x D K_1, where K_1 is the saturated integer kernel of the 32D blocks on the
  low half and D is the diagonal sign matrix of the high blocks, read on the matched coordinates x and 32 + x; K is
  saturated, since D is unimodular. By L9 the other lifts share it. The saturation S of F K is Z^64 meets F(Q K), so
  F^(-1) S is the set of (a, b) in Q K with a + b and a - b integral. Write a = x / 2 and b = D y / 2 with x, y in
  K_1, which holds because 2a and 2b are integral and K_1 and D K_1 are saturated. Integrality of a - b is then
  x = D y = y modulo 2 Z^32, using D = I modulo 2, and x - y lies in K_1 meet 2 Z^32 = 2 K_1. So F^(-1) S / K is
  {(x, y) in K_1 x K_1 : x = y modulo 2 K_1} / (2 K_1 x 2 K_1), which is isomorphic to K_1 / 2 K_1 of order
  2^(r/2). F is injective, so [S : F K] = [F^(-1) S : K] = 2^(r/2). F K itself is not 2 S: F(v, 0) = (v, v) for v
  in K_1.
- **Census (1085 pure two-flat operands of A_5).** L1 to L6, L8 and L9 hold on all 1085, and L7 fails on every
  operand of nonzero nullity. Their 32D nullities are 0, 4, 8 and 12
  on 329, 168, 294 and 294 operands, and every lift doubles them.
- **L6, controls.** A prediction built from a copy of cd_sign with s(1, 2) negated fails L1 on B12. Lifts (O, 0),
  (O, O) and (O, -O) with one coefficient 2 carry an entry of modulus 2, and a block with one entry doubled is not read
  as a signed copy of its partner.

## Scope

- The record covers four lifts, (O, 0), (0, O), (O, O) and (O, -O), of every pure two-flat operand with all
  coefficients +1. It tests no other lift or coefficient pattern, and no level above 64D.
- The star-lattice boundary symmetry of order 672 at 32D and 64D is already retained in
  [cd-star-lattice-tower](../../notes/topics/cd-star-lattice-tower.md) and is not recomputed here.
- The compiled-cost comparison, the second half of MATH-332, is the exploratory record
  [compiled-cost/](compiled-cost/README.md), narrowed to the 8 x 8 blocks of (O, +-O) of B12 and C8; the bit-5-controlled
  pair of 4 x 4 blocks, the lift (O, 0), is not compiled there, so that half of MATH-332 stays open. No QPU
  run was made, and the record makes no claim about post-quantum cryptography.

## Reproduce

On a compute host (not the build host), from the repository root:

```sh
GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 "$PYTHON" -B -W error scripts/a5_four_term_64d_lift.py --check docs/evidence/a5-four-term-64d-lift/result.json
GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 "$PYTHON" -B -W error scripts/a5_four_term_64d_lift.py --self-test
```

The run with L7 to L9 took 22.6 s of wall time at 172 MB resident on the compute workstation.
