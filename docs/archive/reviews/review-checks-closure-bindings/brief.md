# Review brief: review_checks.py lint repair (PR 1188, issue 1122)

Read first: the workspace guide at ~/Projects/gororoba-workspace/AGENTS.md, then AGENTS.md in this repository.

Material: this worktree, branch review-checks-closure-bindings, head a6fa85919. Read the change through `git diff origin/main...HEAD`. Files:
- docs/evidence/a5-twist-form-reductions/review-checks/review_checks.py
- docs/evidence/a5-twist-form-reductions/review-checks/result.json
- docs/evidence/a5-twist-form-reductions/proofs.md (run paragraph near line 140)

Claims, each with its falsifier:
1. Every B023 closure in the original script (`phi` in K1; `dot`, `mv`, `tf_`, `e`, `g` in K2; `put` in `h_ops`) was called only inside the loop iteration that defined it, so the original result had no late-binding defect. Falsifier: a call of one of these after its loop step advanced, or a closure stored and called later.
2. The repaired script computes the same values: hoisted `phi`/`dot`/`mv` and default-argument binding of `tf_`, `e`, `put` read the same objects as before. Falsifier: a default argument that captures a different object than the original free variable (for example, bound before the variable's last assignment in the iteration), or a renamed variable (`left`/`right`, `sreal`, `jv`, `bsym`, `us`) with a missed occurrence that now reads a stale global.
3. `strict=True` on every zip changes no result: each zipped pair has equal lengths. Falsifier: a zip whose inputs differ in length on some path.
4. The commit "ruff format and import order" changes formatting and import order only. Falsifier: a token-level change other than whitespace, parentheses, trailing commas and import order. Note that the reordered imports follow sys.path inserts.
5. proofs.md states the digests correctly: script sha256 8a0f1f8b42f6cca8ca4dbe35e84b85c76fc3198fd1f69a5f96223e2f52d6bfcf, result.json sha256 644ad9e5bd3d8e0f4472b76aca483f5d6db2c5115e52ce6bfab09ae55dbdc3ff (run sha256sum).
6. The seed literals 30465, 26549, 56175, 20016 keep their values and rows in docs/evidence/qrng_seeds/allocations.json.

Measured evidence (on the compute workstation, not reproducible in a read-only sandbox): the original script and the repaired one, run against a 3fb646637 checkout, both reproduce the committed result.json (e23dd698...) in every key but `seconds`, with zero failures. The source gates sources-120..122 pass at the head.

Output: a numbered list of findings, each with file:line, the claim it attacks, the evidence and a severity (important, nit). State "no finding" per claim where none survives. Edit no file. Spawn no subagents.
