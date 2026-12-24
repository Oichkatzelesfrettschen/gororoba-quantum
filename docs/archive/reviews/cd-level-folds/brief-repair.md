# Brief: second short read of gororoba-quantum PR 1321 after its repairs

Read first: the workspace root AGENTS.md (the workspace guide), then gororoba-infrastructure workspace/reference.md sections "Comments, commits and pull-request detail" and "Reviews and merges detail", then the repository AGENTS.md named below. Work read-only: change no file; never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents. This host takes no jobs: limit yourself to reading (ls, cat, rg, git log, git diff, git show, command -v); run no build, test, cargo or Python.

Material: the final files in the gororoba-quantum worktree of branch cd-levels-folds: gororoba_quantum/cd_level_folds.py and tests/test_cd_level_folds.py (read the files directly; git may be unavailable to you). Earlier readers reviewed a version with seeded random corpora; the repairs replaced them with enumerated corpora, added an int-or-Fraction check, a dimension check on orthogonality_mutant, zero operands in every corpus, and a docstring rule for when finite-field composition algebras split.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. The test file takes no random seed, and every comparison of folded and generic nullity runs through parallel.ordered_map with module-level functions. Falsifier: a seed, or a pooled callable that is not picklable.
2. The index arithmetic of test_folded_nullity_equals_the_exact_rank_at_sixteen is right: pairs[: len(two)] is the support-two block (84 at nullity 4), pairs[-1 - len(CONSTRUCTED) : -1] is the constructed block, and pairs[-1] is the zero operand with (16, 16). Falsifier: an off-by-one.
3. The mutant test can fail: on the 882 pure pairs at least one operand has a mutant answer different from the exact rank. Falsifier: a proof that orthogonality holds on every pure pair (it does not when the two halves share a coordinate index).
4. The docstring split rule is correct: over F_q, q odd, the quaternion and octonion algebras of the Cayley-Dickson tower with all structure constants -1 are split; the dimension-2 algebra F_q[t]/(t^2+1) is split exactly when -1 is a square in F_q. Falsifier: a counterexample, or a reason the tower's algebras differ from the standard ones.
5. _rational refuses bool and float coordinates and every dimension outside 1, 2, 4, 8, 16. Falsifier: an input that passes.

Report ranked by consequence, each finding tied to a file:line, marked proved, computed or hypothesis. Print it as your answer, under 60 lines.
