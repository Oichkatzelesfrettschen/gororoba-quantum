# Brief: gororoba-quantum PR 1326, mod-p split fold at levels 0 to 3

Read first: the workspace guide (workspace/AGENTS.md) (workspace guide), then AGENTS.md and gororoba_quantum/AGENTS.md. Work read-only: change no file; never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents. This host takes no jobs: read only (ls, cat, rg, git log, git diff, git show); run no pytest, build or heavy computation; a hand computation of a small case is fine.

Material: worktree the worktree (branch cd-levels-split-fold), read through `git diff origin/main...HEAD` there. Files: gororoba_quantum/cd_level_folds.py, tests/test_cd_level_folds.py. Helper: gororoba_quantum/cd_core.py (left_mult_matrix_exact, cd_sign). Proof cited: gororoba-math lean/GororobaMath/CayleyDickson/SplitNullCone.lean (theorem two_mul_finrank_ker_mulLeft_of_dot_self_eq_zero: at levels k <= 3 over a field with 2 != 0 and trivial star, a nonzero a with dot k a a = 0 has 2 * finrank ker L_a = 2^k) and AlternativeIdentities.lean (normInv_mul_mul_of_le_three: dot k x x != 0 gives normInv x * (x * y) = y).

## Claims under review (each a claim; justify or falsify)

1. left_nullity_folded_mod_p equals the nullity of L_x over F_p for every vector at dimensions 1, 2, 4, 8 and every odd prime p. Status: follows from the two theorems if cd_core's product is a Cayley-Dickson tower whose norm is sum(x_i^2) with trivial scalar star; tested exhaustively on F_3^4, F_3^8, F_5^2, F_5^4, F_7^2 (hosted tests pending). Falsifier: a vector, by hand, where the fold and the rank differ; or a convention mismatch between cd_core and the Lean tower that changes the norm form.
2. left_nullity_generic_mod_p computes the rank of left_mult_matrix_exact mod p correctly (Fraction entries with denominator 1, int conversion, modular inverse, elimination). Falsifier: an input class where int(entry) or the reduction is wrong.
3. The predicted null-cone counts 33, 2241, 9, 145, 1 (zero included) are the counts of sum of squares = 0 over F_3^4, F_3^8, F_5^2, F_5^4, F_7^2. Falsifier: the quadric count formula misapplied (sum of m+m squares over F_q is hyperbolic iff (-1)^m is a square times the discriminant).
4. The test's third assertion (count of folded == dim//2 among nonzero vectors) is right and not vacuous. Falsifier: an off-by-one from pairs[0] being the zero vector (product(range(p), repeat=dim) starts at all zeros).
5. Input validation: _odd_prime rejects 2, 1, negatives, composites, bools; _residues rejects bool, Fraction, float; dimension 16 refused. Falsifier: an accepted bad input.
6. Repository rules: parallel.py for the CPU-bound loops (tests use ordered_map), no seeds, citation form, ASCII/voice of docstrings. Falsifier: a rule of the AGENTS.md files the diff breaks, with its line.

Report ranked by consequence, each finding with file:line, marked proved, computed or hypothesis. Print it as your answer, under 80 lines.
