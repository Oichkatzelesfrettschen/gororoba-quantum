# Four-term A_5 blocks lifted to A_6: signs, kernels and the fold at 64D

`result.json` is the output of [`scripts/a5_four_term_64d_lift.py`](../../../scripts/a5_four_term_64d_lift.py) `--out`.
[predictions.md](predictions.md) holds L1 to L6, committed before the first run (58f3f900b). The record answers the
exact half of pool row MATH-332. The fixtures that row first named (a retained 64D lift, a B12/C8 nullity record and a
fold-index record) were not found, so this record rebuilds the 64D side from `gororoba_quantum/cd_core.py`.

It extends [the four-term block record](../a5-four-term-block-mutation/README.md), whose operands B12 = e1 + e10 +
e20 + e31 and C8 = e1 + e8 + e18 + e27 split L_O at 32D into eight signed 4 x 4 blocks.

## Findings-ledger row

- A5-754: the four-term blocks of every pure two-flat operand O of A_5 survive at A_6 with their signs and kernels.
  - L_(O, 0) and L_(0, O) split into sixteen 4 x 4 blocks of +-1 entries, each a row- and column-signed copy of its
    32D partner.
  - L_(O, O) and L_(O, -O) split into eight 8 x 8 blocks of +-1 entries with even Gram matrices.
  - All four lifts have nullity twice that of L_O: 24 for B12 and 16 for C8.

## What the record establishes

Products are exact (cd_core.left_mult_matrix_exact at 64D). Ranks, kernels and characteristic polynomials are exact
integer computations (python-flint). The predicted tables come from cd_core.cd_sign at 32D alone.

- **L1, (O, 0), held.** The block on c + V0 equals B_c, and the block on 32 + c + V0 is the table s(x, a) of right
  multiplication. That is the t < 0 table of the four-term block record.
- **L2, (0, O), held.** The blocks are the predicted tables. Each is +-B_c up to diagonal row and column signs.
- **L3, kernels, held.** Every 64D block of (O, 0) and (0, O) has the Gram characteristic polynomial of its 32D
  partner. The 32D kernel basis, under the block's column signs, is a kernel basis of the 64D block. Hence nullity
  L_(O, 0) = nullity L_(0, O) = 2 nullity L_O.
- **L4, (O, +-O).** The predicted shape held: eight 8 x 8 blocks on c + V0 + <32>, entries +-1, even Gram entries.
  The nullity, left open in the predictions, is twice the 32D nullity on every operand. Each 8 x 8 block has the summed
  nullity of its two 4 x 4 partners, and (O, O) and (O, -O) agree on every operand. No mechanism for this is derived
  here; one hypothesis is that each 8 x 8 block is signed-equivalent to diag(B_c, B_c).
- **L5, fold, held.** The fold F(u, v) = (u + v, u - v) has determinant 2^16 on Z^32 and 2^32 on Z^64, so its image,
  the pairs of equal parity, has index 2^16 and 2^32. F L F^(-1) is an integer matrix for both (O, O) and (O, -O). As
  predicted, it does not split into operators on u + v and u - v, since the high half carries right-multiplication
  signs.
- **Census (1085 pure two-flat operands of A_5).** L1 to L5 hold on all 1085. Their 32D nullities are 0, 4, 8 and 12
  on 329, 168, 294 and 294 operands, and every lift doubles them.
- **L6, controls.** A prediction built from a copy of cd_sign with s(1, 2) negated fails L1 on B12. A lift with one
  coefficient 2 leaves the +-1 entries.

## Scope

- The record covers four lifts, (O, 0), (0, O), (O, O) and (O, -O), of every pure two-flat operand with all
  coefficients +1. It tests no other lift or coefficient pattern, and no level above 64D.
- The star-lattice boundary symmetry of order 672 at 32D and 64D is already retained in
  [cd-star-lattice-tower](../../notes/topics/cd-star-lattice-tower.md) and is not recomputed here.
- The compiled-cost comparison of folded and unfolded controlled operators, the second half of MATH-332, is not part of
  this record. No QPU run was made, and the record makes no claim about post-quantum cryptography.

## Reproduce

On a compute host (not the build host), from the repository root:

```sh
GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 "$PYTHON" -B -W error scripts/a5_four_term_64d_lift.py --check docs/evidence/a5-four-term-64d-lift/result.json
GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 "$PYTHON" -B -W error scripts/a5_four_term_64d_lift.py --self-test
```

The first run took 7.5 s of wall time at 170 MB resident on the compute workstation.
