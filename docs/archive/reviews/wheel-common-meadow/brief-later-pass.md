# Brief, later pass: the zero-pivot split for every square matrix

Read the repository's AGENTS.md first. Work read-only: change no file except your report, commit nothing, start no job,
spawn no subagent. Each computation stays under one minute.

Material: `git diff $(git merge-base origin/main HEAD)...HEAD`, two files: gororoba_quantum/wheel_algebra.py (module
docstring, meadow_solve, to_meadow, kind_theorem_failures, kind_theorem_matrices, self_test) and
docs/notes/wheels-carlstrom.md ("Use in this repository" to the end).

Resolved by the first pass, for context: the note names the symmetric case where it needs it; a wrong value for the
inverse of the error a cannot reach an output, which is claim 3 itself; "a non-finite output implies det = 0" was
refuted by [[0, 1], [1, 0]].

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. For every square rational A whose first vanishing leading principal minor has pivot index k < n - 1, solve(A, b) is
   bottom in every component for every b. Support: the docstring's argument that the last component is a non-finite
   total times the reciprocal of a non-finite pivot. Falsifier: a matrix with an infinite or finite component there.
2. For k = n - 1 the system is consistent exactly when the reduced last right side is 0; consistent gives all bottom,
   inconsistent gives infinity last and no finite component. So infinity certifies inconsistency for every square A.
   Falsifier: a consistent system with an infinite component, or an inconsistent k = n - 1 system without one.
3. c(solve(A, b)) = meadow_solve(A, b), with the reworded reason "a pivot is non-finite only below the first zero pivot,
   where the entries and right sides that its reciprocal multiplies are non-finite too". Falsifier: a finite operand
   meeting the reciprocal of a non-finite pivot, in elimination or back substitution.
4. The kind check asserts each statement on every matrix it reads, and its positive semidefinite clause (an invertible
   one has no zero leading minor) is right. Falsifier: a wrong wheel or a wrong statement that the check accepts.
   Measured: a wheel with /infinity = infinity fails 3186 systems, a meadow with 0^-1 = 0 fails 33642 of 52488.
5. Every sentence of the docstring and the note is no stronger than its support. Falsifier: quote the sentence.

Report a verdict (confirmed, falsified, undecided) for each claim, then findings ranked by consequence, each with a file
and line, a command with its output, or a derivation.
