# Brief: gororoba-quantum draft PR 1172, the étale chart route for the Iso -> N- fiber-cone clause

Read first: the workspace AGENTS.md, then the sections "Comments, commits and pull-request detail" and "Reviews and merges detail" of the workspace reference (workspace/reference.md), then AGENTS.md. Work read-only: change no file except your report (named at the end); never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents. This host is the owner's build host: run git reads and file reads only, and no Python, Singular, Lean, Rocq or test run. Where a claim needs a computation, state the computation, its cost and the host it fits instead of running it.

Material: worktree the PR worktree on branch iso-nm-fiber-cone-chart-route at head 66d157930; read the change with `git diff origin/main...origin/iso-nm-fiber-cone-chart-route`. The note under review is docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/fiber-cone-chart-route.md. Context: theorem.md beside it (parts L3 to L6, L'1 to L'5, I, B), ../iso-nm-polynomial-chart/README.md and result.json (A5-751), ../iso-lift-column-certificate/README.md (A5-731, A5-733).

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. Phi_H(u, t) = g(u) z_H(t) and Phi_W(u, s) = g(u) z_W(s) are étale at the origin over Q(i). Status: deduction from computed determinants. Support: result.json jacobians.det_header (-2) and det_weight (-4096). Falsifier: a determinant that is not the Jacobian of the map the note names (for example the weight determinant computed with the six tangent vectors and nine normals rather than as d Phi_W), or a zero determinant.
2. Phi_H^* sends the ideal of Y to the extended slice ideal, and the whole ideal I of 10-Pfaffians to I_H O'_H. Status: deduction. Support: L'1 (f_r(g z) = f_r(z); congruence C(g z) = g C(z) g^T) and Pfaffian Cauchy-Binet in both directions with g(u)^-1 polynomial. Falsifier: an ideal inclusion that holds in one direction only, or a 10-Pfaffian ideal that changes under the congruence.
3. Flat local base change gives F(I) = F(I O'_H) and F(I_H) = F(I_H O'_H) degree by degree, and the retraction u -> 0 inverts the second on classes, so restriction induces F(I) -> F(I_H) and F(I) -> F(I_W) isomorphisms. Status: deduction. Support: note, Route step 3. Falsifier: a failure of flatness of O_H -> O'_H (localization of O_H[u] at the origin), a residue-field mismatch, or a retraction that does not carry I_H O'_H onto I_H.
4. The ambient g_j(z) = pf4(N_H(z), q_j) lies in I on all of A^15, with no division by Pf(B_H), and restricts to h_j on the header slice and H_j on the weight slice. Status: deduction from a machine-checked identity. Support: schur_pfaffian_six_pfAdj, gororoba-math lean/GororobaMath/LinearAlgebra/PfaffianAdjugate.lean (sha256 38e84a699418b994e30248d575469e1477aeefe200759f5964ecf2ceed472890 at c490cb756). Falsifier: a hypothesis of that theorem the frame FH does not meet, or a definition of h_j or H_j in theorem.md (Objects) that differs from the restriction of g_j.
5. A5-731 and A5-733 make Lm the unique matrix of the induced map. Status: computed certificates. Falsifier: a gap between the certificate's ring (Q(i)[s1..s9, v], localized) and the local ring O_W of the note.

## Questions to answer

- Sign control: does the route distinguish the map [h_j] -> sum_k Lm[k, j] [PF_(sel k)] from its composite with the degree-sign automorphism of the fiber cone (identity on the graded relations and the projectivization, -1 in degree one)? Name the step that pins the sign and the cheapest exact check (for example g_j(z_W(s)) - H_j(s) = 0 as polynomials, with g_j(z_W(s)) + H_j(s) nonzero in I_W / m I_W).
- Does the note overclaim relative to theorem.md, the ledger rows it cites, or the PR body (gh pr view 1172)?
- Conjecture where nothing is posited: shared structure with the W8 -> N- route; each conjecture with its falsifier and cheapest test.
- Defects: claims, citations and digests, with file:line.

Report ranked by consequence, every claim tied to a file:line, a command with its output, or a theorem name, each marked proved, computed, measured or hypothesis. Print it as your answer; the orchestrator saves it to codex.md, under 150 lines.
