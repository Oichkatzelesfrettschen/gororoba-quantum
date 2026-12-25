# Predictions: kernels of null operands of the Cayley-Dickson algebras

Written on 2026-12-24, before the draw of the seeds and before the first run of
`scripts/cd_null_operand_kernels.py`. An exploratory run preceded this file: with a literal seed at the single prime
32009 it read left nullity 4, 4, 2, 2 at dimensions 8, 16, 32, 64, on 40, 40, 40 and 12 random operands of each kind.
Those values are the reason for P1 and are no evidence for it; P1 uses fresh seeds and adds a prime and a level.

Notation: A_n has dimension D = 2^n and the product of `gororoba_quantum/cd_core.py`, x* is the conjugate of x,
N(x) the sum of the squared coordinates, h = 2^(n-1) and e_h the newest doubling unit. A null operand is a nonzero x
with N(x) = 0 over a field that holds a square root of -1. By A5-661 the null lines with Re(x) != 0 are those of the
idempotents other than 0 and 1, and the others are the lines of square-zero elements.

| Id | Prediction | What counts against it |
|---|---|---|
| P1 | The left nullity of a random idempotent and of a random square-zero element is 4, 4, 2, 2, 2 at n = 3 to 7, modulo 32009 and 65521, on every draw | a draw with a smaller nullity at any level, or a mode other than the stated value; a rare larger value is a point of the jump locus and is reported |
| P2 | x (x* e_h) = N(x) e_h at every x and every n >= 1, checked on the polarized identity at every basis pair for n = 1 to 8 | one failing pair |
| P3 | For a nonzero real pure w with r^2 = N(w), the kernel of r i + L_w over C has half the dimension of the eigenspace of L_w^T L_w for the eigenvalue N(w): the nullities at the six four-unit elements of `eigenvalue_one_dimension_checks.py` are 2, 4, 6, 8, 12 and 16 | any other value |
| P4 | Integer elements of A_6 and A_7 whose eigenspace of eigenvalue N(w) has dimension exactly 4 exist in the family (m a, b), a a witness of the level below and b a basis unit, for some m <= 8 | no such element in the family; the existence proof would then need another b |
| P5 | One flipped sign, s(1, 2), breaks P2 at n = 3 | P2 holds on the mutant |

The written argument for the generic value at every n >= 5 enters the README with the record. It rests on P4 at n = 5
alone, where the element e_1 + e_2 + e_12 + e_25 is already certified.
