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
- `python3 gororoba_quantum/wheel_algebra.py --exhaustive` holds on 546480 systems: 20294 matrices, every 3 x 3 matrix
  over {-1, 0, 1} among them, with every right side over {-1, 0, 1}. The first run of the general split wrote its
  prediction before it ran (2026-12-22 UTC); no system failed.

## Last readers

The Advisor read 2d4f97faf with every disposition above, traced the split against `solve` and upheld each
disposition.

| Finding | Disposition |
|---|---|
| Advisor 1: check the hosted lanes and the source verifier on the note | Boundary: no hosted lane runs `docs/verify_sources.py`, which asks a note for local links alone; it fails on main at a TESS link outside this change |
| Advisor 2: links in the copied reports resolve against the record directory | Fixed in the commit that files this table, in the report of `wheel-elimination-kinds` too |
| Advisor 3: the exhaustive run stood in an unretained script | Fixed in 151400fd9: `--exhaustive` |
| Advisor 4: other records may restate the withdrawn sentence | Fixed in 151400fd9: `docs/evidence/lsq_conditioning/README.md` and `docs/evidence/wheel_zero_divisors/README.md` |
| Advisor 5: the tier line and this section | Fixed in the pull-request text and here |

The hosted Codex round reads the head that files this table; its result stands on the pull request.
