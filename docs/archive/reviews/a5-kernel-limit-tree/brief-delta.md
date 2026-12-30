# Brief: delta read of gororoba-quantum PR 1384 (kernel-limit tree), 8a6f1a132..4f1364cc0

Read first: WORKSPACE/AGENTS.md, then
INFRASTRUCTURE/workspace/reviews.md, then AGENTS.md of this worktree.
Work read-only: change no file except your report; never commit, push, stash, submit to a provider or start a cloud
resource; spawn no subagents. You may run git and $PYTHON (export
GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 GOROROBA_WORKERS=2) under 5 minutes, in a scratch directory outside
the repository.

Material: `git diff 8a6f1a132..4f1364cc0` in this worktree (WORKTREE,
branch a5/kernel-limit-tree). Earlier readers' findings and their dispositions are in
docs/archive/reviews/a5-kernel-limit-tree/README.md; read the delta, not the whole head again.

## Claims under review (each a claim; justify or falsify)

1. Each require added in ba9e89a20 (whole_kernel_degrees, nullity_counts_on_rank8 == {"0": 514}, traces over distinct
   planes == ["0", "2"]) checks the README sentence it backs. Falsifier: a require that passes for another reason, or a
   README or ledger sentence of the delta with no require.
2. The E6 rewording (indicator length j = k at a level with nonzero low part, j = k - 1 at a level with zero low part and
   bit k - 1 set; "the sign factor D of L_(e_m) = X^m D") matches `unrolled` in scripts/a5_kernel_limit_tree.py.
   Falsifier: a level whose emitted indicator length differs.
3. Switching plane_summary from all ordered pairs to combinations changes no other recorded field than "traces".
   Falsifier: another result.json field that changed in the delta for that reason.
4. The review record's dispositions add up to the findings of the three retained reports and the Advisor rows.
   Falsifier: a finding without a row, or a "Fixed" row whose fix is absent from the delta.

Report ranked by consequence, every claim tied to a file:line or a command with its output, marked proved, computed or
hypothesis, under 80 lines.
