# Brief: exact certificate of the Iso -> N- lift (gororoba-quantum PR 1113, head 78b6669e0)

Read first: WORKSPACE/AGENTS.md, then the sections "Comments, commits and pull-request detail" and "Reviews and merges detail" of WORKSPACE/gororoba-infrastructure/workspace/reference.md, then AGENTS.md of the worktree. Work read-only: change no file (your report is captured from your output); never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents.

**Where computation runs.** This machine is the owner's interactive workstation and takes no computation: read files here, but run every Python, Singular or test command on the compute workstation, ssh (host alias withheld), in the worktree `~/worktrees/gororoba-quantum/a5-iso-lift-column-certificate` (detached at 78b6669e0), with `GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096` and the interpreter `~/.cache/gororoba-quantum/ci-py3.14.7/bin/python3`, scratch under `~/scratch/review-1113-<your-name>`, each command under 10 minutes. If your sandbox cannot reach that host, read only and mark every computed claim you could not rerun.

Role: red-teamer. Try to break the certificate: find a tampered certificate, a wrong lift, a non-unit witness or a misread frame that the checker accepts, or a claim in the README or ledger that the certificate does not support. Prefer one decisive counterexample over style notes.

Material: branch a5-iso-lift-column-certificate; read the change with `git diff origin/main...HEAD` (it includes a merge of main; the PR's own files are under docs/evidence/a5-exceptional-fibers/working/runs/iso-lift-column-certificate/, ledger row A5-731, the status-note T1 rows, ci/gates.json entries core-a5-iso-lift-column-certificate*). Inputs it reads: ../iso-induced-slice-map/map-im-qi.sing and induced-im.json (ledger row A5-727). The Lean identity cited: gororoba-math lean/GororobaMath/LinearAlgebra/PfaffianBlock.lean (Matrix.schur_pfaffian_six).

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. For each of the 17 columns, H_j - sum_k Lm[k, j] PF_(sel k) equals the exported combination of J_g, v u0 - 1 and s_r PF_p in Q(i)[s1..s9, v], with Lm = inverse(transpose(G)) from the retained map. Status: computed (check_column.py, python-flint). Falsifier: a nonzero residual, or a checker path that trusts an exported polynomial it should recompute.
2. For each of the 126 PF_q, PF_q - sum_k c_qk PF_(sel k) equals the exported combination (span.txt), with constant c_qk. Status: computed. Falsifier: a residual or a non-constant coefficient that passes.
3. u0(0) != 0; w and J_g lie in Q(i)[s1..s9]; w(0) != 0; w J_g lies in J0 with the exported cofactors; so J_g O = J0 O in the local ring at the origin. Status: computed plus algebra. Falsifier: a witness that is not a unit of O, or J0 parsed differently from the retained script.
4. Hence the selected classes span I_W/mI_W, [H_j] = sum_k Lm[k, j] [PF_(sel k)], I_H = I_W modulo J0 (Nakayama), and Lm is the matrix the chart identification induces. Status: deduction (README "What it establishes"). Falsifier: a step that needs more than items 1 to 3 (for example localization at a point where w or u0 vanishes, or a frame mismatch between N_H and W).
5. Not covered and so stated: independence of the 17 classes, the germ J0 itself, the local-product step of A5-598. Status: scope. Falsifier: any text that claims one of them.
6. The self-test controls fail for their named reasons. Status: computed. Falsifier: a control that fails for another reason, or a tamper of column-*.txt, span.txt or unit.txt that --check accepts.

## Questions to answer

- Defects in code, certificates, README and ledger row, with file:line.
- What is the cheapest next certificate for independence of the 17 classes, and for the other three maps (E8-bar, X, W8)?
- Conjecture where nothing is posited, with falsifier and cheapest test.

Report ranked by consequence, every claim tied to a file:line, a command with its output, or a theorem name, each marked proved, computed, measured or hypothesis. Print it as your answer, under 150 lines.
