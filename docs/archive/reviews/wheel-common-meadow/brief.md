# Brief: the map from the wheel of Q to its common meadow, and the corrected note on wheel elimination

Read first the repository's AGENTS.md. Work read-only: change no file except your report, commit nothing, start no
job and spawn no subagent. Keep each computation under one minute.

Material: branch wheel-algebra/common-meadow-collapse, `git diff origin/main...HEAD` (two files:
gororoba_quantum/wheel_algebra.py and docs/notes/wheels-carlstrom.md). The self-test is
`python3 -W error gororoba_quantum/wheel_algebra.py --self-test`.

Definitions. The wheel of Q has the finite elements, infinity = (1, 0) = /0 and bottom = (0, 0) = 0/0. The common
meadow of Q adds one error a to Q with 0^-1 = a^-1 = a, and a absorbs + and *. The map c keeps finite elements and
sends infinity and bottom to a.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. c preserves + and *, and fails for the reciprocal exactly at infinity. Status: proved in one line in the docstring,
   checked on a 7-element sample. Falsifier: a pair where + or * is not preserved, or another element where c(/x)
   differs from c(x)^-1.
2. For every square rational A and right side b, c(solve(A, b)) = meadow_solve(A, b). Status: proved by the argument
   "once a zero pivot appears, every reciprocal of a non-finite element multiplies a non-finite operand", checked on
   35370 systems with n at most 3. Falsifier: a system of any size where the two differ, or a step of `solve` at which
   the reciprocal of a non-finite element multiplies a finite operand. Trace both the elimination and the back
   substitution, including a zero pivot at the last index and at the first.
3. The self-test can fail: meadow_solve with 0^-1 = 0 disagrees on 21870 of the 35370 systems. Status: measured.
   Falsifier: a wrong meadow_solve or a wrong map that the new checks accept.
4. The note's three statements on the kinds of the output (finite exactly when every leading principal minor is nonzero;
   the positive semidefinite split at k < n - 1 and k = n - 1) agree with the module docstring and are true.
   Falsifier: a counterexample, or a sentence that says more than the docstring.
5. The note describes its sources correctly: Darve arXiv:2601.07791v1 Proposition 1.5; Dias, Dinis, Macías Marques and
   Rebelo arXiv:2612.06058v1 Remark 4.3 and Example 4.4; Bergstra and Ponse arXiv:1406.6878v4 on wheels; Bergstra and
   Tucker 2021 Theorem 1. Falsifier: a statement the source does not make. Mark this undecided where you cannot open
   the source.
6. The note's TESS paragraph is true of the tree: matched_patch solves no linear system, and the vendored TGLC fit
   calls gelsy. Falsifier: a code line that says otherwise.

## Questions

- Is any sentence of the diff stronger than its support, or ambiguous to a cold reader?
- Does the prior-work paragraph overstate novelty?

Report findings ranked by consequence, each with a file and line, a command with its output, or a derivation, and a
verdict (confirmed, falsified, undecided) for each claim.
