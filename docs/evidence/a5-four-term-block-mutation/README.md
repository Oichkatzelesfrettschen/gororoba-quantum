# Four-term coset blocks under the scalar mutations B_t

`result.json` is the output of [`scripts/a5_four_term_block_mutation.py`](../../../scripts/a5_four_term_block_mutation.py)
`--out`. [predictions.md](predictions.md) holds F1 to F6, written before the first run, with their outcome. The
[review record](../../archive/reviews/a5-four-term-block-mutation/README.md) holds the review findings.

The record answers pool row MATH-305, red-team item 9 of
[the SELECT sign-mutation review](../../archive/reviews/a5-select-sign-mutation/README.md). It extends
[the SELECT sign-mutation record](../a5-select-sign-mutation/README.md), which left the 15 `ftb_*` members of the
parallel-coset records out, to the four-term blocks of
[`pathion_four_term_block.py`](../../../gororoba_quantum/pathion_four_term_block.py).

## Findings-ledger row

- A5-737: under the B_t design every arm law of the 16 four-term blocks of B12 and C8 equals its A_5 law at every t of
  the grid. The 15 retained members are included.

## What the record establishes

The products are exact (Fraction, the doubling formula of the SELECT record). The arm laws are float64 statevector
probabilities of the block circuits, compared bin by bin at 1e-9.

- **F5, the sign tables.** For every block and every t, the sign table of e_(a_k) *_t e_(x_n) equals sign(t)^d times
  the A_5 table, with d = 0 exactly when x_n = 0 or x_n = a_k. Each block has one of three kinds:
  - **generic.** The input coset holds neither 0 nor a term (12 blocks). Every entry has d = 1.
  - **input-0.** The coset V0 itself (B12 c0, C8 c0). Column 0 keeps its sign at t < 0.
  - **term.** The support a_0 + V0 (B12 c1, C8 c1). The entries k = n, which form row 0 of every selector block, keep
    their sign at t < 0.
- **F1 to F3, the arm laws.** No arm of any block moves at any t of the grid (t in {1/3, 1/2, 2, 3, -1/2, -1, -3}).
  - At t > 0 the tables equal A_5's. On generic cosets at t < 0 they differ by a global sign.
  - On term cosets at t < 0, row 0 is negated, which keeps each bin's modulus and the Gram matrix.
  - On input-0 cosets at t < 0, column 0 is negated (B' = B S). Each arm input transforms by S, so B' S psi = B psi.
  - The prediction that the cocycle-free arm C moves there failed.
- **Why C does not move.** On an input-0 coset, column 0 of B is the image of e_0 = 1, the four terms themselves. It is
  orthogonal to the other three columns, and the Gram spectrum is (0, 4, 4, 8). So e_0 is an eigenvector of B^T B at 4,
  and the top vector, at 8, has component 0 equal to 0. The negation S fixes the top vector, so C keeps its input.
  - The record checks this orthogonality and the zero component on both input-0 cosets. B12 c3 and C8 c3 share both
    properties.
  - On every block, C moves under a negated component 0 exactly when that component is nonzero; this holds on 12
    blocks. Arm C detects a column-0 negation wherever the top vector has weight on e_0, and no input-0 block of these
    two operands has such weight.
- **F6 (failed, recorded).** Reusing the A_5 top vector as the T input of the B_t design moves nothing, for the same
  reason.
- **F4.** The 15 `ftb_*` members of results/live/2026-11-07T042521.359670Z (ibm_fez) and 2026-11-07T042346.084449Z
  (ibm_kingston) reproduce their recorded ideals at 1e-12. Their blocks B12 c2 and C8 c5 are generic, so the
  hardware rows A5-192 read the same laws under every B_t of the grid.

## Scope

- The statement covers the two operands of `pft.OPERANDS` and the seven grid values. The input-0 mechanism is a fact
  about these blocks' Gram matrices; a two-flat operand whose input-0 top vector has weight on e_0 would move C at
  t < 0.
- The record compares ideal laws only, as the SELECT record does; hardware counts are not re-read.

## Reproduce

On a compute host (not the build host), from the repository root:

```sh
GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 "$PYTHON" -B -W error scripts/a5_four_term_block_mutation.py --check docs/evidence/a5-four-term-block-mutation/result.json
"$PYTHON" -B -W error scripts/a5_four_term_block_mutation.py --self-test
"$PYTHON" -B -W error -O scripts/a5_four_term_block_mutation.py --self-test
```

The run took 22 s of wall time (85 to 128 CPU s) at 190 MB resident on the compute workstation.
