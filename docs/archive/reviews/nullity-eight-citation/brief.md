# Review brief: citation of the Lean proof of statement 12 (gororoba-quantum pull request 1424)

Read first: workspace/AGENTS.md, the section "Comments, commits and pull-request detail" of workspace/reference.md, workspace/reviews.md, then AGENTS.md of the worktree. Work read-only: edit no tracked file and add no file to the worktree; never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents. Read no credential, key, token or login file (credential paths) and nothing of the private documents repositories. Do not build Lean or Mathlib on this host; read the proof, and test small levels with exact arithmetic in Python (interpreter "$PYTHON"). Keep each computation under 5 minutes and 2 threads, with scratch files in a new directory under /tmp outside every repository.

The Lean source is also on this machine: <local path>, read with `git show 4070f5249:lean/GororobaMath/CayleyDickson/HalfSupportNullity.lean`.

You review the diff `git diff origin/main...HEAD` of this worktree, read-only. Read AGENTS.md first. Write no file in the worktree, spawn no agent. The diff touches three files: docs/evidence/a5-kernel-branching/nullity-eight-proof.md, docs/evidence/a5-kernel-branching/README.md and row A5-786 of docs/evidence/a5-exceptional-fibers/ledger.tsv. The cited source is public: https://github.com/Oichkatzelesfrettschen/gororoba-math at commit 4070f5249, file lean/GororobaMath/CayleyDickson/HalfSupportNullity.lean.

Claims, each with what refutes it:

1. The four named theorems prove the three values and the divisibility of statement 12 of README.md, for real coefficients at every level. Refuted by a case of statement 12 (p pure and nonzero in A_m, |p| != 1, q a basis unit other than e_0 of A_(m+1), m >= 2) or a value that no theorem covers, or by a hypothesis of a theorem that the text omits. The kernel in the third value is written ker(R_p^2 + 1) in the README and as the eigenspace of x -> star p (p x) at t^2 = 1 in Lean; check that the dimensions agree.
2. The product convention of the Lean file, (a, b)(c, d) = (a c - star d b, d a + b star c), is the one of nullity-eight-proof.md. Refuted by a difference that changes the nullity.
3. The commit and the sha256 name the file as it stands on gororoba-math main. Refuted by another digest.
4. The limits are stated: the A_7 box and the nullities at |p| = 1 are exact computations outside the Lean proof, and the statement says nothing for p with a component outside A_m or q that is no multiple of a basis unit. Refuted by a sentence in the diff that claims more, or by one elsewhere in the repository that still says no proof checker has verified statement 12.

Report: one finding per defect, with file and line, the check you ran, and its output. Say which claims you confirmed and how. Then list what you did not check.
