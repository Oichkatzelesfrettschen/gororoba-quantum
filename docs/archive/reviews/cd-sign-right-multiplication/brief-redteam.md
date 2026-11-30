# Brief: right-multiplication sign columns (S4) and the right kernel map routing (gororoba-quantum PR 1103, head fdf0a48d7)

Read first: WORKSPACE/AGENTS.md, then the sections "Comments, commits and pull-request detail" and "Reviews and merges detail" of WORKSPACE/gororoba-infrastructure/workspace/reference.md, then WORKTREE/AGENTS.md. Work read-only: change no file (your report is captured from your output); never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents. You may run git, Singular and the interpreter as `GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 python3 -B`, each computation under 5 minutes, scratch only under /tmp/review-scratch-$USER outside every repository. No random sampling is needed.

Role: red-teamer. Try to break the claims: find an input, control, record or reading under which a stated result holds for the wrong reason, a control passes vacuously, or a count/number in prose disagrees with a record. Prefer one decisive counterexample over many style notes.

Material: worktree WORKTREE, branch cd-sign-right-multiplication at fdf0a48d7; read the change with `git diff origin/main...HEAD`. Key files: docs/evidence/cd-sign-pauli-structure/README.md (S1, S2, Lemma 2, new S4), right_columns.py, right-columns.json, cd_sign_pauli_structure.py, gororoba_quantum/cd_core.py (cd_sign is the specification), scripts/right_kernel_map_routing.py, docs/evidence/annihilator-geometry/right-map-predictions.md and right-map-routing.json, docs/design/annihilator-geometry-program.md (right-map paragraph), gororoba_quantum/pathion_kernel_map.py and pathion_kernel_map_fusion.py, scripts/coherent_algebra_routing.py, ci/gates.json entries core-cd-sign-right-columns*, core-right-kernel-map-routing, and docs/archive/reviews/cd-sign-right-multiplication/README.md (an earlier Advisor round and its fixes).

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. R_a = -C L_a C for pure imaginary a, C = diag(1,-1,...,-1), as Lemma 2 in matrix form; so ker R_a = C ker L_a and equal nullity. Status: proved (README S4) and computed (0 failures n = 1..8). Falsifier: an (x, q) pair violating it, or a non-pure-imaginary a used anywhere the identity is applied.
2. The column x -> f(x, q) equals c_q + 1 + u_q.x + 1_G(q)(x), G(q) = F(q) symdiff {0, q}; G_3 = {}; G_(m+1)(p) = G_m(p) U (D + G_m(p)) for 0<p<D; G_(m+1)(D) = {}; G_(m+1)(D+p') = F_m(p') U (D + F_m(p')). Status: proved for every n >= 3 (README) and computed n = 3..8. Falsifier: a gap in the proof or a mismatch.
3. Column degrees at level n: n + 4 of degree 1 and 2^(k+1) - 1 of degree k for k = 2..n-2; this count rests on S1 (finite to n = 8). Status: computed n = 3..8. Falsifier: a histogram that disagrees, or prose that claims the count for all n.
4. Every octonion right unit is a signed Pauli; every sedenion right unit is Clifford; the non-Clifford onset is at n = 4 on the left and n = 5 on the right. Status: deduction from 2-3. Falsifier: a sedenion right unit with a cubic phase, or "degree <= 2 implies Clifford" misapplied (check the diagonal-phase convention).
5. Routing: replacing the fused diagonal by the right tables keeps the ideal half-sum equal to the nullity on all six operands (R1) and changes routed CZ counts 89->46, 100->93, 99->100, 104->57, 96->62, 95->82 on the retained Kingston patch, seed 56793, level 3; prediction R2 (lower on every operand) fails at e2+e27. Status: computed; single seed and level. Falsifier: R1 holding vacuously (e.g. the right diagonal never reaching the measured contrast), a template that is not the right map, or a count that depends on unpinned nondeterminism.
6. The XOR layer is unchanged because R_(e_u) and L_(e_u) both send e_x to a multiple of e_(x XOR u); the right orientation diagonal comes from K_R = R_i^T t R_j. Status: deduction. Falsifier: a mismatch between the circuit's unitary on the measured subspace and R_a.

## Questions to answer

- Defects in code, claims and records, with file:line.
- Does the right map measure what the program text says (right kernels = C x left kernels), and does any text conflate the two?
- Conjecture where nothing is posited: a closed form for the column degree distribution for all n, or a link to the associator-phase degree census (docs/evidence/cd-associator-census); falsifier and cheapest test each.

Report ranked by consequence, every claim tied to a file:line, a command with its output, or a theorem name, each marked proved, computed, measured or hypothesis. Print it as your answer, under 150 lines.