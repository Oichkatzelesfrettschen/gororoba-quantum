# Brief: orientation degree of the right map and a 20-seed sweep (gororoba-quantum PR 1111, head 2d081bfce)

Read first: WORKSPACE/AGENTS.md, then the sections "Comments, commits and pull-request detail" and "Reviews and merges detail" of WORKSPACE/gororoba-infrastructure/workspace/reference.md, then WORKTREE/AGENTS.md. Work read-only: change no file (your report is captured from your output); never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents. You may run git, Singular and the interpreter as `GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 python3 -B`, each computation under 5 minutes, scratch only under /tmp/review-scratch-$USER outside every repository. No random sampling is needed.

Role: red-teamer. Try to break the claims: find an input, control, record or reading under which a stated result holds for the wrong reason, a control passes vacuously, or a count/number in prose disagrees with a record. Prefer one decisive counterexample over many style notes.

Material: worktree WORKTREE, branch right-map-orientation-degree; read the change with `git diff origin/main...HEAD`. Key files: scripts/right_map_orientation_degree.py, scripts/right_kernel_map_routing.py, gororoba_quantum/pathion_kernel_map.py (orientation_signs, _k_matrix), docs/evidence/annihilator-geometry/right-map-orientation-predictions.md and right-map-orientation.json, docs/design/annihilator-geometry-program.md (right-map paragraph), ci/gates.json entries core-right-map-orientation-degree*.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. K_R = C K_L C and C changes only the entry with k = 0, so the right orientation differs from the left one at the single point x = i XOR j. Status: proved (prediction O1) and computed on every pair n = 4..7. Falsifier: a pair that differs elsewhere.
2. For every pair 0 < i < j < 2^n, t = +-1, n = 4..7, the left orientation has odd truth-table weight (F_2 degree n) and the right one degree at most n - 1. Status: computed; the odd weight lacks a proof. Falsifier: one pair with even left weight. Also: can you prove the odd weight?
3. Over transpiler seeds 56793..56812 at level 3 on the retained patch, the right map is lower on all 20 seeds for five operands and one CZ higher on all 20 for e2 + e27. Status: computed (Qiskit 2.6.2). Falsifier: a seed that reverses an ordering, or unpinned nondeterminism.
4. The dropped degree-n phase explains part of the CZ drop. Status: inference. Falsifier: e2 + e27 drops the same phase and routes higher; weigh this.

## Questions to answer

- Defects in code, claims and records, with file:line.
- A proof of claim 2 from Lemma 2 and the sign recursion of docs/evidence/cd-sign-pauli-structure/README.md (S2), or a counterexample at n = 8.

Report ranked by consequence, every claim tied to a file:line, a command with its output, or a theorem name, each marked proved, computed, measured or hypothesis. Print it as your answer, under 150 lines.