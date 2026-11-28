# Brief: red team of gororoba-quantum PR 1056 (a5-type-rule-normal-form)

Read first: WORKSPACE/AGENTS.md, then the sections "Comments, commits and pull-request detail" and "Reviews and merges detail" of WORKSPACE/gororoba-infrastructure/workspace/reference.md, then WORKTREE/AGENTS.md and scripts/AGENTS.md there. Work read-only: change no file (print your report as your answer); never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents. Computation does not run on this machine (the build host): run it over the compute workstation (`ssh the compute workstation`) in the checkout WORKTREE there, which is at commit ba57ec7a6 with a clean tree (`git log -1` there confirms it), writing only under a scratch directory you create in SCRATCH there, each computation under 15 minutes.

Material: gororoba-quantum pull request 1056, branch a5-type-rule-normal-form, head ba57ec7a6, worktree WORKTREE (the same path on the workstation, with "$HOME/venvs/iqm-pin/bin/python" as PYTHON and Singular 4.4.1 on the path). Read the change with `git -C WORKTREE diff origin/main...HEAD`. Files: scripts/a5_type_rule_normal_form.py, docs/evidence/a5-nullity-transitions/type-rule-normal-form.json, README.md there (statement 24, Predictions, Replay), fifth-round-predictions.md (pushed in 54ed22e65 before any run), docs/evidence/a5-exceptional-fibers/ledger.tsv (rows A5-667, A5-671, A5-678, A5-682, A5-683), tests/gororoba_quantum/test_a5_type_rule_normal_form.py, ci/gates.json, docs/design/a5-nullity-transitions-program.md (T2). Prior art: Biss, Dugger, Isaksen, arXiv math/0511691 (Proposition 12.1, Lemmas 9.9, 14.2, 14.3, Theorem 14.6 and its proof on pages 22 to 26); fetch it from arXiv if you need the text.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. J_k lies in the commutant of the compression pencil at every alpha in H with alpha^2 != -1 (A5-682). Support: Singular syzygies F of L_y over Q[a0..a3] (8 generators, rank 8 at a point) satisfy L_y F = 0, L_y J_k F = 0 and the 31 identities F^T L_w J_k F + (J_k F)^T L_w F = 0 as polynomial identities; constant nullity 8 on Case 1 by Theorem 14.6 makes the kernel continuous, and the conditions are closed. Status: proved (certificate plus argument). Falsifier: a Case-1 alpha where J_k fails; a gap in the continuity argument (for instance the kernel not continuous where F drops rank, or the B-form criterion F^T L_w J F + (J F)^T L_w F = 0 not equivalent to commuting with G^-1 F^T L_w F).
2. The normal-form moves (common scaling, a slotwise octonion automorphism) preserve the pencil type, and the zero-half points with dim A = 4 form two orbits (Proposition 12.1 and G_2 transitivity on orthonormal imaginary pairs). Status: argument plus one exact point. Falsifier: a W8 point with dim A > 0 not reached by the normal form or the two orbits.
3. On alpha in <1, k> the commutant has dimension at least 4 at every point; off it the commutant is exactly C at a generic alpha (A5-682). Support: syzygies Z of N_w P Z = Z P N_w, P the adjugate of the Gram matrix; ranks 4 and 2. Falsifier: a plane point with commutant below 4; the adjugate formulation admitting spurious solutions where det G = 0.
4. dim A = 4 exactly on <1, k> and 2 elsewhere (A5-683), from a1 a2 = k, b1 b2 = |alpha|^2 k and Lemmas 14.2, 14.3, 9.9. Falsifier: an alpha off the plane with dim A = 4; a misreading of Lemma 14.3.
5. README sentences and ledger rows state exactly what the record computes or proves; the open parts (upper bounds at special alpha, dim A = 0) are stated as open. Falsifier: a sentence without a require in validate, or an overstated status word.

## Your role

You are a red-teamer: try to break each claim with the cheapest decisive check over the compute workstation. Look especially for: a Case-1 alpha where the commutant exceeds C off the plane (an exception to the open upper bound); a gap in the continuity argument; a W8 point with dim A > 0 outside the normal form and the zero-half orbits; and a proof route for dim A = 0 (type R).

## Questions to answer

- Defects in the script, the record and the documents, with file:line: correctness of each computation, controls that cannot fail, README sentences without a require, gate entries.
- Whether commits, PR body and comments follow the workspace rules.
- A route to the open upper bound (commutant exactly C off the plane at every alpha) with its cheapest decisive test.

Report ranked by consequence, every claim tied to a file:line, a command with its output, or a theorem name, each marked proved, computed, measured or hypothesis. Print it as your answer, under 200 lines.
