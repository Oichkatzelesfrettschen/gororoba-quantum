# Brief: gororoba-quantum PR 1083, exact derivations through D = 32 and the H3 Jordan identity (head 67e73dac5)

Read first: AGENTS.md of this repository, then the sections "Comments, commits and pull-request detail" and "Reviews and merges detail" of gororoba-infrastructure/workspace/reference.md. Work read-only: change no file except your report; never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents. This host runs no builds, Python batches or test suites (owner rule): read and reason; where a check needs computation, write the exact command and the output that would confirm or refute the claim.

Material: worktree worktrees/gororoba-quantum/cd-derivations-jordan on branch cd-derivations-jordan; `git diff origin/main...HEAD`. Files: docs/evidence/cd-derivations-jordan/cd_derivations_jordan.py, result.json, README.md; docs/notes/packages/adjacent-algebras.md (three edits).

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. `derivation_dimension` builds the linear system d(xy) = d(x)y + x d(y) correctly from cd_core.cd_sign (index conventions of e_k e_b and e_a e_k), and its GF(p) nullity equals the derivation dimension or bounds it from above. Falsifier: an index or sign error, or a GF(p) dimension below the rational one.
2. "The octonion derivations g2 extend to every D >= 8 (Schafer 1954)" gives the lower bound 14. Falsifier: the citation does not state it, or the extension fails for this construction's convention.
3. `identity_holds` checks the Jordan identity of H_3(A) with X o Y = XY + YX exactly, and the family's D <= 8 passes and D = 16 failures are what the README says. Falsifier: a product or conjugation error that the self-test misses, or a family too small to mean what the README claims.
4. The self-test's mutant (flipping e_1 e_2 at D = 8) is a valid control. Falsifier: the mutant breaks the identity for a reason unrelated to alternativity.
5. The adjacent-algebras.md edits (D = 32 derivations; anticommutator identity pointer to gororoba-math; no sedenion row of the magic square) state no more than the record and the cited Lean theorem show.

Report ranked by consequence, each item tied to a file:line, marked proved, computed, measured or hypothesis. Print it as your answer, under 150 lines.
