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
  the grid, the 15 retained members included. On the input-0 coset of every pure two-flat operand of A_5 the cocycle-free
  arm C keeps its law at t < 0, and so does every arm when the top Gram eigenvalue is simple (630 of 1085 operands).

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
  - On term cosets at t < 0 the matrix is -S_r B, with row 0 restored, which keeps each bin's modulus and the Gram
    matrix.
  - On input-0 cosets at t < 0 the matrix is B' = -B S, with column 0 restored. Its Gram matrix is S G S with
    G = B^T B.
  - The prediction that the cocycle-free arm C moves there failed.
- **Why nothing moves on the input-0 coset.** Column 0 of B is the image of e_0 = 1, the four terms with sign +1. Column
  n carries the signs of e_(a_k) e_x for the input x = x_n of V0, and x pairs each term a_k with the term a_k XOR x.
  Right multiplication by a pure unit is skew, so sign(e_a e_x) = -sign(e_(a XOR x) e_x), and the entries of column n
  that meet column 0 cancel in pairs. So column 0 is orthogonal to the other columns, G = B^T B = diag(4, G_3), and the
  B_t design's Gram matrix S G S equals G. Both designs therefore feed each arm the same input psi, and the B_t circuit
  applies B' = -B S to it, so an arm keeps its law exactly when S psi = +-psi.
  - **For every operand.** E0, E1, C and the kernel arms D and D2 keep their laws. C's table and input are the same in
    both designs, and the kernel of G lies in slots 1 to 3.
  - **With a simple top eigenvalue.** The top vector is e_0 or lies in slots 1 to 3, so T, F and N keep their laws too.
    On B12 c0 and C8 c0 the integer spectrum is (0, 4, 4, 8) and the top vector has component 0 equal to 0.
  - **Census.** The record checks this on every pure two-flat operand of A_5 (1085 operands), on its input-0 coset at
    t = -1. Column 0 is orthogonal and S G S = G on all 1085. On the 630 operands with a simple top, no arm moves.
  - **Degenerate tops.** On the 455 operands with a degenerate top (G = 4 I), every unit vector is a top vector, and
    `pft.top_vector` returns the eigensolver's choice. The record's probe input (1, 1, 0, 0)/sqrt(2), which S does not
    fix, moves on all 455 (a recorded outcome). No arm moved there in the run, but that is a property of the basis the
    eigensolver returns, not of the algebra.
  - **Which t the census covers.** The table depends on t only through sign(t), by the signed-monomial form of A5-726,
    so t = -1 stands for every t < 0.
  - **Red-team item 9.** Item 9 expected arm C to move on an input-0 coset. C keeps its law on every pure two-flat
    operand.
- **Slot-0 detector.** On every block, C moves under a negated selector-slot-0 component of its input exactly when that
  component is nonzero, which holds on 12 of the 16 blocks. So arm C detects a negation of slot 0 wherever the input has
  weight there. Slot 0 is e_0 only on the input-0 coset. B12 c3 and C8 c3 also have a column 0 orthogonal to the others
  and a zero slot-0 component; the record requires this.
- **F6 (failed, recorded).** Reusing the A_5 top vector as the T input of the B_t design moves nothing, since that
  vector is the B_t design's own top vector.
- **F4.** The 15 `ftb_*` members of results/live/2026-11-07T042521.359670Z (ibm_fez) and 2026-11-07T042346.084449Z
  (ibm_kingston) reproduce their recorded ideals at 1e-12, and their blocks B12 c2 and C8 c5 are generic. The ideal laws
  behind hardware row A5-199 (the IBM four-term blocks) are therefore the laws of every B_t of the grid. A5-199 itself,
  a comparison of counts, is unchanged.

## Scope

- The grid statement covers the two operands of `pft.OPERANDS` and seven values of t. The input-0 statement covers
  every pure two-flat operand of A_5 at t < 0, for T, F and N only where the top eigenvalue is simple.
- The record compares ideal laws. Neither the hardware counts nor the compiled `isa.qpy` regions of the 15 `ftb_*`
  members are re-read; the SELECT record's compiled check (P10) left those members out.

## Reproduce

On a compute host (not the build host), from the repository root:

```sh
GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 "$PYTHON" -B -W error scripts/a5_four_term_block_mutation.py --check docs/evidence/a5-four-term-block-mutation/result.json
GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 "$PYTHON" -B -W error scripts/a5_four_term_block_mutation.py --self-test
GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 "$PYTHON" -B -W error -O scripts/a5_four_term_block_mutation.py --self-test
```

The run after review took 26 s of wall time (262 CPU s, the census most of it) at 190 MB resident on the compute
workstation.
