# Brief of the first round (agy Flash red team)

Scrubbed copy: local paths are repository-relative, and the paths of the shared instruction files are named by role.

# Brief: gororoba-quantum PR 1057, a5-scalar-mutation (head cb2387c73)

Read first: the workspace `AGENTS.md`, then the sections "Comments, commits and pull-request detail" and "Reviews and merges detail" of the workspace reference, then AGENTS.md. Work read-only: change no file except your report; never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents. This host runs no builds, Lean, Python batches or test suites (owner rule): read and reason; where a check needs computation, write the exact command and the output that would confirm or refute the claim, and the orchestrator runs it on the compute host.

Material: worktree the gororoba-quantum worktree on branch a5-scalar-mutation; `git diff origin/main...HEAD` there. Files: scripts/a5_scalar_mutation.py, docs/evidence/a5-scalar-mutation/{README.md,predictions.md,result.json}, tests/gororoba_quantum/test_a5_scalar_mutation.py, ci/gates.json (two entries), docs/README.md (one map row), docs/evidence/a5-exceptional-fibers/ledger.tsv (rows A5-684 to A5-688). The algebra authority is gororoba_quantum/cd_core.py.

Role: red-teamer. Try to break each claim: construct counterexamples, find hidden assumptions, and attack the controls; a claim you cannot break is reported as such with what you tried.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. For t != 0 and real x, y in A_5, x *_t y = (xy + yx)/2 + t (xy - yx)/2 vanishes exactly when xy = 0, so left and right kernels are equal subspaces. Status: proved (README statement 1) and computed on 23 operands at t = 1/2, 2, -3. Falsifier: an operand and t with a different kernel, or a gap in the proof (skewness of pure multiplication, purity of zero-product factors).
2. For pure x over any field with 2 invertible, ker L^(t)_x = D_t ker L_x (D_t scales the real coordinate by t); over Q(i), e_1 + i e_2 keeps complex nullity 16 with a moving kernel, and 1 + i e_1 has complex nullity 16 at t = 1 and 1 at t = 1/2, 2, -3. Status: proved (statement 2) and computed. Falsifier: a pure x violating the D_t rule; a wrong eigenvalue argument for 1 + i e_1.
3. Kernel compressions scale: K^T L^(t)_w K = t K^T L_w K for pure w and a frame K of a real kernel; commutant dimensions 4, 2, 1 at the H, C, R W8 points stay fixed. Status: proved and computed. Falsifier: a pure w or point where scaling fails.
4. B_s and B_t are isomorphic exactly when s^2 = t^2 (trace((L_u)^2) = -(2 + 30 t^2) B(u, u) for pure u; conjugation maps B_t to B_(-t)). Status: proved (statement 4), with the isomorphism-preserves-re-and-B step argued in prose. Falsifier: a gap in that step.
5. Record and code quality: --check reproduces result.json byte for byte; each self-test control fails on its mutant; validate() rejects wrong records; predictions M1 to M6 were written before the first run and M7, M8 after it, as predictions.md states. Falsifier: a control that cannot fail, a validate gap, a misleading statement in README or ledger.

## Questions to answer

- Do the README's claims of mutation-invariance for existing records (type rule of statement 24, sp(2) closure, kernel bundles) follow, or do any of those records use more than projectors and compressions?
- The hypothesis that finite-field fiber computations at p = 32009, 32029 separate the B_t: is the mechanism right, and what is the cheapest decisive mod-p check?
- Conjecture where nothing is posited: other comparison families with the same real annihilator geometry (isotopes, twisted products), each with a falsifier and the cheapest test.
- Defects: code, claims, records, with file:line.

Report ranked by consequence, each item tied to a file:line, a command with its expected output, or a theorem name, and marked proved, computed, measured or hypothesis. Print it as your answer, under 200 lines.
