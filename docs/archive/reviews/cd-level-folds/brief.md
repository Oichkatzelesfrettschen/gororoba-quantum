# Brief: gororoba-quantum PR 1321, cd_level_folds.py

Read first: the workspace root AGENTS.md (the workspace guide), then gororoba-infrastructure workspace/reference.md sections "Comments, commits and pull-request detail" and "Reviews and merges detail", then the repository AGENTS.md named below. Work read-only: change no file; never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents. This host takes no jobs: limit yourself to reading (ls, cat, rg, git log, git diff, git show, command -v); run no build, test, cargo or Python.

Material: the worktree the gororoba-quantum worktree of branch cd-levels-folds (branch cd-levels-folds), read through `git diff origin/main...HEAD` there (repository guide the gororoba-quantum worktree of branch cd-levels-folds/AGENTS.md). Files: gororoba_quantum/cd_level_folds.py (new), tests/test_cd_level_folds.py (new). It imports gororoba_quantum/cd_core.py (left_mult_matrix_exact) and gororoba_quantum/parallel.py (ordered_map). The Lean theorems cited live in gororoba-math lean/GororobaMath/CayleyDickson/SedenionCriterion.lean.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. left_nullity_folded(x) equals dim - rank(L_x) for every rational operand at dimensions 1, 2, 4, 8, 16, where L_x is cd_core.left_mult_matrix_exact. Status: proved in Lean for the Tower product over an ordered field; computed in the test on 1,083 operands. Falsifier: a rational operand where they differ, or a convention mismatch between cd_core's product (cd_sign) and the Lean Tower that changes the criterion.
2. left_nullity_generic is an exact rational rank. Falsifier: a matrix it ranks wrongly.
3. The test obeys the repository rules: parallel.ordered_map for independent items (its function must pickle), no serial CPU-bound loop over independent items, the require() style, typing that passes strict mypy. Falsifier: a rule of the gororoba-quantum worktree of branch cd-levels-folds/AGENTS.md the files break, with the line.
4. The module docstring cites the proof correctly (theorem names exist in the Lean file, at the names given) and claims nothing beyond the theorems' hypotheses. Falsifier: a name that does not exist, or a claim the hypotheses do not cover.

## Questions
- Defects with file:line.
- Which existing callers (scripts/cd_astro_nulling.py, the A_5 census producers) could use the fold, and what blocks each (digest pins, complex or mod-p scalars).

Report ranked by consequence, every finding tied to a file:line or theorem name and marked proved, computed, measured or hypothesis. Print it as your answer, under 100 lines.
