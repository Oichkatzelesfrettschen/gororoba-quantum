# Review record: the zero-pivot split for every square matrix and the common meadow comparison (PR 1353)

Tier T2 (`review_tier.py`: 142 changed lines in two files on the first head). The change compares
`wheel_algebra.solve` with the same elimination over the common meadow of Q, corrects
`docs/notes/wheels-carlstrom.md`, and, after the first pass, states the bottom and infinity split for every square
matrix.

Readers:

- First pass on d2ce5a336, [brief](brief.md): agy on `gemini-4-neon-low` ([report](review-agy.md)) and opencode on
  `opencode/subq-savant-1.4-free` ([report](review-savant.md), [attempts](opencode-attempts.tsv)), whose session
  refused shell execution.
- Later pass on 31cd76861, [brief](brief-later-pass.md): agy on `gemini-4-neon-low`
  ([report](review-agy-later-pass.md)), since the general statement was new.
- The Advisor, then the hosted Codex round, read last; their results stand under "Last readers".

Local links in the reports are made repository-relative. The first agy run exited 5, because another session wrote a
branch tracking entry into the shared Git configuration during the run; the reviewed tree was unchanged.

## First pass

| Finding | Disposition |
|---|---|
| agy 1, Savant claim 5: the four sources could not be opened | Boundary: the session read the cited passages in the copies filed in the documents repositories |
| agy 2: a wrong inverse of the error a passes the self-test | Boundary: that inverse multiplies only a, so its value reaches no output, which is the claim under test |
| agy 3: the note omits "symmetric" beside "positive semidefinite" | Fixed in 31cd76861: the statements drop the condition, and the one that needs it names it |
| agy 3, Savant 2: "gives a partial one" is ambiguous | Fixed in 31cd76861 |
| Savant 1: "bottom and infinity carry no consistency information" is false for infinity | Fixed in 31cd76861: infinity certifies inconsistency for every square matrix. The derivation showed that the split needs no semidefiniteness |
| Savant 1: a non-finite component implies a zero determinant | Refuted: [[0, 1], [1, 0]] has determinant -1 and returns bottom |
| Savant 3: the sentence on non-finite reciprocals skips why the operands are non-finite | Fixed in 31cd76861 |
| Savant 4: Bergstra and Ponse 2015 against arXiv:1406.6878 | Fixed in 31cd76861: the docstring gives both; the chapter appeared in 2015 |
| Savant 5: the self-test does not recompute the count 21870 | Boundary: the count is a mutation measurement; the self-test holds a one-system control |

## Later pass

| Finding | Disposition |
|---|---|
| Claims 1 to 4 (split, certificate, meadow equality, kind check) | Confirmed by derivation and by a replay of both mutation counts |
| 1: a self-test comment still says the kinds carry no consistency information | Fixed in d90afcf1a |
| 2: pivot k is D_(k+1) / D_k when pivots count from 0 and minors from 1 | Fixed in d90afcf1a; the defect entered with PR 1313 |
| 3: only columns k and later become non-finite below the first zero pivot | Fixed in d90afcf1a |

## Measurements

- Self-test: 52488 systems on 1998 matrices, 712 of them nonsymmetric. Mutants: a meadow with 0^-1 = 0 fails 33642
  systems, a wheel with /infinity = infinity fails 3186, the control 0.
- One-off run with the prediction written first (2026-12-22 UTC): every 3 x 3 matrix over {-1, 0, 1} with every right
  side over {-1, 0, 1}. All 361881 systems with a zero leading minor match the split; 46920 of them hold an infinity,
  12922 of the matrices are nonsymmetric and 5528 are invertible. 3000 seeded random matrices of size 4 and 5 (seed
  20261222, 6000 systems) match too.

## Last readers

PENDING
