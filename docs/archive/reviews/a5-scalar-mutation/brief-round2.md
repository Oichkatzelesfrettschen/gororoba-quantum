# Brief of the second round (codex and agy Neon, both pull requests)

Scrubbed copy: local paths are repository-relative, and the paths of the shared instruction files are named by role.

# Brief: scalar mutation of A_5 -- gororoba-quantum PR 1057 (head cb2387c73) and gororoba-math PR 160 (head 385034e74)

Read first: the workspace `AGENTS.md`, then the sections "Reviews and merges detail" and "Comments, commits and pull-request detail" of the workspace reference, then AGENTS.md and gororoba-math:AGENTS.md.

Work read-only: change no file except your report (named at the end); never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents. This host runs no jobs: use git, grep, sed and file reads only, and run no Python, lake, lean or other computation. When a claim needs a computation, state the exact command and the output that would refute the claim; the orchestrator runs it on the compute host.

Material:
- gororoba-quantum worktree the gororoba-quantum worktree, branch a5-scalar-mutation; diff with `git -C the gororoba-quantum worktree diff origin/main...HEAD`. Files: docs/evidence/a5-scalar-mutation/{README.md,predictions.md,result.json}, scripts/a5_scalar_mutation.py, tests/gororoba_quantum/test_a5_scalar_mutation.py, rows A5-684..A5-688 of docs/evidence/a5-exceptional-fibers/ledger.tsv, ci/gates.json, docs/README.md.
- gororoba-math worktree the gororoba-math worktree, branch scalar-mutation-annihilators; diff with `git -C the gororoba-math worktree diff origin/main...HEAD`. File: lean/GororobaMath/CayleyDickson/ScalarMutation.lean (420 lines) and its import in lean/GororobaMath.lean.
- Context records: docs/evidence/a5-nullity-transitions/README.md (statements 5 and 24) in the gororoba-quantum worktree; lean/GororobaMath/CayleyDickson/MorenoKernel.lean and TraceForm.lean in the gororoba-math worktree.

Definition: x *_t y = (xy + yx)/2 + t (xy - yx)/2 on A_5 = R^32 with the doubling (a,b)(c,d) = (ac - conj(d) b, da + b conj(c)); B_t = (R^32, *_t). Lean's `mutMul t x y` is twice this product.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. For t != 0 and real x, y: x *_t y = 0 iff xy = 0, so left and right annihilators of B_t equal those of A_5 as subspaces. Status: written proof (README statement 1) plus exact checks on 23 operands at t = 1/2, 2, -3; Lean `Tower.mutMul_eq_zero_iff`. Falsifier: a real pair with xy = 0 and x *_t y != 0 (or the reverse), or a hypothesis of the Lean theorem that is unsatisfiable or that its instance does not discharge.
2. For pure x over any field with 2 invertible, ker L^(t)_x = D_t ker L_x (D_t scales the real coordinate by t); over Q(i), e_1 + i e_2 keeps complex nullity 16 with a moving kernel, and 1 + i e_1 has complex nullity 16 at t = 1 and 1 at t = 1/2, 2, -3. Status: README statement 2, Lean `Tower.mutMul_eq_zero_iff_mul_scaleRe_inv`, record `complex`. Falsifier: an eigenvalue count of L^(t)_(e_1) on the complement of <1, e_1> that differs from +-i t, or a t outside the tested set where the claimed separation fails (consider t = -1).
3. For a frame K of ker L_x (x a real zero divisor) and pure w, K^T L^(t)_w K = t K^T L_w K; therefore commutants and generated Lie and associative algebras of the compression pencils, and so the type rule of nullity-transitions statement 24 and the sp(2) closure of its statement 5, hold in every B_t with t != 0. Status: README statement 3, Lean `Tower.dot_mutMul_of_re_eq_zero`. Falsifier: a pencil construction in the nullity-transitions record that uses something other than K^T L_w K or G^{-1} K^T L_w K with K pure (for example a Schur complement, a frame containing e_0, a complex Pfaffian), to which the scaling argument does not transfer while the README claims it does.
4. B_s is isomorphic to B_t iff s^2 = t^2: conjugation maps B_t onto B_(-t), and an isomorphism fixing 1 preserves re, the norm and trace((L_u)^2) = -(2 + 30 t^2) B(u, u). Status: README statement 4; Lean `Tower.star_mutMul`, `Tower.sum_dot_mutMul_e_self` (Hilbert-Schmidt norm 4 (2 + (2^k - 2) t^2) dot u u), `Tower.sq_eq_sq_of_mutMul_equiv` (char 0, k >= 2). Falsifier: a step where an isomorphism need not preserve re (for example an unproved claim that it fixes 1), or a Lean statement weaker than the docstring and PR body say (e.g. the converse direction is asserted in prose but not proved).
5. The Gram operator of a pure unit in B_t has spectrum {1 twice, t^2 thirty times}; |e_i *_t e_j|^2 = t^2; the real annihilator geometry plus one calibrated Gram trace determine |t|. Status: README statement 4, ledger A5-688. Falsifier: a basis pair where the spectrum differs.
6. Record hygiene: predictions M1..M8 were written before the runs they concern (M6 failed and is kept); --check, --self-test and the five controls each can fail; ledger rows A5-684..A5-688 match the README; the README section "What the program's records determine" claims no more than statements 1 to 4 support. Falsifier: a control that cannot fail, a ledger status stronger than its support, a "proved" row whose proof is only a computation, an overreach in that section.
7. Lean hygiene: no sorry, axiom, native_decide or other trust widening; docstrings state what each theorem proves; license header and comments follow the gororoba-math guide and a scratch path comment rules. Falsifier: a mismatch with file:line.

## Questions to answer

- Which claimed theorem statements in the Lean module are weaker than the README or PR body text describes, and which hypotheses could be dropped (the PR names characteristic zero and the order)?
- Conjecture where nothing is posited: which observables already retained in gororoba-quantum (records under docs/evidence/a5-*) are mutation-invariant and which separate the B_t; name any record that claims to identify the Cayley-Dickson product from data that statement 1 or 3 makes invariant. Each with its falsifier and cheapest test.
- Defects: code, claims and records, with file:line.

Report ranked by consequence, every claim tied to a file:line, a command with its output, or a theorem name, each marked proved, computed, measured or hypothesis. Under 200 lines.

## Red-team pass (agy Neon)


After the review, red-team the same material: try to break the claims rather than audit them. Hunt for a counterexample family beyond scalar mutation that keeps the same real annihilators but changes something the records call invariant; for a reading under which a Lean theorem is vacuous or proves less than its name; for a test or control in scripts/a5_scalar_mutation.py that passes for the wrong reason. Put the red-team findings in a second section of the same report.

Write the report to the ignored review directory.